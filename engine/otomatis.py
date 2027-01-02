"""Susun video otomatis dari daftar momen. config.py cukup:
    from otomatis import buat
    globals().update(buat(momen=[(90,"knock"), (415,"multi","DOUBLE!")], judul=["1 LAWAN","SEKAMPUNG"]))
Bahan diambil dari data/pool.json (semua bahan, dibuat tools/buat_pool.py) dan digilir tanpa cepat berulang;
data/mood.json (daftar kecil) hanya dipakai kalau pool kosong."""
import os, sys, json, random, subprocess
import numpy as np
import anim
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class Pool(list):
    """daftar utama + cadangan. Cadangan dipakai kalau daftar utama sudah habis, atau sesekali
    (CAMPURAN_CADANGAN) supaya ikut berputar - misalnya sound "lain-lain" yang tidak punya label momen."""
    def __init__(self, utama, cadangan=()):
        super().__init__(utama); self.cadangan = [c for c in cadangan if c not in set(utama)]

CAMPURAN_CADANGAN = .25     # kira-kira 1 dari 4 pilihan boleh dari cadangan, sisanya dari daftar utama

class Gilir:
    """Kocok, habiskan semua, baru ulang. Yang BELUM PERNAH dipakai di video lain diambil lebih dulu
    (data/terpakai.json), supaya semua bahan (pool) benar-benar berputar, bukan itu-itu saja."""
    def __init__(self, rnd): self.rnd, self.sisa, self.cad, self.pakai = rnd, {}, {}, terpakai()
    def __call__(self, key, pool):
        cad = list(dict.fromkeys(getattr(pool, "cadangan", None) or []))
        pool = list(dict.fromkeys(pool))
        if not self.sisa.get(key):
            acak = lambda fs: sorted(fs, key=lambda f: (self.pakai.get(f, 0), self.rnd.random()))
            self.sisa[key], self.cad[key] = acak(pool), acak(cad)
        if self.cad[key] and (not self.sisa[key] or self.rnd.random() < CAMPURAN_CADANGAN): return self.cad[key].pop(0)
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
    """peran sutradara/otomatis -> pool besar (data/pool.json) + cadangan sound umum; kalau tidak ada pakai sound_peran.json"""
    k = {"judul": "judul", "klip": "klip", "besar": "besar", "kill": "kill_besar" if besar else "kill", "sakit": "sakit",
         "gerak": "gerak", "penutup": "penutup"}.get(peran, peran)
    P = pool().get("sound", {})
    return Pool(P[k], pool().get("sound_umum", {}).get(k, [])) if P.get(k) else S[peran]

def reaksi_pool(M, mood):
    """[file, caption, pangkas]; dari pool besar. Caption & pangkas dari daftar kecil (mood.json) tetap dipakai kalau ada."""
    besar = pool().get("reaksi", {}).get(mood)
    if not besar: return [tuple(x) for x in M["reaksi"][mood]]
    meta = {x[0]: (x[1], x[2]) for v in M["reaksi"].values() for x in v}
    return [(f, *meta.get(f, ("", 0))) for f in besar]

def pilih_musik(pilih, musik=None, G=None):
    """musik latar: dari config kalau diisi, kalau tidak diputar bergiliran dari pool (data/pool.json > musik).
    data/gaya.json > musik_tambahan = true: kira-kira separuh video memakai lagu tambahan dari pool > musik_lagu
    (sound panjang yang namanya lagu), sisanya lagu andalan di bahan/musik/."""
    if musik: return musik
    andalan = list(pool().get("musik") or []); tambahan = pool().get("musik_lagu", []) if (G or {}).get("musik_tambahan", True) else []
    if tambahan and (not andalan or pilih.rnd.random() < .5): return pilih("musik-lagu", tambahan)
    return pilih("musik", andalan or ["musik/musik-background-QKThr.mp3"])

def pilih_filter(G, rnd, filter=None):
    """filter warna gameplay (ala CanCut): dari config kalau diisi, kalau tidak acak dari data/gaya.json > filter_warna"""
    if filter: return filter
    fw = G.get("filter_warna") or {}
    return rnd.choice(fw.get("daftar", ["polos"])) if fw.get("pakai", False) else "polos"

