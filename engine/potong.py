"""Potong karakter pemain dari satu frame (latar dibuang) untuk kartu judul. Butuh: pip install rembg[cpu]"""
import os, subprocess
from PIL import Image
def potong(video, frame, kotak, keluar):
    if os.path.exists(keluar): return keluar
    from rembg import remove, new_session
    tmp = keluar + ".src.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-vf", f"select=eq(n\\,{frame})", "-frames:v", "1", tmp], check=True)
    im = Image.open(tmp); W, H = im.size
    im = im.crop((int(kotak[0] * W), int(kotak[1] * H), int(kotak[2] * W), int(kotak[3] * H)))
    o = remove(im, session=new_session("isnet-general-use"))
    o.putalpha(o.getchannel("A").point(lambda a: 0 if a < 90 else min(255, int(a * 1.4))))
    o.crop(o.getbbox()).save(keluar); os.remove(tmp)
    return keluar
