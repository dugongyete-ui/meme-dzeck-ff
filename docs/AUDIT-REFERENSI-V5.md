# Audit referensi v5 ("TRIO APANIH")

Berkas: `referensi/referensi-v5-trio-apanih.mp4` (unggahan pemilik 2026-12-31).
762x576 (4:3), 30 fps, 57,1 dtk, 1712 frame. Mean -11,1 dB, peak 0 dB.
Audit per frame: `tools/audit_frame.py` -> 1712 baris frames.csv, 550 event
terdeteksi (potong/kilat/merah/hitam/goyang/onset suara), 115 lembar kontak.
Semua nomor frame di bawah dari pengukuran itu + isi visual per detik.

## Resep utama (kenapa smooth banget)
1. **Mentahan keluar-masuk pakai crossfade/dissolve**, bukan potong kasar:
   insert anime/meme melebur ke gameplay (f253-263, f605-646, f1394-1427
   wash putih, f1544-1595 pixel dissolve). Mata tidak kaget, tempo tetap cepat.
2. **Split-screen meme**: separuh bawah layar = klip meme + caption kecil
   ("*sedang menyepam", f120-263), gameplay tetap jalan di atasnya.
3. **Inset foto + panah merah melengkung** menunjuk subjek (judul f0-76,
   f750-805, f1434-1515 lingkaran+panah ke musuh/objek).
4. **Stiker chibi/anime outline putih** besar di judul dan punchline,
   pop masuk, tinggal 1-3 dtk, keluar fade.
5. **Label teks kecil kontekstual**: "1." "2." di atas musuh (f438-474),
   "enemy:" (f934-963), caption meme, nama trio di judul.
6. **Panel tim di-zoom** saat knock (f1031-1107) + stiker teks di atasnya.
7. **Merah rage penuh** saat knock/kalah (f506-558 puncak 96, f1656-1664
   puncak 98), masuk seketika luntur ~10 frame.
8. **Kilat putih** di masuk adegan/kill (f91-93, f410, f438, f805-810,
   f1116-1121) selalu bareng onset suara.
9. **Bunyi di tiap perubahan gambar besar**: onset RMS di hampir semua
   potongan/kilat/insert (550 event, suara naik puluhan kali).
10. Intervensi rapat seperti v4 (insert/overlay tiap ~3-4 dtk) tapi
    transisinya dissolve sehingga terasa halus, bukan dipaksakan.

## Alur waktu ringkas (detik)
- 0-2,6 judul TRIO APANIH + 3 chibi + inset mobil panah merah, fade dari putih
- 2,6-3,0 hitam jeda (f77-90)
- 3,0-8,8 terjun + split-screen "*sedang menyepam" + spam quick-chat
- 8,8-14,6 fight rumah/gloo, merah hit, kilat kill, emblem knock
- 14,6-18,6 label musuh 1./2., knock, merah rage + insert wajah merah
- 18,6-27,0 fight + insert anime crossfade, inset foto panah ke teman
- 27,0-34,0 gudang, lingkaran merah musuh, insert "enemy:", sayap naga, knock
- 34,0-42,4 panel tim zoom, stiker teks, revive di gloo, ledakan insert
- 42,4-50,5 scope, insert anime bingung wash, lingkaran+panah objek terbang
- 50,5-57,1 insert reaksi, pixel dissolve, lari, knock akhir merah rage

## Pemetaan ke engine (config, bukan hardcode)
| Momen v5 | Config |
|---|---|
| Judul chibi + inset panah | title + items stiker samping + overlay panah |
| Split-screen meme + caption | type="split" frac=.4-.5 + caption |
| Insert crossfade | insert xin="dissolve" (utama), glitch/mosaic sesekali |
| Inset foto + panah / lingkaran musuh | stiker over + overlay 09-red-arrow / 10-red-circle, efek circle |
| Label 1./2./enemy: | efek text kecil dur singkat |
| Panel tim zoom | punch zoom ke panel + stiker teks |
| Merah rage knock | red a=.9 tau pendek + shake |
| Kilat kill + bunyi | flash + sound tepat di frame kill |

Gaya v5 digabung ke library (docs/GAYA-GABUNGAN.md), bukan menggantikan
v1-v4. Config memilih campuran sesuai gameplay.
