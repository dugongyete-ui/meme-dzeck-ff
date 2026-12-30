# Video 02 v2: "SOLO ATAU APALAH INI" — gaya referensi v4 (audit 30-12-2026)
# Gameplay lv_0_20261230091325.mp4, 960x720, 30 fps, 176,7 dtk.
# Perubahan dari v1: intervensi lebih rapat (ref: satu tiap ~4 dtk), semua bahan fresh
# (rotasi belum-pernah-dipakai), pola kill = kilat(pre)+shake+punch+burst, punchline teks
# hantaman, kartu sunburst spin-out, transisi shatter/glitch/mosaic, split-screen meme,
# stiker snap tanpa fade, caption di klip, beat blur ritmis ~171 BPM.
GAMEPLAY = "gameplay.mp4"
MUSIC = "musik/musik-background-QKThr.mp3"

# nomor FRAME di gameplay saat kejadian (detik = frame / 30)
# double=DOUBLE KILL, wipe1=QUADRA, k9=PENTA KILL (puncak), k10=LEGENDARY
EVENTS = dict(boom=180, boom2=270, k1=939, air=1275, double=1411, wipe1=1766, rush=2235,
              sniper=2809, k7=3207, k8=3308, wipe2=3524, horse=4063, k9=4185, k10=4883,
              hit=5045, faced=5175, die=5220)

def G(name, pts, **kw): return dict(type="game", name=name, pts=pts, **kw)
def I(name, file, dur, **kw): return dict(type="insert", name=name, file=file, dur=dur, **kw)
def SP(name, pts, file, **kw): return dict(type="split", name=name, pts=pts, file=file, **kw)

# pts = [(detik_sumber, kecepatan), ...]
TIMELINE = [
    dict(type="title", name="judul", dur=2.5),
    dict(type="black", name="jeda", dur=0.4),
    # masuk: kilat + zoom blur (ref v4 f91-100)
    G("lobby", [(4.3,1.3),(5.6,1.2),(6.0,.8),(6.5,1.3),(8.6,1.3),(9.0,.8),(9.8,1.0)], tin="flash"),
    I("kucing", "klip/pexels-kucing.mp4", 0.9, ss=0.4, xin="dissolve", caption="kucing juga bingung"),
    G("k1", [(29.6,1.3),(30.9,1.0),(31.25,.65),(31.7,.8),(32.4,1.2),(32.9,1.2)], tin="flash"),
    I("reaksi1", "klip/nick-young-confused.mp4", 1.0, ss=0.2, xin="glitch", caption="bingung gan"),
    # split-screen meme sambil main (ref v4 f300-324 gorilla/orang keluar air)
    SP("split_air", [(41.6,1.2),(42.3,.7),(43.0,.75),(43.6,1.0),(44.0,1.1)], "klip/pexels-anjing-gonggong.mp4", frac=.40, xin="glitch"),
    G("double", [(45.7,1.15),(46.6,1.0),(46.95,.65),(47.6,.8),(48.2,1.0)], tin="whip"),
    I("cinema", "klip/home-alone-scream.mp4", 1.1, ss=0.3, xin="dissolve"),
    G("wipe1", [(57.6,1.2),(58.5,1.0),(58.8,.7),(59.3,.8),(60.3,1.0)], tin="flash", tout="flash"),
    # kartu MODE ala "SKORP MODE": masuk shatter merah, sunburst, keluar spin (ref v4 f695-762)
    dict(type="kartu", name="modeon", dur=2.3, lines=["MODE ON", "DINYALAKAN"], rays=True, exit="spin", xin="shatter",
         items=[dict(file="gif/gif-indo/gif-indo-001.gif", pos=(.33,.33), w=380, ang=-6),
                dict(file="gif/gif-indo/gif-indo-009.gif", pos=(.66,.31), w=400, ang=6)]),
    # beat blur ritmis (ref v4 f212-232: tajam/buram bergantian tiap ~.35 dtk)
    G("idle", [(63.6,1.15),(65.8,1.15)], xin="glitch"),
    G("rush", [(73.3,1.0),(74.0,.8),(74.47,.6)], tin="whip"),
    dict(type="freeze", name="tunjuk", src=74.47, dur=1.3),
    G("rush2", [(74.5,1.1),(75.8,1.2)], tin="flash"),
    I("run", "klip/angry-birds-surprised.mp4", 1.0, ss=0.2, xin="push", caption="burung kaget"),
    # sniper: sorot gelap + magnify circle (ref v4 f466-515)
    G("sniper", [(91.7,1.2),(93.0,.9),(93.6,.6),(94.1,.8),(95.0,1.1)], tin="zoom"),
    G("rumah", [(106.3,1.25),(106.8,.75),(107.2,.85),(108.4,1.7),(109.5,1.2),(110.1,.75),(110.6,.9),(111.0,1.0),(111.6,1.1)], tin="whip"),
    # transisi mosaic ke rumah (ref v4 f256-266 pixel respawn)
    G("wipe2", [(116.3,1.2),(117.2,.9),(117.5,.65),(118.0,.8),(118.4,1.0)], tin="flash", tout="flash", xin="mosaic"),
    I("yay", "klip/shrek-side-eye.mp4", 1.1, ss=0.3, xin="flash", caption="side eye lu"),
    G("kuda", [(133.6,1.25),(134.8,1.0),(135.3,.7),(135.8,.8),(136.4,1.1),(137.0,1.2)], tin="whip"),
    I("harimau", "klip/spongebob-terrified.mp4", 1.0, ss=0.3, xin="dissolve", caption="takut gan"),
    G("k9", [(138.4,1.25),(139.2,1.0),(139.4,.7),(139.9,.9),(140.4,1.0),(141.0,1.1)], tin="flash"),
    # punchline teks hantaman ala "PEGAL" (ref v4 f1554-1561) tepat setelah PENTA
    G("k10", [(162.0,1.1),(162.6,.75),(163.1,.85),(163.8,1.0)], tin="whip"),
    I("anjing", "klip/bruh.mp4", 0.9, ss=0.2, xin="glitch", caption="bruh."),
    G("akhir", [(167.7,1.0),(169.3,1.0),(169.31,1.0)], tin="flash"),
    G("ketemu", [(171.9,.85),(173.9,.8),(174.2,.9),(174.7,1.0)], xin="dissolve", tout="wave"),
    # penutup: klip reaksi + wash putih ke hitam (ref v4 ending)
    I("sedih", "klip/explosion.mp4", 1.2, ss=0.2, xin="dissolve", fadeout=.5, caption="ya sudah"),
    dict(type="black", name="tutup", dur=0.5),
]

