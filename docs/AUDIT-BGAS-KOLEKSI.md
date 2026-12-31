# Audit koleksi @inimah.bgas (23 video gameplay FF)

Diunduh 2026-12-31 dari profil TikTok @inimah.bgas via ssstik (tanpa
watermark), hanya konten gameplay Free Fire: 23 dari 59 video profil.
File lokal `referensi/bgas/01.mp4`..`23.mp4`, semua 762x576 30 fps,
durasi 6,6-70,1 dtk (mayoritas 46-61 dtk). Tiap video diaudit per frame
dengan tools/audit_frame.py (frames.csv + events.txt per video).

## Pola konsisten di 23 video (gaya bgas)
- Judul besar 2 baris + stiker chibi/inset foto panah merah, fade dari
  putih, hitam jeda singkat, masuk gameplay kilat.
- Intervensi rapat: potongan/ganti besar terdeteksi 17-135 per video,
  kilat terang 12-40, onset suara 12-81 — bunyi di tiap perubahan besar.
- Merah sangat sering (68-944 frame terdeteksi per video): hit, knock,
  rage, kartu merah. Masuk seketika, luntur halus.
- Mentahan keluar-masuk dissolve/crossfade di atas gameplay bergerak,
  split-screen meme + caption, inset + panah/lingkaran merah, label
  kecil kontekstual, panel tim zoom, stiker chibi outline putih.
- Durasi target ~50-60 dtk; video pendek (6-11 dtk) = satu momen saja
  tanpa struktur judul lengkap.
- Ini sumber gaya v2 (duo brakatak), v4 (SKORP MODE), v5 (TRIO APANIH):
  ketiganya satu keluarga gaya bgas, beda kepadatan dan transisi.

## Statistik per video (potong/terang/merah-frame/suara-naik)
01 86/27/331/68 · 02 100/22/299/27 · 03 56/32/447/21 · 04 61/40/219/57
05 135/34/419/43 · 06 46/20/155/12 · 07 49/13/184/62 · 08 91/25/191/23
09 76/29/334/19 · 10 49/17/140/21 · 11 100/14/366/30 · 12 79/23/452/46
13 98/32/550/64 · 14 0/0/130/9 · 15 59/25/305/81 · 16 17/20/944/18
17 1/0/48/3 · 18 32/15/162/19 · 19 0/0/0/0 · 20 108/12/95/44
21 33/21/68/14 · 22 24/21/95/12 · 23 48/17/159/29

Catatan: angka merah = frame di atas ambang, bukan jumlah kejadian.
Video 14/17/19 pendek satu momen. Detail per frame ada di hasil
audit_frame tiap video; audit mendalam per gaya tetap di
AUDIT-REFERENSI-V2/V4/V5.
