"""Susun video otomatis dari daftar momen. config.py cukup:
    from otomatis import buat
    globals().update(buat(momen=[(90,"knock"), (415,"multi","DOUBLE!")], judul=["1 LAWAN","SEKAMPUNG"]))
Bahan diambil dari data/mood.json (daftar yang sudah disaring mata), digilir tanpa cepat berulang."""
import os, json, random, subprocess
import numpy as np
import anim
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class Gilir:
    """kocok, habiskan dulu semua, baru ulang"""
    def __init__(self, rnd): self.rnd, self.sisa = rnd, {}
    def __call__(self, key, pool):
        if not self.sisa.get(key): self.sisa[key] = self.rnd.sample(list(pool), len(pool))
        return self.sisa[key].pop()

def puncak(file, dur):
    """detik mulai bagian paling ramai suaranya, supaya klip tidak dipotong di bagian hening"""
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", f"{ROOT}/bahan/{file}", "-vn", "-ac", "1", "-ar", "8000", "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32); n = int(dur * 8000)
    if len(x) <= n: return 0
    e = np.convolve(np.abs(x[::80]), np.ones(n // 80), "valid")
    return round(max(0, int(np.argmax(e > e.max() * .8)) * .01 - .05), 2)

def buat(momen, judul, sub="", seed=1, fps=30, musik="musik/musik-background-QKThr.mp3", sebelum=1.0, sesudah=1.0, mood=None, tunjuk=()):
    M = json.load(open(mood or f"{ROOT}/data/mood.json")); rnd = random.Random(seed); pilih = Gilir(rnd)
    momen = sorted((list(m) + [None])[:3] for m in momen)
    EV = {f"m{i}": m[0] for i, m in enumerate(momen)}
    grup = []                                   # momen berdekatan jadi satu adegan
    for i, (f, jenis, _) in enumerate(momen):
        t = f / fps
        if grup and t - sebelum <= grup[-1][-1][1] + sesudah + .6: grup[-1].append((i, t, jenis))
        else: grup.append([(i, t, jenis)])
    TL = [dict(type="title", name="judul", dur=2.2)]
    FX, ST, SND = [], [], [("vine-boom", "seg:judul+0.16", .9, 1.2)]
    ujung = 0.0; nr = nt = 0
    for g, isi in enumerate(grup):
        a = max(ujung, isi[0][1] - sebelum); pts = [(a, 1.2)]
        for _, t, jenis in isi:
            pelan = .6 if jenis in ("multi", "wipe", "mati") else .8
            for x, v in ((t - .35, 1.0), (t, pelan), (t + .5, 1.1)):
                if x > pts[-1][0] + .05: pts.append((x, v))
        b = isi[-1][1] + sesudah
        if b > pts[-1][0] + .05: pts.append((b, 1.15))
        ujung = b
        potong = [(f / fps, x, y, teks) for f, x, y, teks in tunjuk if a + .1 < f / fps < b - .1]
        for n, (tt, x, y, teks) in enumerate(potong):       # berhenti sejenak, lingkari musuh
            kiri = [q for q in pts if q[0] < tt - .03] + [(tt, 1.0)]
            pts = [(tt, 1.0)] + [q for q in pts if q[0] > tt + .03]
            if len(kiri) > 1 and kiri[-1][0] - kiri[0][0] > .1: TL.append(dict(type="game", name=f"g{g}a{n}", pts=kiri, tin="zoom"))
            TL.append(dict(type="freeze", name=f"t{nt}", src=tt, dur=1.0))
            FX.append(("circle", f"seg:t{nt}+0.08", dict(x=x, y=y, dur=.92, bx=.78 if x < .55 else .22, by=.3)))
            FX.append(("text", f"seg:t{nt}+0.12", dict(lines=[teks], size=110, dur=.85, y=.8)))
            SND.append((["bonk-meme", "huh_37bAoRo"][nt % 2], f"seg:t{nt}+0.1", .9, .8)); nt += 1
        TL.append(dict(type="game", name=f"g{g}", pts=pts, tin=["zoom", "whip", "flash"][g % 3]))
        if g < len(grup) - 1:                               # klip reaksi sesuai suasana momen terakhir
            jenis = {j for *_, j in isi}
            mood_r = "sakit" if "sakit" in jenis else "hebat" if jenis & {"multi", "wipe"} else ("awal" if g < 2 else "lawan")
            if g < 3 or jenis & {"multi", "wipe", "sakit"} or g % 2:
                file, cap, pangkas = pilih("r" + mood_r, [tuple(r) for r in M["reaksi"][mood_r]])
                dur = 1.3 if mood_r == "hebat" else 1.0
                TL.append(dict(type="insert", name=f"r{nr}", file=file, ss=puncak(file, dur), dur=dur, caption=cap, pangkas=pangkas,
                               xin=["glitch", None, "mosaic", "flash", None][nr % 5])); nr += 1
    mati = next((f / fps for f, j, _ in reversed(momen) if j == "mati"), momen[-1][0] / fps)
    akhir = M["penutup"]
    TL.append(dict(type="polaroid", name="foto", src=mati, dur=2.0, caption=akhir["teks"]))
    file, cap, _ = M["reaksi"]["sedih"][0]
    TL.append(dict(type="insert", name="tamat", file=file, ss=puncak(file, 1.8), dur=1.8, caption=cap, xin="dissolve", fadeout=.5))
    SND.append((akhir["sound"], "seg:foto", .7, 2.0))
    sisi = 0; akhir_stiker = -99
    for i, (f, jenis, teks) in enumerate(momen):
        ev = f"ev:m{i}"; t = f / fps; m = M[jenis]; besar = jenis in ("multi", "wipe", "mati")
        if jenis in ("sakit", "mati"):
            FX += [("abu" if jenis == "sakit" else "red", ev, dict(dur=1.1) if jenis == "sakit" else dict(a=.65, tau=.5)), ("shake", ev, dict(amp=24, dur=.5))]
        else:
            FX += [("flash", ev, dict(a=.95 if besar else .75, pre=True)), ("shake", ev, dict(amp=32 if besar else 18)),
                   ("punch", ev, dict(z=.4 if besar else .22, x=.5, y=.45, hold=.2, out=.45))]
            if besar: FX.append(("squash", ev, dict(a=.18)))
            if jenis == "multi": FX.append(("klon", ev + "+0.3", dict(dur=.6)))
        SND.append((pilih(jenis + "s", m["sound"]), ev, 1.1 if besar else .9, 1.2))
        if teks:                                            # teks besar hanya kalau diminta
            FX.append(("text", ev + "+0.15", dict(lines=[teks], size=150, dur=.9, y=.78)))
        if m["stiker"] and jenis in ("knock", "kill") and t - akhir_stiker > 6:
            sisi ^= 1; akhir_stiker = t
            ST.append(dict(at=ev + "+0.15", file=pilih(jenis, m["stiker"]), pos=(.24 if sisi else .74, .52), w=270, dur=1.4,
                           masuk=pilih("in", anim.MASUK), keluar=pilih("out", anim.KELUAR)))
    J = M["judul"]["stiker"]; a, b = rnd.sample(J, 2)
    TITLE = dict(bg_src=next((f / fps for f, j, _ in momen if j == "multi"), momen[0][0] / fps), text=judul, size=150, sub_text=sub,
                 items=[dict(file=a, pos=(.22, .30), w=340, ang=-8, delay=.12), dict(file=b, pos=(.78, .28), w=340, ang=8, delay=.24),
                        dict(file="overlay/10-red-circle.png", pos=(.45, .50), w=300, delay=.4), dict(file="overlay/09-red-arrow.png", pos=(.62, .37), w=210, ang=15, delay=.55)])
    return dict(GAMEPLAY="gameplay.mp4", MUSIC=musik, EVENTS=EV, TIMELINE=TL, EFFECTS=FX, STICKERS=ST, SOUNDS=SND, TITLE=TITLE)
