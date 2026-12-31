# Isi folder demo
- `efek_masuk.mp4` / `efek_keluar.mp4`: semua cara masuk dan keluar stiker, ada namanya.
- `katalog_stiker_*.jpg` / `katalog_gif_*.jpg`: gambar mentahan beserta nama file.
- `daftar_sound.md`: nama sound.

## Cara pakai mentahan
- Stiker/GIF baru: taruh di `bahan/stiker/` atau `bahan/gif/`, lalu masukkan namanya ke jenis momen di `data/mood.json`.
- Sound baru: `.mp3` ke `bahan/sound/`, tulis namanya (tanpa .mp3) di `data/mood.json`.
- Klip reaksi: `.mp4` ke `bahan/klip/`, tambah di `reaksi`: [file, mulai_detik, teks, sound].
- Ganti satu stiker saja: di config.py, setelah `buat(...)`, ubah `STICKERS[n]["masuk"]`, `["keluar"]`, atau `["file"]`.
