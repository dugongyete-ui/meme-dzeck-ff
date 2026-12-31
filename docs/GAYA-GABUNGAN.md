# Library gaya gabungan (v1 + v2 + v3 + v4 + v5)

Prinsip pemilik (2026-12-31): referensi baru TIDAK ditiru mentah-mentah dan
tidak menggantikan gaya lama. Tiap referensi diaudit, resepnya digabungkan ke
engine sebagai pilihan gaya, lalu config per video memilih campuran yang cocok
dengan gameplay-nya. Engine tidak boleh hardcode satu gaya; semua keputusan
gaya ada di config (TIMELINE/EFFECTS/STICKERS/SOUNDS).

## Cara kerja tiap referensi baru
1. Audit frame demi frame (tools/audit_frame.py + lembar kontak seluruh frame).
2. Tulis AUDIT-REFERENSI-Vn.md: kepadatan intervensi, gerak/easing, bunyi per momen.
3. Tambahkan kemampuan baru ke engine sebagai opsi config (bukan mengganti yang lama).
4. Tambahkan baris gaya baru di dokumen ini + skill.
5. Config video berikutnya mencampur gaya sesuai momen gameplay, bahan dirotasi
   dari manifest (utamakan belum-pernah-dipakai).

## Gaya yang tersedia
- **v1 @bouff** (AUDIT-REFERENSI.md): punch zoom hard-cut ke musuh, freeze
  0,5-1 dtk + stiker persegi bawah, vine boom di freeze, insert maks 2x.
  Cocok: encounter tunggal, kill jarak jauh.
- **v2 duo brakatak** (AUDIT-REFERENSI-V2.md): gameplay mengalir, stiker
  meluncur masuk-diam tenang-fade keluar, shake burst kecil, whip/zoom blur,
  kartu judul fade putih. Smooth = gerak tiap efek, bukan efek sedikit.
  Cocok: duo, adegan panjang, momen absurd.
- **v3** (AUDIT-REFERENSI-V3.md + KATALOG-EFEK-REFERENSI.md): katalog efek
  per momen (flash, bars, circle, spot, squash, punch, burst).
  Cocok: memilih satu efek utama per punchline.
- **v4 SKORP MODE** (AUDIT-REFERENSI-V4.md): intervensi layar penuh tiap
  ~4 dtk, punchline = kilat+zoom+blur+stiker snap, teks hantaman, kartu
  sunburst spin-out, transisi mosaic/glitch/shatter, split-screen meme,
  caption klip, beat blur ritmis, bunyi di tiap perubahan gambar besar.
  Cocok: gameplay ramai banyak kill, tempo cepat.

- **v5 TRIO APANIH** (AUDIT-REFERENSI-V5.md): intervensi rapat tapi semua
  mentahan keluar-masuk crossfade/dissolve, split-screen meme separuh bawah
  + caption, inset foto + panah merah, stiker chibi outline putih, label
  kecil kontekstual (1./2./enemy:), panel tim di-zoom, merah rage knock.
  Cocok: trio/squad, gameplay ramai yang mau terasa smooth.
  Kunci smooth-nya: dissolve di insert, bukan potong kasar.

## Aturan campuran
- Satu efek utama per momen; kepadatan dari banyak momen, bukan menumpuk.
- Semua gerak easing/peluruhan, tidak linear, tidak nyala-mati mendadak
  (kecuali stiker snap gaya v4 yang memang tanpa fade).
- Kill/knock diambil dari nomor frame asli hasil audit gameplay lengkap
  (tiap 0,5 dtk seluruh video), momen tembakannya tampil, bukan cuma knock.
- Rasio gameplay tidak diubah (4:3, 1280x960), musik QKThr full,
  tanpa watermark/outro orang lain, tanpa label nama pemain di awal,
  lewati stiker politik/kata kasar.
- Bahan sangat banyak (sound/GIF/stiker/klip/overlay): selalu rotasi dari
  docs/manifest-bahan.json, utamakan belum-pernah-dipakai.

## Koleksi bgas
23 video gameplay FF @inimah.bgas diaudit per frame 2026-12-31
(docs/AUDIT-BGAS-KOLEKSI.md, file referensi/bgas/). Gaya v2/v4/v5 adalah
satu keluarga gaya bgas: judul chibi, intervensi rapat, dissolve,
split-screen caption, inset panah, merah rage, bunyi tiap perubahan besar.
