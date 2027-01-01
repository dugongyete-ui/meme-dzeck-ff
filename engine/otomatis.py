"""Susun video otomatis dari daftar momen. config.py cukup:
    from otomatis import buat
    globals().update(buat(momen=[(90,"knock"), (415,"multi","DOUBLE!")], judul=["1 LAWAN","SEKAMPUNG"]))
Bahan diambil dari data/mood.json (daftar yang sudah disaring mata), digilir tanpa cepat berulang."""
import os, json, random, subprocess
import numpy as np
import anim
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class Gilir:
    """Kocok, habiskan semua, baru ulang. Yang BELUM PERNAH dipakai di video lain diambil lebih dulu
    (data/terpakai.json), supaya 2207 bahan benar-benar berputar, bukan itu-itu saja."""
    def __init__(self, rnd): self.rnd, self.sisa, self.pakai = rnd, {}, terpakai()
    def __call__(self, key, pool):
        pool = list(dict.fromkeys(pool))
        if not self.sisa.get(key): self.sisa[key] = sorted(pool, key=lambda f: (self.pakai.get(f, 0), self.rnd.random()))
        return self.sisa[key].pop(0)

def terpakai():
    try: return json.load(open(f"{ROOT}/data/terpakai.json", encoding="utf-8"))
    except Exception: return {}

def pool():
    try: return json.load(open(f"{ROOT}/data/pool.json", encoding="utf-8"))
    except Exception: return {}

def stiker_pool(M, jenis):
    P = pool().get("stiker", {}); return P.get(jenis) or M[jenis]["stiker"]

def suara_pool(S, peran, besar=False):
    """peran sutradara/otomatis -> pool besar (data/pool.json); kalau tidak ada pakai sound_peran.json"""
    k = {"judul": "judul", "klip": "klip", "besar": "besar", "kill": "kill_besar" if besar else "kill", "sakit": "sakit",
         "gerak": "gerak", "penutup": "penutup"}.get(peran, peran)
    return pool().get("sound", {}).get(k) or S[peran]

def reaksi_pool(M, mood):
    """[file, caption, pangkas]; pool besar hanya punya file -> caption kosong"""
    besar = pool().get("reaksi", {}).get(mood)
    return [(f, "", 0) for f in besar] if besar else [tuple(x) for x in M["reaksi"][mood]]

