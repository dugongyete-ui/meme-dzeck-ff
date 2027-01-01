#!/usr/bin/env python3
"""Daftarkan status + label momen semua bahan ke docs/manifest-bahan.json.
Label gambar/klip diambil dari hasil lihat mata (data/label_visual.json).
Sound belum pernah didengar: labelnya dari nama file. Jalankan dari root: python3 tools/katalog.py
Tidak ada blokir: semua bahan boleh dipakai, hanya status 'rusak' (file terpotong) yang tidak."""
import json, os, hashlib, subprocess, re, collections
M = json.load(open("docs/manifest-bahan.json")); L = json.load(open("data/label_visual.json"))
S = json.load(open("data/status_file.json")); seen = {}
for b in sorted(M["bahan"], key=lambda b: b["file"]):
    f = b["file"]; p = "bahan/" + f
    if f in L: b["momen"] = L[f]; b["sumber_label"] = "dilihat"
    else: b["sumber_label"] = "nama-file"
    b["status"] = S.get(f, "ok")
    if os.path.exists(p):
        h = hashlib.md5(open(p, "rb").read()).hexdigest()
        if h in seen: b["kembar_dari"] = seen[h]
        else: seen[h] = f
    b["boleh_dipakai"] = b["status"] in ("ok", "diperbaiki")     # kembar (isi sama) tetap boleh
json.dump(M, open("docs/manifest-bahan.json", "w"), ensure_ascii=False, indent=1)
print(len(M["bahan"]), "terdaftar |", sum(b["boleh_dipakai"] for b in M["bahan"]), "boleh dipakai |",
      collections.Counter(b["status"] for b in M["bahan"]), "| kembar", sum("kembar_dari" in b for b in M["bahan"]))
