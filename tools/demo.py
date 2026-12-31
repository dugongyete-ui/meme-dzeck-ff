#!/usr/bin/env python3
"""Bikin folder demo/: video semua efek masuk & keluar, katalog stiker/GIF bernomor, daftar sound.
   python3 tools/demo.py"""
import os, sys, glob, json, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f"{ROOT}/engine"); os.chdir(ROOT)
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import anim, render
D = f"{ROOT}/demo"; os.makedirs(D, exist_ok=True)
MOOD = json.load(open("data/mood.json"))
card = render.make_card(render.media(MOOD["multi"]["stiker"][0])[0][0], 340)

def video(nama, daftar, fase):
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "640x480", "-r", "30", "-i", "-",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p", f"{D}/{nama}.mp4"], stdin=subprocess.PIPE)
    for nm in daftar:
        label = render.text_card([f"{fase}: {nm}"], 90, 7)
        st = dict(t0=0, t1=1.5, pos=(.5, .5), seed=.3, masuk=nm if fase == "masuk" else "pop", keluar=nm if fase == "keluar" else "pudar")
        for i in range(48):
            img = np.full((960, 1280, 3), (38, 44, 60), np.float32)
            if i / 30 < 1.5:
                x, y, sx, sy, ang, al = anim.state(st, i / 30)
                render.blit(img, card, x, y, sx, sy, ang, al)
            render.blit(img, label, 640, 870)
            enc.stdin.write(cv2.resize(np.clip(img, 0, 255).astype(np.uint8), (640, 480), interpolation=cv2.INTER_AREA).tobytes())
    enc.stdin.close(); enc.wait()

def katalog():
    f = ImageFont.load_default(14)
    for jenis in ("stiker", "gif"):
        files = sorted(x for x in glob.glob(f"bahan/{jenis}/**/*", recursive=True) if x.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".webp")))
        for h in range(0, len(files), 30):
            sheet = Image.new("RGB", (6 * 200, 5 * 220), (40, 40, 40)); d = ImageDraw.Draw(sheet)
            for i, p in enumerate(files[h:h + 30]):
                x, y = i % 6 * 200, i // 6 * 220
                im = Image.open(p); im.seek(getattr(im, "n_frames", 1) // 2); im = im.convert("RGBA"); im.thumbnail((196, 190))
                sheet.paste(im, (x + 2, y + 2), im); d.text((x + 3, y + 196), os.path.basename(p)[-28:], font=f, fill="white")
            sheet.save(f"{D}/katalog_{jenis}_{h // 30 + 1:02d}.jpg", quality=80)

def suara():
    with open(f"{D}/daftar_sound.md", "w") as out:
        out.write("# Sound yang dipakai otomatis (per jenis momen)\n")
        for k in ("judul", "knock", "kill", "multi", "wipe", "sakit", "mati"):
            out.write(f"\n## {k}\n" + "".join(f"- {s}\n" for s in MOOD[k]["sound"]))
        out.write("\n# Semua file di bahan/sound\n" + "".join(f"- {os.path.basename(p)[:-4]}\n" for p in sorted(glob.glob("bahan/sound/*.mp3"))))

video("efek_masuk", anim.MASUK, "masuk"); video("efek_keluar", anim.KELUAR, "keluar"); katalog(); suara()
def klip():
    cells = []
    for k, v in MOOD["reaksi"].items():
        for file, teks, _ in v:
            c = cv2.VideoCapture("bahan/" + file); c.set(1, int(c.get(7) // 2)); ok, x = c.read()
            if not ok: continue
            x = cv2.resize(x, (320, 240)); cv2.putText(x, f"{k}: {os.path.basename(file)[:26]}", (4, 16), 0, .45, (0, 255, 255), 1); cells.append(x)
    while len(cells) % 4: cells.append(np.zeros((240, 320, 3), np.uint8))
    cv2.imwrite(f"{D}/katalog_klip_reaksi.jpg", np.vstack([np.hstack(cells[i:i + 4]) for i in range(0, len(cells), 4)]))
klip()
print("demo selesai")
