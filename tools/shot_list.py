#!/usr/bin/env python3
"""Daftar shot + BPM otomatis (ide dari rea-video, ditulis ulang ringan untuk meme FF).

  python3 tools/shot_list.py <video.mp4> [--out hasil.json]

Keluaran JSON + ringkasan teks: batas tiap shot (frame & detik), durasi shot,
rata-rata durasi, dan perkiraan BPM musik dari onset audio.
rea-video sendiri tidak dipakai: klasifikasinya (live/AI/3D) salah untuk
gameplay dan deteksi stiker/SFX-nya nyaris kosong di referensi kita;
yang berguna cuma daftar shot dan BPM, jadi dua itu yang diambil.
"""
import sys, os, json, subprocess, wave
import numpy as np
import cv2

def shot_list(video, ambang=0.45, min_jarak=6):
    cap = cv2.VideoCapture(video)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    batas, prev, i = [0], None, 0
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        kecil = cv2.resize(fr, (160, 120))
        hist = cv2.calcHist([kecil], [0, 1, 2], None, [16, 16, 16],
                            [0, 256, 0, 256, 0, 256]).flatten()
        hist = hist / (hist.sum() + 1e-9)
        if prev is not None:
            beda = 0.5 * np.abs(hist - prev).sum()
            if beda > ambang and i - batas[-1] >= min_jarak:
                batas.append(i)
        prev, i = hist, i + 1
    cap.release()
    shots = []
    for a, b in zip(batas, batas[1:] + [i]):
        shots.append({"mulai_frame": a, "selesai_frame": b,
                      "mulai_detik": round(a / fps, 3),
                      "durasi_detik": round((b - a) / fps, 3)})
    return fps, i, shots

def bpm(video):
    tmp = "/tmp/shot_list_audio.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video,
                    "-ac", "1", "-ar", "22050", tmp], check=True)
    wf = wave.open(tmp, "rb"); sr = wf.getframerate()
    aud = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32) / 32768
    hop = 512
    energi = np.array([np.sqrt((aud[j:j + hop] ** 2).mean() + 1e-12)
                       for j in range(0, len(aud) - hop, hop)])
    onset = np.maximum(0, np.diff(np.log(energi + 1e-6)))
    onset = onset - onset.mean()
    kor = np.correlate(onset, onset, "full")[len(onset) - 1:]
    lo, hi = int(60 * sr / hop / 200), int(60 * sr / hop / 60)  # 60-200 BPM
    lag = lo + int(np.argmax(kor[lo:hi]))
    return round(60 * sr / hop / lag, 1)

def main():
    video = sys.argv[1]
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None
    fps, nframe, shots = shot_list(video)
    hasil = {"video": os.path.basename(video), "fps": fps, "frame": nframe,
             "durasi_detik": round(nframe / fps, 2), "jumlah_shot": len(shots),
             "rata_rata_shot_detik": round(np.mean([s["durasi_detik"] for s in shots]), 2),
             "bpm_perkiraan": bpm(video), "shots": shots}
    if out:
        json.dump(hasil, open(out, "w"), indent=1)
    print(f"{hasil['video']}: {hasil['durasi_detik']} dtk, {hasil['jumlah_shot']} shot, "
          f"rata-rata {hasil['rata_rata_shot_detik']} dtk/shot, BPM ~{hasil['bpm_perkiraan']}")
    for s in shots:
        print(f"  {s['mulai_detik']:6.2f}s  frame {s['mulai_frame']:5d}  durasi {s['durasi_detik']:.2f}s")

if __name__ == "__main__":
    main()
