#!/usr/bin/env python3
"""Sinkronisasi bahan: inventaris + klasifikasi momen + manifest.

Menjalankan ulang script ini memperbarui docs/manifest-bahan.json dan
docs/KATALOG-SINKRON.md dari isi folder bahan/ saat ini.
Klasifikasi sound dari nama file + durasi (AI tidak mendengar; label ini
yang dipakai memilih). Stiker/GIF diklasifikasi dari folder + nama file.
"""
import os, re, json, hashlib, subprocess
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BAHAN = os.path.join(ROOT, "bahan")

SOUND_RULES = [
    ("boom-punchline", r"boom|ledak|explosion|nuke|bomb|bass|drop|dun-dun|impact"),
    ("kaget-teriak", r"fah|teriak|kaget|shock|scream|aayein|huh|what|nani|omg|wow|astaga|alamak|waduh|apaan|anjay|anjir"),
    ("ketawa-ngeledek", r"ketawa|ngakak|haha|hehe|wkwk|laugh|chuak|hiyak|mock|ejek|yey|tada"),
    ("bingung-logika", r"bingung|logika|mikir|hmm|confus|otak|pikir|kenapa|gimana|sus"),
    ("ejek-kill-menang", r"tolol|dongo|bego|noob|ez|easy|gg|kill|headshot|booyah|menang|win|penta|wipeout|mantap|kerja-bagus|bonk|bruh|bo-womp"),
    ("sedih-kalah-mati", r"sedih|sad|nangis|cry|mati|tewas|kalah|lose|fail|wasted|emotional|damage|aduh|spongebob-sad"),
    ("hewan-absurd", r"kucing|cat|anjing|dog|meow|gonggong|ayam|bebek|monyet|kuda|burung|huh-cat"),
    ("notifikasi-ui", r"discord|notif|ding|coin|bell|alarm|siren|warning|error|windows|pop|whoosh|scratch|record"),
    ("anime-game", r"anime|naruto|one-piece|goku|pokemon|mario|sonic|minecraft|roblox|free-fire|among|prowler"),
    ("ucapan-indo", r"bang|bro|kids|survei|verifikasi|ijin|tampil|gas|keren|parah|gila|lari|selamat|deg-deg"),
]

def classify_sound(name, dur):
    n = name.lower()
    if dur and dur > 12:
        return "musik-atau-klip-panjang"
    for label, pat in SOUND_RULES:
        if re.search(pat, n):
            return label
    return "lain-lain"

def duration(path):
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", path],
            capture_output=True, text=True, timeout=20)
        return round(float(out.stdout.strip()), 2)
    except Exception:
        return None

