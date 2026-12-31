#!/usr/bin/env python3
"""Bandingkan angka gaya hasil edit dengan video referensi.
  python3 tools/banding.py hasil.mp4 referensi/bgas/*.mp4   (referensi mentah dilewati otomatis)"""
import sys, cv2, numpy as np
def ukur(f):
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
hasil = ukur(sys.argv[1]); ref = [r for r in map(ukur, sys.argv[2:]) if r["potong_per_menit"] > 8]
print(f"{'ukuran':18} {'hasil':>7}   rentang tengah {len(ref)} referensi")
for k, v in hasil.items():
    q = np.percentile([r[k] for r in ref], [25, 75])
    print(f"{k:18} {v:7.1f}   {q[0]:.1f} - {q[1]:.1f}" + ("" if q[0] <= v <= q[1] else "   <- di luar"))
