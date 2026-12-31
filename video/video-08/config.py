# Video 06: campuran library gaya v1-v5, gameplay sama, semua kill masuk "SOLO ATAU APALAH INI"  (gameplay lv_0_20261230091325.mp4, 960x720, 30 fps)
GAMEPLAY = "gameplay.mp4"
MUSIC = "musik/musik-background-QKThr.mp3"

# nomor FRAME di gameplay saat kejadian (detik = frame / 30)
# double=DOUBLE KILL, wipe1=QUADRA, k9=PENTA KILL (puncak), k10=LEGENDARY
EVENTS = dict(boom=180, boom2=270, k1=939, air=1275, double=1411, gloo=1485, wipe1=1766, rush=2235, f82=2475,
              sniper=2809, f97=2985, k7=3207, k8=3308, wipe2=3524, gudang=3750, quadra=3900, horse=4063, k9=4185, f147=4425, f156=4740, k10=4883,
              hit=5045, faced=5175, die=5220)

def G(name, pts, **kw): return dict(type="game", name=name, pts=pts, **kw)
def I(name, file, dur, **kw): return dict(type="insert", name=name, file=file, dur=dur, **kw)
def SP(name, pts, file, **kw): return dict(type="split", name=name, pts=pts, file=file, **kw)

# pts = [(detik_sumber, kecepatan), ...]
TIMELINE = [
    dict(type="title", name="judul", dur=2.5),
    dict(type="black", name="jeda", dur=0.5),
    G("lobby", [(4.0,1.1),(6.0,1.0),(8.6,1.0),(9.8,1.0)], tin="zoom"),
    G("k1", [(29.6,1.1),(30.8,1.0),(31.3,.8),(32.2,.95),(33.2,1.0)], tin="flash"),
    I("kucing", "klip/cat-huh.mp4", 0.9, ss=0.6, xin="dissolve", caption="huh?"),
    SP("split_air", [(41.8,1.1),(42.5,.85),(43.4,1.0),(44.2,1.0)], "klip/pexels-anjing-gonggong.mp4", frac=.40, xin="dissolve", caption="*sedang menyepam"),
    G("airdouble", [(44.2,1.0),(46.2,1.0),(47.0,.8),(48.0,.95),(49.0,1.0)], tin="whip"),
    G("gloo", [(49.0,1.0),(49.5,.85),(50.5,.95),(52.0,1.1)], tin="flash"),
    G("wipe1", [(57.2,1.1),(58.4,1.0),(58.9,.8),(60.0,.95),(61.2,1.0)], tin="flash"),
    dict(type="kartu", name="modeon", dur=2.3, lines=["MODE ON", "DINYALAKAN"], rays=True, exit="spin", xin="shatter",
         items=[dict(file="slot:gif", pos=(.33,.33), w=380, ang=-6),
                dict(file="slot:gif", pos=(.66,.31), w=400, ang=6)]),
    G("rush", [(72.8,1.0),(74.0,.9),(74.5,.8),(75.6,.95),(76.4,1.0)], tin="whip"),
    G("f82", [(81.8,1.1),(82.5,.9),(83.5,.95),(85.0,1.0)], tin="flash"),
    G("sniper", [(91.8,1.0),(93.1,.9),(93.6,.8),(94.6,.95),(95.4,1.0)], tin="zoom"),
    G("f97", [(96.8,1.1),(99.5,.9),(100.5,1.0)], tin="whip"),
    G("rumah", [(105.8,1.1),(106.9,.85),(108.0,1.0),(110.3,.85),(111.4,.95),(112.2,1.0)], tin="whip"),
    G("wipe2", [(116.2,1.1),(117.0,1.0),(117.5,.8),(118.6,.95),(119.4,1.0)], tin="flash"),
    I("yay", "slot:gif", 1.1, xin="dissolve", caption="wipeout!"),
    G("gudang", [(120.5,1.1),(124.5,1.0),(125.0,.85),(126.0,1.0)], tin="whip"),
    G("quadra", [(129.5,1.0),(130.0,.85),(131.0,1.0)], tin="flash"),
    G("kudak9", [(133.8,1.1),(135.4,.85),(136.6,1.0),(139.0,1.0),(139.5,.75),(140.8,.95),(141.6,1.0)], tin="whip"),
    G("f147", [(146.8,1.0),(147.5,.85),(148.5,.95),(149.2,1.0)], tin="flash"),
    G("f156", [(155.8,1.1),(157.5,1.0),(159.0,.9),(160.2,1.0)], tin="whip"),
    G("k10", [(161.2,1.0),(162.3,.9),(162.8,.8),(164.0,.95),(164.6,1.0)], tin="flash"),
    I("anjing", "klip/pug-side-eye.mp4", 0.9, ss=0.5, xin="dissolve", caption="side eye"),
    G("akhir", [(167.2,1.0),(168.2,.9),(170.0,1.0),(173.4,.95),(174.0,.8),(175.2,1.0)], xin="dissolve"),
    I("sedih", "slot:gif", 1.6, xin="dissolve", fadeout=.5),
    dict(type="black", name="tutup", dur=0.5),
]

