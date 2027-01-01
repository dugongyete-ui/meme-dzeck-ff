#!/usr/bin/env python3
"""Bangun pool SEMUA bahan dari label yang sudah ada (bukan daftar kecil buatan tangan).
  python3 tools/buat_pool.py   -> data/pool.json + cek cakupan (gagal kalau ada bahan yang tertinggal)

TIDAK ADA BLOKIR. Semua bahan masuk pool. Satu-satunya yang tidak dipakai: file rusak
(status "rusak" di data/status_file.json = klip yang terpotong saat diunduh, tidak bisa dibuka).

Sumber label:
  stiker/gif/overlay : data/label_visual.json (kaget/kill/menang/ketawa/sakit/mati/netral/tunjuk/bingung/transisi)
  sound              : docs/manifest-bahan.json kolom momen (ejek-kill-menang, kaget-teriak, boom-punchline, ...).
                       Sound tanpa label ("lain-lain") tidak dibuang: jadi cadangan tiap peran (sound_umum),
                       dipakai engine sebagai pengisi (lihat Gilir di engine/otomatis.py).
                       Sound panjang (>12 dtk) dicatat sebagai kandidat musik latar (musik_kandidat).
  klip reaksi        : nama file (kata kunci nangis/takut/ketawa/bingung), sisanya masuk pool awal/umum
  musik              : semua file di bahan/musik, diputar bergiliran oleh engine
Engine memilih dengan Gilir: yang belum pernah dipakai lebih dulu (data/terpakai.json)."""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda f: json.load(open(f"{ROOT}/{f}", encoding="utf-8"))

man = J("docs/manifest-bahan.json")["bahan"]; lab = J("data/label_visual.json")
status = J("data/status_file.json")
rusak = {f for f, s in status.items() if s == "rusak"}

def boleh(f): return status.get(f, "ok") != "rusak"            # satu-satunya pengecualian: file rusak
def berlabel(label):
    return sorted(f for f, v in lab.items() if v == label and boleh(f) and "overlay" not in f)
def nama(b): return os.path.splitext(os.path.basename(b["file"]))[0]

P = {"_info": "dibuat oleh tools/buat_pool.py; jangan diisi tangan. Semua bahan masuk, hanya file rusak yang tidak.",
     "stiker": {}, "sound": {}, "sound_umum": {}, "reaksi": {}}

# ---------------- stiker / GIF (label dari lihat mata)
P["stiker"] = {
    "knock": berlabel("kaget") + berlabel("tunjuk") + berlabel("bingung") + berlabel("netral"),
    "kill":  berlabel("kill") + berlabel("ketawa") + berlabel("bingung") + berlabel("netral"),
    "multi": berlabel("menang") + berlabel("kill") + berlabel("ketawa"),
    "wipe":  berlabel("menang") + berlabel("ketawa") + berlabel("netral"),
    "sakit": berlabel("sakit") + berlabel("mati") + berlabel("kaget"),
    "mati":  berlabel("mati") + berlabel("sakit"),
}
P["judul"] = berlabel("netral") + berlabel("menang") + berlabel("ketawa")

# ---------------- overlay transparan = aset efek. Semua masuk.
# "semua" = daftar lengkap; "besar" = ledakan/impact untuk momen multi & wipe;
# "kecil" = untuk momen kaget/sakit; yang berlabel "tunjuk" (panah & lingkaran merah) sudah dipakai efek "tunjuk".
overlay = sorted(b["file"] for b in man if b["kategori"] == "overlay" and boleh(b["file"]))
P["efek"] = {"semua": overlay,
             "besar": [f for f in overlay if lab.get(f) in ("netral", "menang", "transisi", "mati", "kill", "ketawa")],
             "kecil": [f for f in overlay if lab.get(f) in ("kaget", "sakit", "bingung")]}

# ---------------- sound (label dari nama file + durasi)
snd = [b for b in man if b["kategori"] == "sound" and boleh(b["file"])]
MAKS = dict(judul=3.0, besar=3.5, kill_besar=3.0, gerak=1.2, klip=4.0, penutup=8.0)   # batas durasi per peran
MOMEN = {   # peran -> label momen sound yang cocok
    "knock": ("kaget-teriak", "notifikasi-ui", "bingung-logika"),
    "kill": ("ejek-kill-menang", "kaget-teriak", "bingung-logika"),
    "multi": ("boom-punchline", "ejek-kill-menang", "ucapan-indo"),
    "wipe": ("boom-punchline", "ketawa-ngeledek", "ejek-kill-menang", "ucapan-indo"),
    "sakit": ("sedih-kalah-mati",),
    "mati": ("sedih-kalah-mati",),
    "judul": ("boom-punchline",), "besar": ("boom-punchline",),
    "kill_besar": ("ejek-kill-menang", "ucapan-indo"),
    "gerak": ("notifikasi-ui", "anime-game"), "klip": ("hewan-absurd", "anime-game"),
    "penutup": ("sedih-kalah-mati",),
}
P["sound"] = {k: sorted({nama(b) for b in snd if b.get("momen") in m and (k not in MAKS or (b.get("durasi_detik") or 9) <= MAKS[k])})
              for k, m in MOMEN.items()}
