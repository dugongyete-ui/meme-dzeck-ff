# Edit Meme Free Fire V2

Gaya v2 meniru referensi duo brakatak yang diaudit di [audit referensi v2](references/audit-referensi-v2.md). Gaya ini terpisah dari v1 yang memakai punch zoom lalu freeze stiker. Di v2 gameplay tetap mengalir dan punchline datang dari overlay meme yang bergerak, camera shake, whip blur, dan insert reaksi singkat.

## Siapkan bahan

- Baca audit v2 dan katalog bahan proyek sebelum memilih klip, stiker, dan SFX.
- Pertahankan rasio gameplay apa adanya. Untuk proyek pengguna saat ini outputnya 4:3 1280x960 pada 30 fps.
- Pakai musik background pilihan pengguna secara full dan jaga suara game tetap terdengar di bawahnya.
- Pilih insert dari mentahan meme yang sudah dikatalogkan dan cocokkan ekspresinya dengan momen gameplay.

## Susun struktur video

- Buka dengan title card 2 sampai 2,5 detik yang fade in dari putih, lalu fade ke hitam sebagai beat.
- Perkenalkan pemain dengan label nama dan teks besar gaya Impact bila gameplaynya duo atau squad.
- Susun 4 sampai 6 adegan gameplay yang masing-masing berjalan 3 sampai 8 detik.
- Tutup dengan fade atau hard cut ke hitam sekitar 0,7 detik tanpa outro platform orang lain.
- Jaga durasi total sekitar 55 sampai 65 detik.

## Gerakkan kamera dan transisi

- Beri camera shake 0,3 sampai 0,6 detik saat tembakan, kena damage, knock, dan kill dengan menggeser crop memakai ekspresi sinus dan kosinus berfrekuensi beda lalu scale ulang ke canvas.
- Pakai punch zoom bergerak 1,0 ke 1,6 sampai 2,2 dalam 0,25 detik dengan overshoot tipis, bukan freeze frame.
- Pakai whip pan blur atau zoom blur radial 0,15 sampai 0,25 detik antar adegan.
- Pakai hard cut hanya untuk insert reaksi full-screen.
- Beri flash putih singkat saat masuk lobby atau adegan baru dan flash merah opacity 0,25 sampai 0,4 saat kena hit besar.
- Beri vignette spotlight yang mengikuti subjek absurd selama 1 sampai 2 detik.
- Beri rotate miring minus 2 sampai 2 derajat selama 0,3 detik saat teman mati atau momen kaget.
- Percepat bagian lari dan menunggu ke 1,4 sampai 2,0 kali dan perlambat knock atau jatuh ke 0,7 sampai 0,85 kali sebentar.

## Animasikan overlay meme

- Masukkan overlay dengan meluncur dari samping atau bawah, atau pop scale 0,55 ke 1,05 ke 1,0 dalam 0,22 detik.
- Naikkan opacity overlay dalam 0,15 detik dan turunkan dalam 0,25 detik saat keluar.
- Tinggalkan overlay wajah reaksi di tengah atas selama 1,5 sampai 4 detik selagi gameplay tetap jalan.
- Tinggalkan stiker tertawa di kiri bawah sekitar 35 persen lebar frame selama 2 sampai 3,5 detik.
- Tampilkan popup item atau teks di tengah dengan scale membesar dan opacity naik selama sekitar 1,5 detik.
- Pakai insert full-screen 0,5 sampai 1,5 detik maksimal 4 sampai 5 kali per video.
- Tulis caption pendek 3 sampai 6 kata dengan huruf Impact putih beroutline hitam.

## Campur audio

- Jalankan musik terus dari awal sampai penutup dengan fade out di akhir.
- Tumpuk satu SFX meme utama di tiap punchline, seperti boom, bonk, bruh, chuaks, atau sonic spring.
- Sinkronkan SFX dengan frame overlay masuk, knock, kill, dan insert.
- Jaga mean volume sekitar minus 14 sampai minus 15 dB dan peak sekitar minus 0,5 dB.

## Render dan periksa

- Render segmen per adegan dengan ffmpeg lalu gabungkan, supaya timing overlay dan SFX bisa dihitung dari durasi segmen.
- Periksa hasil dengan ffprobe untuk resolusi, fps, dan durasi, lalu volumedetect untuk mean dan peak.
- Ekstrak contact sheet dan strip frame di momen overlay untuk memastikan stiker bergerak, tidak terpotong, dan teks terbaca.
- Kirim video hasil render di pesan yang sama dengan laporan selesai dan tawarkan revisi spesifik.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Aturan timing dari feedback pengguna (2026-12-29)

