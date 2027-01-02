---
name: edit-meme-ff
description: Edit rekaman gameplay Free Fire jadi video meme lucu 4:3 (kill slow-mo, stiker, GIF, klip reaksi, sound). Pakai setiap kali pemilik minta video meme, gameplay lucu, montage FF, ganti efek/stiker/sound, atau render ulang.
---
# Edit Meme Free Fire

Bicara dengan pemilik dalam Bahasa Indonesia santai. Output 1280x960 30 fps + versi WA sekitar 12 MB.

## Alur
1. `mkdir video/video-XX`, salin rekaman jadi `gameplay.mp4`.
2. Cari momen: `python3 engine/cari_momen.py <gameplay>`; detail frame: tambahkan detik awal dan akhir. Baca banner kill, jangan kira-kira nomor frame.
3. Tulis `config.py` (contoh: `video/video-09/config.py`): `judul`, `sub`, `seed`, `momen=[(frame, jenis, teks?)]`.
   Jenis: knock, kill, multi, wipe, sakit, mati.
4. `bash build.sh video/video-XX` (ada batas waktu: `BUDGET=200`, ulangi sampai "Selesai").
5. Cek cuplikan frame. Loudness sudah diatur build.sh (rata-rata -14 LUFS, puncak -1 dBTP); cek dengan `bash tools/cek_loudness.sh hasil/<file>.mp4`. Setelah build, `tools/qa.py` otomatis menampilkan peringatan kalau angka gaya melenceng dari referensi. Minta pemilik dengar suaranya.

## Berkas
- `engine/otomatis.py`: momen -> adegan, efek, stiker, sound. Ganti `seed` untuk variasi lain.
- `engine/anim.py`: cara masuk, diam, keluar. Efek baru = satu fungsi + daftarkan di MASUK/KELUAR.
- `data/pool.json`: SEMUA bahan (2185), dibuat `tools/buat_pool.py`. Engine memilih lewat `Gilir` di `engine/otomatis.py`: yang belum pernah dipakai lebih dulu.
- `data/gaya.json`: semua sakelar gaya (filter warna, potongan ikut ketukan, caption kata per kata, tunjuk otomatis, musik tambahan, overlay). Daftar kuncinya di README.
- `engine/beat.py`: tempo musik; `engine/musuh.py`: cari posisi musuh untuk momen tunjuk.
- `docs/KESESUAIAN-REFERENSI.md`: tabel teknik video referensi vs engine (apa yang sudah & belum ada).
- `data/mood.json`: daftar kecil (caption klip, teks, penutup); bahan dari sini hanya dipakai kalau pool kosong.
- `tools/demo.py`: bikin ulang folder `demo/` (lihat `demo/PANDUAN.md`).
- Config lama (gaya manual) tetap bisa dipakai.

## Aturan
- Semua bahan boleh dipakai (tidak ada blokir; hanya 22 klip rusak yang tidak). Ambil bahan lewat pool (`data/pool.json`) supaya berputar, jangan acak langsung dari folder.
- Tanpa watermark/outro pembuat referensi.
- Stiker di sisi kiri/kanan, teks besar di bawah, banner kill tidak tertutup.
- Klip reaksi cukup sesekali supaya gameplay tetap terasa.

## Gaya bgas (lihat docs/AUDIT-BGAS-23.md)
- `tunjuk=[(frame, x, y, "teks")]`: gameplay berhenti, musuh dilingkari. x,y = posisi 0..1; lihat frame-nya dulu. Kalau `tunjuk` tidak diisi, posisi musuh dicari otomatis (`tunjuk_otomatis` di `data/gaya.json`).
- Klip reaksi per suasana ada di `data/mood.json` > `reaksi`: [file, teks, pangkas_bawah]. `pangkas` 0.16 memotong watermark di bawah.
- Otomatis: kembaran karakter di multi kill, abu-abu saat kena tembak, foto miring sebagai penutup.
- Teks besar hanya muncul kalau ditulis di `momen`.
