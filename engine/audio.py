#!/usr/bin/env python3
"""Suara: musik + suara game (ikut kecepatan video, nada tetap) + SFX yang dikunci ke momen.
   python3 engine/audio.py video/video-02   -> build/mix.wav"""
import sys, subprocess, wave, numpy as np
from render import Project, asset, FPS
SR = 48000
def load(p, ss=0, d=None):
    c = ["ffmpeg", "-v", "quiet", "-ss", str(ss), "-i", p] + (["-t", str(d)] if d else []) + ["-vn", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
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
def stretch(tmap, n_out, src):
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
def rms(x): return float(np.sqrt((x[np.abs(x).max(1) > .003] ** 2).mean()))
if __name__ == "__main__":                     # python3 engine/audio.py video/video-XX -> build/mix.wav
    p = Project(sys.argv[1])
    N = int(round(p.total * SR))
    src = load(p.src)
    game = np.zeros((N, 2), np.float32); clip = np.zeros_like(game); sfx = np.zeros_like(game)
    for s in p.TL:
        n = int(round(s["dur"] * SR))
        if s["type"] == "game": add(game, fade(stretch(s["map"], n, src), .02, .08), s["start"])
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
            L = int(min(len(x) / SR, 1.2) * SR)
            env = np.concatenate([np.linspace(1, .5, 2400), np.full(L, .5), np.linspace(.5, 1, 14400)])
            j = max(0, int(at * SR) - 2400); e = min(N, j + len(env))
            if e > j: duck[j:e] = np.minimum(duck[j:e], env[:e - j])
    M = p.cfg["MUSIC"]
    mus = load(asset(M))                                   # musik diulang kalau lebih pendek dari video (dulu: sisanya hening)
    if len(mus): mus = np.tile(mus, (int(np.ceil(N / len(mus))), 1))[:N]
    else: mus = np.zeros((N, 2), np.float32)
    mus *= .14 / rms(mus); game *= .085 / rms(game)
    fo = int(2.0 * SR); mus[-fo:] *= np.linspace(1, 0, fo)[:, None]
    for s in p.TL:                                 # musik & suara game mengalah saat klip reaksi bicara
        if s["type"] == "insert":
            i, j = int(s["start"] * SR), int((s["start"] + s["dur"]) * SR); duck[i:j] = np.minimum(duck[i:j], .3); game[i:j] *= .2
    mix = mus * duck[:, None] + game + clip * .9 + sfx * .9
    mix = np.tanh(mix * 1.05) / 1.05
    with wave.open(f"{p.work}/mix.wav", "wb") as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    print("audio ok", round(len(mix) / SR, 2))