def main():
    # pemakaian di config video mana pun
    usage = {}
    for dirpath, _, files in os.walk(os.path.join(ROOT, "video")):
        for f in files:
            if f.endswith(".py"):
                text = open(os.path.join(dirpath, f), errors="ignore").read()
                for ref in re.findall(r'"((?:klip|gif|stiker|overlay|musik|sound)/[^"]+)"', text):
                    usage[ref] = usage.get(ref, 0) + 1
                for name in re.findall(r'\(\"([a-z0-9_\-]+)\", \"(?:seg|ev|src):', text):
                    usage[f"sound/{name}.mp3"] = usage.get(f"sound/{name}.mp3", 0) + 1

    entries = []
    for dirpath, _, files in os.walk(BAHAN):
        for f in sorted(files):
            path = os.path.join(dirpath, f)
            rel = os.path.relpath(path, BAHAN)
            cat = rel.split(os.sep)[0]
            entries.append({"file": rel.replace(os.sep, "/"), "kategori": cat,
                            "ukuran_kb": round(os.path.getsize(path) / 1024),
                            "dipakai": usage.get(rel.replace(os.sep, "/"), 0),
                            "_path": path})

    # judul asli MyInstants = transkrip/deskripsi bunyi untuk AI
    titles = {}
    idx_path = os.path.join(ROOT, "docs/index.json")
    if os.path.exists(idx_path):
        for item in json.load(open(idx_path)):
            titles[os.path.basename(item["mp3"])] = item["title"]

    sounds = [e for e in entries if e["kategori"] == "sound"]
    with ThreadPoolExecutor(max_workers=16) as ex:
        for e, dur in zip(sounds, ex.map(lambda e: duration(e["_path"]), sounds)):
            e["durasi_detik"] = dur
            base = os.path.basename(e["file"])
            e["deskripsi"] = titles.get(base, base.replace("-", " ").replace(".mp3", ""))
            e["momen"] = classify_sound(base + " " + e["deskripsi"], dur)

    for e in entries:
        if e["kategori"] in ("gif", "stiker"):
            parts = e["file"].split("/")
            e["momen"] = parts[1] if len(parts) > 2 else e["kategori"]
        elif e["kategori"] == "overlay":
            e["momen"] = "overlay-transparan"
        elif e["kategori"] == "klip":
            e["momen"] = "insert-reaksi"
        elif e["kategori"] == "musik":
            e["momen"] = "musik-background"
        del e["_path"]

    # rotasi: tandai yang belum pernah dipakai, urut per kategori+momen
    for e in entries:
        e["rotasi"] = "belum-pernah-dipakai" if e["dipakai"] == 0 else f"sudah-{e['dipakai']}x"

    manifest = {"total_file": len(entries), "rasio_output": "4:3 (1280x960, 30 fps)",
                "catatan": "Pilih bahan dari label momen di manifest ini. "
                           "Utamakan rotasi=belum-pernah-dipakai supaya stiker/gif/sound tidak itu-itu saja.",
                "bahan": entries}
    with open(os.path.join(ROOT, "docs/manifest-bahan.json"), "w") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=1)

    lines = ["# Katalog Sinkron Bahan", "",
             "Rasio output: **4:3 (1280x960, 30 fps)**. Manifest lengkap per file: `manifest-bahan.json`.",
             "Aturan rotasi: utamakan bahan berlabel `belum-pernah-dipakai` supaya stiker/GIF/sound tidak itu-itu saja.", ""]
    from collections import Counter, defaultdict
    by_cat = Counter(e["kategori"] for e in entries)
    lines.append("## Ringkasan per kategori\n")
    for cat, n in sorted(by_cat.items()):
        used = sum(1 for e in entries if e["kategori"] == cat and e["dipakai"] > 0)
        lines.append(f"- **{cat}**: {n} file, {used} sudah pernah dipakai, {n-used} belum")
    by_moment = defaultdict(list)
    for e in entries:
        if e["kategori"] == "sound":
            by_moment[e["momen"]].append(e)
    lines.append("\n## Sound per momen (contoh pilihan, utamakan yang belum dipakai)\n")
    for momen, items in sorted(by_moment.items()):
        items.sort(key=lambda e: (e["dipakai"], e["durasi_detik"] or 99))
        lines.append(f"\n### {momen} ({len(items)})\n")
        for e in items[:25]:
            lines.append(f"- `{os.path.basename(e['file'])}` — \"{e.get('deskripsi','')}\", {e['durasi_detik']} dtk, {e['rotasi']}")
    lines.append("\n## Stiker/GIF belum pernah dipakai (kandidat rotasi berikutnya)\n")
    for cat in ("stiker", "gif", "overlay"):
        fresh = [e["file"] for e in entries if e["kategori"] == cat and e["dipakai"] == 0]
        lines.append(f"\n### {cat} ({len(fresh)} belum dipakai)\n")
        lines += [f"- `{f}`" for f in fresh[:40]]
        if len(fresh) > 40:
            lines.append(f"- …dan {len(fresh)-40} lainnya di manifest")
    with open(os.path.join(ROOT, "docs/KATALOG-SINKRON.md"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"total {len(entries)} file; sound {len(sounds)}")
    print(Counter(e["momen"] for e in sounds))

if __name__ == "__main__":
    main()
    subprocess.run(["python3", os.path.join(ROOT, "tools/katalog.py")], cwd=ROOT)
