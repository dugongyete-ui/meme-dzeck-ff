# Audit Referensi V2 — @inimah.bgas "BERMAIN RANK WITH DUO BRAKATAK"

Diaudit 2026-12-29 atas permintaan pengguna. Ini gaya **v2**, terpisah dari v1 (@bouff: punch zoom + freeze stiker). File: 762x576 (mendekati 4:3), 30 fps, 63,3 detik, audio AAC stereo, mean -13,0 dB, peak 0 dB, audio aktif terus sampai 60,4 detik lalu outro TikTok senyap. Watermark/outro TikTok orang lain tidak ditiru.

## Ciri utama yang membedakan v2 dari v1

1. **Cerita duo**, bukan kumpulan encounter lepas. Ada title card, perkenalan dua pemain, loading, lalu gameplay duo sampai akhir. Nama pemain dilabeli di layar.
2. **Gameplay mengalir lebih lama** per adegan (3-8 detik), bukan freeze tiap encounter. Punchline datang dari overlay meme yang **bergerak** di atas gameplay yang tetap jalan.
3. **Efek gerak/getar di mana-mana**: kamera shake saat tembak/kena damage, whip pan blur antar adegan, zoom blur radial, flash putih, speed ramp, vignette spotlight, frame miring/warp, stiker meluncur dan membesar dengan opacity.
4. **Overlay meme picture-in-picture**: gambar/video meme muncul di tengah-atas atau meluncur dari samping, tinggal 1-3 detik, lalu pergi dengan gerakan, bukan hard on/off.
5. **Insert full-screen singkat** dipakai sebagai reaksi (anime, SpongeBob teriak, orang dansa), 0,5-1,5 detik, hard cut.
6. Teks besar gaya meme (Impact putih outline hitam) untuk judul dan caption pendek.

## Bedah per bagian

- 0,0-2,6 Title card: gambar duo karakter meme + teks besar dua baris. Muncul dari fade putih (opacity naik sekitar 0,7 detik), tahan, lalu fade ke hitam.
- 2,6-3,8 Layar hitam sebagai beat/jeda sebelum masuk lobby.
- 3,8-5,8 Lobby emote duo: masuk dengan flash + zoom blur, karakter dansa, kamera sedikit zoom dan goyang mengikuti beat.
- 5,8-6,6 Insert orang dansa full-screen, hard cut.
- 6,6-8,8 Loading screen diberi overlay kartu karakter, teks pixel "frifair lagi kita coy", avatar lingkaran dua pemain, kartu profil TikTok meluncur naik dari bawah, foto duo di tengah. Banyak lapisan bergerak bersamaan.
- 8,8-11,5 Encounter kolam: gameplay normal, tembak, TEAM WIPEOUT. Kecepatan normal, HUD utuh.
- 11,5-16,5 Lari, kena tembak, knock. Layar memerah (damage flash), kamera shake keras, sudut pandang jatuh. Reaksi knock dibuat dramatis, bukan freeze.
- 16,5-23,5 Revive: overlay wajah meme di tengah-atas tinggal sekitar 4 detik selama revive berjalan, api/efek lingkaran, kill feed jalan terus. Overlay tidak menghentikan gameplay.
- 23,5-24,3 Insert anime duo full-screen singkat dengan label nama di atas kepala.
- 24,3-28,5 Scope tembak atap, kena knock lagi, kamera jatuh dan berputar.
- 28,5-31,5 Stiker Jerry tertawa meluncur masuk dari kiri, tinggal di kiri-bawah sekitar 3 detik sambil gameplay jalan, ukuran sekitar 35% lebar frame.
- 31,5-34,5 Kena headshot, insert SpongeBob teriak full-screen sekitar 1,5 detik, lalu hitam singkat.
- 34,5-42,5 Adegan kuda: insert anime bingung tanda tanya, stiker SpongeBob api pop di tengah-bawah, kuda terbakar diberi vignette spotlight oval yang mengikuti kuda. Momen absurd diberi sorotan visual.
- 42,5-50,0 Arena gloo: tembak-menembak cepat, whip pan blur saat kamera berputar, zoom blur radial masuk ke karakter, shake tiap tembakan, frame miring/warp saat teman mati.
- 50,0-55,5 Popup "Coin Jar" membesar di tengah dengan opacity, tinggal sekitar 1,5 detik, lalu gameplay lanjut. Zoom ke musuh jauh dengan lingkaran target.
- 55,5-56,5 Insert orang dansa ala Michael Jackson full-screen.
- 56,5-59,5 Tembak akhir arena, shake, asap, fade ke hitam.
- 59,5-63,3 Outro TikTok (tidak ditiru).

## Resep efek v2 (yang harus direplikasi)

