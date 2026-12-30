# Audit Referensi Edit Meme Free Fire

Sumber: video yang diunggah pengguna pada 2026-12-29, watermark TikTok `@bouff`.
Tujuan file ini: resep tetap agar edit berikutnya stabil dan konsisten, bukan sekadar meniru sekali.

## 1. Spesifikasi file referensi (terukur)

- Durasi total: **51,64 detik**
- Isi utama: sekitar **0–46,8 detik**
- Layar hitam: **46,83–47,73 detik**
- Outro TikTok: sekitar **47,7–51,6 detik** (tidak perlu ditiru)
- Resolusi: **576 × 768**
- Rasio file asli: **3:4 portrait, bukan 1:1**
- Frame rate: **30 fps**
- Video: H.264, sekitar 1,0 Mbps (sudah terkompresi; zoom terlihat pecah/blur dan itu bagian dari gaya meme-nya)
- Audio: AAC stereo 44,1 kHz, sekitar 128 kbps
- Audio aktif sampai sekitar **48,7 detik**, lalu senyap
- Level audio keseluruhan keras: mean sekitar **-12,8 dB**, peak **0 dB** (ada bagian yang mentok/clipping)

### Keputusan rasio untuk output kita

Catatan lama menyebut output 3:4 mengikuti referensi, tetapi keputusan terakhir pengguna: **output 4:3 (1280 × 960)**, rasio gameplay jangan diubah. File referensi v1 sendiri memang 3:4.

## 2. Pola besar editnya

Video ini bukan satu gameplay utuh. Isinya **5 encounter pendek** yang disambung jump cut:

1. **0,0–16,5 dtk** — musuh di dalam bangunan, lalu musuh kedua di tangga/luar trailer, berakhir Double Kill.
2. **16,5–25,5 dtk** — masuk rumah, musuh dekat di dalam ruangan, kill.
3. **25,5–32,0 dtk** — musuh muncul tiba-tiba di pintu/jendela, Quadra Kill.
4. **32,0–36,0 dtk** — musuh lain di dalam rumah, ditembak dari jarak menengah.
5. **36,0–46,8 dtk** — musuh lari di lapangan, dikejar, ditembak, meme penutup, lalu hitam.

Rumus tiap encounter hampir selalu sama:

> jalan/cari musuh (1–3 dtk) → lihat musuh → **punch-in zoom ke musuh** → **freeze + stiker meme 0,5–1,0 dtk** → balik normal → tembak → **zoom ke damage/kill** → jump cut encounter berikutnya

Yang membuat lucu bukan transisi mewah, melainkan **timing**: reaksi meme muncul tepat saat musuh terlihat aneh, kaget, kabur, atau mati dengan cara konyol.

## 3. Timeline per gerakan

Timestamp adalah perkiraan ±0,3 detik dari audit frame 2 fps + deteksi freeze/scene.

