#!/usr/bin/env python3
"""Mesin edit meme FF (gaya referensi v3). Semua pengaturan ada di video/<nama>/config.py.
  python3 engine/render.py video/video-02 --info
  python3 engine/render.py video/video-02 --preview 3,10.5,20
  python3 engine/render.py video/video-02 --render --budget 270   (ulangi sampai tertulis SELESAI)"""
import os, sys, math, glob, subprocess, time, runpy, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import anim

ENGINE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(ENGINE)
FONT = f"{ENGINE}/font/anton-latin-400-normal.woff"
W, H, FPS = 1280, 960, 30
cv2.setNumThreads(2)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)
def back_out(x, s=2.2): x = clamp(x) - 1; return 1 + x * x * ((s + 1) * x + s)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
R = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
EDGE = np.clip((R - .35) / .95, 0, 1)[..., None].astype(np.float32)
CENTER = np.clip(1.15 - .35 * R, 0, 1)[..., None].astype(np.float32)

_SLOT_N = {}
def asset(p):
    if str(p).startswith("slot:"):      # placeholder bahan: rotasi dari pool
        import glob as _g
        kind = p.split(":", 1)[1]
        pats = {"stiker": "bahan/stiker/*/*", "gif": "bahan/gif/*/*",
                "klip": "bahan/klip/*.mp4"}.get(kind, "bahan/stiker/*/*")
        pool = sorted(_g.glob(f"{ROOT}/{pats}"))
        n = _SLOT_N.get(kind, 0); _SLOT_N[kind] = n + 1
        return pool[(n * 11 + 5) % len(pool)]
    q = p if os.path.isabs(p) else f"{ROOT}/bahan/{p}"
    if not os.path.exists(q): raise FileNotFoundError(q)
    return q

# ------------------------------------------------------------------ aset
MEDIA = {}
POTONG_LATAR = [False]        # diset Project dari config STIKER_POTONG: latar polos stiker (putih/warna satu) dibuang
def potong_latar(fr):
    """Buang latar polos stiker (contoh: karakter di atas putih) supaya jadi potongan bebas tanpa kotak.
    Hanya latar yang seragam di tepi dan tersambung ke tepi yang dibuang; teks/gambar di dalam tetap."""
    rgb = fr[..., :3].astype(np.float32)
    tepi = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]]); warna = np.median(tepi, 0)
    if tepi.std(0).mean() > 30 or fr[..., 3].min() < 250: return fr        # tepi tidak polos / sudah transparan
    jarak = np.sqrt(((rgb - warna) ** 2).sum(-1))
    n, lab = cv2.connectedComponents((jarak < 28).astype(np.uint8), connectivity=4)
    if n < 2: return fr
    sentuh = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    if not sentuh: return fr
    latar = np.isin(lab, list(sentuh)); out = fr.copy()
    out[..., 3] = np.where(latar, np.clip((jarak - 28) / 26, 0, 1) * 255, fr[..., 3])
    return out

def media(path, limit=10.0):
    """gambar / GIF / video -> (daftar frame RGBA, durasi tiap frame)"""
    if path in MEDIA: return MEDIA[path]
    p = asset(path); fr, du = [], []
    if p.lower().endswith((".mp4", ".mov", ".webm")):
        cap = cv2.VideoCapture(p); fps = cap.get(5) or 30
        while len(fr) < limit * fps:
            ok, f = cap.read()
            if not ok: break
            fr.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGBA)); du.append(1 / fps)
    else:
        im = Image.open(p)
        for i in range(getattr(im, "n_frames", 1)):
            im.seek(i)
            fr.append(np.array(im.convert("RGBA"))); du.append(max(im.info.get("duration", 100), 20) / 1000)
            if sum(du) > limit: break
        if POTONG_LATAR[0] and path.startswith("stiker/") and len(fr) == 1: fr[0] = potong_latar(fr[0])
    MEDIA[path] = (fr, np.cumsum(du))
    return MEDIA[path]

def media_at(path, t):
    fr, cum = media(path)
    return fr[min(len(fr) - 1, int(np.searchsorted(cum, t % cum[-1], side="right")))]

