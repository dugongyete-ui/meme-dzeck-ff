"""Animasi stiker/GIF: MASUK, DIAM, KELUAR berdiri sendiri, jadi bebas dikombinasikan.
Tiap fungsi menerima p (0..1) dan mengubah state s = dict(x, y, sx, sy, ang, al)."""
import math
W, H = 1280, 960
def _c(x): return max(0.0, min(1.0, x))
def _sm(x): x = _c(x); return x * x * (3 - 2 * x)
def _bo(x, k=1.9): x = _c(x) - 1; return 1 + x * x * ((k + 1) * x + k)   # lewat sedikit lalu balik
def _out(x): return 1 - (1 - _c(x)) ** 3
def _side(s): return -1 if s["x"] < W / 2 else 1
def _scale(s, a, b=None): s["sx"] *= a; s["sy"] *= a if b is None else b

# ---------- MASUK
def m_geser(s, p):  s["x"] += _side(s) * (1 - _bo(p, 1.4)) * W * .45; s["al"] *= _sm(p * 3)
def m_pop(s, p):    _scale(s, .05 + .95 * _bo(p, 2.4)); s["ang"] -= 35 * (1 - _c(p)) ** 2
def m_naik(s, p):   s["y"] += (1 - _bo(p, 1.8)) * H * .65; q = math.sin(math.pi * _c(p)); _scale(s, 1 - .12 * q, 1 + .25 * q)
def m_jatuh(s, p):  # jatuh lalu gepeng saat mendarat
    if p < .65: s["y"] -= (1 - (p / .65) ** 2) * H * .8; _scale(s, .9, 1.15)
    else: q = math.sin(math.pi * (p - .65) / .35); _scale(s, 1 + .25 * q, 1 - .25 * q)
def m_lempar(s, p): e = _out(p); s["x"] += _side(s) * (1 - e) * W * .4; s["y"] += (1 - _bo(p)) * H * .55; s["ang"] += _side(s) * 60 * (1 - e)
def m_putar(s, p):  _scale(s, .1 + .9 * _out(p)); s["ang"] += 360 * (1 - _out(p)); s["al"] *= _sm(p * 3)
def m_melar(s, p):  _scale(s, .2 + .8 * _bo(p, 2.2), 1.2 - .2 * _sm(p))
def m_balik(s, p):  _scale(s, max(.04, _bo(p, 1.6)), 1); s["al"] *= _sm(p * 4)
def m_hantam(s, p): _scale(s, 2.6 - 1.6 * _out(p)); s["al"] *= _sm(p * 2.5); s["ang"] += 8 * math.sin(p * 9) * (1 - p)
def m_koin(s, p):    # item pop-up ala game: meluncur dari kanan sambil berputar (lebar flip 3D), lalu memantul sedikit
    e = _out(p); s["x"] += (1 - e) * W * .42; s["sx"] *= max(.06, abs(math.cos(math.pi * (1 - e) * 1.5))); s["ang"] += 18 * (1 - e)
    _scale(s, 1 + .22 * math.sin(math.pi * _c((p - .55) / .45)) if p > .55 else 1)

# ---------- KELUAR (p: 0 = masih utuh, 1 = hilang)
def k_pudar(s, p):   s["al"] *= 1 - _sm(p); _scale(s, 1 - .08 * p)
def k_jatuh(s, p):   s["y"] += p * p * H * .9; s["ang"] += _side(s) * 40 * p
def k_geser(s, p):   s["x"] += _side(s) * p ** 3 * W * .5; s["al"] *= 1 - _sm(p * 1.4 - .4)
def k_kecil(s, p):   _scale(s, max(.02, 1 - p ** 2 + .25 * math.sin(math.pi * p))); s["al"] *= 1 - _sm(p * 2 - 1)
def k_putar(s, p):   _scale(s, max(.02, 1 - p * p)); s["ang"] += 300 * p * p
def k_terbang(s, p): s["y"] -= p ** 3 * H * .9; _scale(s, 1 - .2 * p, 1 + .3 * p)
def k_gepeng(s, p):  _scale(s, 1 + .8 * p, max(.02, 1 - p * p)); s["al"] *= 1 - _sm(p * 2 - 1)
def k_balik(s, p):   _scale(s, max(.03, 1 - _sm(p)), 1); s["al"] *= 1 - _sm(p * 2 - 1)
def k_potong(s, p):  s["al"] *= 0.0 if p > .25 else 1.0          # hilang seketika (1-2 frame), paling umum di referensi

MASUK = dict(geser=m_geser, pop=m_pop, naik=m_naik, jatuh=m_jatuh, lempar=m_lempar, putar=m_putar, melar=m_melar, balik=m_balik, hantam=m_hantam, koin=m_koin)
KELUAR = dict(pudar=k_pudar, jatuh=k_jatuh, geser=k_geser, kecil=k_kecil, putar=k_putar, terbang=k_terbang, gepeng=k_gepeng, balik=k_balik, potong=k_potong)
# Diukur dari 27 video referensi (tools/ukur_animasi.py -> docs/ANALISIS-ANIMASI.md):
# masuk median 4 frame (0,13 dtk); keluar 1-2 frame. Sebelumnya .32/.26 dtk = 2,5x terlalu lambat.
LAMA_MASUK, LAMA_KELUAR = .14, .10

def state(st, t):
    u = t - st["t0"]; dur = st["t1"] - st["t0"]; left = st["t1"] - t
    s = dict(x=st["pos"][0] * W, y=st["pos"][1] * H, sx=1.0, sy=1.0, ang=0.0, al=1.0)
    tm, tk = min(LAMA_MASUK, dur * .4), min(LAMA_KELUAR, dur * .35)
    # DIAM: referensi >=50% stiker diam total, sisanya getar kecil. getar = px (lebar 1280), 0 = diam.
    g = st.get("getar", 0); k = _sm((u - tm) / .25) * _sm((left - tk) / .2) * g
    if k:
        ph = u * 6 + st.get("seed", 0)
        s["y"] += k * math.sin(ph); s["ang"] += .25 * k * math.sin(ph * .7); _scale(s, 1 + .002 * k * math.sin(ph * 1.3))
    if u < tm: MASUK[st["masuk"]](s, _c(u / tm))
    if left < tk: KELUAR[st["keluar"]](s, _c(1 - left / tk))
    return s["x"], s["y"], s["sx"], s["sy"], s["ang"], _c(s["al"])
