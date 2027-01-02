"""Sutradara: susunan edit mengikuti urutan video referensi bgas.
putih -> kartu judul (karakter dipotong) -> hitam -> gameplay panjang + potong keras ke klip reaksi
-> tunjuk musuh -> kartu sunburst -> foto miring -> reaksi menggelap.
Semua angka di data/gaya.json, sound di data/sound_peran.json, bahan di data/pool.json (semua bahan; data/mood.json kalau pool kosong)."""
import cv2, json, os, random
from otomatis import Gilir, puncak, ROOT, stiker_pool, suara_pool, reaksi_pool, pilih_musik, pilih_filter, tunjuk_otomatis
from otomatis import pool as _pool
from potong import pilih_karakter
from deteksi import deteksi
BOBOT = dict(wipe=5, multi=4, sakit=4, kill=2, knock=1, mati=0)

def buat(vdir, momen=None, judul=None, sub=None, karakter=None, kartu=None, penutup=None, tunjuk=(), seed=None, fps=None,
         musik=None, filter=None):
    J = lambda f: json.load(open(f"{ROOT}/data/{f}.json"))
    G, S, M, N = J("gaya"), J("sound_peran"), J("mood"), J("judul"); T = G["tata"]
    video = f"{vdir}/gameplay.mp4"; info = cv2.VideoCapture(video)
    fps = fps or info.get(5) or 30; total = int(info.get(7))
    seed = total if seed is None else seed           # video lain -> pilihan bahan lain, tapi bisa diulang
    rnd = random.Random(seed); pilih = Gilir(rnd); musik = pilih_musik(pilih, musik, G)
    if momen is None:                                # deteksi sekali, simpan supaya bisa dikoreksi tangan
        cache = f"{vdir}/momen.json"
        if not os.path.exists(cache): json.dump(deteksi(video), open(cache, "w"))
        momen = json.load(open(cache))
    momen = sorted((list(m) + [None])[:3] for m in momen)
    if len(momen) < 2: raise SystemExit("Momen terdeteksi kurang dari 2. Isi video/<nama>/momen.json: [[frame, jenis], ...]")
    FILTER = pilih_filter(G, rnd, filter); KATA = G.get("caption_per_kata", True)
    if not tunjuk and G.get("tunjuk_otomatis", True):           # lingkari musuh otomatis kalau tidak ditulis tangan
        tunjuk = tunjuk_otomatis(momen, video, G.get("tunjuk_teks"), fps, rnd, jarak=G["stiker_jarak"], maks=G.get("tunjuk_maks", 2))
    jumlah = lambda j: sum(m[1] == j for m in momen)
    gol = "wipe" if jumlah("wipe") else "ramai" if jumlah("multi") >= 2 else "biasa"
    j0, s0 = (lambda t: (t[:2], t[2]))(rnd.choice(N[gol]))
    judul = judul or j0; sub = sub or s0; kartu = kartu or rnd.choice(N["kartu"]); penutup = penutup or rnd.choice(N["penutup"])
    EV = {f"m{i}": m[0] for i, m in enumerate(momen)}
    contoh = [int(total * x) for x in (.02, .15, .35, .55, .7, .85)] if karakter is None else [karakter[0]]
    orang = pilih_karakter(video, karakter[1] if karakter else T["potong_karakter"], contoh, f"{vdir}/karakter.png")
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
    LD = G.get("loading") or {}
    if LD.get("pakai") and rnd.random() < LD.get("peluang", .5):          # adegan loading ala ref v2 (f184-255)
        posisi = [(.22, .36), (.78, .34), (.25, .60), (.75, .58)]; sumber = _pool().get("judul") or M["judul"]["stiker"]
        TL.append(dict(type="loading", name="loading", dur=LD.get("dtk", 2.4), src=momen[0][0] / fps, caption=rnd.choice(LD.get("caption") or ["*loading"]),
                       kartu=[judul[0] if judul else "LOADING..."], items=[dict(file=pilih("loading-stiker", sumber), pos=posisi[j % 4], w=300) for j in range(min(LD.get("jumlah", 4), 4))]))
    FX, ST, SND = [], [], [(pilih("judul", suara_pool(S, "judul")), "seg:judul+0.55", .9, 2.0)]
    if G.get("judul_bars", True): FX.append(("bars", "seg:judul", dict(dur=G["judul_dtk"], h=.07)))       # bilah hitam di judul (ref 22)
    if (G.get("bingkai") or {}).get("pakai"): FX.append(("bingkai", 0.0, dict(dur=1e9, **{k: v for k, v in G["bingkai"].items() if k not in ("_info", "pakai")})))
    kecil = _pool().get("efek", {}).get("kecil") or []; PH = G.get("penghitung") or {}; SA = G.get("split_awal") or {}
    n = dict(g=0, r=0, t=0)
    def game(pts, masuk=None):
        if pts[-1][0] - pts[0][0] < .25: return
        if n["g"] == 0 and SA.get("pakai") and reaksi_pool(M, "awal"):    # adegan pertama = split-screen meme (ref v5)
            sf, _, _ = pilih("r-split", reaksi_pool(M, "awal"))
            TL.append(dict(type="split", name="g0", pts=pts, tin=masuk, file=sf, ss=puncak(sf, 3.0), frac=SA.get("frac", .42), caption=rnd.choice(SA.get("caption") or ["*sedang menyepam"])))
        else:
            TL.append(dict(type="game", name=f"g{n['g']}", pts=pts, tin=masuk))
        n["g"] += 1
    def klip(jenis, mood=None, dur=None, cap=None):
        r = mood or ("sakit" if jenis == "sakit" else "hebat" if jenis in ("multi", "wipe") else "lawan")
        file, teks, pangkas = pilih("r" + r, reaksi_pool(M, r))
        d = dur or round(rnd.uniform(*G["dur_klip"]), 2); nama = f"r{n['r']}"; n["r"] += 1
        TL.append(dict(type="insert", name=nama, file=file, ss=puncak(file, d), dur=d, caption=cap or teks, pangkas=pangkas, per_kata=KATA, xin=G["transisi_klip"][(n["r"] - 1) % len(G["transisi_klip"])]))
        SND.append((pilih("klip", suara_pool(S, "klip")), f"seg:{nama}", .45, d))
        return TL[-1]

    ujung = 0.0; bekU = [-99]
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
            c = t + T["jeda_reaksi"]
            if i in dipilih or i == i_kartu:
                if k + 1 < len(isi) and isi[k + 1][1] - c < .5: c = isi[k + 1][1] - .5
                sela.append((min(max(c, t + .5), akhir - .05), "kartu" if i == i_kartu else "klip", jenis))
        B = G["bekukan"]
        sela += [(t - B["sebelum"], "beku", None) for _, t, jenis in isi if jenis in B["jenis"] and mulai + .5 < t - B["sebelum"]
                and t - B["sebelum"] - bekU[-1] >= B.get("jarak", 0)]
        bekU += [t - B["sebelum"] for _, t, jenis in isi if jenis in B["jenis"] and mulai + .5 < t - B["sebelum"]]
        masuk = "whip" if a % 4 == 3 else None
        for c, apa, isi_sela in sorted(sela, key=lambda x: x[0]):
            if c <= pts[0][0] + .2: continue
            game([q for q in pts if q[0] < c - .05] + [(c, 1.0)], masuk); masuk = None
            pts = [(c, 1.0)] + [q for q in pts if q[0] > c + .05]
            if apa == "beku":
                nama = f"t{n['t']}"; n["t"] += 1
                TL.append(dict(type="freeze", name=nama, src=c, dur=B["dtk"]))
                teks_beku = pilih("beku", B["teks"])
                FX += [("punch", f"seg:{nama}+0.05", dict(z=.35, x=.5, y=.45, hold=B["dtk"] - .35, out=.15)),
                       ("text", f"seg:{nama}+0.15", dict(lines=[teks_beku], size=96, dur=B["dtk"] - .2, y=.82, per_kata=len(teks_beku.split()) > 1 and G.get("teks_per_kata", True)))]
                SND.append((pilih("gerak", suara_pool(S, "gerak")), f"seg:{nama}+0.05", .8, .8))
            elif apa == "klip": klip(isi_sela)
            elif apa == "kartu":
                if G["gelombang_sebelum_kartu"] and TL[-1]["type"] == "game": TL[-1]["tout"] = "wave"
                TL.append(dict(type="kartu", name="kartu", dur=G["kartu_dtk"], lines=kartu, rays=True,
                               items=[dict(file=orang, pos=tuple(T["kartu_karakter"][:2]), w=T["kartu_karakter"][2], ang=T["kartu_karakter"][3])]))
                SND.append((pilih("besar", suara_pool(S, "besar")), "seg:kartu+0.05", .9, 1.6))
            else:
                x, y, teks = isi_sela; nama = f"t{n['t']}"; n["t"] += 1
                TL.append(dict(type="freeze", name=nama, src=c, dur=1.0))
                FX.append(("circle", f"seg:{nama}+0.08", dict(x=x, y=y, dur=.92, bx=.78 if x < .55 else .22, by=.3)))
                FX.append(("text", f"seg:{nama}+0.12", dict(lines=[teks], size=96, dur=.85, y=.82, per_kata=len(teks.split()) > 1 and G.get("teks_per_kata", True))))
                SND.append((pilih("gerak", suara_pool(S, "gerak")), f"seg:{nama}+0.08", .9, 1.0))
        game(pts, masuk)

    stiker_akhir = -99; sisi = 0
    for i, (f, jenis, teks) in enumerate(momen):
        ev = f"ev:m{i}"; t = f / fps
        E = G["efek"].get(jenis, {})
        if E.get("punch"): FX.append(("punch", ev, dict(z=E["punch"], x=.5, y=.5, hold=.1, out=.35)))
        if E.get("putar"): FX.append(("putar", ev + "+0.1", dict(sudut=E["putar"] * (1 if i % 2 else -1))))
        if E.get("merah"): FX.append(("red", ev, dict(a=E["merah"])))
        if E.get("hijau"): FX.append(("hijau", ev + "+0.3", dict(a=E["hijau"])))
        X = G.get("ekstra", {}).get(jenis)
        if X and rnd.random() < .55:                                  # satu efek tambahan, tidak menumpuk
            apa = rnd.choices([k for k, w in X], [w for k, w in X])[0]
            if apa == "squash": FX.append(("squash", ev, dict(a=.2)))
            elif apa == "flash": FX.append(("flash", ev, dict(a=.45, pre=True)))
            elif apa == "punch": FX.append(("punch", ev, dict(z=.25, x=.5, y=.45, hold=.1, out=.35)))
            elif apa == "putar": FX.append(("putar", ev + "+0.1", dict(sudut=4.0 * (1 if i % 2 else -1))))
        if jenis in ("sakit", "mati"):
            FX += [("abu" if jenis == "sakit" else "red", ev, dict(dur=1.0) if jenis == "sakit" else dict(a=.6, tau=.5)),
                   ("putar", ev, dict(sudut=-4.0, dur=.5)),
                   *([("shake", ev, dict(amp=22, dur=.45))] if jenis in G["goyang"]["jenis"] else [])]
            if jenis in G.get("kamera_jatuh", {}).get("jenis", ["sakit", "mati"]):       # layar turun & miring (ref v2/v5)
                FX.append(("jatuh", ev + "+0.05", dict(dur=G["kamera_jatuh"].get("dur", 1.3), arah=-1 if i % 2 else 1)))
        if G.get("efek_kecil", True) and kecil and jenis == "knock" and rnd.random() < .4:   # bintang pusing / asap / tinta
            ST.append(dict(at=ev + "+0.06", file=pilih("efek-kecil", kecil), pos=(.5, .46), w=700, dur=.5, masuk="pop", keluar="pudar"))
        if PH.get("pakai", True) and jenis in ("knock", "kill", "multi", "wipe"):                       # penghitung di pojok
            FX.append(("counter", ev, dict(jenis="knock" if jenis == "knock" else "kill", label="KNOCK" if jenis == "knock" else "KILL", x=PH.get("x", .86), y=PH.get("y", .17))))
            SND.append((pilih("sakit", suara_pool(S, "sakit")), ev, .8, 1.2)); continue
        besar = jenis in ("multi", "wipe")
        if jenis in G["goyang"]["jenis"]: FX.append(("shake", ev, dict(amp=24)))
        if besar:
            FX += [("flash", ev, dict(a=G["kilat_besar"], pre=True)), ("punch", ev, dict(z=.3, x=.5, y=.45, hold=.2, out=.4))]
            from otomatis import pool as _p
            if G.get("efek_overlay", True) and _p().get("efek", {}).get("besar"):        # overlay ledakan/impact dari pool efek
                ST.append(dict(at=ev + "+0.04", file=pilih("efek", _p()["efek"]["besar"]), pos=(.5, .46), w=820, dur=.5, masuk="pop", keluar="pudar"))
        SND.append((pilih("besar" if besar else "kill", suara_pool(S, "besar" if besar else "kill", besar)), ev, .9, 1.4))
        if teks: FX.append(("text", ev + "+0.15", dict(lines=[teks], size=140, dur=.9, y=.8)))
        kumpulan = stiker_pool(M, jenis)
        if kumpulan and i not in dipilih and i != i_kartu and t - stiker_akhir >= G["stiker_jarak"]:
            sisi ^= 1; stiker_akhir = t
            ST.append(dict(at=ev + "+0.12", file=pilih("stiker-" + jenis, kumpulan), pos=tuple(T["stiker_pos"][0 if sisi else 1]), w=rnd.randint(*G["stiker_lebar"]),
                           dur=round(rnd.uniform(*G["stiker_dur"]), 2), masuk=rnd.choices(*zip(*[(k, w) for k, w in G["animasi"]["masuk"].items()]))[0],
                           keluar=rnd.choices(*zip(*[(k, w) for k, w in G["animasi"]["keluar"].items()]))[0],
                           getar=rnd.choices(*zip(*G["animasi"]["getar"]))[0]))
            SND.append((pilih("gerak", suara_pool(S, "gerak")), ev + "+0.12", .5, .8))

    combo = 0; lalu = -99; warna = [(80, 230, 80), (255, 215, 0), (255, 60, 50)]   # beruntun ala ref 23: 2X, 3X COMBO
    for i, (f, jenis, teks) in enumerate(momen):
        if jenis in ("sakit", "mati"): combo = 0; continue
        combo = combo + 1 if f / fps - lalu <= G["combo"]["jendela"] and combo < G["combo"]["maks"] else 1; lalu = f / fps
        if combo >= 2:
            FX.append(("text", f"ev:m{i}+0.25", dict(lines=[f"{combo}X", "COMBO"], size=90, dur=.9, x=.82, y=.42, color=warna[min(combo - 2, 2)])))
            SND.append(("ding-sound-effect_1", f"ev:m{i}+0.25", .5, .8))
    mati = next((f / fps for f, j, _ in reversed(momen) if j == "mati"), momen[-1][0] / fps)
    TL.append(dict(type="polaroid", name="foto", src=mati, dur=2.0, caption=penutup))
    SND.append((pilih("penutup", suara_pool(S, "penutup")), "seg:foto", .7, 3.5))
    TL.append(dict(klip("kill", "sedih", 1.8), name="tamat", fadeout=.9)); TL.pop(-2); SND.pop()
    stiker = _pool().get("judul") or M["judul"]["stiker"]; a, b = rnd.sample(stiker, 2)
    k, p = T["judul_karakter"], T["judul_panah"]
    TITLE = dict(geser=.89 if G.get("judul_bars", True) else .935, bg_src=momen[1][0] / fps - .6, text=judul, size=T["judul_ukuran"], sub_text=sub, putih=G["putih_dtk"], blur=T["judul_blur"],
                 items=[dict(file=orang, pos=(k[0], k[1]), w=k[2], delay=0)]
                 + [dict(file=f, pos=(x, y), w=w, ang=g, delay=.08 * (n + 1)) for n, (f, (x, y, w, g)) in enumerate(zip((a, b), T["judul_stiker"]))]
                 + [dict(file="overlay/09-red-arrow.png", pos=(p[0], p[1]), w=p[2], ang=p[3], delay=.3)])
    return dict(GAMEPLAY="gameplay.mp4", MUSIC=musik, EVENTS=EV, TIMELINE=TL, EFFECTS=FX, STICKERS=ST, SOUNDS=SND, TITLE=TITLE,
                FILTER=FILTER, BEAT=G.get("potong_ikuti_ketukan", True), STIKER_POTONG=G.get("stiker_potong", True), STIKER_OUTLINE=G.get("stiker_outline", 0))