TITLE = dict(bg_src=135.6, text=["SOLO ATAU", "APALAH INI"], size=150, sub_text="SENDIRIAN GINI AMAT MAS",
    items=[dict(file="slot:gif", pos=(.27,.34), w=410, ang=-5, delay=.15),
           dict(file="slot:stiker", pos=(.70,.31), w=390, ang=6, delay=.3),
           dict(file="overlay/09-red-arrow.png", pos=(.50,.16), w=200, ang=20, delay=.55)])

# (jenis, waktu, opsi). waktu: 'ev:nama+detik' | 'src:detik' | 'seg:nama+detik'
def kill(ev, z=0, x=.5, y=.5, amp=28, a=.9):
    out = [("flash", f"ev:{ev}", dict(a=a, pre=True)), ("shake", f"ev:{ev}", dict(amp=amp))]
    if z: out.append(("punch", f"ev:{ev}", dict(z=z, x=x, y=y, hold=.2, out=.45)))
    return out
EFFECTS = [
    ("flash","ev:boom2",dict(a=.7)),
    *kill("k1", .3, .5, .4), *kill("air", .2, .5, .35, 20, .8), *kill("double", .3, .5, .5, 28, .95), ("squash","ev:double",dict(a=.18)),
    *kill("gloo", .25, .5, .45, 22, .85),
    *kill("wipe1", .25, .5, .45, 26), ("squash","ev:wipe1",dict(a=.16)),
    *kill("rush", .3, .6, .5, 22, .85),
    *kill("f82", .25, .5, .45, 22, .85),
    *kill("sniper", .4, .5, .5, 22), *kill("f97", .25, .5, .45, 22, .85),
    *kill("k7", .3, .62, .55, 22, .8), *kill("k8", .3, .60, .35, 24, .8),
    *kill("wipe2", .2, .5, .4, 28, .95),
    *kill("gudang", .3, .5, .45, 24, .9), *kill("quadra", .35, .5, .45, 28, .95), ("squash","ev:quadra",dict(a=.18)),
    *kill("horse", .25, .45, .55, 24), *kill("k9", .42, .55, .42, 34, .95), ("squash","ev:k9",dict(a=.2)),
    *kill("f147", .25, .5, .45, 22, .85), *kill("f156", .25, .5, .45, 22, .85),
    *kill("k10", .2, .5, .4, 22, .85),
    ("red","ev:hit",dict(a=.55,tau=.32)), ("shake","ev:hit",dict(amp=18)),
    ("red","ev:die",dict(a=.65,tau=.45)), ("shake","ev:die",dict(amp=24,dur=.5)), ("flash","ev:die",dict(a=.55)),
]

