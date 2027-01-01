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

def pilih_karakter(video, kotak, frames, keluar):
    """Coba beberapa frame, ambil potongan yang paling utuh (tinggi, berisi, tidak menempel tepi kotak)."""
    if os.path.exists(keluar): return keluar
    terbaik = (-1, None)
    for k, f in enumerate(frames):
        t = potong(video, f, kotak, f"{keluar}.{k}.png")
        a = Image.open(t).getchannel("A"); w, h = a.size
        isi = sum(a.histogram()[200:]) / max(1, w * h)
        nilai = sum(a.histogram()[200:]) * (1.0 if 1.2 < h / w < 3.5 else .25) * (1.0 if .2 < isi < .7 else .3)
        if nilai > terbaik[0]: terbaik = (nilai, t)
    os.replace(terbaik[1], keluar)
    for k in range(len(frames)):
        if os.path.exists(f"{keluar}.{k}.png"): os.remove(f"{keluar}.{k}.png")
    return keluar
