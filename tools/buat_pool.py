#!/usr/bin/env python3
"""Bangun pool bahan BESAR dari label yang sudah ada (bukan daftar kecil buatan tangan).
  python3 tools/buat_pool.py   -> data/pool.json

Sumber label:
  stiker/gif/overlay : data/label_visual.json (kaget/kill/menang/ketawa/sakit/mati/netral/tunjuk; "blokir" dilewati)
  sound              : docs/manifest-bahan.json kolom momen (ejek-kill-menang, kaget-teriak, boom-punchline, ...)
  klip reaksi        : nama file (kata kunci nangis/takut/ketawa/bingung), sisanya masuk pool umum
Setiap pool diurutkan dan nanti dipilih oleh engine dengan aturan: yang belum pernah dipakai lebih dulu
(lihat data/terpakai.json & Gilir di engine/otomatis.py)."""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda f: json.load(open(f"{ROOT}/{f}", encoding="utf-8"))

man = J("docs/manifest-bahan.json")["bahan"]; lab = J("data/label_visual.json")
st = {b["file"] for b in man if b["kategori"] in ("stiker", "gif", "overlay")}
status = J("data/status_file.json")

def boleh(f): return status.get(f, "ok") not in ("rusak", "diblokir")
def berlabel(label): return sorted(f for f in st if lab.get(f) == label and boleh(f) and "overlay" not in f)

P = {"_info": "dibuat oleh tools/buat_pool.py; jangan diisi tangan", "stiker": {}, "sound": {}, "reaksi": {}, "judul": []}
P["stiker"] = {
    "knock": berlabel("kaget") + berlabel("tunjuk") + berlabel("netral"),
    "kill":  berlabel("kill") + berlabel("ketawa") + berlabel("netral"),
    "multi": berlabel("menang") + berlabel("kill") + berlabel("ketawa"),
    "wipe":  berlabel("menang") + berlabel("ketawa") + berlabel("netral"),
    "sakit": berlabel("sakit") + berlabel("mati") + berlabel("kaget"),
    "mati":  berlabel("mati") + berlabel("sakit"),
}
P["judul"] = berlabel("netral") + berlabel("menang") + berlabel("ketawa")
P["efek"] = sorted(f for f in st if lab.get(f) == "transisi" and boleh(f)) or sorted(f for f in st if "overlay" in f)

snd = [b for b in man if b["kategori"] == "sound" and boleh("sound/" + os.path.basename(b["file"]))]
def suara(momen, maks=None):
    out = []
    for b in snd:
        if b.get("momen") in momen and (maks is None or (b.get("durasi_detik") or 9) <= maks): out.append(os.path.splitext(os.path.basename(b["file"]))[0])
    return sorted(set(out))
P["sound"] = {
    "knock":   suara(("kaget-teriak", "notifikasi-ui")),
    "kill":    suara(("ejek-kill-menang", "kaget-teriak")),
    "multi":   suara(("boom-punchline", "ejek-kill-menang")),
    "wipe":    suara(("boom-punchline", "ketawa-ngeledek", "ejek-kill-menang")),
    "sakit":   suara(("sedih-kalah-mati",)),
    "mati":    suara(("sedih-kalah-mati",)),
    "judul":   suara(("boom-punchline",), 3.0),
    "besar":   suara(("boom-punchline",), 3.5),
    "kill_besar": suara(("ejek-kill-menang",), 3.0),
    "gerak":   suara(("notifikasi-ui", "anime-game"), 1.2),
    "klip":    suara(("hewan-absurd", "anime-game"), 4.0),
    "penutup": suara(("sedih-kalah-mati",), 8.0),
}
kl = [b["file"] for b in man if b["kategori"] == "klip" and boleh(b["file"])]
KW = dict(sedih=r"nangis|sedih|cry|sad|tangis", sakit=r"takut|terrified|scream|aduh|home.alone|aahh|kaget|jumpscare",
          hebat=r"ketawa|laugh|gg\b|good job|yes|win|gangnam|joget|dance|yey|happy", lawan=r"confused|huh|bruh|side.eye|nick|monyet|kucing|cat|anjing|dog|bingung")
P["reaksi"] = {k: sorted(f for f in kl if re.search(w, os.path.basename(f).lower())) for k, w in KW.items()}
dipakai = set(sum(P["reaksi"].values(), []))
P["reaksi"]["awal"] = sorted(f for f in kl if f not in dipakai) or kl
P["reaksi"]["umum"] = sorted(kl)

json.dump(P, open(f"{ROOT}/data/pool.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("pool.json:", {k: {kk: len(vv) for kk, vv in v.items()} if isinstance(v, dict) else len(v) for k, v in P.items() if k != "_info"})
