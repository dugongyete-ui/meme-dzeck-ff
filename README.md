# Project edit meme Free Fire (gaya referensi v3)

Bicara dengan pemilik dalam Bahasa Indonesia informal yang sederhana, tanpa istilah teknis editing.

**Cara pakai terbaru ada di [SKILL.md](SKILL.md); demo di `demo/`.**

## Aturan dari pemilik
- Rasio 4:3, hasil 1280x960 30 fps, plus versi sekitar 12 MB untuk WhatsApp/TikTok. (Catatan lama di bahan menyebut 3:4; yang berlaku 4:3.)
- Semirip mungkin dengan referensi (referensi/), rapi, gerakan halus.
- Selingan klip reaksi di momen, stiker hidup, efek gepeng, kilat, merah halus, shake hanya di momennya.
- Tanpa watermark/outro pembuat referensi. Tanpa label nama pemain di awal.
- Semua bahan boleh dipakai, termasuk stiker tokoh politik dan yang berkata kasar (tidak ada blokir; ini meme). Hanya file rusak yang dilewati.
- Pastikan kill/knock diambil dari nomor frame asli, jangan dikira-kira.
- Deteksi otomatis: `python3 -c "import sys; sys.path.insert(0,'engine'); import deteksi, json; json.dump(deteksi.deteksi('video/video-XX/gameplay.mp4'), open('video/video-XX/momen.json','w'))"`
  membaca lambang HUD (knock, kill, double/triple/quadra, team wipe), bar HP merah (sakit), dan HUD hilang di akhir (mati).
  Kalau di satu rekaman tidak ada satu pun lambang kill (game menampilkan lambang yang sama untuk semua takedown),
  semua lambang itu dihitung kill, jadi jumlah momen cocok dengan kill di layar hasil.

## Isi
    engine/        render.py (gambar), audio.py (suara), cari_momen.py, font/
    video/video-02 config.py  <- SEMUA pengaturan video terakhir
    bahan/         sound/ gif/ stiker/ overlay/ klip/ musik/
    referensi/     dua video referensi
    docs/          audit referensi dan katalog sound
    data/pool.json SEMUA bahan siap dipilih engine (dibuat tools/buat_pool.py)
    build.sh       render + loudness otomatis

## Butuh
ffmpeg, python3, numpy, opencv-python-headless, pillow, rembg (`pip install "rembg[cpu]"`; dipakai `engine/sutradara.py` untuk memotong karakter)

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
6. `bash build.sh video/video-03`, lalu cek potongan frame. Loudness sudah diatur otomatis oleh build.sh
   (rata-rata -14 LUFS, puncak -1 dBTP); cek dengan `bash tools/cek_loudness.sh hasil/<nama>-1280x960.mp4`.

## Pool bahan: semua masuk (100%)
- `python3 tools/buat_pool.py` membuat `data/pool.json` lalu mengecek cakupan, dan gagal kalau ada bahan yang tertinggal.
  Hasil: 2185 dari 2185 bahan masuk (stiker 159, gif 75, overlay 14, klip 90, sound 1845, musik 2).
- Satu-satunya yang tidak dipakai: 22 klip rusak (terpotong saat diunduh, tidak bisa dibuka; daftar = status `rusak`
  di `data/status_file.json`). Unduh ulang klipnya kalau mau benar-benar lengkap.
- Tidak ada blokir atau pengecualian lain. Label `blokir` di `data/label_visual.json` sudah diganti label momen biasa.
- Sound tanpa label ("lain-lain") menjadi pengisi setiap peran: kira-kira 1 dari 4 pilihan, sisanya sound berlabel.
- Overlay transparan (ledakan, api, kilat, dsb.) muncul sebentar di momen multi/wipe. Matikan dengan
  `"efek_overlay": false` di `data/gaya.json`. Musik latar diputar bergilir dari `bahan/musik/`.
- `otomatis.buat` dan `sutradara.buat` sama-sama mengambil stiker, sound, dan klip dari pool ini.