# Cadangan tiap peran (dipakai engine sebagai pengisi, dipotong ke durasi peran):
#   - sound "lain-lain" (nama file tanpa kata kunci), sesuai batas durasi peran bila ada
#   - sound berlabel peran itu yang terlalu panjang untuk perannya (supaya tidak ada yang tertinggal)
umum = [b for b in snd if b.get("momen") == "lain-lain"]
P["sound_umum"] = {}
for k, m in MOMEN.items():
    sesuai = {nama(b) for b in umum if k not in MAKS or (b.get("durasi_detik") or 9) <= MAKS[k]}
    terlalu_panjang = {nama(b) for b in snd if b.get("momen") in m} - set(P["sound"][k])
    P["sound_umum"][k] = sorted((sesuai or {nama(b) for b in umum}) | terlalu_panjang)

# ---------------- musik latar: diputar bergiliran; sound panjang = kandidat (dipakai kalau config memilih)
P["musik"] = sorted(b["file"] for b in man if b["kategori"] == "musik" and boleh(b["file"]))
P["musik_kandidat"] = sorted(b["file"] for b in snd if b.get("momen") == "musik-atau-klip-panjang")
# di antara sound panjang, yang dari namanya jelas lagu (phonk, tema, remix, OST) ikut bergilir sebagai musik latar
# kalau data/gaya.json > musik_tambahan = true. Hapus entri yang kurang cocok langsung di sini.
LAGU = re.compile(r"phonk|music|song|theme|soundtrack|remix|musik|lagu|ost|instrumental|dj-|bgm|beat", re.I)
BUKAN_LAGU = re.compile(r"laugh|fart|hold-up|heart|whistle|pig", re.I)
P["musik_lagu"] = [b["file"] for b in snd if b.get("momen") == "musik-atau-klip-panjang" and LAGU.search(b["file"]) and not BUKAN_LAGU.search(b["file"])]

# ---------------- klip reaksi (kata kunci nama file)
kl = [b["file"] for b in man if b["kategori"] == "klip" and boleh(b["file"])]
KW = dict(sedih=r"nangis|sedih|cry|sad|tangis", sakit=r"takut|terrified|scream|aduh|home.alone|aahh|kaget|jumpscare",
          hebat=r"ketawa|laugh|gg\b|good job|yes|win|gangnam|joget|dance|yey|happy", lawan=r"confused|huh|bruh|side.eye|nick|monyet|kucing|cat|anjing|dog|bingung")
P["reaksi"] = {k: sorted(f for f in kl if re.search(w, os.path.basename(f).lower())) for k, w in KW.items()}
dipakai = set(sum(P["reaksi"].values(), []))
P["reaksi"]["awal"] = sorted(f for f in kl if f not in dipakai) or kl
P["reaksi"]["umum"] = sorted(kl)

json.dump(P, open(f"{ROOT}/data/pool.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("pool.json:", {k: {kk: len(vv) for kk, vv in v.items()} if isinstance(v, dict) else len(v) for k, v in P.items() if k != "_info"})

# ---------------- CEK CAKUPAN: setiap bahan (kecuali rusak) harus ada di pool mana pun
tercakup = set()
def kutip(o):
    if isinstance(o, str): tercakup.add(o)
    elif isinstance(o, dict): [kutip(v) for v in o.values()]
    elif isinstance(o, list): [kutip(v) for v in o]
kutip({k: v for k, v in P.items() if k not in ("sound", "sound_umum")})
for k in P["sound"]:
    tercakup |= {"sound/" + n + ".mp3" for n in P["sound"][k] + P["sound_umum"][k]}
perlu = {b["file"] for b in man} - rusak
tinggal = sorted(perlu - tercakup)
print(f"\nCakupan: {len(perlu) - len(tinggal)}/{len(perlu)} bahan masuk pool ({len(rusak)} file rusak di luar)")
for cat in ("stiker", "gif", "overlay", "klip", "sound", "musik"):
    tot = [f for f in perlu if f.split("/")[0] == cat]
    print(f"  {cat:8s} {len(tot) - sum(f.startswith(cat + '/') for f in tinggal):5d}/{len(tot):<5d} masuk")
if tinggal:
    print("TERTINGGAL:", *tinggal[:30], sep="\n  "); sys.exit(1)
print("Lengkap: tidak ada bahan yang tertinggal.")
