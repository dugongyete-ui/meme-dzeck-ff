#!/usr/bin/env python3
"""Audit referensi per frame: hitung metrik TIAP frame, deteksi event efek.

  python3 tools/audit_frame.py <video.mp4> [--outdir /tmp/audit]
Keluaran:
  frames.csv   : satu baris per frame (frame, detik, terang, merah, hitam, bar-atas,
                 bar-bawah, beda-ke-frame-sebelumnya, geser-x, geser-y, saturasi, rms-audio)
  events.txt   : daftar event terdeteksi (potongan adegan, kilat, merah, gepeng, hitam, goyang, onset suara)
  sheets/      : lembar kontak 15 frame x 4 (utk dibaca mata)
Cocok untuk video 30 fps 4:3 ala referensi; semua ambang mudah diubah.
"""
import os, sys, subprocess, csv, math
import numpy as np
import cv2

def run(video, outdir):
    os.makedirs(f"{outdir}/sheets", exist_ok=True)
    cap = cv2.VideoCapture(video)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    W = int(cap.get(3)); H = int(cap.get(4))
    # audio mono 48k
    wav = f"{outdir}/audio.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-ac", "1", "-ar", "48000", wav], check=True)
    import wave as wavmod
    wf = wavmod.open(wav, "rb"); sr = wf.getframerate(); nch = wf.getnchannels()
    sw = wf.getsampwidth()
    raw = wf.readframes(wf.getnframes())
    if sw == 2: aud = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    else: aud = np.frombuffer(raw, np.uint8).astype(np.float32) / 255 - .5
    if nch > 1: aud = aud.reshape(-1, nch).mean(1)

    rows = []; prev = None; prev_small = None
    idx = 0
    while True:
        ok, f = cap.read()
        if not ok: break
        small = cv2.resize(f, (190, 144), interpolation=cv2.INTER_AREA)
        b, g, r = f[..., 0].astype(np.float32), f[..., 1].astype(np.float32), f[..., 2].astype(np.float32)
        terang = float(b.mean() * .114 + g.mean() * .587 + r.mean() * .299)
        merah = float(np.maximum(0, r - (g + b) / 2).mean())
        hitam = float((terang and 0) or ((b < 12) & (g < 12) & (r < 12)).mean())
        # bar: baris hitam berurutan dari atas/bawah (baris dengan rerata < 10)
        rowmean = f.mean(axis=(1, 2))
        atas = int(np.argmax(rowmean > 10)) if rowmean[0] < 10 else 0
        bawah = int(np.argmax(rowmean[::-1] > 10)) if rowmean[-1] < 10 else 0
        hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
        sat = float(hsv[..., 1].mean())
        beda = 0.0; dx = dy = 0.0
        if prev is not None:
            beda = float(np.abs(small.astype(np.int16) - prev.astype(np.int16)).mean())
            if beda < 30:
                g1 = cv2.cvtColor(prev_small, cv2.COLOR_BGR2GRAY).astype(np.float32)
                g2 = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY).astype(np.float32)
                h1, w1 = g1.shape
                try:
                    (sx, sy), _ = cv2.phaseCorrelate(g1, g2); dx, dy = float(sx), float(sy)
                except Exception: pass
        a0 = int(idx * sr / fps); a1 = int((idx + 1) * sr / fps)
        rms = float(np.sqrt((aud[a0:a1] ** 2).mean() + 1e-12)) if a1 <= len(aud) else 0.0
        rows.append(dict(frame=idx, t=idx / fps, terang=terang, merah=merah, hitam=hitam,
                         bar_atas=atas, bar_bawah=bawah, beda=beda, dx=dx, dy=dy, sat=sat, rms=rms))
        prev = small; prev_small = small; idx += 1
    with open(f"{outdir}/frames.csv", "w", newline="") as fh:
        w_ = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w_.writeheader(); w_.writerows(rows)

    # ---------- deteksi event
    ev = []
    T = [r["terang"] for r in rows]; M = [r["merah"] for r in rows]; D = [r["beda"] for r in rows]
    def lab(f, s): ev.append((f, f / fps, s))
    for i in range(len(rows)):
        r = rows[i]
        if r["beda"] > 34: lab(i, "POTONG/ganti besar")
        elif r["beda"] > 22 and i and rows[i - 1]["beda"] < 12: lab(i, "potongan?")
        if r["terang"] > 215: lab(i, f"TERANG {r['terang']:.0f}")
        if r["merah"] > 26: lab(i, f"MERAH {r['merah']:.0f}")
        if r["hitam"] > .93: lab(i, "HITAM")
        if r["bar_atas"] > 22 and r["bar_bawah"] > 22: lab(i, f"BAR gepeng atas={r['bar_atas']} bawah={r['bar_bawah']}")
        if abs(r["dx"]) + abs(r["dy"]) > 3.5 and r["beda"] < 30: lab(i, f"GOYANG dx={r['dx']:.1f} dy={r['dy']:.1f}")
        if i and r["rms"] - rows[i - 1]["rms"] > .12 and r["rms"] > .18: lab(i, f"SUARA naik rms={r['rms']:.2f}")
        if i and rows[i - 1]["rms"] - r["rms"] > .12 and rows[i - 1]["rms"] > .2: lab(i, f"SUARA turun")
    with open(f"{outdir}/events.txt", "w") as fh:
        lastt = -9; lastk = ""
        for f, t, s in ev:
            fh.write(f"{f:5d} {t:7.2f} {s}\n")
    print(f"{len(rows)} frame -> {outdir}/frames.csv ; event {len(ev)}")

    # ---------- lembar kontak 15x4 (setiap frame, per detik) — untuk membaca mata
    cap = cv2.VideoCapture(video); i = 0; sheet = []; sn = 0
    while True:
        ok, f = cap.read()
        if not ok: break
        t = cv2.resize(f, (190, 144))
        cv2.putText(t, f"{i}", (4, 14), 0, .45, (0, 0, 0), 3); cv2.putText(t, f"{i}", (4, 14), 0, .45, (255, 255, 0), 1)
        sheet.append(t); i += 1
        if len(sheet) == 15:
            cv2.imwrite(f"{outdir}/sheets/s{sn:03d}.jpg", np.vstack([np.hstack(sheet[k:k + 5]) for k in range(0, 15, 5)])); sn += 1; sheet = []
    if sheet:
        while len(sheet) < 15: sheet.append(np.zeros((144, 190, 3), np.uint8))
        cv2.imwrite(f"{outdir}/sheets/s{sn:03d}.jpg", np.vstack([np.hstack(sheet[k:k + 5]) for k in range(0, 15, 5)]))
    print(f"lembar kontak: {sn + 1} -> {outdir}/sheets/")

if __name__ == "__main__":
    vid = sys.argv[1]; out = sys.argv[sys.argv.index("--outdir") + 1] if "--outdir" in sys.argv else "/tmp/audit"
    run(vid, out)
