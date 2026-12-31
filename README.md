# Project edit meme Free Fire (gaya referensi v3)

Bicara dengan pemilik dalam Bahasa Indonesia informal yang sederhana, tanpa istilah teknis editing.

**Cara pakai terbaru ada di [SKILL.md](SKILL.md); demo di `demo/`.**

## Aturan dari pemilik
- Rasio 4:3, hasil 1280x960 30 fps, plus versi sekitar 12 MB untuk WhatsApp/TikTok. (Catatan lama di bahan menyebut 3:4; yang berlaku 4:3.)
- Semirip mungkin dengan referensi (referensi/), rapi, gerakan halus.
- Selingan klip reaksi di momen, stiker hidup, efek gepeng, kilat, merah halus, shake hanya di momennya.
- Tanpa watermark/outro pembuat referensi. Tanpa label nama pemain di awal.
- Lewati stiker tokoh politik dan yang berkata kasar.
- Pastikan kill/knock diambil dari nomor frame asli, jangan dikira-kira.

## Isi
    engine/        render.py (gambar), audio.py (suara), cari_momen.py, font/
    video/video-02 config.py  <- SEMUA pengaturan video terakhir
    bahan/         sound/ gif/ stiker/ overlay/ klip/ musik/
    referensi/     dua video referensi
    docs/          audit referensi dan katalog sound
    build.sh

## Butuh
ffmpeg, python3, numpy, opencv-python-headless, pillow

## Render ulang video 02
Taruh rekaman `lv_0_20261230091325.mp4` di `video/video-02/gameplay.mp4`, lalu:
    bash build.sh video/video-02
Kalau ada batas waktu per perintah: `BUDGET=200 bash build.sh video/video-02`, ulangi sampai "Selesai".
Ubah config.py lalu render ulang: hapus dulu `video/video-02/build/` (potongan lama dipakai ulang kalau tidak dihapus).

## Video baru
1. `mkdir video/video-03`, salin config.py video-02, taruh gameplay.mp4 di situ.
2. `python3 engine/cari_momen.py video/video-03/gameplay.mp4` lalu lihat lembarnya; baca banner kill.
3. Detail frame: tambahkan detik awal dan akhir, mis. `... gameplay.mp4 42 44`.
4. Isi EVENTS (nomor frame), TIMELINE, TITLE, EFFECTS, STICKERS, SOUNDS.
5. `python3 engine/render.py video/video-03 --info` dan `--preview 3,10,20` (hasil build/preview.jpg).
6. `bash build.sh video/video-03`, lalu cek potongan frame dan loudness (rata-rata sekitar -15 dB, puncak di bawah 0).

## Jenis di config
Adegan: title, black, game (pts = detik sumber dan kecepatan), insert (GIF/MP4/gambar, opsi caption="teks bawah"), freeze (gambar diam), kartu (teks animasi; opsi rays=True sunburst berputar, exit="spin" keluar berputar).
Masuk adegan: tin = zoom/flash/whip; xin = dissolve/red/push/flash/mosaic (blok pixel)/glitch (blok putih kelap-kelip)/shatter (sobekan merah, cocok untuk kartu)/wash (dip ke putih); tout = flash/wave; xout = detik. Adegan split = gameplay atas + klip meme blur bawah (frac = porsi bawah).
Efek: flash, shake, punch, squash, red, bars (gepeng), spot (sorot musuh), circle (lingkaran+panah+perbesaran), text (teks besar hantaman ala "PEGAL"; opsi lines, size, dur, y).
Stiker: melar, pop, lempar, naik, koin, samping (meluncur dari sisi terdekat).
Resep tiap referensi ada di docs/AUDIT-REFERENSI*.md; audit referensi "SKORP MODE" terbaru = docs/AUDIT-REFERENSI-V4.md.

## Keterbatasan yang jujur
- Sound dipilih dari nama file; belum pernah didengar oleh pembuat edit. Minta pemilik cek.
- Klip reaksi video bersuara masih sedikit; sebagian selingan memakai GIF kecil (agak buram di layar penuh).
- Belum ada stiker potongan tangan/tinju tanpa latar seperti referensi.
- Frame sumber 960x720 dibesarkan ke 1280x960.

## Bahan tidak ikut di repo ini
Sound, GIF, stiker, klip, musik, video referensi, dan rekaman gameplay milik pihak lain atau pribadi,
jadi tidak diunggah ke repo publik. Taruh sendiri di `bahan/` dan `referensi/` (ambil dari zip project pribadi).

## Font
Anton, lisensi SIL Open Font License 1.1.

## Sinkronisasi bahan & rotasi
- Manifest semua bahan ada di `docs/manifest-bahan.json`, ringkasannya di `docs/KATALOG-SINKRON.md`. Perbarui dengan `python3 tools/sinkron_bahan.py`.
- AI memilih sound dari label `momen` + `deskripsi` (judul asli) + `durasi_detik` di manifest, bukan dari mendengar.
- Rotasi wajib: utamakan stiker/GIF/sound berlabel `belum-pernah-dipakai` supaya tidak itu-itu saja. Yang sudah dipakai di config video sebelumnya ditandai `sudah-Nx`.
- Rasio output selalu 4:3 (1280x960). Penyebutan 3:4 hanya untuk file referensi v1 aslinya.