def make_card(rgba, w, outline=0):
    """kartu premultiplied RGBA float; gambar transparan dipakai sebagai potongan bebas.
    outline > 0: garis putih mengelilingi potongan (ala stiker chibi referensi v5)"""
    if outline and rgba[..., 3].min() <= 250:
        a = cv2.dilate((rgba[..., 3] > 40).astype(np.uint8) * 255, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * outline + 1,) * 2))
        rgba = rgba.copy(); sel = a > rgba[..., 3]; rgba[sel] = (255, 255, 255, 255)
    h = max(2, int(round(rgba.shape[0] * w / rgba.shape[1])))
    if h > H * .62: h = int(H * .62); w = int(round(rgba.shape[1] * h / rgba.shape[0]))
    im = cv2.resize(rgba, (w, h), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    if rgba[..., 3].min() > 250:                       # bingkai putih ala stiker
        im = cv2.copyMakeBorder(im, 10, 10, 10, 10, cv2.BORDER_CONSTANT, value=(255, 255, 255, 255)); h, w = im.shape[:2]; rgba = im
    pad = 34; cw, ch = w + 2 * pad, h + 2 * pad
    a = np.zeros((ch, cw), np.float32)
    if rgba[..., 3].min() > 250:                       # foto kotak: sudut tumpul + bayangan
        m = Image.new("L", (cw, ch), 0); ImageDraw.Draw(m).rounded_rectangle([pad, pad, pad + w - 1, pad + h - 1], 22, fill=255)
        a = np.asarray(m, np.float32) / 255
    else:
        a[pad:pad + h, pad:pad + w] = im[..., 3] / 255
    shadow = cv2.GaussianBlur(np.roll(a, 10, 0), (0, 0), 11) * .5
    col = np.zeros((ch, cw, 3), np.float32); col[pad:pad + h, pad:pad + w] = im[..., :3]
    return np.dstack([col * a[..., None], (a + shadow * (1 - a)) * 255]).astype(np.float32)

def text_card(lines, size, stroke=8, fill=(255, 255, 255), gap=10):
    f = ImageFont.truetype(FONT, size); d = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    bb = [d.textbbox((0, 0), l, font=f, stroke_width=stroke) for l in lines]
    w = max(b[2] - b[0] for b in bb) + 24; h = sum(b[3] - b[1] + gap for b in bb) + 24
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = 12
    for l, b in zip(lines, bb):
        d.text(((w - (b[2] - b[0])) // 2 - b[0], y - b[1]), l, font=f, fill=fill + (255,), stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
        y += b[3] - b[1] + gap
    a = np.array(im, np.float32); a[..., :3] *= a[..., 3:] / 255
    return a

def blit(dst, card, cx, cy, sx=1.0, sy=1.0, ang=0.0, alpha=1.0, prev=None, samples=1):
    ch, cw = card.shape[:2]
    cur = np.array([cx, cy, sx, sy, ang], float); states = [cur]
    if prev is not None and samples > 1:
        p = np.array(prev, float); states = [p + (cur - p) * (.35 + .65 * (i + 1) / samples) for i in range(samples)]
    half = .5 * math.hypot(cw, ch) * max(max(abs(s[2]), abs(s[3])) for s in states) + 4
    x0 = int(max(0, min(s[0] for s in states) - half)); x1 = int(min(W, max(s[0] for s in states) + half))
    y0 = int(max(0, min(s[1] for s in states) - half)); y1 = int(min(H, max(s[1] for s in states) + half))
    if x1 <= x0 or y1 <= y0 or alpha <= .003: return
    acc = np.zeros((y1 - y0, x1 - x0, 4), np.float32)
    for s in states:
        A = cv2.getRotationMatrix2D((0, 0), s[4], 1.0)[:, :2] @ np.diag([s[2], s[3]])
        tv = np.array([s[0] - x0, s[1] - y0]) - A @ np.array([cw / 2, ch / 2])
        acc += cv2.warpAffine(card, np.hstack([A, tv[:, None]]), (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
    acc *= alpha / len(states)
    roi = dst[y0:y1, x0:x1]; roi *= 1 - acc[..., 3:] / 255; roi += acc[..., :3]

# ------------------------------------------------------------------ filter warna (resep ala CanCut look.rs)
# Semua bekerja di gambar RGB float32 (H, W, 3). t = detik, dipakai untuk butiran film yang berubah tiap frame.
def _luma(img): return img @ np.array([.299, .587, .114], np.float32)
def _duotone(img, gelap, terang):                 # gradasi dua warna mengikuti terang-gelap
    l = (_luma(img) / 255)[..., None]; return np.array(gelap, np.float32) * (1 - l) + np.array(terang, np.float32) * l
def _bintik(img, t, kuat):
    rng = np.random.default_rng(int(t * 1000) & 0xffff); return img + (rng.random(img.shape[:2])[..., None] - .5) * kuat
def _vignette(img, k): return img * (1 - k * EDGE)
def f_hangat(img, t):     return np.clip((img * np.array([1.08, 1.0, .90], np.float32) + np.array([10, 2, -6], np.float32)) * 1.05 - 5, 0, 255)
def f_dingin(img, t):     return np.clip((img * np.array([.92, .99, 1.08], np.float32) + np.array([-6, 0, 10], np.float32)) * 1.05 - 5, 0, 255)
def f_bioskop(img, t):    # teal-orange: bayangan ke biru kehijauan, yang terang ke oranye
    l = (_luma(img) / 255)[..., None]
    out = img * .85 + (np.array([10, 70, 80], np.float32) * (1 - l) + np.array([60, 20, -30], np.float32) * l)
    return _vignette(np.clip((out - 128) * 1.10 + 128, 0, 255), .35)
def f_duo_ungu(img, t):   return _duotone(img, (28, 10, 50), (255, 190, 220))
def f_duo_hijau(img, t):  return _duotone(img, (8, 30, 20), (220, 255, 200))
def f_delapan_puluhan(img, t):
    l = (_luma(img) / 255)[..., None]
    out = img * .6 + (np.array([120, 20, 160], np.float32) * (1 - l) + np.array([20, 200, 230], np.float32) * l) * .6
    return _bintik(_vignette(np.clip(out + 18, 0, 255), t, 10), .45)
def f_disposable(img, t): # kamera sekali pakai: pucat, sedikit kehijauan, tepi gelap
    return _vignette(np.clip((img * np.array([1.02, 1.04, .92], np.float32) - 128) * .82 + 140, 0, 255), .55)
def f_inframerah(img, t): # daun/tanaman jadi merah
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    return np.clip(np.stack([g * 1.3, (r + b) * .35, r * .45], -1), 0, 255)
def f_koran_lama(img, t):
    out = _luma(img)[..., None] * np.array([1.08, 1.0, .82], np.float32) + 20
    return _bintik(_vignette(np.clip((out - 128) * .9 + 128, 0, 255), t, 26), .5)
def f_emas_hitam(img, t): return _duotone(img, (12, 10, 8), (250, 205, 95))
FILTERS = dict(polos=lambda img, t: img, hangat=f_hangat, dingin=f_dingin, bioskop=f_bioskop, duo_ungu=f_duo_ungu, duo_hijau=f_duo_hijau,
               delapan_puluhan=f_delapan_puluhan, disposable=f_disposable, inframerah=f_inframerah, koran_lama=f_koran_lama, emas_hitam=f_emas_hitam)

# ------------------------------------------------------------------ proyek
class Project:
    def __init__(self, vdir):
        self.dir = os.path.abspath(vdir)
        self.cfg = runpy.run_path(f"{self.dir}/config.py")
        self.src = os.environ.get("GAMEPLAY") or os.path.join(self.dir, self.cfg.get("GAMEPLAY", "gameplay.mp4"))
        if not os.path.exists(self.src): sys.exit(f"Gameplay tidak ditemukan: {self.src}\nTaruh file di situ atau set GAMEPLAY=/path/file.mp4")
        self.work = os.environ.get("WORK") or f"{self.dir}/build"; os.makedirs(self.work, exist_ok=True)
        cap = cv2.VideoCapture(self.src); self.nsrc = int(cap.get(7)); self.srcfps = cap.get(5)
        self.FILT = FILTERS.get(self.cfg.get("FILTER"), FILTERS["polos"])
        POTONG_LATAR[0] = bool(self.cfg.get("STIKER_POTONG", False)); self.outline = int(self.cfg.get("STIKER_OUTLINE", 0))
        self.grid = None                             # ketukan musik (engine/beat.py): ujung adegan non-gameplay diajakan ke ketukan
        if self.cfg.get("BEAT") and self.cfg.get("MUSIC"):
            try:
                from beat import Grid; self.grid = Grid(asset(self.cfg["MUSIC"]))
            except Exception as e: print("ketukan musik tidak terbaca, potongan biasa saja:", e)
        self.TL = [dict(s) for s in self.cfg["TIMELINE"]]
        t = 0.0
        for i, seg in enumerate(self.TL):
            seg["idx"] = i; seg["start"] = round(t * FPS) / FPS
            if seg["type"] in ("game", "split"):
                s, m, pts = seg["pts"][0][0], [], seg["pts"]
                while s < pts[-1][0]:
                    m.append(s); s += self.speed_at(pts, s) / FPS
                seg["map"] = np.array(m); seg["dur"] = len(m) / FPS
            seg["n"] = round(seg["dur"] * FPS); seg["dur"] = seg["n"] / FPS
            if self.grid and seg["type"] not in ("game", "split") and seg.get("beat", True):
                ujung = self.grid.terdekat(seg["start"] + seg["dur"])
                if abs(ujung - seg["start"] - seg["dur"]) < self.grid.period * .49 and ujung - seg["start"] >= 2 / FPS:
                    seg["n"] = max(2, round((ujung - seg["start"]) * FPS)); seg["dur"] = seg["n"] / FPS
            t = seg["start"] + seg["dur"]
        self.total = t
        self.games = [s for s in self.TL if s["type"] in ("game", "split")]
        self.EV = {k: v / self.srcfps for k, v in self.cfg["EVENTS"].items()}
        self.FX = {k: [] for k in ("flash", "shake", "punch", "squash", "red", "bars", "spot", "circle", "burst", "text", "klon", "abu", "putar", "hijau", "jatuh", "counter", "bingkai")}
        self.STICK = []
        self.build_fx(); self.PREV = {}; self.reader = None; self.cache = {}; self.cache_badge = {}

    @staticmethod
    def speed_at(pts, s):
        for (a, va), (b, vb) in zip(pts, pts[1:]):
            if a <= s <= b: return va + (vb - va) * smooth((s - a) / (b - a))
        return pts[0][1] if s < pts[0][0] else pts[-1][1]

    def when(self, ref):
        """'ev:nama+0.3' | 'src:12.5' | 'seg:nama+0.2' | angka (detik hasil)"""
        if not isinstance(ref, str): return float(ref)
        kind, rest = ref.split(":", 1); off = 0.0
        for sign in "+-":
            if sign in rest[1:]:
                i = rest.rindex(sign); off = float(rest[i:]); rest = rest[:i]; break
        if kind == "seg":
            return [s for s in self.TL if s.get("name") == rest][0]["start"] + off
        sec = self.EV[rest] if kind == "ev" else float(rest)
        for s in self.games:
            if s["pts"][0][0] <= sec < s["pts"][-1][0]:
                return s["start"] + float(np.searchsorted(s["map"], sec - 1e-4)) / FPS + off
        raise ValueError(f"{ref}: detik sumber {sec:.2f} tidak ada di timeline")

    def build_fx(self):
        for e in self.cfg.get("EFFECTS", []):
            kind, ref, *a = e; t = self.when(ref); kw = a[0] if a else {}
            self.FX[kind].append(dict(t=t, **kw))
            if kw.get("repeat", 1) > 1:      # burst/flash ritmis: ulang tiap gap dtk (blur beat 171 BPM ~ .35)
                for r in range(1, kw["repeat"]):
                    c = {k2: v2 for k2, v2 in kw.items() if k2 not in ("repeat", "gap")}
                    self.FX[kind].append(dict(t=t + r * kw.get("gap", .35), **c))
        for i, s in enumerate(self.cfg.get("STICKERS", [])):
            s = dict(s); s["t0"] = self.when(s["at"]); s["t1"] = s["t0"] + s.get("dur", 1.5)
            seg = [g for g in self.TL if g["start"] <= s["t0"] + 1e-6][-1]
            if not s.get("over"): s["t1"] = min(s["t1"], seg["start"] + seg["dur"] - .03)
            s["seed"] = i * 1.7 + .3; s.setdefault("w", 390)
            # PLACEHOLDER: file "slot:stiker"/"slot:gif", style "slot" ->
            # engine memilih bahan rotasi + efek masuk bergantian, tidak hardcode
            if str(s.get("file", "")).startswith("slot:"):
                pool_kind = s["file"].split(":", 1)[1]
                import glob as _g, hashlib as _h
                pats = {"stiker": "bahan/stiker/*/*", "gif": "bahan/gif/*/*",
                        "klip": "bahan/klip/*"}.get(pool_kind, "bahan/stiker/*/*")
                pool = sorted(_g.glob(pats))
                off = int(_h.md5((self.cfg.get("NAME", "") + pool_kind).encode()).hexdigest()[:6], 16)
                s["file"] = pool[(off + i * 7) % len(pool)].replace("bahan/", "", 1)
            seq = list(anim.MASUK), list(anim.KELUAR)
            s.setdefault("masuk", seq[0][i % len(seq[0])]); s.setdefault("keluar", seq[1][i % len(seq[1])])
            media(s["file"])
            if s["masuk"] == "hantam": self.FX["flash"].append(dict(t=s["t0"] + .1, a=.35))
            self.STICK.append(s)

    # ---------------- gameplay
    def get(self, n):
        n = max(0, min(n, self.nsrc - 1))
        if n in self.cache: return self.cache[n]
        if self.reader is None or n < self.pos or n > self.pos + 90:
            if self.reader: self.reader.kill(); self.reader.wait()
            self.reader = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{n / self.srcfps:.4f}", "-i", self.src, "-vf",
                f"scale={W}:{H}:flags=lanczos,unsharp=5:5:0.55,eq=saturation=1.14:contrast=1.05",
                "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=W * H * 3)
            self.pos = n - 1; self.cache = {}
        while self.pos < n:
            b = self.reader.stdout.read(W * H * 3)
            if len(b) < W * H * 3: return self.cache.get(self.pos)
            self.pos += 1; self.cache[self.pos] = np.frombuffer(b, np.uint8).reshape(H, W, 3); self.cache.pop(self.pos - 3, None)
        return self.cache[n]

    def src_frame(self, s):
        x = s * self.srcfps; i = int(x + 1e-3); f = x - i
        a = self.get(i)
        if f < .25: return a
        a = a.copy(); b = self.get(i + 1)
        if f > .75: return b
        return cv2.addWeighted(a, 1 - f, b, f, 0)

    # ---------------- kamera
    def camera(self, t):
        z, cx, cy, dx, dy, ang, sx, sy = 1.0, .5, .5, 0.0, 0.0, 0.0, 1.0, 1.0
        for e in self.FX["punch"]:
            u = t - e["t"]; dz, hold, out = e.get("z", .3), e.get("hold", .1), e.get("out", .45)
            if 0 <= u < .2 + hold + out:
                k = back_out(u / .2, 1.4) if u < .2 else (1 + .03 * (u - .2) if u < .2 + hold else 1 - smooth((u - .2 - hold) / out))
                z *= 1 + dz * k; cx = .5 + (e.get("x", .5) - .5) * min(k, 1); cy = .5 + (e.get("y", .5) - .5) * min(k, 1)
        for e in self.FX["shake"]:
            u = t - e["t"]; amp, dur = e.get("amp", 28), e.get("dur", .42)
            if 0 <= u < dur:
                env = math.exp(-u * 4.2 / dur) * smooth((dur - u) / (dur * .35))
                dx += amp * env * math.sin(2 * math.pi * 13.3 * u + .6); dy += amp * .75 * env * math.sin(2 * math.pi * 11.1 * u + 2.1)
                ang += amp * .055 * env * math.sin(2 * math.pi * 9 * u)
        for e in self.FX["putar"]:              # kamera miring sesaat (ref 01, 05, 18)
            u = t - e["t"]; dur = e.get("dur", .6)
            if 0 <= u < dur:
                k = math.sin(math.pi * u / dur); ang += e.get("sudut", 3.0) * k; z *= 1 + .07 * k
        for e in self.FX["squash"]:
            u = t - e["t"]
            if 0 <= u < .55:
                o = e.get("a", .2) * math.exp(-u * 6) * math.sin(2 * math.pi * 3.9 * u) * smooth((.55 - u) / .15)
                sy *= 1 - o * 1.25; sx *= 1 + o * .55
        for e in self.FX["jatuh"]:               # kamera jatuh: layar turun & miring seolah pemain roboh (knock/mati)
            u = t - e["t"]; dur = e.get("dur", 1.3)
            if 0 <= u < dur:
                k = smooth(u / .22) * smooth((dur - u) / .45); sisi = e.get("arah", 1)
                dy += H * .16 * k; dx += sisi * W * .03 * k; ang += sisi * e.get("miring", 7.0) * k; z *= 1 - .05 * k
        return z, cx, cy, dx, dy, ang, sx, sy

    @staticmethod
    def affine(c):
        z, cx, cy, dx, dy, ang, sx, sy = c
        z *= 1 + abs(dx) / W * 1.6 + abs(dy) / H * .6 + abs(ang) * .018
        M = cv2.getRotationMatrix2D((0, 0), ang, 1.0)[:, :2] @ np.diag([z * sx, z * sy])
        px = clamp(cx, .5 / z, 1 - .5 / z) * W; py = clamp(cy, .5 / z, 1 - .5 / z) * H
        return np.hstack([M, (np.array([W / 2 + dx, H / 2 + dy]) - M @ np.array([px, py]))[:, None]])

    def apply_camera(self, img, t):
        c = self.camera(t)
        if c == (1.0, .5, .5, 0, 0, 0, 1.0, 1.0): return img
        p = self.camera(t - .5 / FPS)
        move = abs(c[3] - p[3]) + abs(c[4] - p[4]) + (abs(c[0] - p[0]) + abs(c[7] - p[7])) * 500
        n = 5 if move > 7 else 1; acc = None
        for i in range(n):
            cc = self.camera(t - (i / n) * .6 / FPS) if n > 1 else c
            w = cv2.warpAffine(img, self.affine(cc), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            acc = w.astype(np.float32) if acc is None else acc + w
        return (acc / n).astype(np.uint8)

    # ---------------- stiker
    def stick_state(self, st, t): return anim.state(st, t)

    def draw_stickers(self, img, t):
        for st in self.STICK:
            if not (st["t0"] <= t < st["t1"]): continue
            x, y, sx, sy, ang, al = self.stick_state(st, t)
            prev = self.stick_state(st, max(st["t0"], t - 1 / FPS))[:5]
            fr, cum = media(st["file"])
            i = 0 if len(fr) == 1 else min(len(fr) - 1, int(np.searchsorted(cum, (t - st["t0"]) % cum[-1], side="right")))
            key = (st["file"], i, st["w"], st.get("outline", self.outline))
            if key not in self.cache_cards: self.cache_cards[key] = make_card(fr[i], st["w"], st.get("outline", self.outline))
            dist = math.hypot(x - prev[0], y - prev[1]) + abs(sx - prev[2]) * st["w"]
            blit(img, self.cache_cards[key], x, y, sx, sy, ang, al, prev, int(clamp(dist / 9, 2, 12)))
    cache_cards = {}

    # ---------------- efek layar
    def color_fx(self, img, t):
        for e in self.FX["red"]:
            u = t - e["t"]; a, tau = e.get("a", .55), e.get("tau", .28)
            if -.04 <= u < tau * 3.5:
                k = a * (smooth((u + .04) / .09) if u < .05 else math.exp(-(u - .05) / tau) * smooth((tau * 3.5 - u) / .2))
                tint = img * np.array([1, .28, .25], np.float32) + np.array([70, 0, 0], np.float32)
                m = np.clip(k * (.55 + .9 * EDGE), 0, 1); img = img * (1 - m) + tint * m
        for e in self.FX["hijau"]:
            u = t - e["t"]; dur = e.get("dur", .7)
            if 0 <= u < dur:
                k = e.get("a", .55) * smooth(u / .1) * smooth((dur - u) / .2)
                img = img * (1 - k) + (img * np.array([.45, 1.0, .45], np.float32) + np.array([0, 45, 0], np.float32)) * k
        for e in self.FX["spot"]:                # keys: [(ref, x, y), ...]
            t0 = e["t"]; t1 = t0 + e.get("dur", 1.5)
            if t0 <= t < t1:
                k = smooth((t - t0) / .25) * smooth((t1 - t) / .25)
                keys = e["keys"]; tt = [t0 + a[0] for a in keys]
                px = float(np.interp(t, tt, [a[1] for a in keys])) * W; py = float(np.interp(t, tt, [a[2] for a in keys])) * H
                r = np.sqrt((xx - px) ** 2 + (yy - py) ** 2) / (H * e.get("r", .17))
                m = np.clip((r - .9) / .25, 0, 1); m = m * m * (3 - 2 * m)
                img = img * (1 - .7 * k * m[..., None]) * (1 + .16 * k * (1 - m[..., None]))
                if e.get("label"):
                    if "lab" not in e: e["lab"] = text_card([e["label"]], 56, 6, (255, 235, 235))
                    blit(img, e["lab"], px + 4 * math.sin(t * 30), py + H * .22, alpha=k)
        fa = 0.0
        for e in self.FX["flash"]:
            u = t - e["t"]; a, tau = e.get("a", .9), e.get("tau", .065)
            if -1.2 / FPS <= u < tau * 5:
                fa = max(fa, a * .35 if u < -.5 / FPS else a * math.exp(-max(u, 0) / tau))
        if fa > .015:
            small = cv2.resize(img, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
            glow = cv2.resize(cv2.GaussianBlur(np.clip(small - 110, 0, None) * 1.9, (0, 0), 7), (W, H))
            img = np.clip(img * (1 + .35 * fa) + glow * fa, 0, 255)
            white = np.clip(fa * (.35 + .65 * CENTER ** 2), 0, .97); img = 255 - (255 - img) * (1 - white)
        return img

    def circle_fx(self, img, t):
        """lingkaran merah + panah + kotak perbesaran"""
        for e in self.FX["circle"]:
            u = t - e["t"]; dur = e.get("dur", 1.2)
            if not 0 <= u < dur: continue
            x, y = e["x"] * W, e["y"] * H; bx, by = e.get("bx", .8) * W, e.get("by", .27) * H
            al = smooth((dur - u) / .15)
            if "c" not in e:
                e["c"] = make_card(media("overlay/10-red-circle.png")[0][0], 280)
                e["a"] = make_card(media("overlay/09-red-arrow.png")[0][0], 250)
                a = e["a"][..., 3] > 128
                ys, xs_ = np.nonzero(a); pts = np.stack([xs_, ys], 1).astype(float); pts -= pts.mean(0)
                v = np.linalg.eigh(pts.T @ pts)[1][:, -1]; pr = pts @ v
                wid = lambda m: np.ptp(pts[m] @ np.array([-v[1], v[0]])) if m.any() else 0
                if wid(pr > pr.max() * .45) < wid(pr < pr.min() * .45): v = -v      # ujung panah = sisi lebar
                e["ang"] = math.degrees(math.atan2(v[1], v[0]))
            hw, hh = 120, 100
            cxp, cyp = int(clamp(x, hw, W - hw)), int(clamp(y, hh, H - hh))
            crop = cv2.resize(img[cyp - hh:cyp + hh, cxp - hw:cxp + hw], (360, 300), interpolation=cv2.INTER_CUBIC)
            box = np.zeros((324, 384, 4), np.float32); box[..., :] = (225, 25, 25, 255); box[12:312, 12:372, :3] = crop
            p = back_out(clamp(u / .18), 2.0)
            blit(img, box, bx, by, p, p, 3 * math.sin(u * 24) * math.exp(-u * 3), al)
            sc = 1.9 - .9 * back_out(clamp(u / .22), 1.6)
            blit(img, e["c"], x, y, sc, sc, 8 * math.sin(u * 5), al)
            d = np.array([x - bx, y - by]); dist = np.linalg.norm(d); d /= dist
            mid = np.array([bx, by]) + d * (dist * .52 + 8 * math.sin(u * 22))
            want = math.degrees(math.atan2(d[1], d[0]))
            blit(img, e["a"], mid[0], mid[1], .8 * p, .8 * p, e["ang"] - want, al)
        return img

    def text_fx(self, img, t):
        """teks besar ala ref v4 (\"PEGAL\", \"AKU PERGI\"): hantaman dari atas + getar, keluar smear blur"""
        if not self.FX["text"]: return img
        if img.dtype != np.float32: img = img.astype(np.float32)
        for e in self.FX["text"]:
            u = t - e["t"]; dur = e.get("dur", 1.2)
            if not 0 <= u < dur: continue
            left = dur - u
            if e.get("per_kata"):                    # subtitle kata per kata: tiap kata muncul sendiri dengan hentakan
                if "words" not in e:
                    size = e.get("size", 150); jeda = size * .12; words = []
                    for li, line in enumerate(e["lines"]):
                        cards = [text_card([wd], size, 10, fill=tuple(e.get("color", (255, 255, 255)))) for wd in line.split()]
                        x = (W - (sum(c.shape[1] for c in cards) + jeda * (len(cards) - 1))) / 2
                        for c in cards: words.append((c, x + c.shape[1] / 2, H * e.get("y", .17) + li * size * 1.05)); x += c.shape[1] + jeda
                    e["words"] = words
                for k, (card, x, y) in enumerate(e["words"]):
                    v = u - k * e.get("jeda", .14)
                    if v < 0: continue
                    p = back_out(clamp(v / .16), 2.4); al = smooth(v / .04) * smooth(left / .1)
                    blit(img, card, x, y - (1 - p) * H * .35, 1 + .35 * (1 - p), 1 + .35 * (1 - p), 6 * math.sin(v * 28) * math.exp(-v * 6), al)
                continue
            if "card" not in e:
                e["card"] = text_card(e["lines"], e.get("size", 150), 10, fill=tuple(e.get("color", (255, 255, 255))))
            left = dur - u
            ei = back_out(clamp(u / .15), 2.4)
            y = H * e.get("y", .17) - (1 - ei) * H * .45
            sc = 1 + .3 * (1 - ei)
            wob = 5 * math.sin(u * 32) * math.exp(-u * 5.5)
            ang = 7 * math.sin(u * 26) * math.exp(-u * 5)
            al = smooth(u / .05) * smooth(left / .1)
            prev = (W * e.get("x", .5), y - 150 * (1 - smooth(left / .12)), sc, sc, ang) if left < .12 else None
            blit(img, e["card"], W * e.get("x", .5) + wob, y, sc, sc, ang, al, prev, 10)
        return img

    # ---------------- jenis adegan
    def title(self, seg, u):
        c = self.cfg["TITLE"]
        if "bg" not in c:
            b = self.src_frame(c["bg_src"]).copy()
            c["bg"] = (cv2.GaussianBlur(b, (0, 0), c.get("blur", 3)) * .72).astype(np.uint8)
            c["main"] = text_card(c["text"], c.get("size", 150), 10); c["sub"] = text_card([c["sub_text"]], 54, 5)
        d = seg["dur"]; z = 1.03 + .07 * smooth(u / d)
        img = cv2.warpAffine(c["bg"], np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * H / 2]]), (W, H)).astype(np.float32)
        for j, it in enumerate(c["items"]):
            v = u - c.get("putih", 0) - it.get("delay", .1 * j)
            if v < 0: continue
            p = back_out(clamp(v / .3), 2.2); n = v * FPS
            card = make_card(media_at(it["file"], v), it["w"])
            blit(img, card, it["pos"][0] * W + 4 * math.sin(n * 2.45 + j), it["pos"][1] * H + (1 - p) * 260 + 4 * math.sin(n * 2.8 + j),
                 p, p, it.get("ang", 0) + 1.5 * math.sin(n * 2.1 + j), smooth(v / .12))
        p = smooth((u - c.get("putih", 0)) / .3)
        blit(img, c["main"], W / 2, H * .76 + (1 - p) * 300)
        blit(img, c["sub"], W / 2, H * c.get("geser", .935) + (1 - p) * 320)
        hold = c.get("putih", 0)
        return img + (255 - img) * (1 - smooth((u - hold) / .25 if hold else u / .8))

    def kartu(self, seg, u):
        """kartu teks: huruf masuk satu-satu, maskot menyusul, keluar meluncur turun"""
        if "letters" not in seg:
            f = ImageFont.truetype(FONT, 170); y = .66 * H; letters = []; k = 0
            for line in seg["lines"]:
                adv = [f.getlength(ch) for ch in line]; x = (W - sum(adv)) / 2
                for ch, a in zip(line, adv):
                    if ch != " ": letters.append((text_card([ch], 170, 10), x + a / 2, y, k * .032)); k += 1
                    x += a
                y += 178
            seg["letters"] = letters
            bg = np.zeros((H, W, 3), np.float32); bg[..., 0] = 135
            bg *= (1.15 - .55 * np.clip(R - .2, 0, 1))[..., None].astype(np.float32)
            for x0 in (80, 150, 1110, 1190): bg[:, x0:x0 + 28] *= .72
            seg["bg"] = bg
        img = seg["bg"].copy()
        if seg.get("rays"):                    # sunburst merah berputar (ref v4 "SKORP MODE")
            a0 = np.arctan2(yy - H / 2, xx - W / 2)
            rays = (np.sin(a0 * 14 + u * 2.4) * .5 + .5) ** 1.5
            img *= (.72 + .5 * rays)[..., None]
        for j, it in enumerate(seg["items"]):
            v = u - .12 - .18 * j
            if v < 0: continue
            p = back_out(clamp(v / .28), 2.4); n = v * FPS
            card = make_card(media_at(it["file"], v), it["w"])
            blit(img, card, it["pos"][0] * W + 3 * math.sin(n * 2.4 + j), it["pos"][1] * H + (1 - p) * 500, p, p, it.get("ang", 0) + 2 * math.sin(v * 7 + j))
        for card, x, y, delay in seg["letters"]:
            v = u - delay
            if v < 0: continue
            p = back_out(clamp(v / .22), 2.0)
            blit(img, card, x, y + (1 - p) * 420 + 3 * math.sin(u * 14 + x * .02), 1.0 + .8 * (1 - clamp(v / .22)), clamp(.35 + p, 0, 1.15), 25 * (1 - clamp(v / .22)))
        v = u - (seg["dur"] - (.35 if seg.get("exit") == "spin" else .2))
        if v > 0 and seg.get("exit") == "spin" and seg["idx"] + 1 < len(self.TL):
            # spin-out: kartu berputar mengecil + buram (ref v4 f756-760)
            k = smooth(v / .35)
            M = cv2.getRotationMatrix2D((W / 2, H / 2), 38 * k * k, 1 - .58 * k)
            out = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
            img = cv2.blur(out, (1, 1 + 2 * int(26 * math.sin(math.pi * k))))
        elif v > 0 and seg["idx"] + 1 < len(self.TL):
            nxt = self.TL[seg["idx"] + 1]; k = smooth(v / .2)
            under = self.src_frame(float(nxt["map"][0])).astype(np.float32) if nxt["type"] == "game" else np.zeros_like(img)
            off = int(H * k * k); out = under.copy()
            if off < H: out[off:] = img[:H - off]
            img = cv2.blur(out, (1, 1 + 2 * int(30 * math.sin(math.pi * k))))
        return img

    def loading(self, seg, u):
        """adegan 'loading' ala referensi v2 (f184-255): latar gameplay gelap-buram, caption besar,
        gambar masuk satu per satu bergantian dari kiri/kanan, kartu nama naik dari bawah, bilah progres."""
        if "bg" not in seg:
            b = self.src_frame(seg.get("src", 0.0)); seg["bg"] = (cv2.GaussianBlur(b, (0, 0), 18) * .42).astype(np.float32)
            seg["cap"] = text_card([seg["caption"]], 62, 7); seg["kartu"] = text_card(seg.get("kartu", ["LOADING..."]), 54, 6)
        img = seg["bg"].copy(); d = seg["dur"]
        for j, it in enumerate(seg.get("items", [])):
            v = u - .12 - j * .26
            if v < 0: continue
            p = 1 - (1 - smooth(v / .34)) ** 3; sisi = -1 if j % 2 == 0 else 1
            x = it["pos"][0] * W + sisi * (1 - p) * W * .75; y = it["pos"][1] * H
            card = make_card(media_at(it["file"], v), it["w"])
            blit(img, card, x, y, 1, 1, sisi * 22 * (1 - p), smooth(v / .14))
        v = u - seg.get("kartu_dtk", 1.0)
        if v > 0:
            p = back_out(clamp(v / .38), 1.6); kotak = np.zeros((150, 470, 4), np.float32); kotak[..., :3] = 22; kotak[..., 3] = 225
            blit(img, kotak, W / 2, H * .83 + (1 - p) * 320, 1, 1, 0, p); blit(img, seg["kartu"], W / 2, H * .83 + (1 - p) * 320, 1, 1, 0, p)
        bw = int(W * .46 * clamp(u / d)); bar = np.zeros((16, max(2, bw), 4), np.float32); bar[..., :3] = (255, 215, 0); bar[..., 3] = 255
        blit(img, bar, W / 2 - W * .23 + bw / 2, H * .905, 1, 1, 0, smooth(u / .2))
        blit(img, seg["cap"], W / 2, H * .955, 1, 1, 0, smooth(u / .25))
        return img

    def overlay_fx(self, img, t):
        """penghitung kill di pojok (efek 'counter') dan bingkai bertema (efek 'bingkai')"""
        if self.FX["counter"]:
            y = H * self.FX["counter"][0].get("y", .17)
            for jenis in dict.fromkeys(e["jenis"] for e in self.FX["counter"] if e["t"] <= t):
                ev = [e for e in self.FX["counter"] if e["jenis"] == jenis and e["t"] <= t]; e = ev[-1]; n = len(ev); u = t - e["t"]
                if (jenis, n) not in self.cache_badge:
                    teks = text_card([f"{e.get('label', 'KILL')} {n}"], 46, 6, fill=tuple(e.get("warna", (255, 215, 0))))
                    kotak = np.zeros((teks.shape[0] + 20, teks.shape[1] + 44, 4), np.float32); kotak[..., :3] = 20 * .85; kotak[..., 3] = 215
                    self.cache_badge[(jenis, n)] = kotak + np.pad(teks, ((10, 10), (22, 22), (0, 0)))
                p = 1 + .28 * math.exp(-u * 7) * math.sin(u * 26) if u < .5 else 1
                blit(img, self.cache_badge[(jenis, n)], W * e.get("x", .86), y, p, p, 0, 1); y += self.cache_badge[(jenis, n)].shape[0] + 8
        for e in self.FX["bingkai"]:
            if e["t"] <= t < e["t"] + e.get("dur", 1e9):
                tebal = int(H * e.get("tebal", .012)); warna = tuple(e.get("warna", (255, 40, 40)))
                img[:tebal] = warna; img[-tebal:] = warna; img[:, :tebal] = warna; img[:, -tebal:] = warna
        return img

    def klon(self, img, t):
        """tiga kembaran karakter berjejer, ala referensi bgas"""
        for e in self.FX["klon"]:
            v = t - e["t"]; dur = e.get("dur", .55)
            if 0 <= v < dur:
                k = back_out(clamp(v / .18), 1.6) * smooth((dur - v) / .15); out = img.copy()
                x0, x1, y0 = int(W * .30), int(W * .56), int(H * .28)
                part = img[y0:, x0:x1]; pw = x1 - x0
                m = np.clip(np.minimum(np.arange(pw), pw - 1 - np.arange(pw)) / 60.0, 0, 1)[None, :, None]
                for side in (-1, 1):
                    nx = int(x0 + side * W * .25 * k); a, b = max(0, nx), min(W, nx + pw)
                    mm = m[:, a - nx:b - nx]
                    out[y0:, a:b] = (out[y0:, a:b] * (1 - mm) + part[:, a - nx:b - nx] * mm).astype(out.dtype)
                img = out
        return img

    def polaroid(self, seg, u):
        """gambar momen dibekukan jadi foto miring, penutup ala referensi"""
        if "foto" not in seg:
            f = self.src_frame(seg["src"]); bg = (cv2.GaussianBlur(f, (0, 0), 14) * .35).astype(np.float32)
            foto = cv2.copyMakeBorder(cv2.resize(f, (880, 660)), 26, 110, 26, 26, cv2.BORDER_CONSTANT, value=(248, 248, 245))
            seg["foto"] = np.dstack([foto, np.full(foto.shape[:2], 255)]).astype(np.float32); seg["bgf"] = bg
            seg["cap"] = text_card([seg["caption"]], 66, 7)
        img = seg["bgf"].copy(); p = back_out(clamp(u / .35), 1.8)
        sc = 1.7 - .7 * p; ang = -5 * p + .6 * math.sin(u * 3)
        blit(img, seg["foto"], W / 2, H / 2, sc, sc, ang)
        blit(img, seg["cap"], W / 2, H * .815, 1, 1, ang, smooth((u - .35) / .2))
        return img + (255 - img) * .85 * math.exp(-u / .09)

    def insert(self, seg, u):
        rgba = media_at(seg["file"], seg.get("ss", 0) + u * seg.get("speed", 1.0))
        rgb = rgba[..., :3]
        if rgba[..., 3].min() < 250: rgb = (rgb * (rgba[..., 3:] / 255.0)).astype(np.uint8)
        if "kotak" not in seg:                  # buang bilah polos kiri/kanan, sekali hitung
            probe = media_at(seg["file"], seg.get("ss", 0) + .3)[..., :3].astype(np.float32)
            g_hijau = (probe[..., 1] > 180) & (probe[..., 0] < 90) & (probe[..., 2] < 90)
            isi = np.where((probe.std(axis=(0, 2)) > 9) & (g_hijau.mean(0) < .8))[0]
            x0, x1 = (int(isi[0]), int(isi[-1]) + 1) if len(isi) else (0, probe.shape[1])
            if x1 - x0 < probe.shape[1] * .3: x0, x1 = 0, probe.shape[1]
            seg["kotak"] = (x0, x1, int(probe.shape[0] * (1 - seg.get("pangkas", 0))))
        x0, x1, y1 = seg["kotak"]; rgb = np.ascontiguousarray(rgb[:y1, x0:x1])
        h, w = rgb.shape[:2]
        def cover(f):
            s = max(W / f.shape[1], H / f.shape[0]); g = cv2.resize(f, (int(math.ceil(f.shape[1] * s)), int(math.ceil(f.shape[0] * s))), interpolation=cv2.INTER_CUBIC)
            y0 = (g.shape[0] - H) // 2; x0 = (g.shape[1] - W) // 2
            return g[y0:y0 + H, x0:x0 + W]
        if 1.12 < w / h < 1.6:
            out = cover(rgb).copy()
        else:                               # beda bentuk: isi sisi dengan versi buram, tidak digepengkan
            out = (cv2.GaussianBlur(cover(rgb), (0, 0), 22) * .55).astype(np.uint8)
            s = min(W / w, H / h); g = cv2.resize(rgb, (int(w * s), int(h * s)), interpolation=cv2.INTER_CUBIC)
            y0 = (H - g.shape[0]) // 2; x0 = (W - g.shape[1]) // 2; out[y0:y0 + g.shape[0], x0:x0 + g.shape[1]] = g
        if max(h, w) < 600: out = cv2.addWeighted(out, 1.45, cv2.GaussianBlur(out, (0, 0), 2), -.45, 0)
        z = 1.14 - .14 * back_out(u / .25, 1.2) + .045 * u
        out = cv2.warpAffine(out, np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * H / 2]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        out = zoom_blur(out, .16 * (1 - smooth(u / .22))).astype(np.float32)
        cap = seg.get("caption")
        if cap:                                 # teks kecil di bawah klip (ref v4 \"suara ziplane\")
            d = seg["dur"]; al = smooth(u / .2) * smooth((d - u) / .25)
            if seg.get("per_kata"):             # caption kata per kata
                if "capk" not in seg:
                    jeda = 58 * .25; cards = [text_card([wd], 58, 6) for wd in cap.split()]
                    x = W / 2 - (sum(c.shape[1] for c in cards) + jeda * (len(cards) - 1)) / 2; seg["capk"] = []
                    for c in cards: seg["capk"].append((c, x + c.shape[1] / 2)); x += c.shape[1] + jeda
                for k, (card, x) in enumerate(seg["capk"]):
                    v = u - .08 - k * .12
                    if v < 0: continue
                    p = back_out(clamp(v / .15), 2.2)
                    blit(out, card, x, H * .88 - (1 - p) * 40, .7 + .3 * p, .7 + .3 * p, 0, al)
            else:
                if "capc" not in seg: seg["capc"] = text_card([cap], 58, 6)
                blit(out, seg["capc"], W / 2, H * .88, 1, 1, 0, al)
        return out

    def frame(self, seg, i):
        u = i / FPS; t = seg["start"] + u; d = seg["dur"]; ty = seg["type"]; idx = seg["idx"]
        if ty == "black": return np.zeros((H, W, 3), np.uint8)
        if ty == "split":                      # gameplay jalan di atas, klip meme blur di bawah (ref v4 respawn)
            frac = seg.get("frac", .46); hb = max(2, int(H * frac))
            img = self.src_frame(float(seg["map"][i])).astype(np.float32)
            rgba = media_at(seg["file"], seg.get("ss", 0) + u * seg.get("speed", 1.0))
            rgb = rgba[..., :3]
            if rgba[..., 3].min() < 250: rgb = (rgb * (rgba[..., 3:] / 255.0)).astype(np.uint8)
            s = max(W / rgb.shape[1], hb / rgb.shape[0])
            g = cv2.resize(rgb, (W, hb), interpolation=cv2.INTER_CUBIC)
            z = 1.0 + .06 * u / max(seg["dur"], .01)
            g = cv2.warpAffine(g, np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * hb / 2]]), (W, hb), borderMode=cv2.BORDER_REFLECT)
            img[H - hb:] = cv2.GaussianBlur(g, (0, 0), 2.2)
            if seg.get("caption"):                    # caption kecil di bawah klip meme (ref v5 "*sedang menyepam")
                if "capc" not in seg: seg["capc"] = text_card([seg["caption"]], 50, 6)
                blit(img, seg["capc"], W / 2, H * .965, 1, 1, 0, smooth(u / .3))
            img = self.color_fx(img, t)
        if ty == "title": img = self.title(seg, u)                 # judul tetap lewat jalur efek (bilah hitam, dll.)
        nxt = self.TL[idx + 1] if idx + 1 < len(self.TL) else {}
        if ty == "title": pass
        elif ty == "game":
            img = self.apply_camera(self.src_frame(float(seg["map"][min(i, len(seg["map"]) - 1)])), t)
            if self.FILT is not FILTERS["polos"]: img = self.FILT(img.astype(np.float32), t)      # filter warna gameplay
            for e in self.FX["flash"]:               # buram menumpuk menjelang kill
                v = t - e["t"]
                if e.get("pre") and -.2 <= v < .12: img = zoom_blur(img, .13 * (smooth((v + .2) / .2) if v < 0 else smooth(1 - v / .12)))
            tin = seg.get("tin")
            if tin == "whip": img = whip(img, 1 - smooth(u / .22), 1)
            if tin in ("zoom", "flash"): img = zoom_blur(img, (.3 if tin == "zoom" else .18) * (1 - smooth(u / .3)))
            if nxt.get("tin") == "whip": img = whip(img, smooth(1 - (d - u) / .18), -1)
            if seg.get("tout") == "flash": img = zoom_blur(img, .22 * smooth(1 - (d - u) / .2))
            if seg.get("tout") == "wave" and u > d - .8:
                v = u - (d - .8); img = (wave(img, smooth(v / .4), v).astype(np.float32) * (1 - .55 * smooth(v / .8))).astype(np.uint8)
            img = self.klon(img, t)
            img = self.color_fx(img.astype(np.float32), t)
            for e in self.FX["abu"]:                 # abu-abu saat kena tembak
                v = t - e["t"]; dur = e.get("dur", 1.0)
                if 0 <= v < dur:
                    k = smooth(v / .08) * smooth((dur - v) / .3); gray = img.mean(2, keepdims=True)
                    img = img * (1 - k) + gray * k * .92
            img = self.circle_fx(img, t)
            if tin == "flash": img = img + (255 - img) * .65 * math.exp(-u / .08)
            if seg.get("tout") == "flash": img = img + (255 - img) * .65 * smooth(1 - (d - u) / .13)
        elif ty == "freeze":                         # gambar dihentikan untuk menunjuk sesuatu
            z = 1.0 + .03 * smooth(u / d)
            img = cv2.warpAffine(self.src_frame(seg["src"]), np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * H / 2]]), (W, H), borderMode=cv2.BORDER_REFLECT).astype(np.float32)
            if self.FILT is not FILTERS["polos"]: img = self.FILT(img, t)
            img = img * (1 - .2 * smooth(u / .15) * np.clip(R - .5, 0, 1)[..., None])
            img = self.circle_fx(self.color_fx(img, t), t)
        elif ty == "polaroid": img = self.polaroid(seg, u)
        elif ty == "insert": img = self.color_fx(self.insert(seg, u), t)
        elif ty == "kartu": img = self.color_fx(self.kartu(seg, u), t)
        elif ty == "loading": img = self.loading(seg, u)
        img = np.ascontiguousarray(img, np.float32)
        img = self.text_fx(img, t)
        img = self.overlay_fx(img, t)
        for e in self.FX["burst"]:
            v = t - e["t"]
            if 0 <= v < e["dur"]: img = cv2.GaussianBlur(img, (0, 0), .1 + 7 * (1 - smooth(v / e["dur"])))
        for e in self.FX["bars"]:                    # layar gepeng: bilah hitam atas-bawah
            v = t - e["t"]; dur = e.get("dur", 1.6)
            if 0 <= v < dur:
                k = back_out(clamp(v / .22), 1.7) * smooth((dur - v) / .2)
                b = int(H * e.get("h", .11) * max(k, 0))
                if b > 0:
                    out = np.zeros_like(img); out[b:H - b] = cv2.resize(img, (W, H - 2 * b)); img = out
        self.draw_stickers(img, t)
        img = self.transition(seg, img, u)
        if seg.get("fadein"): img = img * smooth((u + .04) / seg["fadein"])
        if seg.get("fadeout"): img = img * smooth((d - u) / seg["fadeout"])
        return np.clip(img, 0, 255).astype(np.uint8)

    def last(self, idx):
        if idx not in self.PREV: self.PREV[idx] = self.frame(self.TL[idx], self.TL[idx]["n"] - 1).astype(np.float32)
        return self.PREV[idx]

    def transition(self, seg, img, u):
        kind = seg.get("xin"); idx = seg["idx"]
        if kind == "flash": img = img + (255 - img) * .9 * math.exp(-u / .08)
        elif kind == "dissolve" and u < .45:
            # crossfade di atas adegan lama yang TETAP BERGERAK (ref v5), bukan frame beku
            a = smooth(u / .45)
            prev = self.frame(self.TL[idx - 1], self.TL[idx - 1]["n"] + int(u * FPS)).astype(np.float32)
            img = prev * (1 - a) + img * a
        elif kind == "red" and u < .3:
            a = smooth(u / .3); img = (self.last(idx - 1) * np.array([1, .4, .4], np.float32) + [60 * a, 0, 0]) * (1 - a) + img * a
        elif kind == "push" and u < .3:
            off = int(H * (1 - back_out(u / .3, .7)))
            if off > 0:
                out = self.last(idx - 1).copy(); out[off:] = img[:H - off]
                img = cv2.blur(out, (1, 1 + 2 * int(22 * (1 - u / .3))))
        elif kind == "mosaic" and u < .45:
            # larik pixel-mosaic: blok acak beralih dari adegan lama ke baru (ref v4 f256-266)
            if "msc" not in seg:
                rng = np.random.default_rng(7); by, bx = 12, 10
                seg["msc"] = np.argsort(rng.random(by * bx)); seg["msz"] = (by, bx)
            prev = self.last(idx - 1)
            a = 1 - smooth(u / .45); by, bx = seg["msz"]
            keep = (seg["msc"] < int(by * bx * a)).reshape(by, bx).astype(np.uint8) * 255
            big = cv2.resize(keep, (W, H), interpolation=cv2.INTER_NEAREST) > 0
            pix = lambda f: cv2.resize(cv2.resize(f, (W // 9, H // 9), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_NEAREST)
            old = pix(prev) if a > .02 else prev
            img = np.where(big[..., None], old, pix(img) if a > .02 else img)
            img = img + (255 - img) * .28 * a
        elif kind == "shatter" and u < .62:
            # sobekan panel merah gelap menutup layar dari tepi, lalu buka ke adegan baru (ref v4 f695-716)
            if "shr" not in seg:
                rng = np.random.default_rng(11); tris = []
                for i in range(30):
                    pts = np.array([[rng.uniform(-.08, 1.08), rng.uniform(-.08, 1.08)] for _ in range(3)]) * [W, H]
                    c = pts.mean(0)
                    entry = min(c[0] / W, c[1] / H, (W - c[0]) / W, (H - c[1]) / H) * (1 + .5 * rng.random())
                    tris.append((pts.astype(np.int32), entry))
                seg["shr"] = tris
            prev = self.last(idx - 1).astype(np.float32)
            k = clamp(u / .5)
            out = prev.copy()
            for pts, entry in seg["shr"]:
                if entry <= k:
                    cv2.fillConvexPoly(out, pts, (95, 18, 18))
            out = out * (1 - .12 * k) + 18 * k
            a = clamp((u - .5) / .1)
            img = out * (1 - a) + img.astype(np.float32) * a
            if .5 <= u < .58: img = img + (255 - img) * .55 * math.exp(-(u - .5) / .05)
        elif kind == "glitch" and u < .38:
            # blok glitch putih kelap-kelip pergantian adegan (ref v4 f272-274)
            if "gli" not in seg:
                rng = np.random.default_rng(23); seg["gli"] = []
                for i in range(46):
                    w = int(rng.uniform(.05, .3) * W); h = int(rng.uniform(.02, .12) * H)
                    seg["gli"].append((int(rng.uniform(0, W - w)), int(rng.uniform(0, H - h)), w, h, rng.uniform(0, 1)))
            base = (self.last(idx - 1) if u < .19 else img).astype(np.float32)
            for x0, y0, w, h, ph in seg["gli"]:
                if ((u * 24 + ph * 7) % 1.0) < .48:
                    v = 255.0 if ((u * 24 + ph * 3) % 2.0) < 1.0 else 55.0
                    base[y0:y0 + h, x0:x0 + w] = v
            img = base
        elif kind == "wash" and u < .55:
            # dip ke putih lalu buka adegan baru (ref v4 ending wash 50%->0)
            if u < .27:
                a = smooth(u / .27); img = self.last(idx - 1).astype(np.float32) * (1 - a) + 255 * a
            else:
                a = smooth((u - .27) / .28); img = 255 * (1 - a) + img.astype(np.float32) * a
        if idx > 0 and self.TL[idx - 1].get("xout") and u < self.TL[idx - 1]["xout"]:
            a = smooth(u / self.TL[idx - 1]["xout"]); img = self.last(idx - 1) * (1 - a) + img * a
        return img

    def at(self, t):
        seg = [s for s in self.TL if s["start"] <= t + 1e-6][-1]
        return self.frame(seg, min(seg["n"] - 1, int(round((t - seg["start"]) * FPS))))

def zoom_blur(img, k):
    if k <= .003: return img
    acc = img.astype(np.float32)
    for i in range(1, 6):
        z = 1 + k * i / 5
        acc += cv2.warpAffine(img, np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * H / 2]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    return (acc / 6).astype(img.dtype)

def whip(img, k, direction):
    if k <= .01: return img
    img = cv2.warpAffine(img, np.float32([[1, 0, direction * 260 * k * k], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    return cv2.blur(img, (int(1 + 170 * k) | 1, 1))

def wave(base, k, u):
    if k <= .003: return base
    wob = math.exp(-u * 2.6)
    sx = (1 - .11 * k) * (1 + .10 * wob * k * math.sin(2 * math.pi * 3.2 * u)); sy = (1 - .15 * k) * (1 - .22 * wob * k * math.sin(2 * math.pi * 3.2 * u))
    mx = (xx - W / 2) / sx + W / 2 + 28 * k * np.sin(yy / 105 + u * 11); my = (yy - H / 2) / sy + H / 2 + 24 * k * np.sin(xx / 120 + u * 9)
    return cv2.remap(base, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderValue=(0, 0, 0))

def encode(p, seg, out):
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-f", "mp4", out + ".tmp"], stdin=subprocess.PIPE)
    for i in range(seg["n"]): enc.stdin.write(p.frame(seg, i).tobytes())
    enc.stdin.close(); enc.wait()
    if enc.returncode: sys.exit("ffmpeg gagal")
    os.replace(out + ".tmp", out)

if __name__ == "__main__":
    p = Project(sys.argv[1])
    if "--info" in sys.argv:
        print(f"TOTAL {p.total:.2f} dtk")
        for s in p.TL: print(f"  {s['idx']:2d} {s['start']:6.2f} +{s['dur']:5.2f} {s['type']:7s} {s.get('name', '')}")
        for s in p.STICK: print(f"  stiker {s['t0']:6.2f} +{s['t1'] - s['t0']:.2f} {s['file']}")
    elif "--preview" in sys.argv:
        out = []
        for tt in [float(x) for x in sys.argv[sys.argv.index("--preview") + 1].split(",")]:
            g = cv2.resize(cv2.cvtColor(p.at(tt), cv2.COLOR_RGB2BGR), (320, 240))
            cv2.putText(g, f"{tt:.2f}", (4, 16), 0, .5, (0, 255, 255), 1); out.append(g)
        while len(out) % 5: out.append(np.zeros_like(out[0]))
        cv2.imwrite(f"{p.work}/preview.jpg", np.vstack([np.hstack(out[i:i + 5]) for i in range(0, len(out), 5)]))
    elif "--render" in sys.argv:
        budget = float(sys.argv[sys.argv.index("--budget") + 1]) if "--budget" in sys.argv else 1e9
        t0 = time.time()
        for seg in p.TL:
            out = f"{p.work}/part{seg['idx']:03d}.mp4"
            if os.path.exists(out): continue
            if time.time() - t0 > budget: print("BELUM, jalankan lagi"); sys.exit(0)
            s = time.time(); encode(p, seg, out); print(f"adegan {seg['idx']} {seg['type']} {time.time() - s:.0f}s", flush=True)
        open(f"{p.work}/list.txt", "w").write("".join(f"file part{s['idx']:03d}.mp4\n" for s in p.TL))
        print("SELESAI")
