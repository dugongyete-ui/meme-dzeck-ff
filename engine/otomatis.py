"""Susun video otomatis dari daftar momen. config.py cukup:
    from otomatis import buat
    globals().update(buat(momen=[(90,"knock"), (415,"multi","DOUBLE!")], judul=["1 LAWAN","SEKAMPUNG"]))
Bahan diambil dari data/mood.json (daftar yang sudah disaring mata), digilir tanpa cepat berulang."""
import os, json, random
import anim
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class Gilir:
    """kocok, habiskan dulu semua, baru ulang"""
    def __init__(self, rnd): self.rnd, self.sisa = rnd, {}
    def __call__(self, key, pool):
        if not self.sisa.get(key): self.sisa[key] = self.rnd.sample(list(pool), len(pool))
        return self.sisa[key].pop()

def buat(momen, judul, sub="", seed=1, fps=30, musik="musik/musik-background-QKThr.mp3", sebelum=1.0, sesudah=1.3, mood=None):
    M = json.load(open(mood or f"{ROOT}/data/mood.json")); rnd = random.Random(seed); pilih = Gilir(rnd)
    momen = sorted((list(m) + [None])[:3] for m in momen)
    EV = {f"m{i}": m[0] for i, m in enumerate(momen)}
    grup = []                                   # momen berdekatan jadi satu adegan
    for i, (f, jenis, _) in enumerate(momen):
        t = f / fps
        if grup and t - sebelum <= grup[-1][-1][1] + sesudah + .6: grup[-1].append((i, t, jenis))
        else: grup.append([(i, t, jenis)])
    TL = [dict(type="title", name="judul", dur=2.4)]
    FX, ST, SND = [], [], [("vine-boom", "seg:judul+0.16", .9, 1.2)]
    ujung = 0.0; n_reaksi = 0; terakhir = -9
    for g, isi in enumerate(grup):
        a = max(ujung, isi[0][1] - sebelum); pts = [(a, 1.15)]
        for _, t, jenis in isi:                 # melambat tepat di momen
            pelan = .65 if jenis in ("multi", "wipe", "mati") else .82
            for x, v in ((t - .35, 1.0), (t, pelan), (t + .6, 1.05)):
                if x > pts[-1][0] + .05: pts.append((x, v))
        b = isi[-1][1] + sesudah
        if b > pts[-1][0] + .05: pts.append((b, 1.1))
        ujung = b
        TL.append(dict(type="game", name=f"g{g}", pts=pts, tin=["zoom", "whip", "flash"][g % 3]))
        besar = any(j in ("multi", "wipe", "sakit") for *_, j in isi)
        if besar and g - terakhir >= 3 and g < len(grup) - 1:       # selingan reaksi, tidak kebanyakan
            file, ss, cap, snd = pilih("reaksi", [tuple(r) for r in M["reaksi"]])
            TL.append(dict(type="insert", name=f"r{n_reaksi}", file=file, ss=ss, dur=.95, caption=cap, xin=["dissolve", "glitch"][n_reaksi % 2]))
            SND.append((snd, f"seg:r{n_reaksi}+0.05", .75, 1.0)); n_reaksi += 1; terakhir = g
    akhir = M["penutup"]
    TL.append(dict(type="insert", name="tamat", file=akhir["file"], dur=1.8, caption=akhir["teks"], xin="dissolve", fadeout=.5))
    SND.append((akhir["sound"], "seg:tamat", .85, 1.8))
    sisi = 0; akhir_stiker = -99
    for i, (f, jenis, teks) in enumerate(momen):
        ev = f"ev:m{i}"; t = f / fps; m = M[jenis]; besar = jenis in ("multi", "wipe", "mati")
        if jenis in ("sakit", "mati"):
            FX += [("red", ev, dict(a=.6, tau=.45)), ("shake", ev, dict(amp=24, dur=.5))]
        else:
            FX += [("flash", ev, dict(a=.95 if besar else .8, pre=True)), ("shake", ev, dict(amp=32 if besar else 20)),
                   ("punch", ev, dict(z=.4 if besar else .22, x=.5, y=.45, hold=.2, out=.45))]
            if besar: FX.append(("squash", ev, dict(a=.18)))
        SND.append((pilih(jenis + "s", m["sound"]), ev, 1.1 if besar else .9, 1.2))
        teks = teks or (pilih(jenis + "t", m["teks"]) if m["teks"] else None)
        if teks:
            kata = teks.split(); baris = [teks] if len(teks) <= 11 else [" ".join(kata[:-1]), kata[-1]]
            FX.append(("text", ev + "+0.15", dict(lines=baris, size=130 if len(baris) > 1 else 160, dur=1.0, y=.76)))
        if m["stiker"] and t - akhir_stiker > 1.1:           # jangan tumpuk stiker
            sisi ^= 1; akhir_stiker = t
            ST.append(dict(at=ev + "+0.2", file=pilih(jenis, m["stiker"]), pos=(.18 if sisi else .81, .42), w=360 if not besar else 400, dur=1.6,
                           masuk=pilih("in", anim.MASUK), keluar=pilih("out", anim.KELUAR)))
    J = M["judul"]["stiker"]; a, b = rnd.sample(J, 2)
    TITLE = dict(bg_src=next((f / fps for f, j, _ in momen if j == "multi"), momen[0][0] / fps), text=judul, size=150, sub_text=sub,
                 items=[dict(file=a, pos=(.27, .33), w=390, ang=-6, delay=.15), dict(file=b, pos=(.72, .31), w=390, ang=6, delay=.3)])
    return dict(GAMEPLAY="gameplay.mp4", MUSIC=musik, EVENTS=EV, TIMELINE=TL, EFFECTS=FX, STICKERS=ST, SOUNDS=SND, TITLE=TITLE)