def _gameplay_pemanggil():
    """path gameplay dari config.py yang memanggil buat(); dipakai deteksi musuh otomatis"""
    try:
        d = os.path.dirname(sys._getframe(2).f_globals["__file__"])
        p = os.environ.get("GAMEPLAY") or os.path.join(d, "gameplay.mp4")
        return p if os.path.exists(p) else None
    except Exception: return None

def tunjuk_otomatis(momen, video, teks, fps, rnd, jarak=4.0, maks=2):
    """Cari musuh otomatis di frame momen kill/knock (engine/musuh.py) -> [(frame, x, y, teks), ...].
    Kalau file gameplay tidak ada di tempat, hasilnya kosong (tidak ada momen tunjuk)."""
    if not video or not teks: return ()
    import cv2
    from musuh import cari_musuh
    cap = cv2.VideoCapture(video); out = []; last = -99
    for m in sorted((m for m in momen if m[1] in ("kill", "knock")), key=lambda m: m[0]):
        f = m[0]
        if len(out) >= maks or f / fps - last < jarak: continue
        cap.set(1, f); ok, a = cap.read()
        if not ok: continue
        x, y, _, _ = cari_musuh(a); out.append((f, round(x, 3), round(y, 3), rnd.choice(teks))); last = f / fps
    return tuple(out)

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
    add(c.get("MUSIC"))
    json.dump(T, open(f"{ROOT}/data/terpakai.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"terpakai: {n} bahan dicatat ({len(T)} jenis total)")

def puncak(file, dur):
    """detik mulai bagian paling ramai suaranya, supaya klip tidak dipotong di bagian hening"""
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", f"{ROOT}/bahan/{file}", "-vn", "-ac", "1", "-ar", "8000", "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32); n = int(dur * 8000)
    if len(x) <= n: return 0
    e = np.convolve(np.abs(x[::80]), np.ones(n // 80), "valid")
    return round(max(0, int(np.argmax(e > e.max() * .8)) * .01 - .05), 2)

def buat(momen, judul, sub="", seed=1, fps=30, musik=None, sebelum=None, sesudah=None, mood=None, tunjuk=(), gaya=None, filter=None):
    M = json.load(open(mood or f"{ROOT}/data/mood.json")); rnd = random.Random(seed); pilih = Gilir(rnd)
    G = json.load(open(gaya or f"{ROOT}/data/gaya.json")); S = json.load(open(f"{ROOT}/data/sound_peran.json"))
    musik = pilih_musik(pilih, musik, G); FILTER = pilih_filter(G, rnd, filter)
    if not tunjuk and G.get("tunjuk_otomatis", True):          # lingkari musuh otomatis kalau tidak ditulis tangan
        tunjuk = tunjuk_otomatis(momen, _gameplay_pemanggil(), G.get("tunjuk_teks"), fps, rnd, jarak=G["stiker"]["jarak_dtk"], maks=G.get("tunjuk_maks", 2))
    KATA = G.get("caption_per_kata", True)                       # caption klip muncul kata per kata
    sebelum = G["sebelum"] if sebelum is None else sebelum; sesudah = G["sesudah"] if sesudah is None else sesudah
    momen = sorted((list(m) + [None])[:3] for m in momen)
    EV = {f"m{i}": m[0] for i, m in enumerate(momen)}
    grup = []                                   # momen berdekatan jadi satu adegan
    for i, (f, jenis, _) in enumerate(momen):
        t = f / fps
        if grup and t - sebelum <= grup[-1][-1][1] + sesudah + .6: grup[-1].append((i, t, jenis))
        else: grup.append([(i, t, jenis)])
    TL = [dict(type="title", name="judul", dur=G["judul_dtk"]), dict(type="black", name="jeda", dur=G["hitam_dtk"])]
    LD = G.get("loading") or {}
    if LD.get("pakai") and rnd.random() < LD.get("peluang", .5):          # adegan loading ala ref v2 (f184-255)
        posisi = [(.22, .36), (.78, .34), (.25, .60), (.75, .58)]; sumber = pool().get("judul") or M["judul"]["stiker"]
        TL.append(dict(type="loading", name="loading", dur=LD.get("dtk", 2.4), src=momen[0][0] / fps, caption=rnd.choice(LD.get("caption") or ["*loading"]),
                       kartu=[judul[0] if judul else "LOADING..."], items=[dict(file=pilih("loading-stiker", sumber), pos=posisi[j % 4], w=300) for j in range(min(LD.get("jumlah", 4), 4))]))
    FX, ST, SND = [], [], [(pilih("judul", suara_pool(S, "judul")), "seg:judul+0.16", .9, 1.2)]
    if G.get("judul_bars", True): FX.append(("bars", "seg:judul", dict(dur=G["judul_dtk"], h=.07)))       # bilah hitam di judul (ref 22)
    if (G.get("bingkai") or {}).get("pakai"): FX.append(("bingkai", 0.0, dict(dur=1e9, **{k: v for k, v in G["bingkai"].items() if k not in ("_info", "pakai")})))
    kecil = pool().get("efek", {}).get("kecil") or []; besar_efek = pool().get("efek", {}).get("besar") or []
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
            FX.append(("text", f"seg:t{nt}+0.12", dict(lines=[teks], size=110, dur=.85, y=.8, per_kata=len(teks.split()) > 1 and G.get("teks_per_kata", True))))
            SND.append((["bonk-meme", "huh_37bAoRo"][nt % 2], f"seg:t{nt}+0.1", .9, .8)); nt += 1
        def klip(jenis_set):
            nonlocal nr
            r = "sakit" if "sakit" in jenis_set else "hebat" if jenis_set & {"multi", "wipe"} else ("awal" if g < 2 else "lawan")
            file, cap, pangkas = pilih("r" + r, reaksi_pool(M, r))
            dur = G["dur_klip_besar"] if r == "hebat" else round(rnd.uniform(*G["dur_klip"]), 2)
            TL.append(dict(type="insert", name=f"r{nr}", file=file, ss=puncak(file, dur), dur=dur, caption=cap, pangkas=pangkas, per_kata=KATA,
                           xin=G["masuk_klip"][nr % len(G["masuk_klip"])])); nr += 1
        bagian = 0; sisa = pts                               # potong di tengah adegan panjang: kill besar -> reaksi -> lanjut
        for k, (_, t, jenis) in enumerate(isi[:-1]):
            c = t + G["jeda_potong"]
            if jenis not in G["klip_di_tengah_setelah"] or isi[k + 1][1] - c < .5 or c - sisa[0][0] < .6: continue
            kiri = [q for q in sisa if q[0] < c - .05] + [(c, 1.0)]
            TL.append(dict(type="game", name=f"g{g}b{bagian}", pts=kiri, tin=pilih("tin", G["masuk_gameplay"])))
            klip({jenis}); sisa = [(c, 1.0)] + [q for q in sisa if q[0] > c + .05]; bagian += 1
        SA = G.get("split_awal") or {}; rsplit = reaksi_pool(M, "awal")
        if g == 0 and SA.get("pakai") and rsplit:                           # adegan pertama = split-screen meme (ref v5)
            sf, _, _ = pilih("r-split", rsplit)
            TL.append(dict(type="split", name=f"g{g}", pts=sisa, tin=pilih("tin", G["masuk_gameplay"]), file=sf, ss=puncak(sf, 3.0),
                           frac=SA.get("frac", .42), caption=rnd.choice(SA.get("caption") or ["*sedang menyepam"])))
        else:
            TL.append(dict(type="game", name=f"g{g}", pts=sisa, tin=pilih("tin", G["masuk_gameplay"])))
        if g < len(grup) - 1 and (g % G["klip_antar_adegan_tiap"] == 0 or {j for *_, j in isi} & {"wipe", "sakit"}): klip({j for *_, j in isi})
    mati = next((f / fps for f, j, _ in reversed(momen) if j == "mati"), momen[-1][0] / fps)
    akhir = dict(M["penutup"]); akhir["teks"] = rnd.choice(akhir.get("teks_lain") or [akhir["teks"]])
    TL.append(dict(type="polaroid", name="foto", src=mati, dur=2.0, caption=akhir["teks"]))
    file, cap, _ = rnd.choice(M["reaksi"]["sedih"])
    TL.append(dict(type="insert", name="tamat", file=file, ss=puncak(file, 1.8), dur=1.8, caption=cap, xin="dissolve", fadeout=.5, per_kata=KATA))
    SND.append((akhir["sound"], "seg:foto", .7, 2.0))
    sisi = 0; akhir_stiker = -99
    for i, (f, jenis, teks) in enumerate(momen):
        ev = f"ev:m{i}"; t = f / fps; m = M[jenis]; besar = jenis in ("multi", "wipe", "mati")
        if jenis in ("sakit", "mati"):
            FX += [("abu" if jenis == "sakit" else "red", ev, dict(dur=1.1) if jenis == "sakit" else dict(a=.65, tau=.5)), ("shake", ev, dict(amp=24, dur=.5))]
            if jenis in G.get("kamera_jatuh", {}).get("jenis", ["sakit", "mati"]):       # layar turun & miring (ref v2/v5)
                FX.append(("jatuh", ev + "+0.05", dict(dur=G["kamera_jatuh"].get("dur", 1.3), arah=-1 if i % 2 else 1)))
        else:
            FX += [("flash", ev, dict(a=G["kilat"]["besar" if besar else "biasa"], pre=True)), ("shake", ev, dict(amp=32 if besar else 18)),
                   ("punch", ev, dict(z=.4 if besar else .22, x=.5, y=.45, hold=.2, out=.45))]
            if besar: FX.append(("squash", ev, dict(a=.18)))
            if besar and jenis != "mati" and G.get("efek_overlay", True) and besar_efek:
                ST.append(dict(at=ev + "+0.04", file=pilih("efek", besar_efek), pos=(.5, .46), w=820, dur=.5, masuk="pop", keluar="pudar"))
        if G.get("efek_kecil", True) and kecil and jenis == "knock" and rnd.random() < .4:   # bintang pusing / asap / tinta
            ST.append(dict(at=ev + "+0.06", file=pilih("efek-kecil", kecil), pos=(.5, .46), w=700, dur=.5, masuk="pop", keluar="pudar"))
        PH = G.get("penghitung") or {}
        if PH.get("pakai", True) and jenis in ("knock", "kill", "multi", "wipe"):                       # penghitung di pojok
            FX.append(("counter", ev, dict(jenis="knock" if jenis == "knock" else "kill", label="KNOCK" if jenis == "knock" else "KILL", x=PH.get("x", .86), y=PH.get("y", .17))))
        SND.append((pilih(jenis + "s", suara_pool(S, jenis, besar)), ev, 1.1 if besar else .9, 1.2))
        if teks:                                            # teks besar hanya kalau diminta
            FX.append(("text", ev + "+0.15", dict(lines=[teks], size=150, dur=.9, y=.78, per_kata=len(teks.split()) > 1 and G.get("teks_per_kata", True))))
        kumpulan = stiker_pool(M, jenis)
        if kumpulan and jenis in ("knock", "kill") and t - akhir_stiker > G["stiker"]["jarak_dtk"]:
            sisi ^= 1; akhir_stiker = t
            ST.append(dict(at=ev + "+0.15", file=pilih(jenis, kumpulan), pos=(.24 if sisi else .74, .52), w=rnd.randint(*G["stiker"]["lebar"]), dur=round(rnd.uniform(*G["stiker"]["dur"]), 2),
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
    J = pool().get("judul") or M["judul"]["stiker"]; a, b = rnd.sample(J, 2)
    TITLE = dict(geser=.89 if G.get("judul_bars", True) else .935, bg_src=next((f / fps for f, j, _ in momen if j == "multi"), momen[0][0] / fps), text=judul, size=150, sub_text=sub,
                 items=[dict(file=a, pos=(.22, .30), w=340, ang=-8, delay=.12), dict(file=b, pos=(.78, .28), w=340, ang=8, delay=.24),
                        dict(file="overlay/10-red-circle.png", pos=(.45, .50), w=300, delay=.4), dict(file="overlay/09-red-arrow.png", pos=(.62, .37), w=210, ang=15, delay=.55)])
    return dict(GAMEPLAY="gameplay.mp4", MUSIC=musik, EVENTS=EV, TIMELINE=TL, EFFECTS=FX, STICKERS=ST, SOUNDS=SND, TITLE=TITLE,
                FILTER=FILTER, BEAT=G.get("potong_ikuti_ketukan", True), STIKER_POTONG=G.get("stiker_potong", True), STIKER_OUTLINE=G.get("stiker_outline", 0))