| Waktu | Gerakan/kejadian | Teknik edit |
|---|---|---|
| 0,0–0,9 | Karakter lari di samping bangunan | Normal 1×, HUD penuh |
| 0,9–1,8 | Musuh terlihat jauh di dalam ruangan | **Hard punch-in ±3–4×** ke musuh; freeze 1,23–1,83 |
| 1,8–2,6 | Insert foto tentara full-screen | Gambar random diam, freeze 2,10–2,57, pillarbox hitam |
| 2,6–3,8 | Balik ke musuh yang masih diam/aneh | Zoom musuh + stiker anjing bingung “?”; freeze 3,13–3,77 |
| 3,8–4,8 | Karakter menunggu di luar pintu | Normal 1×, jeda komedi |
| 4,8–5,6 | Musuh bergerak di dalam | Punch-in ekstrem ke badan musuh, blur, lingkaran merah hitmarker game ikut membesar |
| 5,6–7,0 | Wajah orang close-up random | Insert full-screen, lalu blur/dissolve balik ke gameplay sekitar 6,5–7,0 |
| 7,0–8,4 | Karakter masuk, naik/melihat musuh di luar jendela | Normal, kamera mengikuti karakter |
| 8,4–9,4 | Musuh di tangga/luar | Stiker “WELADALAH 😂” di bawah; freeze 8,40–9,37 |
| 9,4–10,8 | Karakter keluar dan mengejar ke trailer | Normal, gerakan lari + lompat |
| 10,8–13,6 | Tembak musuh jarak dekat | Zoom ±2,5–3,5× mengikuti musuh; angka damage 73/22/21 membesar; freeze singkat 13,37–13,63 |
| 13,6–16,5 | Gloo Wall, musuh kedua, Double Kill | Normal; banner kill dibiarkan terbaca; jump cut sesudahnya |
| 16,5–18,5 | Lari ke rumah berikutnya, masuk pintu | Normal 1× |
| 18,5–19,2 | Musuh membelakangi di dalam rumah | Zoom ringan + stiker “Apa Le...”; freeze 18,53–19,20 |
| 19,2–20,0 | Musuh berbalik jarak dekat | Stiker emoji “PEMUDA LUCU” muncul singkat di bawah |
| 20,0–24,5 | Duel di dalam ruangan, musuh muter-muter | Normal, kamera game yang bergerak; tidak banyak zoom agar kekacauan terbaca |
| 24,5–25,5 | Kill jarak dekat | Punch-in ke musuh/damage 26, banner kill, lalu jump cut |
| 25,5–27,6 | Pindah ruangan, musuh muncul di pintu | Normal lalu kamera cepat mengikuti |
| 27,6–28,6 | Kaget jarak sangat dekat | Zoom wajah/badan musuh + stiker “MENGKAGET”, lalu stiker kucing bengong; dua freeze berurutan |
| 28,6–30,0 | Tembak musuh | Normal/zoom sedang, damage 19/20 |
| 30,0–30,7 | Reaksi meme | Stiker “DONGO”; freeze 30,03–30,67 |
| 30,7–32,0 | Quadra Kill | Normal, banner kill jelas, jump cut |
| 32,0–33,2 | Lari masuk bangunan lain | Normal |
| 33,2–33,9 | Musuh terlihat di dalam | Zoom musuh + stiker “MANGSUT”; freeze 33,17–33,90 |
| 33,9–36,0 | Tembak musuh di ruangan | Zoom sedang ke musuh, lalu normal |
| 36,0–39,0 | Musuh lari jauh di lapangan | **Crop zoom mengikuti musuh** (tracking pan), HUD hilang, gambar pecah |
| 39,0–39,7 | Musuh masih lari | Stiker “APA?” muncul lalu fade-out |
| 39,7–42,0 | Musuh mendekat sambil lari | Tracking zoom dipertahankan, musuh dijaga dekat tengah frame |
| 42,0–43,0 | Tembak jarak dekat | Normal/zoom ringan, damage terlihat |
| 43,0–45,5 | Kejar musuh berikutnya | Normal, lari di lapangan |
| 45,5–46,8 | Damage besar + meme penutup | Zoom damage, stiker “MENGTOLOL”, lalu stiker anak kaget; freeze berurutan 45,6–47,6 |
| 46,8–47,7 | Hitam | Penutup keras, bukan fade panjang |
| 47,7–51,6 | Outro TikTok | Abaikan untuk edit kita |

## 4. Cara zoom-nya (inti gaya ini)

Zoom di referensi **bukan zoom halus ala sinematik**. Aturannya:

- **Normal 1×** untuk jalan, masuk ruangan, dan banner kill. HUD kompas/HP terlihat.
- **Punch-in keras (hard cut)** saat musuh pertama terlihat:
  - musuh jauh/kecil: crop sekitar **25–35% lebar frame** lalu upscale, hasil zoom terasa **3–4×**
  - duel jarak dekat: crop sekitar **35–45% lebar frame**, zoom **2,2–2,9×**
  - tidak ada animasi zoom masuk 0,5 detik; frame langsung membesar dalam 1 frame
