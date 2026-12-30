# Audit referensi v4 ("MODE ON AKTIF" / "SKORP MODE")

Berkas: `referensi/referensi-v3-skorp-mode.mp4` (unggahan pemilik, unduhan TikTok).
762x576 (4:3), 30 fps, 57,5 dtk, 1725 frame. Loudness -11,1 LUFS (LRA 5,5), musik ~171 BPM.
Isi kreatif sampai frame 1724 (fade to hitam); tidak ada outro platform.
Semua nomor frame hasil pengukuran otomatis tiap frame (`tools/audit_frame.py`):
terang/merah/hitam/beda-frame/goyangan per frame + lembar kontak seluruh frame.

## Resep utama (apa yang bikin hidup)
1. **Intervensi layar penuh sangat sering**: 13-14 sisipan/selipan dalam 57,5 dtk
   (satu tiap ~4 dtk, total ~19 dtk). Gameplay polos tidak pernah lebih dari ~4 dtk.
2. **Semua momen punya bunyi**: lonjakan RMS terdeteksi tepat di tiap kilat/kartu/stiker
   (f94, f254, f417, f489, f544, f603, f656, f665, f849, f912, f1045, f1217, f1233, f1252, f1473).
3. **Punchline = kombinasi kilat + zoom + blur + stiker**, bukan satu efek sendirian.
4. **Stiker potongan tanpa kotak** (tangan, emoji, emblem, wajah B&W) muncul snap full-opacity, tanpa fade.
5. **Teks besar muncul sebagai HANTAMAN** ("PEGAL", "AKU PERGI", "SKORP MODE") dengan zoom/getar, keluar smear.
6. **Tidak ada efek gepeng/bilah hitam sama sekali** (beda dengan referensi v2/v3 yang punya "bars").
   Verifikasi: bar hitam bawah maksimum = 0 baris di seluruh 1725 frame.

