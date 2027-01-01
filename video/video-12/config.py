import os
from sutradara import buat
# momen otomatis dari deteksi HUD (video/video-12/momen.json); judul/kartu/penutup dari data/judul.json
globals().update(buat(os.path.dirname(os.path.abspath(__file__))))