TITLE = dict(bg_src=135.6, text=["SOLO ATAU", "APALAH INI"], size=150, sub_text="SENDIRIAN GINI AMAT MAS",
    items=[dict(file="stiker/indo/stiker-indo-001.jpg", pos=(.27,.34), w=410, ang=-5, delay=.15),
           dict(file="stiker/indo/stiker-indo-002.jpg", pos=(.70,.31), w=390, ang=6, delay=.3),
           dict(file="overlay/09-red-arrow.png", pos=(.50,.16), w=200, ang=20, delay=.55)])

# (jenis, waktu, opsi). waktu: 'ev:nama+detik' | 'src:detik' | 'seg:nama+detik'
def kill(ev, z=0, x=.5, y=.5, amp=28, a=.9):
    out = [("flash", f"ev:{ev}", dict(a=a, pre=True)), ("shake", f"ev:{ev}", dict(amp=amp))]
    if z: out.append(("punch", f"ev:{ev}", dict(z=z, x=x, y=y, hold=.2, out=.45)))
    return out
EFFECTS = [
    ("flash","ev:boom",dict(a=.7)), ("shake","ev:boom",dict(amp=22)), ("punch","ev:boom",dict(z=.2,y=.4)),
    ("flash","ev:boom2",dict(a=.8)), ("shake","ev:boom2",dict(amp=26)), ("squash","ev:boom2",dict(a=.18)),
    *kill("k1", .4, .55, .4),
    *kill("air", .2, .5, .35, 24, .8),
    *kill("double", .3, .5, .5, 36, 1.0), ("squash","ev:double",dict(a=.24)),
    # beat blur ritmis di seg idle (4 denyut, gap .35 = 171 BPM)
    ("burst","seg:idle+0.25",dict(dur=.22, repeat=4, gap=.35)),
    *kill("wipe1", .25, .5, .45, 32),
    ("circle","seg:tunjuk+0.08",dict(x=.90,y=.69,bx=.23,by=.23,dur=1.2)), ("flash","seg:tunjuk",dict(a=.7)),
    ("spot","ev:sniper-1.25",dict(dur=1.15,r=.16,label="MUSUH",keys=[(0,.30,.55),(.45,.52,.50),(1.15,.50,.50)])),
    *kill("sniper", .45, .5, .5, 26), *kill("k7", .35, .62, .55, 26, .8), *kill("k8", .35, .60, .35, 28, .8),
    *kill("wipe2", .2, .5, .4, 34, 1.0), *kill("horse", .25, .45, .55, 28), ("squash","ev:horse",dict(a=.2)),
    *kill("k9", .48, .55, .42, 42, 1.0), ("squash","ev:k9",dict(a=.27)),
    # punchline teks hantaman tepat saat LEGENDARY muncul (ref v4 "PEGAL")
    ("text","ev:k10+0.1",dict(lines=["GILA BANG"], size=160, dur=1.2)),
    *kill("k10", .2, .5, .4, 26, .85),
    ("red","src:167.9",dict(a=.65,tau=.3)), ("shake","src:167.9",dict(amp=22)), ("squash","src:167.9",dict(a=.2)),
    ("red","src:168.8",dict(a=.6,tau=.35)), ("shake","src:168.8",dict(amp=18)),
    ("punch","seg:ketemu+0.5",dict(z=.28,hold=1.0,x=.62,y=.25,out=.4)),
    ("red","ev:die",dict(a=.7,tau=.45)), ("shake","ev:die",dict(amp=30,dur=.5)), ("flash","ev:die",dict(a=.6)),
]