# style: melar (gepeng lalu melebar) | pop (dari titik) | lempar | naik | koin
def S(at, file, pos, style="melar", w=390, dur=1.5, **kw): return dict(at=at, file=file, pos=pos, style=style, w=w, dur=dur, **kw)
STICKERS = [
    S("seg:lobby+0.2", "slot:stiker", (.20,.62), "slot", 360, 2.3),
    S("ev:k1+0.3", "slot:stiker", (.21,.66), "slot", 380, 2.1),
    S("ev:air+0.35", "slot:gif", (.77,.60), "slot", 370, 2.2),
    S("ev:gloo+0.35", "slot:stiker", (.21,.66), "slot", 380, 2.1),
    S("ev:wipe1+0.35", "overlay/05-confetti-burst.png", (.50,.42), "pop", 760, .9),
    S("ev:rush+0.35", "slot:stiker", (.78,.62), "slot", 380, 2.1),
    S("ev:f82+0.35", "slot:gif", (.21,.66), "slot", 390, 2.1),
    S("ev:sniper+0.45", "slot:gif", (.78,.64), "slot", 420, 2.0),
    S("ev:f97+0.35", "slot:stiker", (.21,.66), "slot", 380, 2.1),
    S("ev:k8+0.3", "slot:stiker", (.22,.66), "slot", 380, 1.9),
    S("ev:gudang+0.35", "slot:gif", (.78,.62), "slot", 390, 2.1),
    S("ev:quadra+0.3", "overlay/04-sparks-burst.png", (.55,.42), "pop", 720, .7),
    S("ev:horse+0.3", "slot:gif", (.22,.62), "slot", 400, 2.1),
    S("ev:k9+0.3", "slot:stiker", (.77,.60), "slot", 390, 2.1),
    S("ev:f147+0.35", "slot:stiker", (.21,.66), "slot", 380, 2.0),
    S("ev:f156+0.35", "slot:gif", (.78,.62), "slot", 390, 2.1),
    S("src:168.1", "overlay/07-screen-crack.png", (.5,.5), "melar", 1400, 1.4),
    S("ev:die+0.1", "overlay/02-smoke-puff.png", (.55,.55), "pop", 560, .8),
]

# (nama file di bahan/sound tanpa .mp3, waktu, volume, durasi maksimal)
SOUNDS = [
    ("vine-boom", "seg:judul+0.16", .9, 1.2), ("pop_7e9Is8L", "seg:judul+0.32", .6, .3),
    ("fast-whoosh", "seg:lobby-0.1", .55, .8), ("anime-wow-sound-effect", "ev:boom", .7, 1.0),
    ("vine-boom", "ev:k1", 1.0, 1.1), ("kerja-bagus-ff", "ev:k1+0.35", .8, 1.0),
    ("huh_37bAoRo", "seg:kucing+0.05", .9, .8),
    ("omg-wow", "ev:air+0.05", .9, 1.5), ("vine-boom", "ev:double", 1.1, 1.3),
    ("chuaks", "ev:gloo+0.35", .8, 1.0),
    ("confetti-pop-sound", "ev:wipe1", .9, 1.4),
    ("dun-dun-dun-sound-effect-brass_8nFBccR", "seg:modeon+0.1", .9, 2.1),
    ("vine-boom", "ev:rush", 1.0, 1.1), ("bonk-meme", "ev:f82", 1.0, .5),
    ("deg-deg-sussy", "ev:sniper-1.3", .8, 1.3), ("vine-boom", "ev:sniper", 1.0, 1.2),
    ("hiyakkk", "ev:f97+0.35", .8, 1.0),
    ("bonk-meme", "ev:k7", 1.0, .5), ("bonk-meme", "ev:k8", 1.0, .5),
    ("vine-boom", "ev:wipe2", 1.05, 1.0), ("children-yey-sfx", "seg:yay", .85, 1.15),
    ("vine-boom", "ev:gudang", 1.0, 1.1), ("tadaaa", "ev:quadra+0.2", .75, 1.1),
    ("vine-boom", "ev:horse", 1.0, 1.1), ("mantap", "ev:horse+0.35", .8, 1.2),
    ("vine-boom", "ev:k9", 1.2, 1.3), ("tadaaa", "ev:k9+0.2", .7, 1.1),
    ("bonk_7zPAD7C", "ev:f147", .9, .6), ("chuaks", "ev:f156+0.35", .8, 1.0),
    ("vine-boom", "ev:k10", 1.0, 1.1), ("huh-cat", "seg:anjing+0.05", .7, .9),
    ("aduhh", "ev:hit", 1.0, .6),
    ("bo-womp", "ev:die+0.05", 1.1, 1.2), ("spongebob-sad-song", "seg:sedih", .85, 2.0),
]
