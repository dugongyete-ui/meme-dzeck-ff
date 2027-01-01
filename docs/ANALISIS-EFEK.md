# Analisis efek 23 video referensi (diukur per frame)

Alat: `python3 tools/analisis_efek.py referensi/bgas/*.mp4` -> `data/efek_referensi.json` (frame awal-akhir tiap kejadian).
Angka di bawah dari 20 video yang sudah diedit (14, 17, 19 rekaman mentah). Detektor otomatis bisa salah hitung
(gerak kamera game ikut terbaca sebagai zoom/putar), jadi pakai sebagai pembanding, bukan hitungan pasti.

| efek | referensi /menit | di engine |
|---|---|---|
| potongan | 28,5 | setara |
| zoom masuk / keluar / hentak | ~19 | ada (punch, zoom transisi) |
| putar / miring kamera | 18,8 | ada (FX putar), masih lebih jarang |
| guncang | 8,2 | ada, masih lebih jarang |
| buram gerak | 7,5 | ada |
| tint merah | 7,1 | ada |
| kilat putih | 4,3 | ada, masih lebih jarang |
| bekukan / gambar diam | 3,5 | ada (freeze otomatis sebelum wipe) |
| sorot | 1,8 | ada |
| tint biru / hijau | 1,1 / 0,7 | hijau ditambahkan |
| hitam putih | 0,8 | ada (saat kena tembak) |

## Dicek dengan mata pada contoh frame
- Transisi larut (bayangan tumpang) game <-> klip, mozaik kotak, layar menyusut/bergelombang (video 12): dipakai.
- Kartu gambar meme menempel di layar (12, 13, 20), lingkaran + panah merah, label "enemy:" di pojok atas.
- Judul besar dengan bar hitam atas bawah (22), penghitung di pojok (13, 16, 23).

## Belum ada di mode otomatis
- Lingkaran penunjuk musuh (posisi musuh belum bisa dideteksi).
- Bingkai HUD bertema (22), penghitung bertema (13, 16), intro nama pemain (05), reaction cam kecil (20).
- Lelucon yang dibuat khusus per kejadian.