## Alur waktu (frame @ 30 fps)
| Dtk | Frame | Kejadian | Cara masuk / keluar |
|---|---|---|---|
| 0,0-2,6 | 0-76 | JUDUL/thumbnail: teks "MODE ON AKTIF" + sub "SEMUA ORANG NAFSU SAMA INI SENJATA"; emoji marah, stick-figure + MP5-SD, panah merah + kartu kucing "TEWAS TERTETekan!" | pudar dari putih 9 frame; emoji masuk dari kiri, kartu kucing dari kanan (sliver f10 → penuh f40); jitter halus; potong ke hitam |
| 2,6-3,0 | 77-90 | HITAM jeda napas | |
| 3,0-3,3 | 91-100 | Masuk gameplay: kilat putih ~90% | kilat + buram gerak, glow merah kaki, "stabilkan"; kilat meluruh 92-94 |
| 3,3-7,1 | 100-212 | Gameplay berjalan; hit red glow f202-208 | |
| 7,1-7,7 | 212-232 | MERAH (puncak 99) + blur ritmis bergantian tajam/buram (f212 buram, 214 tajam, 216 buram, 220 tajam) — "punch" sinkron beat | whip pan kanan 224-228 mengungkap musuh kedua, merah naik sampai hampir penuh |
| 7,8-8,5 | 233-256 | Pemain di-knock: "@$Wawan+++ Knocked down V7•Bagass (UMP)" | merah 90→0 di f244; banner "Team Revival diaktifkan..."; zoom ringan |
| 8,5-8,9 | 256-266 | TRANSISI PIXEL-MOSAIC | ledakan partikel pixel putih 256 → mosaic penuh 258-262 → pecah 264-266 ke tampakan aerial; lonjakan bunyi f254 |
| 8,9-10,8 | 266-324 | Respawn aerial: "*respawn", landing di pesawat; 280-307 STIKER KUCING TOPI menetap; SPLIT-SCREEN setengah bawah = meme gorilla blur (300-310), lalu orang keluar dari air (324) | |
| 10,9-14,1 | 326-422 | Spawn indoor banner "Muncul"; STIKER GLITCH audio-bar hitam-putih-merah menutupi name tag (326-334, drift, countdown 1,2→1,0 dtk); stiker emoji statis 360-404; glitch lagi 422 | |
| 14,1-14,8 | 424-444 | KENA HIT: laser sniper merah masuk dari kanan (428-432), impact kedua 436, knock "★ASDAR★ Knocked down V7•Bagass (MAG-7)" 440 | blur+shake+merah 40 di 424, tajam 428, jatuh 444; bunyi lompat f417 |
| 15,4-16,2 | 463-487 | SISIPAN MONYET NANGIS (full) | crossfade masuk/peluah, zoom pelan |
| 18,1-18,2 | 542-546 | POTONG + kilat; zoom musuh | STIKER INSET LINGKARAN (wanita dansa) + panah merah ~2 frame, keluar saat zoom rileks |
| 18,5-19,0 | 555-570 | Stiker anime girl overlap (562-565); bagian gelap 570-587; api trail 598-601 | |
| 20,1-20,7 | 603-620 | Fight dekat: damage "20" per tembak, ping "ku menandai musuh dekat sini!", knock melebihi pilar | potong keras 603 + bunyi; zoom+blur+burst 618-620 |
| 20,9-21,7 | 626-650 | EMBER KILL kuning-hitam graffiti menetap di atas; whip pan kasar merah 50-60 (634-636) ke angle balik; vignette merah kanan 60→15 | |
| 21,9-22,1 | 656-664 | WHIP-PAN 180° kamera: knock → peak blur+shake 658-660 → settle 664 | musuh telentang + HP bar merah |
| 23,1-25,4 | 687-763 | **KARTU "SKORP MODE"** (2,3 dtk) | silhouette merah masuk 692-698 → SHATTER MERAH panel 695-716 menutup layar → pinwheel sunburst merah berputar (saturasi 230!) → DUA TANGAN meme terbang masuk dari tepi dengan blur 716-720 → senjata Skorpion pop di tangan 730 → teks "SKORP MODE" pop 740 → hold zoom pelan 740-756 → SPIN-OUT (putar mengecil + blur) 756-760 → balik gameplay streak merah + shake, koin 400→1100 |
| 25,8-27,0 | 775-809 | SISIPAN SQUIDWARD + caption "*suara ziplane" | crossfade masuk 775-780, hold, keluar 807-809 |
| 28,2-28,4 | 846-850 | Kamera spin 180°; ZOOM PUNCH 848 | meme B&W derp-face + DUA panah merah melengkung masuk SNAP full-opacity (tanpa fade), tahan; bunyi lompat f849 |
| 29,8-31,5 | 895-945 | Kejar + damage 22/16; slash sabit merah 918; 920-924 ZOOM 150-160% + kilat + blur + STIKER KNOCKDOWN graffiti spin masuk atas; 937 wide + kill feed "V7•Bagass knocked down AdamstRase (Skorp)"; 940-955 OVERLAY MONSTER HITAM bersayap full-screen + asap + petir ungu | bunyi f912/f918 |
| 31,6-35,2 | 948-1056 | Crossfade anime girl singkat (956-960); teks "nightmare" 998; LOGO KLAN + KILAT PUTIH 70-80 + ikon petir 1000-1003 → whip-up ke langit, emblem membesar blur lalu tajam (1003-1015); SISIPAN COWBOY "COME ON SIR" 1017-1056 | |
| 35,4-36,4 | 1061-1089 | Fight koridor; knock "gosong52485 (Skorp)" 1069; 1071 KILAT 80 + zoom punch: musuh TERBANG (knockback); STREAK SLASH MERAH diagonal menyapu 1076-1080 + damage numbers burst | merah 40-60, kilat meluruh 80→20 |
| 37,6-39,0 | 1127-1169 | Ruangan: banner "GDayz ☠ (headshot) VORTEXZZツ (Trogon)"; gold pickup "950" 1143 + kilat; 1146 kilat 80 + blur whip; 1150-1153 STIKER PUKULAN haymaker (segitiga oranye) slide masuk atas-tengah; fade 1156-1163 | |
| 39,0-40,3 | 1170-1208 | SISIPAN PRAJURIT + MP5 "THANK YOU SIR" | crossfade 1170, zoom pelan 1182-1208, POTONG kilat 90 (1208-1212) balik gameplay; bunyi f1217 |
| 40,5-42,0 | 1215-1260 | Gelap/dim; BEAM KUNING sorot musuh 1237-1250; spotlight vignette putih 1250 | |
| 42,6-44,0 | 1278-1320 | POTONG ke siang: kejar "Laine" + "UDIN-BOKEP"; tembakan 1300; GLOO WALL 1310 | |
| 44,0-44,7 | 1320-1341 | SISIPAN PATRICK "Fite me" | crossfade 1320-1330 (merah 1319-1321), hold, dissolve keluar 1336-1341 |
| 45,3-46,6 | 1360-1377 | Melee: cincin skill cyan; KILAT 1362; damage 292; launch + kilat 40 + shake 1372; sparks merah + star sparkles 1376 | |
| 46,0-46,9 | 1380-1408 | SISIPAN KATAK + BATA MERAH | stiker katak overlay 1380-1385, bata jatuh 1392-1397, IMPACT merah 49 + shake + blur (f1395-1398), katak telentang merangkak |
| 49,5-49,7 | 1484-1491 | **RED RAGE SWEEP**: tenang 1484 → merah 90 + blur + shake 1486 → merah 100 max blur 1489 → merah 70, karakter "transformed" 1491; bunyi f1473 | masuk seketika, luruhan ~7 frame |
| 49,9-50,7 | 1496-1520 | SISIPAN WASIT (lapangan bola, ticker "S. 1 TO 1 INT...") | masuk/keluar potong, blur |
| 50,7-52,0 | 1520-1560 | Kill banner "ROTE people knocked down TURUK友 (FAMAS)"; SAYAP NAGA raksasa berayun di atas pemain; pemain tunduk/bow 1538-1540; zoom ke wajah 1553-1558 | |
| 51,8-52,0 | 1554-1561 | **TEKS "PEGAL"** slam | zoom impact + slam dari atas 1557 + getar 1558-1560, keluar SMEAR blur vertikal + whip 1561 |
| 52,0-53,3 | 1561-1600 | SISIPAN MERPATI (desaturate) + caption "PEGAL" di bawah | potong whip masuk, hold |
| 53,3-54,8 | 1600-1640 | Jeep terbang; caption "AKU PERGI" slide dari bawah | |
| 54,8-57,5 | 1640-1724 | CROSSFADE WHITE-WASH ke wajah anime wolf-girl + stiker "?" (1672-1724 zoom pelan, wash 50→10) | fade ke hitam 1718-1724; audio pelan |

