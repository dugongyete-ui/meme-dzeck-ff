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
5. Cek cuplikan frame dan loudness (rata-rata sekitar -15 dB). Minta pemilik dengar suaranya.

## Berkas
- `engine/otomatis.py`: momen -> adegan, efek, stiker, sound. Ganti `seed` untuk variasi lain.
- `engine/anim.py`: cara masuk, diam, keluar. Efek baru = satu fungsi + daftarkan di MASUK/KELUAR.
- `data/mood.json`: bahan per jenis momen. Hanya berisi bahan yang sudah dilihat mata.
- `tools/demo.py`: bikin ulang folder `demo/` (lihat `demo/PANDUAN.md`).
- Config lama (gaya manual) tetap bisa dipakai.

## Aturan
- Tanpa stiker tokoh politik atau berkata kasar; jangan ambil acak dari seluruh folder.
- Tanpa watermark/outro pembuat referensi.
- Stiker di sisi kiri/kanan, teks besar di bawah, banner kill tidak tertutup.
- Klip reaksi cukup sesekali supaya gameplay tetap terasa.

## Gaya bgas (lihat docs/AUDIT-BGAS-23.md)
- `tunjuk=[(frame, x, y, "teks")]`: gameplay berhenti, musuh dilingkari. x,y = posisi 0..1; lihat frame-nya dulu.
- Klip reaksi per suasana ada di `data/mood.json` > `reaksi`: [file, teks, pangkas_bawah]. `pangkas` 0.16 memotong watermark di bawah.
- Otomatis: kembaran karakter di multi kill, abu-abu saat kena tembak, foto miring sebagai penutup.
- Teks besar hanya muncul kalau ditulis di `momen`.
