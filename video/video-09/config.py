from otomatis import buat
# (nomor_frame, jenis, teks opsional). jenis: knock kill multi wipe sakit mati
globals().update(buat(judul=["1 LAWAN", "SEKAMPUNG"], sub="MUSUHNYA SAMPAI ANTRE", seed=9, momen=[
    (90, "knock"), (200, "kill"), (340, "knock"), (415, "multi", "DOUBLE!"), (610, "knock"),
    (743, "multi", "TRIPLE!!"), (908, "multi", "QUADRA!!!"), (975, "sakit"), (1129, "knock"), (1368, "wipe"),
    (1607, "knock"), (1717, "kill"), (1812, "knock"), (1993, "wipe"), (2124, "knock"),
    (2340, "multi", "SERAKAH!"), (2481, "knock"), (2556, "knock"), (2700, "mati")]))