## Fitur otomatis (sakelar di data/gaya.json)
Tabel lengkap teknik referensi vs engine: [docs/KESESUAIAN-REFERENSI.md](docs/KESESUAIAN-REFERENSI.md).
| Kunci | Kalau true |
|---|---|
| `potong_ikuti_ketukan` | Ujung adegan judul/jeda/klip reaksi/kartu/foto jatuh di ketukan musik (tempo musik dideteksi otomatis, `engine/beat.py`). |
| `filter_warna` (`pakai`, `daftar`) | Gameplay diberi filter warna acak tiap video (hangat, dingin, bioskop, dll.). **Nonaktif secara default: warna gameplay asli.** Aktifkan dengan `pakai: true`. Semua resep: `FILTERS` di `engine/render.py`. |
| `caption_per_kata`, `teks_per_kata` | Caption klip dan teks besar muncul kata demi kata dengan hentakan. |
| `tunjuk_otomatis` (+ `tunjuk_teks`, `tunjuk_maks`) | Musuh dicari otomatis di frame kill/knock (`engine/musuh.py`: nama merah; kalau tidak kelihatan, pakai tengah layar) lalu dilingkari. Tetap bisa ditulis tangan lewat `tunjuk=[(frame, x, y, "teks")]`. |
| `musik_tambahan` | Kira-kira separuh video memakai lagu tambahan dari pool (`musik_lagu`); sisanya 2 lagu andalan. Musik pendek kini diulang, tidak hening. |
| `efek_overlay` | Overlay ledakan/kilat/api muncul sebentar di momen multi/wipe. |
| `efek_kecil` | Bintang pusing / asap / tinta muncul sebentar di momen knock. |
| `stiker_potong`, `stiker_outline` | Latar polos stiker dibuang supaya jadi potongan bebas, dengan garis putih di pinggir (ala stiker chibi referensi v5). |
| `kamera_jatuh` | Layar turun dan miring saat pemain kena/roboh (referensi v2 & v5). |
| `loading` (`pakai`, `peluang`, `dtk`, `caption`) | Adegan "loading" ala referensi v2: gambar masuk bergantian dari samping, kartu, bilah progres. |
| `split_awal` | Adegan gameplay pertama jadi split-screen: meme di bawah + caption (referensi v5). |
| `judul_bars` | Bilah hitam atas-bawah saat judul (referensi video 22). |
| `bingkai` | Bingkai warna mengelilingi layar (referensi video 22). Nonaktif default. |

Dari config juga bisa: `buat(..., filter="bioskop")` untuk memaksa satu filter.
Setelah build, `tools/qa.py` otomatis membandingkan angka gaya hasil render (potongan/menit, % kilat, % hitam, % goyang)
dengan video di `referensi/`, lalu mengecek rasio, fps, loudness, dan ukuran versi WA. Yang melenceng ditandai `PERINGATAN` / `di luar rentang`.

## Jenis di config
Adegan: title, black, loading (ala ref v2), game (pts = detik sumber dan kecepatan), insert (GIF/MP4/gambar, opsi caption="teks bawah"), freeze (gambar diam), kartu (teks animasi; opsi rays=True sunburst berputar, exit="spin" keluar berputar).
Masuk adegan: tin = zoom/flash/whip; xin = dissolve/red/push/flash/mosaic (blok pixel)/glitch (blok putih kelap-kelip)/shatter (sobekan merah, cocok untuk kartu)/wash (dip ke putih); tout = flash/wave; xout = detik. Adegan split = gameplay atas + klip meme blur bawah (frac = porsi bawah).
Efek: flash, shake, punch, squash, red, bars (gepeng), spot (sorot musuh), circle (lingkaran+panah+perbesaran), text (teks besar hantaman ala "PEGAL"; opsi lines, size, dur, y).
Stiker: melar, pop, lempar, naik, koin (item pop-up berputar dari kanan), samping/geser, jatuh, putar, balik, hantam.
Resep tiap referensi ada di docs/AUDIT-REFERENSI*.md; audit referensi "SKORP MODE" terbaru = docs/AUDIT-REFERENSI-V4.md.

## Keterbatasan yang jujur
- Sound dipilih dari nama file; belum pernah didengar oleh pembuat edit. Minta pemilik cek.
- Klip reaksi video bersuara masih sedikit; sebagian selingan memakai GIF kecil (agak buram di layar penuh).
- Stiker berlatar polos kini dipotong latarnya (`stiker_potong`); stiker meme berlatar penuh tetap tampil sebagai kotak bergaris putih.
- Frame sumber 960x720 dibesarkan ke 1280x960.

## Bahan tidak ikut di repo ini
Sound, GIF, stiker, klip, musik, video referensi, dan rekaman gameplay milik pihak lain atau pribadi,
jadi tidak diunggah ke repo publik. Taruh sendiri di `bahan/` dan `referensi/` (ambil dari zip project pribadi).
Setelah menaruh bahan (mis. dari release `bahan-v1`), jalankan berurutan:
1. `python3 tools/perbaiki_bahan.py` - perbaiki 92 klip yang terpotong di dalam arsip (wajib; kalau tidak, klip reaksi error saat render).
2. `python3 tools/sinkron_bahan.py` - perbarui manifest dari isi `bahan/`.
3. `python3 tools/buat_pool.py` - bangun `data/pool.json` + cek cakupan sampai "Lengkap".

## Font
Anton, lisensi SIL Open Font License 1.1.

## Sinkronisasi bahan & rotasi
- Manifest semua bahan ada di `docs/manifest-bahan.json`, ringkasannya di `docs/KATALOG-SINKRON.md`. Perbarui dengan `python3 tools/sinkron_bahan.py`.
- AI memilih sound dari label `momen` + `deskripsi` (judul asli) + `durasi_detik` di manifest, bukan dari mendengar.
- Rotasi wajib: utamakan stiker/GIF/sound berlabel `belum-pernah-dipakai` supaya tidak itu-itu saja. Yang sudah dipakai di config video sebelumnya ditandai `sudah-Nx`.
- Rasio output selalu 4:3 (1280x960). Penyebutan 3:4 hanya untuk file referensi v1 aslinya.
