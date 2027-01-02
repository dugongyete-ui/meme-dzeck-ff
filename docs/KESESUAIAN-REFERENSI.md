# Kesesuaian dengan video referensi (audit ulang 2026-01-02)

Sumber yang dibedah: `referensi/referensi-v1-bouff.mp4` (51,6 dtk, 45 shot, ~61 BPM) dan
`referensi/referensi-v2-duo-brakatak.mp4` (63,3 dtk, 37 shot, ~117 BPM), ditambah audit pemilik
(`AUDIT-REFERENSI-V2..V5.md`, `KATALOG-EFEK-REFERENSI.md`, `ANALISIS-ANIMASI.md` dari 27 video).
Alat: `tools/shot_list.py` (daftar shot + BPM) dan lembar kontak per frame.

Kolom "Sejak": `lama` = sudah ada sebelumnya, `2027-01-01` / `2027-01-02` = ditambahkan pada tanggal itu.

| Teknik di referensi (contoh frame) | Cara di engine | Sejak |
|---|---|---|
| Judul: pudar dari putih, teks naik dari bawah, stiker di sisi, panah merah, inset foto (v2 f0-61) | adegan `title` + `items` + `overlay/09-red-arrow` | lama |
| Bilah hitam atas-bawah saat judul (video 22) | efek `bars` di judul (`judul_bars`) | 2027-01-02 |
| Adegan "loading": latar gelap, caption, gambar masuk bergantian dari samping, kartu naik (v2 f184-255) | adegan `loading` (`loading` di gaya.json) | 2027-01-02 |
| Hitam jeda lalu masuk kilat + zoom blur (v2 f106-112) | `black` + `tin` flash/zoom | lama |
| Split-screen: gameplay atas + meme bawah + caption (v5 f120-263) | adegan `split`, dipakai otomatis di adegan pertama (`split_awal`) | 2027-01-02 |
| Insert reaksi melebur: dissolve, potong keras, dorong dari bawah, wash putih, pixel dissolve, mozaik, glitch, sobekan (v2, v5) | `xin` dissolve/push/wash/mosaic/glitch/shatter | lama |
| Kill: buram gerak makin kuat lalu ledakan terang (v2 f290-316) | flash `pre` + zoom blur + `flash` | lama |
| Kena hit: kilat putih-merah muda + zoom sentak + merah luntur (v2 f394-404) | `red` + `punch` | lama |
| Knock: merah pekat lebih lama + kamera jatuh (v2 f422-470, v5) | `red` + `jatuh` (`kamera_jatuh`) | jatuh: 2027-01-02 |
| Whip antar arah 1-2 frame (v2 f1382) | `tin` whip | lama |
| Sorot: layar gelap, lingkaran terang mengikuti subjek (v2 f1202-1277) | efek `spot` | lama |
| Meleyot: tepi bergelombang, mengecil, lalu dissolve (v2 f1478-1508) | `tout` wave | lama |
| Zoom musuh: kilat lalu zoom (v2 f1632) | `tin` flash/zoom + `punch` | lama |
| Lingkaran + panah merah + kotak perbesaran ke musuh (v2 f1632, v5 f750-805) | efek `circle`; posisi musuh dicari otomatis (`tunjuk_otomatis`, `engine/musuh.py`) | otomatis: 2027-01-01 |
| Label teks kecil "1." "2." "enemy:" (v5 f438-474, f934-963) | efek `text` dengan `x`,`y` | lama |
| Panel tim di-zoom saat knock (v5 f1031-1107) | `punch` dengan `x`,`y` | lama |
| Stiker masuk: melar (v2 f864), lempar-putar (f1170), naik-ayun (f540), dari samping (f186) | `anim.py`: melar, lempar, naik, geser | lama |
| Stiker masuk ala item pop-up berputar dari kanan + kilat (v2 f1540-1582) | `anim.py`: `koin` | 2027-01-02 |
| Stiker diam/getar halus, keluar 1-2 frame (626 kejadian) | `anim.py` (`getar`, `potong`) | 2027-01-01 |
| Stiker potongan tanpa latar + garis putih (chibi v5) | `stiker_potong`, `stiker_outline` (latar polos dibuang) | 2027-01-02 |
| GIF bergerak sebagai stiker | `media()` membaca semua frame GIF | lama |
| Penghitung kill/knock di pojok (video 13, 16, 23) | pernah dibuat, dihapus atas permintaan pemilik (2027-01-02) | - |
| Combo 2X / 3X (ref 23) | teks combo di kedua direktur | sutradara: 2027-01-02 |
| Bingkai HUD bertema (video 22) | efek `bingkai` (`bingkai`, nonaktif default) | 2027-01-02 |
| Reaksi wajah kecil di atas gameplay (ref 20) | `kamera_reaksi` | lama |
| Potongan mengikuti ketukan musik; bunyi di tiap perubahan gambar | `engine/beat.py` + sound per momen | 2027-01-01 |
| Overlay ledakan/api/kilat/konfeti di momen besar; bintang pusing/asap/tinta di knock | pool `efek` besar & kecil (`efek_overlay`, `efek_kecil`) | 2027-01-01/02 |
| Subtitle / caption kata per kata | `per_kata` | 2027-01-01 |
| Volume rata antar video | loudness otomatis -14 LUFS di `build.sh` | 2027-01-01 |
| Filter warna | `FILTERS` (nonaktif default: warna gameplay asli) | 2027-01-01 |

## Yang tidak bisa disamakan dari bahan yang ada
- Aset milik pembuat referensi: lobby joget duo, kartu loading asli, profil TikTok, klip anime/SpongeBob/joget.
- GIF stiker yang isinya benar-benar bergerak tanpa kotak (bahan GIF kita kecil dan berbingkai).
- Intro nama pemain (video 05): dilarang aturan pemilik ("tanpa label nama pemain di awal").
- Lelucon yang dibuat khusus untuk satu kejadian (perlu orang).
