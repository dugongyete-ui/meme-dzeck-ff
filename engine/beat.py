"""Ketukan musik: perkirakan tempo (BPM) dan titik ketukan dari file musik, supaya potongan video
mengikuti ketukan (ala "cut to beat"). Tanpa library tambahan: energi frekuensi -> puncak perubahan ->
autokorelasi. Hasil disimpan di data/beat.json agar tidak dihitung ulang.
  python3 engine/beat.py bahan/musik/phonk-bed-162bpm-original.mp3
ketukan(path) -> dict(bpm, offset, period) ; grid(t) -> detik ketukan terdekat ke t"""
import json, os, subprocess, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def _onset(path):
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", path, "-vn", "-ac", "1", "-ar", "22050", "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32); hop = 256; n = (len(x) - 512) // hop
    spec = np.abs(np.fft.rfft(np.stack([x[i * hop:i * hop + 512] for i in range(n)]) * np.hanning(512), axis=1))
    tepi = np.unique(np.geomspace(2, spec.shape[1], 33).astype(int))       # tepi pita frekuensi (unik, tidak ada pita kosong)
    E = np.stack([np.log1p(spec[:, a:b].mean(1)) for a, b in zip(tepi, tepi[1:])], 1)
    flux = np.concatenate([[0], np.maximum(0, np.diff(E, axis=0)).sum(1)])
    k = 32; halus = np.convolve(flux, np.ones(k) / k, "same")            # buang tren lambat, sisakan puncak
    return np.maximum(0, flux - halus), hop / 22050

def ketukan(path):
    cache = f"{ROOT}/data/beat.json"
    try: C = json.load(open(cache))
    except Exception: C = {}
    kunci = os.path.basename(path)
    if kunci in C: return C[kunci]
    flux, dt = _onset(path)
    f = flux - flux.mean(); ac = np.correlate(f, f, "full")[len(f) - 1:]
    def nilai(L): return ac[L] + .5 * ac[2 * L] if 2 * L < len(ac) else ac[L]   # utamakan periode yang harmoniknya juga kuat
    lag = np.arange(int(.28 / dt), int(1.05 / dt)); L = int(max(lag, key=nilai))   # tempo 57-214 BPM, dilipat ke 90-180
    while 60 / (L * dt) < 90: L //= 2                                        # simpan di rentang wajar 90-180 BPM (ketukan penuh)
    while 60 / (L * dt) > 180: L *= 2
    off = int(max(range(L), key=lambda o: flux[o::L].sum()))                 # fase: offset dengan puncak terbanyak
    C[kunci] = dict(bpm=round(60 / (L * dt), 1), offset=round(off * dt, 3), period=round(L * dt, 4))
    json.dump(C, open(cache, "w"), indent=1)
    return C[kunci]

class Grid:
    def __init__(self, path):
        k = ketukan(path); self.period, self.offset = k["period"], k["offset"]; self.bpm = k["bpm"]
    def terdekat(self, t):
        return self.offset + round((t - self.offset) / self.period) * self.period

if __name__ == "__main__":
    import sys
    for p in sys.argv[1:]: print(os.path.basename(p), "->", ketukan(p))