- Titik crop selalu di **musuh**, bukan tengah layar. Musuh dijaga di tengah atau sedikit di atas tengah.
- Saat musuh bergerak dalam zoom, crop window **mengikuti musuh dengan pan kasar** dan sedikit terlambat/goyang. Jangan distabilkan terlalu mulus; goyangan kecil adalah bagian komedinya.
- Blur/pixel saat zoom **dibiarkan**. Jangan di-upscale AI sampai bersih, karena referensi memang sengaja terlihat pecah.
- Keluar zoom juga hard cut balik ke 1×, biasanya tepat sebelum tembakan/kill agar banner dan konteks terbaca.
- Freeze dipakai bersama stiker: gameplay berhenti **0,5–1,0 detik**, stiker muncul, lalu gerakan lanjut dari posisi yang sama.

Preset yang akan dipakai agar konsisten:

- `ZOOM_MUSUH_JAUH = crop 30% lebar, pusat di musuh, hard cut`
- `ZOOM_DUEL = crop 40% lebar, pusat di musuh/damage, hard cut`
- `ZOOM_TRACKING_LARI = crop 35% lebar, pan mengikuti musuh, shake ringan`
- `FREEZE_MEME = 0,6 detik standar; 0,9 detik untuk punchline besar`

## 5. Stiker/meme: kapan dipakai

Stiker hampir selalu berbentuk **kotak persegi**, lebar sekitar **38–45% canvas**, diletakkan **bawah-tengah agak ke kiri**, menutup sebagian HUD bawah. Muncul dengan pop/hard cut, jarang fade kecuali “APA?”.

Kategori yang dibutuhkan:

1. **Bingung** — anjing “?” saat musuh diam/aneh (3,1 dtk)
2. **Side-eye / tidak percaya** — “WELADALAH 😂” saat musuh terlihat di posisi konyol (8,4 dtk)
3. **Apa ini** — “Apa Le...” saat musuh membelakangi/tidak sadar (18,5 dtk)
4. **Ngeledek** — emoji grin “PEMUDA LUCU” sebelum duel dekat (19,5 dtk)
5. **Kaget** — “MENGKAGET” + kucing bengong saat musuh muncul tiba-tiba (27,7 dtk)
6. **Ejekan sesudah kena tembak** — “DONGO” (30,0 dtk)
7. **Reaksi datar** — “MANGSUT” (33,2 dtk)
8. **Tidak paham** — “APA?” saat musuh lari tidak jelas arahnya (39,0 dtk)
9. **Penutup** — “MENGTOLOL” lalu anak kaget (45,6 dtk)

Teks stiker: huruf kapital, font tebal mirip Impact/Arial Black, putih dengan outline hitam, di bagian bawah gambar stiker.

Catatan aset: kalau ingin stiker wajah/orang yang **persis sama**, pengguna perlu menyediakan file stikernya. Kalau tidak, kita buat versi setara dengan emoji/teks dan gambar meme lain agar tidak asal mengambil karya orang.

## 6. Insert random full-screen

Ada dua insert besar:

- Foto tentara diam sekitar **1,8–2,6 dtk**, dengan bar hitam kiri-kanan.
- Wajah orang close-up sekitar **5,6–6,5 dtk**, lalu blur/dissolve kembali ke game.

Fungsinya sebagai jeda absurd 0,5–0,9 detik sesudah melihat musuh. Untuk edit kita cukup siapkan **2–3 gambar/klip reaksi random**; jangan terlalu sering, maksimal 1–2 kali per video 45 detik.

## 7. Transisi

- **90% hard cut / jump cut.** Antar-encounter langsung pindah lokasi tanpa transisi.
- **Blur/dissolve 0,3–0,5 dtk** hanya sesudah insert wajah full-screen dan sesekali saat pindah adegan.
- **Freeze frame** adalah transisi komedi utama sebelum/selama stiker.
- **Hitam 0,9 dtk** di akhir sebelum outro.
- Tidak ada whip pan, glitch, light leak, atau transisi CapCut yang mencolok.

## 8. Audio

Bagian ini dilengkapi dari audit audio terpisah di bawah. Fakta terukur yang sudah pasti:

