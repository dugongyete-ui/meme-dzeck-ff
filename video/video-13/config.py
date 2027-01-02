import os
from sutradara import buat
# momen otomatis dari deteksi HUD: SEMUA momen rekaman 7:46 (video/video-13/momen.json, salinan di momen-semua.json)
globals().update(buat(os.path.dirname(os.path.abspath(__file__))))