Pengguna menilai hasil gaya v2 pertama masih kurang layak: tidak ada cahaya flash seperti blitz kamera foto di momen timing, kurang smooth dan terasa berantakan, stiker kaku dan diam, shake asal-asalan tidak hanya di momennya, fade in/out kurang, layar merah tidak smooth, dan tidak ada efek gepeng (squash) di momen tertentu seperti referensi. Aturan perbaikan yang wajib dipakai:

- Flash kamera: di frame punchline (kill, knock, stiker masuk, insert masuk) beri cahaya putih full-frame yang meledak lalu meluruh dalam 0,12 sampai 0,18 detik, alpha bertingkat menurun, bukan kotak putih diam. Flash yang sama dipakai sebagai jembatan antar adegan menggantikan hard cut kasar.
- Shake hanya di momen: kamera stabil di luar momen. Shake adalah burst 0,3 sampai 0,5 detik tepat di tembakan penentu, knock, kill, atau kena hit, dengan amplitudo besar di awal lalu meluruh eksponensial sampai nol. Dilarang shake terus-menerus sepanjang segmen.
- Gepeng (squash and stretch): di momen kena hit, jatuh, atau punchline, frame memampat vertikal sekitar 0,85 lalu memantul overshoot 1,05 dalam 0,3 sampai 0,45 detik dengan osilasi meluruh, seperti kartun. Sumbu horizontal bergerak berlawanan tipis.
- Stiker hidup: stiker tidak pernah diam. Selama tampil, stiker bergoyang cepat amplitudo kecil (geser x/y sinus 30-45 Hz sebesar 4-8 px), scale berdenyut tipis 3-5 persen, dan masuk dengan easing smoothstep, bukan gerak linear. Layout mengikuti referensi: kiri bawah sekitar 35 persen lebar, atau tengah atas untuk wajah reaksi.
- Fade smooth di semua pintu: overlay fade in 0,15-0,2 detik dan fade out 0,25-0,35 detik, layar merah naik-turun alpha bertingkat halus 0,35 detik, segmen fade in/out hitam atau putih 0,15-0,25 detik di pergantian adegan besar.
- Satu efek utama per momen: jangan menumpuk shake, flash, gepeng, dan overlay di detik yang sama kecuali flash tipis menemani punchline. Beri ruang napas antar punchline supaya tidak berantakan.
- Semua gerakan memakai easing (smoothstep atau peluruhan eksponensial), tidak ada gerak linear kaku dan tidak ada efek yang menyala-mati mendadak tanpa fade.

## Library gaya gabungan (prinsip pemilik, 2026-12-31)

Referensi baru tidak ditiru mentah-mentah dan tidak menggantikan gaya lama.
Tiap referensi diaudit frame demi frame, resepnya digabungkan ke engine
sebagai pilihan gaya (opsi config, bukan hardcode), lalu config per video
mencampur gaya yang cocok dengan gameplay-nya. Library lengkap:
`~/workspace/meme-dzeck-ff/docs/GAYA-GABUNGAN.md` (v1 freeze stiker,
v2 duo brakatak smooth, v3 katalog efek per momen, v4 SKORP MODE intervensi
rapat + teks hantaman + kartu sunburst). Bahan sangat banyak: selalu rotasi
dari manifest, utamakan yang belum pernah dipakai.

## Gaya v5 TRIO APANIH (audit 2026-12-31, 1712 frame)

Intervensi rapat seperti v4 tetapi mentahan (stiker/GIF/klip random/sound)
keluar-masuk crossfade/dissolve sehingga smooth: split-screen meme separuh
bawah + caption kecil, inset foto + panah merah melengkung, stiker chibi
outline putih pop, label kecil kontekstual (1./2./enemy:), panel tim
di-zoom saat knock, merah rage penuh luntur ~10 frame, kilat kill selalu
bareng onset suara. Detail: repo `docs/AUDIT-REFERENSI-V5.md`.

## Koleksi @inimah.bgas (23 video, audit 2026-12-31)

Sumber gaya v2/v4/v5 satu keluarga: judul besar + chibi/inset panah,
intervensi rapat, dissolve di atas gameplay bergerak, split-screen +
caption, label kecil, panel tim zoom, merah rage, bunyi di tiap perubahan
gambar besar, durasi ~50-60 dtk. Detail: repo docs/AUDIT-BGAS-KOLEKSI.md.