# style: melar | pop | lempar | naik | koin | samping | snap (potongan seketika, ref v4)
def S(at, file, pos, style="melar", w=390, dur=1.5, **kw): return dict(at=at, file=file, pos=pos, style=style, w=w, dur=dur, **kw)
STICKERS = [
    S("seg:lobby+0.2", "stiker/indo/stiker-indo-003.jpg", (.20,.62), "lempar", 360, 1.5),
    S("ev:k1+0.3",  "stiker/indo/stiker-indo-004.jpg", (.21,.66), "pop", 380, 1.3),
    S("ev:air+0.35", "gif/gif-indo/gif-indo-013.gif", (.77,.60), "naik", 370, 1.4),
    S("ev:wipe1+0.35", "overlay/05-confetti-burst.png", (.50,.42), "pop", 760, .9),
    # snap: potongan meme tanpa fade ala derp-face ref v4
    S("seg:idle+0.35", "stiker/indo/stiker-indo-005.jpg", (.22,.60), "snap", 400, 1.4),
    S("ev:sniper+0.45", "stiker/indo/stiker-indo-006.jpg", (.78,.64), "koin", 420, 1.2),
    S("ev:k7+0.02", "overlay/01-cartoon-explosion-boom.png", (.66,.52), "pop", 320, .5),
    S("ev:k8+0.3", "stiker/indo/stiker-indo-007.jpg", (.22,.66), "lempar", 380, 1.1),
    S("ev:horse+0.3", "gif/gif-indo/gif-indo-016.gif", (.22,.62), "naik", 400, 1.3),
    S("ev:k9+0.02", "overlay/04-sparks-burst.png", (.55,.42), "pop", 720, .7),
    S("ev:k9+0.3", "stiker/indo/stiker-indo-008.jpg", (.77,.60), "lempar", 390, 1.3),
    S("src:168.1", "overlay/07-screen-crack.png", (.5,.5), "melar", 1400, 1.4),
    S("seg:ketemu+0.6", "stiker/indo/stiker-indo-009.jpg", (.22,.66), "samping", 390, 1.5),
    S("ev:die+0.1", "overlay/02-smoke-puff.png", (.55,.55), "pop", 560, .8),
]

# (nama file di bahan/sound tanpa .mp3, waktu, volume, durasi maksimal) — semua fresh (rotasi)
SOUNDS = [
    ("vine-boom", "seg:judul+0.16", .9, 1.2), ("pop_7e9Is8L", "seg:judul+0.32", .6, .3), ("fast-whoosh", "seg:judul+0.52", .5, .6),
    ("fast-whoosh", "seg:lobby-0.1", .6, .8), ("anime-wow-sound-effect", "ev:boom", .7, 1.0), ("vine-boom", "ev:boom2", .9, 1.2),
    ("huh_37bAoRo", "seg:kucing+0.05", .9, .8),
    ("vine-boom", "ev:k1", 1.0, 1.1), ("kerja-bagus-ff", "ev:k1+0.35", .8, 1.0),
    ("error-glitch", "seg:reaksi1+0.02", .85, .9),
    ("minecraft-water-splash-sound-effect", "seg:split_air+0.05", .8, 1.0),
    ("whoosh", "seg:double-0.12", .45, .6), ("vine-boom", "ev:double", 1.15, 1.3),
    ("ahh-disappearing-scream", "seg:cinema+0.05", .85, 1.1),
    ("confetti-pop-sound", "ev:wipe1", .9, 1.4),
    ("metal-pipe-vine-boom", "seg:modeon+0.05", 1.0, 1.3),
    ("sus-violin", "seg:idle+0.35", .7, 1.6),
    ("sudden-shocking-suspense", "seg:tunjuk", 1.15, 1.3),
    ("lari-selamatkan-diri", "seg:run", .85, 1.1),
    ("deg-deg-sussy", "ev:sniper-1.3", .8, 1.3), ("record-scratch-clean", "ev:sniper-0.12", .5, .4), ("vine-boom", "ev:sniper", 1.0, 1.2),
    ("bonk-meme", "ev:k7", 1.0, .5), ("bonk-meme", "ev:k8", 1.0, .5),
    ("tv-error", "seg:wipe2+0.02", .8, .9), ("vine-boom", "ev:wipe2", 1.05, 1.0), ("children-yey-sfx", "seg:yay", .85, 1.15),
    ("vine-boom", "ev:horse", 1.0, 1.1), ("mantap", "ev:horse+0.35", .8, 1.2),
    ("ketawa-jahat-puas-sampe-gila", "seg:harimau", .75, 1.05),
    ("vine-boom", "ev:k9", 1.25, 1.3), ("tadaaa", "ev:k9+0.2", .7, 1.1), ("vine-boom", "ev:k10", 1.0, 1.1),
    ("bruh-sound-effect_WstdzdM", "seg:anjing+0.05", .9, .8),
    ("aduhh", "src:167.9", 1.0, .6), ("aduhh", "src:168.8", .8, .6),
    ("naruto-the-raising-fighting-spirit-extended-audiotrimmer_7wvXRts", "seg:ketemu", .65, 2.7),
    ("bo-womp", "ev:die+0.05", 1.1, 1.2),
]
