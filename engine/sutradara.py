"""Sutradara: susunan edit mengikuti urutan video referensi bgas.
putih -> kartu judul (karakter dipotong) -> hitam -> gameplay panjang + potong keras ke klip reaksi
-> tunjuk musuh -> kartu sunburst -> foto miring -> reaksi menggelap.
Semua angka di data/gaya.json, sound di data/sound_peran.json, bahan di data/mood.json."""
import json, os, random
from otomatis import Gilir, puncak, ROOT
from potong import potong
BOBOT = dict(wipe=5, multi=4, sakit=4, kill=2, knock=1, mati=0)

def buat(vdir, momen, judul, sub, karakter, kartu, penutup, tunjuk=(), seed=1, fps=30,
         musik="musik/musik-background-QKThr.mp3"):
    J = lambda f: json.load(open(f"{ROOT}/data/{f}.json"))
    G, S, M = J("gaya"), J("sound_peran"), J("mood"); rnd = random.Random(seed); pilih = Gilir(rnd)
    momen = sorted((list(m) + [None])[:3] for m in momen)
    EV = {f"m{i}": m[0] for i, m in enumerate(momen)}
    orang = potong(f"{vdir}/gameplay.mp4", karakter[0], karakter[1], f"{vdir}/karakter.png")
    adegan = []                                        # waktu mati dibuang, sisanya dibiarkan panjang
    for i, (f, jenis, _) in enumerate(momen):
        t = f / fps
        if adegan and t - adegan[-1][-1][1] <= G["sebelum"] + G["sesudah"] + G["sambung_jika_jeda"]:
            adegan[-1].append((i, t, jenis))
        else: adegan.append([(i, t, jenis)])
    durasi = sum(a[-1][1] - a[0][1] + G["sebelum"] + G["sesudah"] for a in adegan)
    jatah = round(durasi / G["reaksi_tiap_dtk"])       # klip reaksi: momen terbesar dulu, tidak berdempetan
    dipilih = []
    for i, (f, jenis, _) in sorted(enumerate(momen), key=lambda x: (-BOBOT[x[1][1]], x[0])):
        if len(dipilih) < jatah and BOBOT[jenis] and all(abs(f - momen[k][0]) / fps >= G["jarak_min_reaksi"] for k in dipilih):
            dipilih.append(i)
    wipe = [i for i, m in enumerate(momen) if m[1] == "wipe"]
    i_kartu = wipe[0] if wipe else None

    TL = [dict(type="title", name="judul", dur=G["judul_dtk"]), dict(type="black", name="jeda", dur=G["hitam_dtk"])]
    FX, ST, SND = [], [], [(S["judul"][0], "seg:judul+0.55", .9, 2.0)]
    n = dict(g=0, r=0, t=0)
    def game(pts, masuk=None):
        if pts[-1][0] - pts[0][0] < .25: return
        TL.append(dict(type="game", name=f"g{n['g']}", pts=pts, tin=masuk)); n["g"] += 1
    def klip(jenis, mood=None, dur=None, cap=None):
        r = mood or ("sakit" if jenis == "sakit" else "hebat" if jenis in ("multi", "wipe") else "lawan")
        file, teks, pangkas = pilih("r" + r, [tuple(x) for x in M["reaksi"][r]])
        d = dur or round(rnd.uniform(*G["dur_klip"]), 2); nama = f"r{n['r']}"; n["r"] += 1
        TL.append(dict(type="insert", name=nama, file=file, ss=puncak(file, d), dur=d, caption=cap or teks, pangkas=pangkas))
        SND.append((pilih("klip", S["klip"]), f"seg:{nama}", .45, d))
        return TL[-1]

    ujung = 0.0
    for a, isi in enumerate(adegan):
        mulai = max(ujung, isi[0][1] - G["sebelum"]); akhir = isi[-1][1] + G["sesudah"]; ujung = akhir
        pts = [(mulai, 1.0)]
        for _, t, jenis in isi:
            v = G["pelan"]["besar" if BOBOT[jenis] >= 4 else "biasa"]
            for x, s in ((t - .4, 1.0), (t, v), (t + .6, G["cepat_antara"])):
                if x > pts[-1][0] + .05: pts.append((x, s))
        pts.append((max(akhir, pts[-1][0] + .1), 1.0))
        sela = [(f / fps, "tunjuk", (x, y, teks)) for f, x, y, teks in tunjuk if mulai + .2 < f / fps < akhir - .2]
        for k, (i, t, jenis) in enumerate(isi):
            c = t + 1.0
            if i in dipilih or i == i_kartu:
                if k + 1 < len(isi) and isi[k + 1][1] - c < .5: c = isi[k + 1][1] - .5
                sela.append((min(max(c, t + .5), akhir - .05), "kartu" if i == i_kartu else "klip", jenis))
        masuk = "whip" if a % 4 == 3 else None
        for c, apa, isi_sela in sorted(sela, key=lambda x: x[0]):
            if c <= pts[0][0] + .2: continue
            game([q for q in pts if q[0] < c - .05] + [(c, 1.0)], masuk); masuk = None
            pts = [(c, 1.0)] + [q for q in pts if q[0] > c + .05]
            if apa == "klip": klip(isi_sela)
            elif apa == "kartu":
                TL.append(dict(type="kartu", name="kartu", dur=G["kartu_dtk"], lines=kartu, rays=True,
                               items=[dict(file=orang, pos=(.5, .34), w=300, ang=-4)]))
                SND.append((S["besar"][0], "seg:kartu+0.05", .9, 1.6))
            else:
                x, y, teks = isi_sela; nama = f"t{n['t']}"; n["t"] += 1
                TL.append(dict(type="freeze", name=nama, src=c, dur=1.0))
                FX.append(("circle", f"seg:{nama}+0.08", dict(x=x, y=y, dur=.92, bx=.78 if x < .55 else .22, by=.3)))
                FX.append(("text", f"seg:{nama}+0.12", dict(lines=[teks], size=96, dur=.85, y=.82)))
                SND.append((pilih("gerak", S["gerak"]), f"seg:{nama}+0.08", .9, 1.0))
        game(pts, masuk)

    stiker_akhir = -99; sisi = 0; kembar = False
    for i, (f, jenis, teks) in enumerate(momen):
        ev = f"ev:m{i}"; t = f / fps
        if jenis in ("sakit", "mati"):
            FX += [("abu" if jenis == "sakit" else "red", ev, dict(dur=1.0) if jenis == "sakit" else dict(a=.6, tau=.5)),
                   ("shake", ev, dict(amp=22, dur=.45))]
            SND.append((pilih("sakit", S["sakit"]), ev, .8, 1.2)); continue
        besar = jenis in ("multi", "wipe")
        FX.append(("shake", ev, dict(amp=24 if besar else 12)))
        if besar:
            FX += [("flash", ev, dict(a=G["kilat_besar"], pre=True)), ("punch", ev, dict(z=.3, x=.5, y=.45, hold=.2, out=.4))]
            if jenis == "multi" and not kembar: FX.append(("klon", ev + "+0.15", dict(dur=.6))); kembar = True
        SND.append((pilih("besar" if besar else "kill", S["besar" if besar else "kill"]), ev, .9, 1.4))
        if teks: FX.append(("text", ev + "+0.15", dict(lines=[teks], size=140, dur=.9, y=.8)))
        kumpulan = M[jenis]["stiker"]
        if kumpulan and i not in dipilih and i != i_kartu and t - stiker_akhir >= G["stiker_jarak"]:
            sisi ^= 1; stiker_akhir = t
            ST.append(dict(at=ev + "+0.12", file=pilih(jenis, kumpulan), pos=(.27 if sisi else .72, .5), w=rnd.randint(*G["stiker_lebar"]),
                           dur=round(rnd.uniform(*G["stiker_dur"]), 2), masuk="pop", keluar=pilih("out", ["kecil", "pudar", "jatuh"])))
            SND.append((pilih("gerak", S["gerak"]), ev + "+0.12", .5, .8))

    mati = next((f / fps for f, j, _ in reversed(momen) if j == "mati"), momen[-1][0] / fps)
    TL.append(dict(type="polaroid", name="foto", src=mati, dur=2.0, caption=penutup))
    SND.append((S["penutup"][0], "seg:foto", .7, 3.5))
    TL.append(dict(klip("kill", "sedih", 1.8), name="tamat", fadeout=.9)); TL.pop(-2); SND.pop()
    stiker = M["judul"]["stiker"]; a, b = rnd.sample(stiker, 2)
    TITLE = dict(bg_src=momen[1][0] / fps - .6, text=judul, size=140, sub_text=sub, putih=G["putih_dtk"], blur=7,
                 items=[dict(file=orang, pos=(.50, .40), w=340, delay=0),
                        dict(file=a, pos=(.15, .42), w=270, ang=-7, delay=.08), dict(file=b, pos=(.85, .22), w=270, ang=7, delay=.16),
                        dict(file="overlay/09-red-arrow.png", pos=(.68, .40), w=200, ang=15, delay=.3)])
    return dict(GAMEPLAY="gameplay.mp4", MUSIC=musik, EVENTS=EV, TIMELINE=TL, EFFECTS=FX, STICKERS=ST, SOUNDS=SND, TITLE=TITLE)