- Audio tidak pernah benar-benar senyap selama isi utama; jeda paling terasa sekitar **4 dtk** dan **7 dtk** (RMS per detik turun ke sekitar -27 dB dan -22 dB), bertepatan dengan jeda komedi/insert.
- Lonjakan keras bertepatan dengan tembakan, kill, dan punchline stiker, antara lain sekitar **5,1; 8,5–9,5; 18,9; 23,0; 28,2; 30,1; 33,2; 39,1; 42,2; 45,6–46,4 dtk**.
- Levelnya sangat keras dan beberapa peak mentok 0 dB. Untuk edit kita targetkan peak sekitar **-1 dB** agar tidak pecah di TikTok, sambil mempertahankan rasa “nendang”.

### Hasil dengar audio

Ya, audionya bisa dianalisis. Musik, bass boom, tembakan, dan perubahan volume terdeteksi kuat. Ucapan/meme voice tertutup musik dan efek yang sangat keras, jadi transkrip kata-katanya tidak cukup pasti untuk dijadikan lirik/dialog resmi.

**Lagu/musik latar**

- Musik elektronik/phonk-like berjalan hampir terus-menerus dari **0,0 sampai sekitar 48,0 detik**.
- Ciri utamanya: nada organ/keyboard ditahan panjang (jelas pada 0,9–2,9 dan 6,7–8,5 dtk), sub-bass dominan, hi-hat/beat elektronik cepat saat pertarungan.
- Tempo sekitar **160–165 BPM** (terasa half-time 80–82 BPM).
- Tidak ada nyanyian/rap yang jelas. **Judul dan artis tidak dapat dipastikan** dari audio ini, jadi tidak ditebak.
- Musik tidak berhenti total di tengah; volumenya diturunkan saat transisi/insert, lalu dinaikkan lagi saat boom/tembakan.

**Suara manusia / meme voice**

- Tidak ada dialog panjang atau voice-over narator.
- **5,1–6,7 dtk:** meme voice/teriakan terdistorsi paling menonjol, diakhiri bunyi mirip boing pada 6,24–6,80 dtk. Kata-katanya tidak cukup jelas untuk ditranskrip pasti.
- Teriakan/shout pendek tertutup tembakan sekitar 14,9–15,8 dtk.
- Sapuan meme voice/teriakan mono sekitar **3,0–3,45 dtk** dan **33,04–33,45 dtk** (yang kedua bersamaan insert “MANGSUT”).

**Sound effect tambahan yang terdeteksi**

| Waktu | Bunyi | Pasangan visual |
|---|---|---|
| 3,0–3,45 | Sapuan meme/teriakan naik-turun | Insert/stiker anjing “?” |
| 5,1–6,7 | Meme voice terdistorsi | Insert wajah close-up |
| 6,24–6,80 | Boing/pantulan kartun | Akhir insert wajah, blur balik ke game |
| 8,50–9,70 | Sub-bass boom panjang ±1 dtk | Stiker “WELADALAH” |
| 13,9–15,0 | Boom/ledakan di bawah tembakan | Duel trailer |
| 15,5–16,5 | Sirene/whistle naik (kemungkinan efek edit atau bunyi game yang diperkuat) | Menjelang Double Kill |
| 18,61–19,70 | Sub-bass boom besar | Stiker “PEMUDA LUCU” |
| 22,6–24,2 | Meow kucing dua kali, sekitar 23,0 dan 24,0 dtk | Duel dalam ruangan |
| 24,43–25,10 | Boom/benturan besar | Kill dalam ruangan |
| 27,9–29,9 | Sub-bass boom panjang | Stiker “MENGKAGET”/menjelang “DONGO” |
| 33,04–33,45 | Sapuan meme voice tajam | Insert “MANGSUT” |
| 39,05–40,30 | Sub-bass boom besar | Stiker “APA?” |
| 42,17–42,70 | Gonggongan anjing/bow-wow + benturan | Awal tembak musuh di lapangan |
| 45,5–47,5 | Sub-bass boom panjang terakhir | Stiker “MENGTOLOL”/anak kaget |
| 47,63 | Hentakan/cut final sangat keras | Layar hitam |
| 48,0–48,7 | Ding/chink seperti koin/notifikasi memudar | Awal outro |
| 48,83–akhir | Praktis hening | Outro TikTok tanpa musik/voice-over |