- Canvas mengikuti gameplay, untuk proyek ini 4:3 1280x960 30 fps. Jangan crop rasio.
- Title card 2-2,5 detik: fade in dari putih 0,6 detik, teks Impact besar, fade ke hitam 0,4 detik, hitam 0,8-1,2 detik sebagai beat.
- Transisi antar adegan: whip pan blur 0,15-0,25 detik atau zoom blur radial 0,2 detik, bukan hard cut polos terus-menerus. Hard cut hanya untuk insert reaksi.
- Camera shake: geser crop x/y acak halus 6-14 px pada 1280 lebar, 0,3-0,6 detik, dipicu tembakan, kena damage, knock, kill. Di ffmpeg pakai crop dengan ekspresi sin/cos frekuensi beda plus scale ulang.
- Punch zoom tetap ada tapi bergerak: zoom masuk 1,0 ke 1,6-2,2 dalam 0,25 detik dengan sedikit overshoot, tahan, zoom keluar. Bukan freeze.
- Overlay meme bergerak: masuk meluncur dari samping/bawah atau pop scale 0,55 ke 1,05 ke 1,0 dalam 0,22 detik, opacity fade in 0,15 detik, tinggal 1,5-3,5 detik, keluar meluncur/fade 0,25 detik. Posisi tengah-atas untuk wajah reaksi, kiri-bawah untuk stiker tertawa, tengah untuk popup item.
- Insert full-screen 0,5-1,5 detik maksimal 4-5 kali per video, lebih sering dari v1, dipilih dari mentahan meme yang sudah dikatalogkan.
- Speed ramp: bagian lari/nunggu 1,4-2,0x, momen tembak normal, knock/jatuh 0,7-0,85x sebentar.
- Damage flash: overlay merah opacity 0,25-0,4 selama 0,2 detik saat kena hit besar, plus shake.
- Vignette spotlight untuk momen absurd: gelapkan tepi, oval terang mengikuti subjek 1-2 detik.
- Warp/miring: rotate -2 sampai 2 derajat atau perspective tipis 0,3 detik saat teman mati/kaget.
- Teks: Impact/Arial Black putih outline hitam, judul 2 baris besar, caption pendek 3-6 kata, label nama pemain di atas karakter saat intro.
- Audio: musik jalan terus, SFX meme ditumpuk di punchline (boom, bonk, bruh, chuaks, sonic spring), suara game tetap terdengar di bawah, mean sekitar -14 sampai -15 dB, peak -0,5 dB. Musik background proyek ini tetap QKThr full kecuali pengguna mengganti.
- Durasi target 55-65 detik dengan struktur intro, 4-6 adegan, penutup hitam 0,7 detik.

## Bahan yang cocok dari katalog yang sudah ada

- Insert: 100 scene meme YouTube/MediaFire, 12 klip Vlipsy, stiker WA/Pinterest.
- SFX: 125 SFX Drive (bonk, bruh, chuaks, sonic-spring, whoosh, emotional damage, kerja bagus FF) plus 45 MP3 awal pengguna.
- Overlay wajah/stiker: stiker pengguna dan Pinterest, dianimasikan meluncur/pop, bukan ditempel diam.

## Audit mendalam putaran kedua (2026-12-29)

Deteksi potongan adegan (scene score di atas 0,30) menemukan cut/efek besar di detik: 2,07 (title ke hitam), 3,53 (hitam ke lobby), 6,13 (insert dansa), 8,53 (loading ke gameplay), 10,33, 12,03, 13,10, 17,50 (revive overlay), 23,13-23,97 (insert anime beruntun), 25,23, 26,67, 32,43, 34,43, 35,30 (insert kuda/anime), 39,03, 40,03, 42,63, 45,47, 46,03 (whip blur arena), 47,03, 49,00-49,07 (warp tiga frame beruntun), 51,63 (popup Coin Jar), 54,40, 57,17, 58,30-58,40 (insert dansa akhir). Polanya: cut besar tiap 1-6 detik, dan efek warp/whip muncul sebagai rangkaian 2-3 frame berubah drastis, bukan transisi panjang.

Audio: tidak ada jeda senyap berarti dari 0 sampai 60,37 detik, lalu senyap 2,95 detik di outro TikTok. Waveform tersimpan di `referensi-v2/waveform.png`. Lagu dan SFX persisnya tidak diidentifikasi judulnya pada audit ini, sama seperti audit v1 yang tidak menebak judul lagu. Yang terukur pasti: mean -13,0 dB, peak 0 dB, audio padat terus tanpa ruang kosong, sehingga SFX punchline ditumpuk di atas musik dan suara game, bukan menggantikannya.

Perbandingan jujur dengan audit v1: audit v1 lebih lama karena resep freeze/stiker dibangun dari nol termasuk identifikasi boom per timestamp. Audit v2 putaran pertama memakai contact sheet 2 fps dan strip 4 fps di enam bagian, metadata file, dan loudness, sehingga strukturnya terbaca cepat. Putaran kedua ini menambahkan deteksi cut per frame dan waveform supaya timestamp efeknya terukur, bukan perkiraan dari strip saja.