## Daftar efek dan nomor frame terukur
- **Kilat putih penuh**: f0-9 (buka), 91, 261, 542, 616, 846, 918, 1001-1003, 1069-1070, 1143-1144, 1208, 1362, 1669-1698 (wash ending).
- **Merah**: 212-232 (99), 328-333 (50), 422-423 (72), 429, 434, 631-639 (80), **692-762 (147, kartu SKORP)**, 1395 (49), 1484-1489 (65). Selalu masuk seketika, luntur halus.
- **Whip pan kasar**: 224-228, 424-445 (impact), 634-636, 656-664, 1003 (ke langit), 1146, 1561.
- **Hitam jeda**: 77-90. (Hanya sekali; tidak ada bilah hitam sama sekali.)
- **Zoom punch 150-160% + kilat + blur**: 618, 920-924, 1003, 1071, 1146, 1208.
- **Shake terukur (|dx|+|dy|>3,5 px/frame)**: 209-232, 424-445, 474, 621, 636-647, 662-665, 690-716, 751-753, 812, 924-925, 1002-1015, 1073, 1153-1163, 1249, 1264-1268, 1348-1368, 1395-1400, 1486-1491, 1562, 1609-1612. Selalu burst pendek, bukan terus-menerus.
- **Stiker/overlay yang menetap** (≥0,8 dtk): kucing topi 280-307, glitch-bar 326-334, emoji statis 360-404, emblem kill 626-650, tangan+gun+teks 716-756, derp-face+2 panah 848-850+, emblem klan 1003-1015, haymaker 1150-1163, katak 1380-1408, "?" 1660-1724.

## Audio
- Musik berjalan terus ~171 BPM (terasa 85 half-time), -11,1 LUFS, peak di bawah 0.
  Catatan: lebih keras dari target repo (-15 dB). Keputusan target tetap milik pemilik.
- 15 lonjakan RMS kuat, semua bertepatan dengan kilat/kartu/potongan (daftar di atas, selisih < 0,35 dtk).
- Ending (55-57,5 dtk) pelan (RMS 0,055) — jeda napas sebelum fade hitam.
- Resep: satu bunyi baru SETIAP kali gambar berubah besar (kartu, sisipan, kilat kill), plus musik full.

## Pemetaan ke engine (konfigurasi)
Efek referensi ini semuanya sekarang BISA ditulis langsung di config:

| Momen referensi | Config engine |
|---|---|
| Judul + stiker masuk dari tepi | `title` + item stiker `style="samping"` |
| Hitam jeda | adegan `black` 0,3-0,4 dtk |
| Masuk adegan kilat+blur | `tin="flash"` / `xin="flash"` |
| Blur ritmis beat | `burst` berulang tiap ~0,35 dtk (6-8 kali, 171 BPM) |
| Merah luntur saat kena hit | `("red", ref, dict(a=.55-.9))` |
| Respawn/pindah besar | `xin="mosaic"` *(BARU)* |
| Split-screen meme bawah | stiker besar `over=True, w=1280, pos=(.5, ~.75)` + klip tanpa transparansi |
| Glitch penutup name tag | stiker `klip/youtube-deskripsi/TV Error...` potong pendek, `style="melar"` |
| Magnify + panah ke musuh | efek `circle` |
| Spotlight gelap | efek `spot` |
| Kilat+zoom+stiker spin masuk | `flash a=.8` + `punch z=.3` + `burst` + stiker `style="pop"` |
| Whip pan | `tin="whip"` / `xout` |
| **Kartu MODE merah sunburst** | adegan `kartu`, `lines=[...], rays=True, exit="spin"` *(BARU)* + items tangan/senjata |
| Sisipan + caption kecil | `insert ... caption="suara ziplane"` *(BARU)* + `xin="dissolve"` |
| **Teks hantaman "PEGAL"/"AKU PERGI"** | `("text", ref, dict(lines=["PEGAL"], dur=1.2, size=170))` *(BARU)* |
| Red rage sweep | `red a=.9` + `burst dur=.5` + `shake amp=32` |
| Ending anime + fade | `insert xin="dissolve", fadeout=1.0` + audio pelan |