Boom-nya bukan vine boom klasik yang pendek; bentuknya **sub-bass drop/boom panjang 0,8–2,0 detik**, dominan frekuensi sangat rendah, dan selalu sinkron dengan freeze/stiker punchline. Tidak ditemukan bukti pasti bonk klasik atau record scratch.

**Pola volume**

- Bagian pelan/transisi: 3,5–5,0; 6,7–8,5; 17,0–18,5; 25,5–27,4; 32,0–33,0; 36,0–38,9 dtk. Paling pelan sekitar 4,0–4,5 dtk, tetapi bukan hening total.
- Boom/drop utama: **8,50; 18,61; 27,90; 39,05; 45,50; 47,63 dtk**.
- Bagian pertarungan keras: 10,5–16,7; 19,7–25,5; 27,5–36,0; 42,2–48,0 dtk.
- Tembakan, hit/benturan, dan langkah yang sinkron dengan damage/kill adalah audio gameplay asli. Musik, boom stiker, meme voice, boing, meow, gonggongan, sapuan teriakan, dan ding penutup adalah tambahan edit.

**Resep audio tetap:** musik elektronik/phonk-like 160–165 BPM berjalan terus dan di-ducking saat transisi; tembakan gameplay dibiarkan menonjol; setiap freeze/stiker diberi sub-bass boom mono 0,8–2,0 detik; sisipkan meme voice/meow/gonggongan/boing hanya 1 kali per encounter; tutup dengan hentakan keras + ding singkat lalu hening. Peak akhir kita targetkan sekitar -1 dB, tidak sementok referensi.

## 9. Mentahan yang dibutuhkan dari pengguna

### Wajib

1. **Gameplay mentah 4–6 encounter**, masing-masing 10–20 detik:
   - 2–3 detik sebelum musuh terlihat
   - momen musuh terlihat/kaget/kabur
   - tembakan sampai kill banner
   - 1 detik sesudah kill
2. Rekaman **resolusi tertinggi yang tersedia**, jangan di-crop dan jangan diberi watermark dulu.
3. HUD tetap menyala (kompas, HP, damage, banner kill justru penting).
4. Suara game menyala, terutama tembakan dan hitmarker.
5. Sebutkan encounter mana yang paling lucu menurut pengguna, kalau ada.

### Sangat membantu

- File stiker meme yang ingin dipakai persis.
- 2–3 gambar/klip reaksi random untuk insert full-screen.
- Nama yang ingin ditampilkan sebagai watermark sendiri (pengganti `@bouff`), atau tanpa watermark.

### Tidak perlu disediakan

- Transisi, zoom, freeze, teks stiker, dan penyusunan timing: itu dikerjakan saat edit.
- Lagu persis referensi tidak wajib; lebih aman memakai audio yang memang boleh dipakai pengguna di platform tujuan.

## 10. Resep produksi tetap

- Canvas master: 1280 × 960 (4:3), mengikuti gameplay. (Referensi v1 aslinya 3:4.)
- 30 fps, H.264, audio AAC 48 kHz.
- Durasi target: 40–50 detik, 4–5 encounter.
- Setiap encounter: normal → punch zoom → freeze+stiker → normal → tembak → zoom damage/kill → jump cut.
- Stiker: lebar 42% canvas, posisi bawah-tengah, durasi standar 0,6 detik.
- Insert random: maksimal 2, masing-masing 0,5–0,9 detik.
- Transisi: hard cut; blur/dissolve hanya untuk insert full-screen.
- Audio: suara game tetap terdengar; SFX meme menonjol di punchline; peak akhir sekitar -1 dB.
- Jangan meniru watermark/outro TikTok `@bouff`; pakai identitas pengguna sendiri atau tanpa watermark.
