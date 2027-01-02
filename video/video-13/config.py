import os
from sutradara import buat
# momen otomatis dari deteksi HUD (video/video-13/momen.json = bagian 6:00-akhir; daftar lengkap di momen-semua.json)
globals().update(buat(os.path.dirname(os.path.abspath(__file__))))
