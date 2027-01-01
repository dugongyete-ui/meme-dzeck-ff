#!/usr/bin/env python3
"""QA otomatis setelah render (dipanggil build.sh setelah selesai; hanya memberi peringatan, tidak menggagalkan build).
  python3 tools/qa.py video/video-09        -> cek hasil/<nama>-1280x960.mp4 dan hasil/<nama>-WA-12MB.mp4
Yang dicek: (1) angka gaya dibanding video referensi (referensi/*.mp4): potongan/menit, % kilat, % hitam, % goyang;
(2) ketentuan: 1280x960, 30 fps, loudness rata-rata -14 LUFS (maks -12,5), puncak di bawah 0, versi WA sekitar 12 MB.
Hasil ukur referensi disimpan di data/qa_referensi.json supaya tidak dihitung ulang tiap render."""
import glob, json, os, re, subprocess, sys
import cv2, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def ukur(f):                                   # sama dengan tools/banding.py
    c = cv2.VideoCapture(f); prev = None; n = cut = kilat = hitam = goyang = 0; last = -9
    while True:
        ok, a = c.read()
        if not ok: break
        g = cv2.cvtColor(cv2.resize(a, (160, 120)), cv2.COLOR_BGR2GRAY).astype(np.float32)
        kilat += g.mean() > 215; hitam += g.mean() < 12
        if prev is not None:
            d = np.abs(g - prev).mean()
            if d > 38 and n - last > 4: cut += 1; last = n
            elif d >= .6:
                (x, y), r = cv2.phaseCorrelate(prev, g); goyang += r > .25 and 2 < np.hypot(x, y) < 30
        prev = g; n += 1
    return dict(detik=n / 30, potong_per_menit=cut / n * 1800, persen_kilat=100 * kilat / n, persen_hitam=100 * hitam / n, persen_goyang=100 * goyang / n)

def probe(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height,r_frame_rate:format=duration", "-of", "json", f], capture_output=True, text=True)
    return json.loads(r.stdout or "{}")

def loudness(f):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    s = r.stderr[r.stderr.rfind("Summary:"):]
    I = re.search(r"I:\s+(-?[\d.]+) LUFS", s); P = re.search(r"Peak:\s+(-?[\d.]+) dBFS", s)
    return (float(I.group(1)) if I else None, float(P.group(1)) if P else None)

def referensi():
    cache = f"{ROOT}/data/qa_referensi.json"
    try: C = json.load(open(cache))
    except Exception: C = {}
    for f in sorted(glob.glob(f"{ROOT}/referensi/*.mp4")):
        k = os.path.basename(f); sz = os.path.getsize(f)
        if C.get(k, {}).get("ukuran") != sz:
            C[k] = dict(ukuran=sz, hasil=ukur(f)); json.dump(C, open(cache, "w"), indent=1)
    return [v["hasil"] for k, v in C.items() if os.path.exists(f"{ROOT}/referensi/{k}")]

def main(vdir):
    nama = os.path.basename(vdir.rstrip("/")); M = f"{ROOT}/hasil/{nama}-1280x960.mp4"; C = f"{ROOT}/hasil/{nama}-WA-12MB.mp4"
    if not os.path.exists(M): sys.exit(f"QA: hasil belum ada ({M})")
    h = ukur(M); refs = referensi(); p = probe(M); v = (p.get("streams") or [{}])[0]
    I, P = loudness(M); wa = os.path.getsize(C) / 1e6 if os.path.exists(C) else None
    print(f"\nQA {nama}  ({h['detik']:.1f} dtk, {len(refs)} referensi)")
    print(f"  {'ukuran':18s} {'hasil':>8s}   {'rentang referensi':>18s}")
    for k in ("potong_per_menit", "persen_kilat", "persen_hitam", "persen_goyang"):
        q = [min(r[k] for r in refs), max(r[k] for r in refs)] if refs else None
        status = "" if q is None or q[0] - .15 * max(q[1], 1) <= h[k] <= q[1] + .15 * max(q[1], 1) else "   <- di luar rentang referensi"
        print(f"  {k:18s} {h[k]:8.1f}   {('%5.1f - %5.1f' % tuple(q)) if q else '   (tidak ada)':>18s}{status}")
    cek = [("rasio 1280x960", v.get("width") == 1280 and v.get("height") == 960, f"{v.get('width')}x{v.get('height')}"),
           ("30 fps", abs(eval(v.get("r_frame_rate", "0/1")) - 30) < .1, v.get("r_frame_rate")),
           ("loudness rata-rata -14 LUFS (maks -12,5)", I is not None and -17 <= I <= -12.5, f"{I} LUFS"),
           ("puncak di bawah 0 dB", P is not None and P < -.3, f"{P} dBTP"),
           ("versi WA sekitar 12 MB (9-14)", wa is not None and 9 <= wa <= 14, f"{wa:.1f} MB" if wa else "belum ada")]
    for nama_c, ok, nilai in cek: print(f"  {'OK ' if ok else 'PERINGATAN':10s} {nama_c:40s} {nilai}")

if __name__ == "__main__": main(sys.argv[1])
