#!/usr/bin/env python3
"""Satu perintah untuk video gameplay baru, tanpa mengisi config:
  python3 tools/edit.py gameplay.mp4 [nama] [--judul "BARIS 1|BARIS 2"] [--sub "teks"]
Momen terdeteksi otomatis -> video/<nama>/momen.json (boleh dikoreksi lalu jalankan lagi)."""
import argparse, glob, os, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = argparse.ArgumentParser(); a.add_argument("video"); a.add_argument("nama", nargs="?"); a.add_argument("--judul"); a.add_argument("--sub")
o = a.parse_args()
nama = o.nama or os.path.splitext(os.path.basename(o.video))[0]; d = f"{ROOT}/video/{nama}"; os.makedirs(d, exist_ok=True)
baru = f"{d}/gameplay.mp4"
if not os.path.exists(baru) or os.path.getsize(baru) != os.path.getsize(o.video):
    shutil.copy(o.video, baru)
    for f in ("momen.json", "karakter.png"):
        if os.path.exists(f"{d}/{f}"): os.remove(f"{d}/{f}")
arg = "".join(f", {k}={v!r}" for k, v in (("judul", o.judul and o.judul.split("|")), ("sub", o.sub)) if v)
open(f"{d}/config.py", "w").write(f"from sutradara import buat\nimport os\nglobals().update(buat(os.path.dirname(os.path.abspath(__file__)){arg}))\n")
for _ in range(20):                                  # render bertahap sampai versi WA jadi
    r = subprocess.run(["bash", "build.sh", f"video/{nama}"], cwd=ROOT, env=dict(os.environ, BUDGET="240"))
    if r.returncode: sys.exit("render gagal, lihat pesan di atas")
    if glob.glob(f"{ROOT}/hasil/{nama}-WA-*.mp4"): break
