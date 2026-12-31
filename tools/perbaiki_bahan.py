#!/usr/bin/env python3
"""Setelah ekstrak ulang bahan dari release: perbaiki file terpotong (status 'diperbaiki')."""
import json, os, subprocess, shutil, tempfile
for f, s in json.load(open("data/status_file.json")).items():
    p = "bahan/" + f
    if s != "diperbaiki" or not os.path.exists(p): continue
    t = os.path.join(tempfile.mkdtemp(), "x" + os.path.splitext(f)[1])
    c = ["ffmpeg", "-v", "quiet", "-y", "-err_detect", "ignore_err", "-i", p]
    if f.endswith(".mp4"): c += ["-c:v", "libx264", "-crf", "22", "-pix_fmt", "yuv420p", "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-c:a", "aac"]
    subprocess.run(c + [t])
    if os.path.exists(t): shutil.move(t, p); print("ok", f)