Fitur baru yang ditambahkan ke engine untuk meniru video ini
(2026-12-30, sudah diuji render end-to-end 1280x960):
1. `xin="mosaic"` — larik pixel-mosaic: blok acak 128x96 beralih dari adegan lama ke baru
   selama 0,45 dtk + putih 28% memudar (meniru f256-266).
2. Stiker `style="samping"` — meluncur cepat 0,18 dtk dari sisi TERDEKAT dengan target,
   overshoot tipis + blur gerak, keluar jatuh-putar (meniru stiker loading).
3. `kartu` opsi `rays=True` — sunburst merah gelap berputar 14 arah (meniru "SKORP MODE"),
   dan `exit="spin"` — keluar berputar mengecil + blur 0,35 dtk (meniru f756-760).
4. Efek `text` — teks besar hantaman dari atas + getar impact, keluar smear vertikal
   (meniru "PEGAL" f1554-1561 / "AKU PERGI").
5. `insert` opsi `caption="..."` — teks putih outline hitam kecil di bawah klip
   (meniru "suara ziplane" f775-809).

## Resep produksi untuk video berikutnya (copy gaya ini)
1. **Kepadatan**: minimal 10 intervensi layar penuh/split per 55 dtk; gameplay polos maks 4 dtk.
2. **Pola kill** (dipakai 5x di referensi):
   kilat(pre)+shake+punch+burst → stiker pop → banner kill asli terbaca → potong/whip keluar.
3. **Pola punchline teks**: zoom ke wajah → `text` slam 1,2 dtk → whip keluar → sisipan reaksi.
4. **Pola kartu MODE**: trigger dari momen frustasi (di-knock) → shatter merah → kartu
   rays dengan 1-2 item potongan → hold 1,2 dtk → spin-out → balik gameplay streak merah.
5. **Rotasi bahan** (semua `belum-pernah-dipakai` saat audit ini):
   - glitch: `klip/youtube-deskripsi/TV ErrorStand By Screen...`, `sound/error-glitch.mp3`
   - petir: `overlay/06-lightning-bolt.png`, `sound/thunder-sound-effect.mp3`
   - ledakan: `klip/explosion.mp4`, `overlay/01-cartoon-explosion-boom.png`
   - reaksi: `klip/cat-huh.mp4`(1x), `klip/cat-scream.mp4`, `klip/spongebob-terrified.mp4`,
     `klip/youtube-komentar/088-Monyet Bermain laptop...`, `klip/angry-birds-surprised.mp4`
   - SFX impact: `sound/slash-sword.mp3`, `sound/fast-swoosh.mp3`, `sound/capcut-explosion-sound.mp3`
6. **Bahan yang masih kurang** (tidak ada padanan di bahan/): potongan tangan tanpa latar
   (untuk kartu MODE), klip merpati, stick-figure senjata. Kalau pemilik punya, tambahkan;
   kalau tidak, ganti dengan gif/gif-indo + emblem.

## Catatan yang belum pasti
- Feed kill/knock dibaca dari banner asli game (beberapa nama sulit terbaca karena blur):
  "★ASDAR★", "@$Wawan+++ (UMP)", "AdamstRase (Skorp)", "gosong52485 (Skorp)",
  "GDayz ☠ VORTEXZZツ (Trogon)", "TURUK友 (FAMAS)", "Laine", "UDIN-BOKEP".
  Untuk render kita: nomor frame kill/knock WAJIB dari gameplay asli (aturan pemilik).
- Sayap nagа/monster bersayap 1535-1550 dan 940-955 kemungkinan model/event dalam game
  (bukan editan) — dipertahankan apa adanya saat memilih frame sumber.
- "hat cat" (f280-307) dan gorilla split-screen mungkin potongan klip pribadi kreator.
- Ticker bola "S. 1 TO 1 INT..." (f1496-1520) tidak diketahui konteks aslinya; fungsinya
  sekadar sisipan absurd — ganti dengan klip reaksi bermakna serupa.
- Deskripsi isi frame dibantu model vision pada lembar kontak seluruh 1725 frame;
  metrik (terang/merah/bars/shake/potong/onset audio) diukur langsung dari berkas.
