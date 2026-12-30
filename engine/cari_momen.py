#!/usr/bin/env python3
"""Cari momen di gameplay baru.
  python3 engine/cari_momen.py gameplay.mp4                -> momen/lembar_*.jpg (tiap 0,5 dtk)
  python3 engine/cari_momen.py gameplay.mp4 42.0 44.0      -> momen/detail.jpg (tiap 2 frame, tertulis nomor frame)"""
import sys, os, cv2, numpy as np
cap = cv2.VideoCapture(sys.argv[1]); fps = cap.get(5); n = int(cap.get(7)); os.makedirs("momen", exist_ok=True)
detail = len(sys.argv) > 3
want = range(int(float(sys.argv[2]) * fps), int(float(sys.argv[3]) * fps), 2) if detail else range(0, n, int(round(fps / 2)))
want = set(want); cells = []; page = 0
def save(c, name):
    while len(c) % 6: c.append(np.zeros_like(c[0]))
    cv2.imwrite(name, np.vstack([np.hstack(c[i:i + 6]) for i in range(0, len(c), 6)]))
for i in range(max(want) + 1):
    ok, f = cap.read()
    if not ok: break
    if i not in want: continue
    g = cv2.resize(f, (320, 240) if detail else (240, 180)); cv2.rectangle(g, (0, 0), (130, 18), (0, 0, 0), -1)
    cv2.putText(g, f"f{i} {i / fps:.1f}s", (2, 13), 0, .45, (0, 255, 255), 1); cells.append(g)
    if not detail and len(cells) == 48: save(cells, f"momen/lembar_{page:02d}.jpg"); page += 1; cells = []
if cells: save(cells, "momen/detail.jpg" if detail else f"momen/lembar_{page:02d}.jpg")
print("lihat folder momen/")
