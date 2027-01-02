"""Deteksi momen otomatis dari HUD Free Fire (tidak perlu daftar frame manual).
Ikon/banner di tengah atas dicocokkan dengan data/templat/*.png; bar HP merah = sakit; HUD hilang di akhir = mati."""
import cv2, numpy as np, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# nama templat: (frame contoh, x0, y0, x1, y1) pada lebar 960
CONTOH = dict(knock=(615, 422, 88, 498, 156), kill=(1740, 520, 92, 572, 148), double=(430, 410, 122, 535, 147),
              triple=(760, 418, 122, 542, 147), quadra=(925, 410, 122, 540, 147), wipe=(1385, 388, 134, 532, 162))
WARNA = dict(kill=(170, 8, .10), knock=(12, 32, .08))     # rentang hue dan porsi piksel minimal
def buat_templat(video):
    c = cv2.VideoCapture(video)
    for n, (f, x0, y0, x1, y1) in CONTOH.items():
        c.set(1, f); ok, a = c.read(); a = cv2.resize(a, (960, round(a.shape[0] * 960 / a.shape[1])))
        cv2.imwrite(f"{ROOT}/data/templat/{n}.png", cv2.cvtColor(a[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY))
def deteksi(video, langkah=3):
    T = {n: cv2.imread(f"{ROOT}/data/templat/{n}.png", 0) for n in CONTOH}
    skala = {n: [cv2.resize(t, None, fx=s, fy=s) for s in (.9, 1.0, 1.1)] for n, t in T.items()}
    c = cv2.VideoCapture(video); fps = c.get(5) or 30; i = 0; kena = []; hp = []; hud = []
    while True:
        ok = c.grab()
        if not ok: break
        if i % langkah == 0:
            a = c.retrieve()[1]; a = cv2.resize(a, (960, round(a.shape[0] * 960 / a.shape[1]))); H = a.shape[0]
            g = cv2.cvtColor(a[50:215, 300:660], cv2.COLOR_BGR2GRAY)
            skor = {}
            for n, v in skala.items():
                hasil = [(cv2.minMaxLoc(cv2.matchTemplate(g, t, cv2.TM_CCOEFF_NORMED)), t.shape) for t in v]
                (_, nilai, _, (x, y)), (th, tw) = max(hasil, key=lambda q: q[0][1]); skor[n] = float(nilai)
                if n in WARNA and nilai > .5:           # ikon harus benar-benar berwarna, bukan tembok polos
                    hsv = cv2.cvtColor(a[50 + y:50 + y + th, 300 + x:300 + x + tw], cv2.COLOR_BGR2HSV)
                    lo, hi, minimal = WARNA[n]; h, sat, val = hsv[..., 0], hsv[..., 1], hsv[..., 2]
                    hue = ((h >= lo) & (h <= hi)) if lo <= hi else ((h >= lo) | (h <= hi))
                    if (hue & (sat > 150) & (val > 80)).mean() < minimal: skor[n] = 0.0
            kena.append((i, skor))
            bar = a[int(H * .88):int(H * .995), 330:640].astype(int); b, gg, r = bar[..., 0], bar[..., 1], bar[..., 2]
            hp.append(((r > 150) & (gg < 70) & (b < 70)).sum(1).max())
            hud.append(((r > 190) & (gg > 190) & (b > 190)).sum(1).max() > 25 or hp[-1] > 60)
        i += 1
    ambang = dict(knock=.62, kill=.66, double=.62, triple=.62, quadra=.62, wipe=.6)
    ev = []; terakhir = -99
    for k, (f, s) in enumerate(kena):
        calon = [n for n in s if s[n] >= ambang[n]]
        if not calon: continue
        banner = [n for n in calon if n in ("double", "triple", "quadra", "wipe")]
        n = max(banner or calon, key=s.get)
        jenis = "wipe" if n == "wipe" else "multi" if banner else n
        teks = dict(double="DOUBLE!", triple="TRIPLE!", quadra="QUADRA!!!", wipe="TEAM WIPE!").get(n)
        if ev and f - terakhir <= fps * .8:                       # ikon yang sama masih tampil
            if banner and ev[-1][1] in ("knock", "kill"): ev[-1] = [ev[-1][0], jenis, teks]
        else: ev.append([f, jenis, teks])
        terakhir = f
    if not any(e[1] == "kill" for e in ev):        # tidak ada satu pun lambang kill di rekaman ini = game menampilkan
        for e in ev:                                # lambang yang sama untuk semua takedown (mode tanpa knock), hitung kill
            if e[1] == "knock": e[1] = "kill"
    for k in range(1, len(hp)):
        f = kena[k][0]
        if hp[k] > 60 and hp[k - 1] <= 60 and all(abs(f - e[0]) > fps for e in ev if e[1] == "sakit"): ev.append([f, "sakit", None])
    ev.sort()
    mati = next((kena[k][0] for k in range(len(hud) - 1, -1, -1) if hud[k]), None)
    if mati is not None and i - mati > fps * 1.5:       # HUD hilang di ujung video = pemain tumbang
        t = max(0, mati - int(fps)); ev = [e for e in ev if e[0] < t - fps * .5] + [[t, "mati", None]]
    return ev
