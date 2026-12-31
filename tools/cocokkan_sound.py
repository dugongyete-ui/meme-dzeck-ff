#!/usr/bin/env python3
"""Cari sound mana dari bahan/ yang benar-benar dipakai di video referensi (sidik suara).
  python3 tools/cocokkan_sound.py   -> data/sound_referensi.json"""
import glob, json, os, subprocess, numpy as np
from concurrent.futures import ThreadPoolExecutor
SR, HOP, WIN = 16000, 320, 1024
tepi = np.unique(np.geomspace(6, 500, 41).astype(int))
def spek(p, maks=None):
    c = ["ffmpeg", "-v", "quiet", "-i", p] + (["-t", str(maks)] if maks else []) + ["-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(c, capture_output=True).stdout, np.float32)
    if len(x) < WIN * 4: return None
    fr = np.lib.stride_tricks.sliding_window_view(x, WIN)[::HOP] * np.hanning(WIN)
    a = np.abs(np.fft.rfft(fr, axis=1))
    m = np.stack([a[:, i:j].mean(1) for i, j in zip(tepi[:-1], tepi[1:])], 1)
    m = np.log(m + 1e-2)
    # tonjolan spektrum: buang warna rata-rata supaya musik latar tidak mendominasi
    return (m - np.apply_along_axis(lambda v: np.convolve(v, np.ones(7) / 7, "same"), 1, m)).astype(np.float32)
refs = sorted(glob.glob("referensi/bgas/*.mp4")); R = [spek(f) for f in refs]
batas = np.cumsum([0] + [len(r) for r in R]); A = np.concatenate(R); N = 1 << int(np.ceil(np.log2(len(A) + 400)))
FA = np.fft.rfft(A, N, axis=0); E = np.concatenate([[0], np.cumsum((A ** 2).sum(1))])
def cocok(p):
    s = spek(p, 3.0)
    if s is None or len(s) < 20: return None
    kuat = np.abs(s).sum(1); aktif = np.where(kuat > kuat.max() * .45)[0]
    if not len(aktif): return None
    awal = max(0, aktif[0] - 2); s = s[awal:awal + 100]; n = len(s)
    if n < 20: return None
    c = np.fft.irfft((FA * np.conj(np.fft.rfft(s, N, axis=0))).sum(1), N)[:len(A) - n]
    skor = c / (np.sqrt((s ** 2).sum()) * np.sqrt(np.maximum(E[n:len(A)] - E[:len(A) - n], 1e-6)))
    hasil = []
    while len(hasil) < 6:
        i = int(np.argmax(skor))
        if skor[i] < .42: break
        v = int(np.searchsorted(batas, i, "right") - 1)
        hasil.append((os.path.basename(refs[v])[:2], round((i - batas[v]) * HOP / SR, 2), round(float(skor[i]), 3)))
        skor[max(0, i - n):i + n] = 0
    return (os.path.basename(p), round(n * HOP / SR, 2), hasil) if hasil else None
files = sorted(glob.glob("bahan/sound/*.mp3"))
res = [r for r in ThreadPoolExecutor(2).map(cocok, files) if r]
res.sort(key=lambda r: -max(h[2] for h in r[2]))
json.dump([dict(file=a, durasi=b, muncul=c) for a, b, c in res], open("data/sound_referensi.json", "w"), indent=0)
for lo in (.7, .6, .5, .42): print(">=", lo, sum(max(h[2] for h in c) >= lo for _, _, c in res))
for a, b, c in res[:45]: print(f"{a[:48]:48} {b:4} {c[:3]}")
