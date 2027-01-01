#!/usr/bin/env python3
"""Cari kejadian efek di setiap frame video referensi -> data/efek_referensi.json
  python3 tools/analisis_efek.py referensi/bgas/*.mp4"""
import sys, os, json, cv2, numpy as np
from multiprocessing import Pool
def runtut(m, minimal, celah=2):
    i = np.where(m)[0]; out = []
    for k in i:
        if out and k - out[-1][1] <= celah: out[-1][1] = int(k)
        else: out.append([int(k), int(k)])
    return [(a, b) for a, b in out if b - a + 1 >= minimal]
def satu(f):
    c = cv2.VideoCapture(f); prev = None; R = []
    while True:
        ok, a = c.read()
        if not ok: break
        s = cv2.resize(a, (240, 180)); g = cv2.cvtColor(s, cv2.COLOR_BGR2GRAY); hsv = cv2.cvtColor(s, cv2.COLOR_BGR2HSV)
        d = sc = rot = tx = 0.0
        if prev is not None:
            d = float(cv2.absdiff(g, prev).mean())
            p = cv2.goodFeaturesToTrack(prev, 80, .02, 6)
            if p is not None and d < 35:
                q, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, p, None)
                if st.sum() > 12:
                    M, inl = cv2.estimateAffinePartial2D(p[st == 1], q[st == 1])
                    if M is not None and inl.sum() > 10:
                        sc = float(np.hypot(M[0, 0], M[1, 0]) - 1); rot = float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
                        tx = float(np.hypot(*(M @ [120, 90, 1] - [120, 90])))
        b, gg, r = s.reshape(-1, 3).mean(0)
        gelap_tepi = g[:, :30].mean() + g[:, -30:].mean()
        R.append((d, sc, rot, tx, g.mean(), hsv[..., 1].mean(), r - (gg + b) / 2, gg - (r + b) / 2, b - (r + gg) / 2,
                  cv2.Laplacian(g, cv2.CV_32F).var(), g[50:130, 70:170].mean() * 2 - gelap_tepi))
        prev = g
    d, sc, rot, tx, terang, sat, merah, hijau, biru, tajam, sorot = np.array(R).T
    halus = np.convolve(sc, np.ones(5) / 5, "same")
    E = dict(
        potong=[(a, b) for a, b in runtut(d > 38, 1, 4)],
        zoom_masuk=runtut(halus > .012, 4), zoom_keluar=runtut(halus < -.012, 4),
        zoom_hentak=runtut(sc > .06, 1), putar=runtut(np.abs(rot) > 1.2, 3), guncang=runtut((tx > 4) & (np.abs(sc) < .03), 5),
        beku=runtut(d < .45, 12), kilat_putih=runtut(terang > 205, 2), gelap=runtut((terang < 45) & (terang > 8), 6),
        hitam=runtut(terang <= 8, 3), hitam_putih=runtut((sat < 20) & (terang > 25) & (terang < 200), 8),
        tint_merah=runtut(merah > 35, 4), tint_hijau=runtut(hijau > 25, 4), tint_biru=runtut(biru > 35, 6),
        buram=runtut((tajam < np.median(tajam) * .25) & (terang > 30) & (terang < 200), 4), sorot=runtut(sorot > 110, 10))
    return os.path.basename(f)[:2], dict(frame=len(R), efek=E)
if __name__ == "__main__":
    H = dict(Pool(2).map(satu, sorted(sys.argv[1:])))
    json.dump(H, open("data/efek_referensi.json", "w"))
    menit = sum(v["frame"] for n, v in H.items() if n not in ("14", "17", "19")) / 1800
    for k in H["01"]["efek"]:
        semua = [(b - a + 1) / 30 for n, v in H.items() if n not in ("14", "17", "19") for a, b in v["efek"][k]]
        dipakai = sum(bool(v["efek"][k]) for n, v in H.items() if n not in ("14", "17", "19"))
        print(f"{k:12} {len(semua):4} kali {len(semua)/menit:5.1f}/menit  median {np.median(semua) if semua else 0:.2f} dtk  di {dipakai}/20 video")
