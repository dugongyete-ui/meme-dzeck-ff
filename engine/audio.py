#!/usr/bin/env python3
"""Suara: musik + suara game (ikut kecepatan video, nada tetap) + SFX yang dikunci ke momen.
   python3 engine/audio.py video/video-02   -> build/mix.wav"""
import sys, subprocess, wave, json, os, numpy as np
from render import Project, asset, FPS
SR = 48000
VOL = {"musik": .14, "suara_game": .085, "klip": .9, "sfx": .9, "turun_saat_sfx": .5,
       "turun_saat_klip": .3, "game_saat_klip": .2, "fade_musik_awal": .5, "fade_musik_akhir": 2.0}
try:
    VOL.update(json.load(open(os.path.join(os.path.dirname(__file__), "..", "data", "gaya.json"))).get("volume", {}))
except Exception:
    pass
def kurva(n, a, b):  # cosine halus a -> b
    return a + (b - a) * (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, max(n, 1))))
def haluskan(x, ms=60):  # rata-rata bergerak, menghilangkan patahan volume
    n = max(1, int(ms / 1000 * SR)); k = np.ones(n, np.float32) / n
    return np.convolve(np.pad(x, n // 2, mode="edge"), k, "valid")[:len(x)].astype(np.float32)
def load(p, ss=0, d=None):
    c = ["ffmpeg", "-v", "quiet", "-ss", str(ss), "-i", p] + (["-t", str(d)] if d else []) + ["-vn", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
if __name__ != "__main__": raise SystemExit("audio.py dijalankan langsung: python3 engine/audio.py video/<nama>")
p = Project(sys.argv[1]); N = int(round(p.total * SR))
def add(bus, x, at, g=1.0):
    i = int(round(at * SR))
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), N - i)
    if n > 0: bus[i:i + n] += x[:n] * g
def fade(x, a=.015, b=.03):
    na, nb = min(len(x), int(a * SR)), min(len(x), int(b * SR))
    if na: x[:na] *= np.linspace(0, 1, na)[:, None]
    if nb: x[-nb:] *= np.linspace(1, 0, nb)[:, None]
    return x
src = load(p.src)
def stretch(tmap, n_out):
    win = 1920; hop = win // 2; w = np.hanning(win + 1)[:-1][:, None].astype(np.float32)
    mono = src.mean(1); out = np.zeros((n_out + win * 2, 2), np.float32); prev = None
    for o in range(-hop, n_out, hop):
        t = max(o, 0) / SR * FPS
        s = np.interp(t, np.arange(len(tmap)), tmap) * SR + min(o, 0)
        q = int(max(0, min(s, len(src) - win - 600)))
        if prev is not None and prev + hop + win < len(src):
            ref = mono[prev + hop:prev + hop + hop]; lo = max(0, q - 400); seg = mono[lo:q + 400 + hop]
            if len(seg) > len(ref): q = lo + int(np.argmax(np.correlate(seg, ref, 'valid')))
        out[o + hop:o + hop + win] += src[q:q + win] * w; prev = q
    return out[hop:hop + n_out]
game = np.zeros((N, 2), np.float32); clip = np.zeros_like(game); sfx = np.zeros_like(game)
for s in p.TL:
    n = int(round(s["dur"] * SR))
    if s["type"] == "game": add(game, fade(stretch(s["map"], n), .02, .08), s["start"])
    elif s["type"] == "insert" and s["file"].lower().endswith(".mp4"):
        x = load(asset(s["file"]), s.get("ss", 0), s["dur"])
        if len(x): x *= min(3.0, .75 / (np.abs(x).max() + 1e-6)); add(clip, fade(x, .02, .1), s["start"])
duck = np.ones(N, np.float32)
for name, ref, gain, maxd in p.cfg["SOUNDS"]:
    at = p.when(ref)
    x = load(asset(f"sound/{name}.mp3"))
    m = np.abs(x).max(1); on = int(np.argmax(m > .12 * m.max())); x = x[max(0, on - 240):]      # buang hening di awal
    x = x[:int(maxd * SR)]
    loud = np.sqrt((x[np.abs(x).max(1) > .01] ** 2).mean() + 1e-9)
    x *= min(.85 / (np.abs(x).max() + 1e-6), .2 / loud)
    add(sfx, fade(x, .004, min(.2, maxd * .3)), at, gain)
    if gain >= .6:
        t = VOL["turun_saat_sfx"]; turun, naik = int(.120 * SR), int(.350 * SR)
        L = int(min(len(x) / SR, 1.2) * SR)
        env = np.concatenate([kurva(turun, 1, t), np.full(L, t), kurva(naik, t, 1)]).astype(np.float32)
        j = max(0, int(at * SR) - turun); e = min(N, j + len(env))
        if e > j: duck[j:e] = np.minimum(duck[j:e], env[:e - j])
M = p.cfg["MUSIC"]
mus = load(asset(M))                                   # musik diulang kalau lebih pendek dari video (tidak hening di belakang)
mus = np.tile(mus, (int(np.ceil(N / max(1, len(mus)))), 1))[:N] if len(mus) else np.zeros((N, 2), np.float32)
rms = lambda x: float(np.sqrt((x[np.abs(x).max(1) > .003] ** 2).mean()))
mus *= VOL["musik"] / rms(mus); game *= VOL["suara_game"] / rms(game)
fi = min(N, int(VOL["fade_musik_awal"] * SR)); fo = min(N, int(VOL["fade_musik_akhir"] * SR))
if fi: mus[:fi] *= kurva(fi, 0, 1)[:, None]
if fo: mus[-fo:] *= kurva(fo, 1, 0)[:, None]
for s in p.TL:                                 # musik & suara game mengalah saat klip reaksi bicara
    if s["type"] == "insert":
        i, j = int(s["start"] * SR), min(N, int((s["start"] + s["dur"]) * SR)); tepi = int(.100 * SR)
        env = np.full(j - i, VOL["turun_saat_klip"], np.float32)
        env[:tepi] = kurva(tepi, 1, VOL["turun_saat_klip"]); env[-tepi:] = kurva(tepi, VOL["turun_saat_klip"], 1)
        duck[i:j] = np.minimum(duck[i:j], env)
        genv = np.full(j - i, VOL["game_saat_klip"], np.float32)
        genv[:tepi] = kurva(tepi, 1, VOL["game_saat_klip"]); genv[-tepi:] = kurva(tepi, VOL["game_saat_klip"], 1)
        game[i:j] *= genv[:, None]
duck = haluskan(duck, 60)
mix = mus * duck[:, None] + game + clip * VOL["klip"] + sfx * VOL["sfx"]
mix = np.tanh(mix * 1.05) / 1.05
with wave.open(f"{p.work}/mix.wav", "wb") as f:
    f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
print("audio ok", round(len(mix) / SR, 2))
