# Video 11: "MALAM TAHUN BARU, ALIANSI DIBUBARIN"
# Sumber: Screen-record-1a2cd105a1b.mp4 (1600x720 rasio HP) -> crop tengah 4:3 960x720, 30 fps konstan.
# Momen: deteksi otomatis (engine/deteksi.py) + verifikasi banner; momen.json dikoreksi:
# frame 2361 (layar hitam akhir) diganti 2230 (frame bersih) supaya foto penutup bukan hitam,
# ditambah 1800 (pemain telantang pakai medkit). Pemain keluar paksa match di akhir (dialog WARNING f2280).
from sutradara import buat
import os
globals().update(buat(os.path.dirname(os.path.abspath(__file__)),
    judul=["MALAM TAHUN BARU", "ALIANSI DIBUBARIN"], sub="SELAMAT TAHUN BARU, ALIANSINYA BUBAR",
    kartu=["MODE ALIANSI", "DIBUBARIN"], penutup="udahan dulu, mau tahun baru"))
