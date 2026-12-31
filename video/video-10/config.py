# Video 10: "SOLO TAPI ANTRE MATI" — gameplay lv_0_20261231112231.mp4 (960x720, 30 fps, 93 dtk)
# Pemain "ST ZECK?" solo di Alpine: musuh datang bergantian, 2x QUADRA, TRIPLE, DOUBLE,
# 2x TEAM WIPEOUT, GRAND ENTRANCE. Momen dari tools/deteksi_kill.py + verifikasi banner (31-12-2026).
# Semua frame di bawah = frame ASLI gameplay (kill/knock bukan kira-kira).
from otomatis import buat
globals().update(buat(
    judul=["SOLO TAPI", "ANTRE MATI"], sub="MUSUH DATANG SATU-SATU, PULANG BARENGAN", seed=10,
    sebelum=1.3, sesudah=0.7,
    tunjuk=[(1145, .23, .70, "*malaikat senjata"),      # ikon loot melayang di samping kepala
            (2535, .55, .26, "*nganter diri sendiri"),  # musuh turun payung tepat ke hadapan
            (2672, .28, .55, "*nempel di gloo")],      # musuh terpental nempel gloo wall
    momen=[
        (90,   "knock"),                       # Syah.121 knocked
        (198,  "kill"),                        # headshot Syah.121
        (340,  "knock", "PACARNYA ORANG!"),    # knocked down pacarnya.H (namanya emang itu)
        (413,  "multi", "DOUBLE!"),           # DOUBLE KILL (headshot pacarnya.H)
        (612,  "knock"),                       # knocked bsk_popexx
        (740,  "multi", "TRIPLE!"),            # TRIPLE KILL
        (910,  "multi", "QUADRA!!!"),          # QUADRA KILL
        (975,  "sakit"),                       # langsung kena hantam habis quadra
        (1128, "knock"),                       # knocked yusuftemola
        (1367, "wipe", "TEAM WIPE!"),          # TEAM WIPEOUT
        (1388, "sakit"),                       # ledakan kena pemain tepat setelah wipe
        (1637, "knock"),                       # knocked _Bdg6
        (1735, "kill"),                        # GRAND ENTRANCE (headshot)
        (1812, "knock"),                       # knocked Love KiNGG
        (1989, "wipe"),                        # TEAM WIPEOUT ke-2
        (2122, "knock"),                       # knocked NAFUE
        (2339, "multi", "LAGI QUADRA?!"),      # QUADRA KILL ke-2
        (2558, "knock", "DARI LANGIT"),        # knocked _Bdn6 (yang tadi turun payung)
        (2705, "sakit"),                      # hantaman besar di parit (penultimate)
    ]))
