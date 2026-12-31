#!/usr/bin/env python3
"""Detektor kill/knock Free Fire otomatis (ide killfeed montage_maker, tanpa OCR).

Banner kill FF muncul di tengah-atas layar (sayap + teks emas/putih).
Alat ini memindai TIAP frame, mengukur piksel terang-emas di ROI banner,
dan mencatat frame saat banner MUNCUL (lonjakan), bukan selama banner tampil.

  python3 tools/deteksi_kill.py gameplay.mp4
Keluaran: daftar frame + detik kandidat kill/knock, siap jadi EVENTS config.
Tetap verifikasi dengan lembar kontak (engine/cari_momen.py) sebelum render.
"""
import sys, cv2, numpy as np

def detect(path):
    cap = cv2.VideoCapture(path); fps = cap.get(5) or 30
    W = int(cap.get(3)); H = int(cap.get(4))
    # ROI banner: tengah-atas, relatif supaya skala ke resolusi apa pun
    x0, x1 = int(W * .40), int(W * .60); y0, y1 = int(H * .07), int(H * .15)
    scores = []; i = 0
    while True:
        ok, f = cap.read()
        if not ok: break
        roi = f[y0:y1, x0:x1].astype(np.int16)
        b, g, r = roi[..., 0], roi[..., 1], roi[..., 2]
        gold = ((r > 170) & (g > 130) & (b < 130)).mean()          # teks/sayap emas
        bright = ((r > 215) & (g > 215) & (b > 200)).mean()        # teks putih banner
        scores.append(gold * 2 + bright); i += 1
    s = np.array(scores)
    # banner muncul = skor naik tajam melewati ambang, lalu tahan (cooldown 1,2 dtk)
    events = []; last = -999
    for i in range(2, len(s)):
        if s[i] > .045 and s[i] - s[i - 2] > .03 and i - last > fps * 1.2:
            events.append(i); last = i
    return fps, events, s

if __name__ == "__main__":
    fps, events, s = detect(sys.argv[1])
    print(f"{len(s)} frame dipindai, {len(events)} kandidat kill/knock:")
    for i in events:
        print(f"  frame {i:5d}  {i / fps:7.2f} dtk  skor {s[i]:.3f}")