def catat(vdir):
    """Catat bahan yang terpakai di sebuah video (dipanggil build.sh setelah render sukses)."""
    import runpy
    c = runpy.run_path(f"{vdir}/config.py"); T = terpakai(); n = 0
    def add(f):
        nonlocal n
        if f and not f.startswith("slot:"): T[f] = T.get(f, 0) + 1; n += 1
    for s in c.get("STICKERS", []): add(s.get("file"))
    for s in c.get("TIMELINE", []):
        if s.get("file"): add(s["file"])
        for it in s.get("items", []) or []: add(it.get("file"))
    for it in c.get("TITLE", {}).get("items", []) or []: add(it.get("file"))
    for name, *_ in c.get("SOUNDS", []): add("sound/" + name + ".mp3")
    json.dump(T, open(f"{ROOT}/data/terpakai.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"terpakai: {n} bahan dicatat ({len(T)} jenis total)")

def puncak(file, dur):
    """detik mulai bagian paling ramai suaranya, supaya klip tidak dipotong di bagian hening"""
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", f"{ROOT}/bahan/{file}", "-vn", "-ac", "1", "-ar", "8000", "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32); n = int(dur * 8000)
    if len(x) <= n: return 0
    e = np.convolve(np.abs(x[::80]), np.ones(n // 80), "valid")
    return round(max(0, int(np.argmax(e > e.max() * .8)) * .01 - .05), 2)

def buat(momen, judul, sub="", seed=1, fps=30, musik="musik/musik-background-QKThr.mp3", sebelum=None, sesudah=None, mood=None, tunjuk=(), gaya=None):
    M = json.load(open(mood or f"{ROOT}/data/mood.json")); rnd = random.Random(seed); pilih = Gilir(rnd)
    G = json.load(open(gaya or f"{ROOT}/data/gaya.json"))
    sebelum = G["sebelum"] if sebelum is None else sebelum; sesudah = G["sesudah"] if sesudah is None else sesudah
    momen = sorted((list(m) + [None])[:3] for m in momen)
    EV = {f"m{i}": m[0] for i, m in enumerate(momen)}
    grup = []                                   # momen berdekatan jadi satu adegan
    for i, (f, jenis, _) in enumerate(momen):
        t = f / fps
        if grup and t - sebelum <= grup[-1][-1][1] + sesudah + .6: grup[-1].append((i, t, jenis))
        else: grup.append([(i, t, jenis)])
    TL = [dict(type="title", name="judul", dur=G["judul_dtk"]), dict(type="black", name="jeda", dur=G["hitam_dtk"])]
    FX, ST, SND = [], [], [("vine-boom", "seg:judul+0.16", .9, 1.2)]
    ujung = 0.0; nr = nt = 0
    for g, isi in enumerate(grup):
        a = max(ujung, isi[0][1] - sebelum); pts = [(a, G["cepat_awal"])]
        for _, t, jenis in isi:
            pelan = G["pelan"]["besar" if jenis in ("multi", "wipe", "mati") else "biasa"]
            for x, v in ((t - .35, 1.0), (t, pelan), (t + .5, 1.1)):
                if x > pts[-1][0] + .05: pts.append((x, v))
        b = isi[-1][1] + sesudah
        if b > pts[-1][0] + .05: pts.append((b, G["cepat_akhir"]))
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
        def klip(jenis_set):
            nonlocal nr
            r = "sakit" if "sakit" in jenis_set else "hebat" if jenis_set & {"multi", "wipe"} else ("awal" if g < 2 else "lawan")
            file, cap, pangkas = pilih("r" + r, [tuple(x) for x in M["reaksi"][r]])
            dur = G["dur_klip_besar"] if r == "hebat" else round(rnd.uniform(*G["dur_klip"]), 2)
            TL.append(dict(type="insert", name=f"r{nr}", file=file, ss=puncak(file, dur), dur=dur, caption=cap, pangkas=pangkas,
                           xin=G["masuk_klip"][nr % len(G["masuk_klip"])])); nr += 1
        bagian = 0; sisa = pts                               # potong di tengah adegan panjang: kill besar -> reaksi -> lanjut
        for k, (_, t, jenis) in enumerate(isi[:-1]):
            c = t + G["jeda_potong"]
            if jenis not in G["klip_di_tengah_setelah"] or isi[k + 1][1] - c < .5 or c - sisa[0][0] < .6: continue
            kiri = [q for q in sisa if q[0] < c - .05] + [(c, 1.0)]
            TL.append(dict(type="game", name=f"g{g}b{bagian}", pts=kiri, tin=pilih("tin", G["masuk_gameplay"])))
            klip({jenis}); sisa = [(c, 1.0)] + [q for q in sisa if q[0] > c + .05]; bagian += 1
        TL.append(dict(type="game", name=f"g{g}", pts=sisa, tin=pilih("tin", G["masuk_gameplay"])))
        if g < len(grup) - 1 and (g % G["klip_antar_adegan_tiap"] == 0 or {j for *_, j in isi} & {"wipe", "sakit"}): klip({j for *_, j in isi})
    mati = next((f / fps for f, j, _ in reversed(momen) if j == "mati"), momen[-1][0] / fps)
    akhir = dict(M["penutup"]); akhir["teks"] = rnd.choice(akhir.get("teks_lain") or [akhir["teks"]])
    TL.append(dict(type="polaroid", name="foto", src=mati, dur=2.0, caption=akhir["teks"]))
    file, cap, _ = rnd.choice(M["reaksi"]["sedih"])
    TL.append(dict(type="insert", name="tamat", file=file, ss=puncak(file, 1.8), dur=1.8, caption=cap, xin="dissolve", fadeout=.5))
    SND.append((akhir["sound"], "seg:foto", .7, 2.0))
    sisi = 0; akhir_stiker = -99
    for i, (f, jenis, teks) in enumerate(momen):
        ev = f"ev:m{i}"; t = f / fps; m = M[jenis]; besar = jenis in ("multi", "wipe", "mati")
        if jenis in ("sakit", "mati"):
            FX += [("abu" if jenis == "sakit" else "red", ev, dict(dur=1.1) if jenis == "sakit" else dict(a=.65, tau=.5)), ("shake", ev, dict(amp=24, dur=.5))]
        else:
            FX += [("flash", ev, dict(a=G["kilat"]["besar" if besar else "biasa"], pre=True)), ("shake", ev, dict(amp=32 if besar else 18)),
                   ("punch", ev, dict(z=.4 if besar else .22, x=.5, y=.45, hold=.2, out=.45))]
            if besar: FX.append(("squash", ev, dict(a=.18)))
            if jenis == "multi": FX.append(("klon", ev + "+0.3", dict(dur=.6)))
        SND.append((pilih(jenis + "s", m["sound"]), ev, 1.1 if besar else .9, 1.2))
        if teks:                                            # teks besar hanya kalau diminta
            FX.append(("text", ev + "+0.15", dict(lines=[teks], size=150, dur=.9, y=.78)))
        if m["stiker"] and jenis in ("knock", "kill") and t - akhir_stiker > G["stiker"]["jarak_dtk"]:
            sisi ^= 1; akhir_stiker = t
            ST.append(dict(at=ev + "+0.15", file=pilih(jenis, m["stiker"]), pos=(.24 if sisi else .74, .52), w=rnd.randint(*G["stiker"]["lebar"]), dur=round(rnd.uniform(*G["stiker"]["dur"]), 2),
                           masuk=pilih("in", anim.MASUK), keluar=pilih("out", anim.KELUAR)))
    K = G["kamera_reaksi"]; kam = -99; muka = [r for k in ("lawan", "hebat") for r in M["reaksi"][k]]
    dipakai = {e["file"] for e in TL if e["type"] == "insert"}
    for i, (f, jenis, _) in enumerate(momen):            # kamera reaksi kecil ala ref 20
        if jenis in K["jenis"] and f / fps - kam > K["jarak_dtk"] and not any(x["at"].startswith(f"ev:m{i}+") for x in ST):
            kam = f / fps
            ST.append(dict(at=f"ev:m{i}+0.2", file=pilih("kam", [r[0] for r in muka if r[0] not in dipakai] or [r[0] for r in muka]),
                           pos=tuple(K["posisi"]), w=K["lebar"], dur=K["dur"], masuk="pop", keluar="kecil"))
    combo = 0; lalu = -99                               # hitung beruntun ala ref 23: 2X, 3X COMBO
    warna = [(80, 230, 80), (255, 215, 0), (255, 60, 50)]
    for i, (f, jenis, teks) in enumerate(momen):
        if jenis in ("sakit", "mati"): combo = 0; continue
        combo = combo + 1 if f / fps - lalu <= G["combo"]["jendela"] and combo < G["combo"]["maks"] else 1; lalu = f / fps
        if combo >= 2:
            FX.append(("text", f"ev:m{i}+0.25", dict(lines=[f"{combo}X", "COMBO"], size=90, dur=.9, x=.82, y=.42, color=warna[min(combo - 2, 2)])))
            SND.append(("ding-sound-effect_1", f"ev:m{i}+0.25", .5, .8))
    J = M["judul"]["stiker"]; a, b = rnd.sample(J, 2)
    TITLE = dict(bg_src=next((f / fps for f, j, _ in momen if j == "multi"), momen[0][0] / fps), text=judul, size=150, sub_text=sub,
                 items=[dict(file=a, pos=(.22, .30), w=340, ang=-8, delay=.12), dict(file=b, pos=(.78, .28), w=340, ang=8, delay=.24),
                        dict(file="overlay/10-red-circle.png", pos=(.45, .50), w=300, delay=.4), dict(file="overlay/09-red-arrow.png", pos=(.62, .37), w=210, ang=15, delay=.55)])
    return dict(GAMEPLAY="gameplay.mp4", MUSIC=musik, EVENTS=EV, TIMELINE=TL, EFFECTS=FX, STICKERS=ST, SOUNDS=SND, TITLE=TITLE)
