# Analisis animasi referensi (diukur per frame, 27 video, 22,6 menit)

Alat: `python3 tools/ukur_animasi.py referensi/bgas/*.mp4 referensi/referensi-v*.mp4` -> `data/animasi_referensi.json`.
Berbeda dari `ANALISIS-EFEK.md` (frekuensi efek), dokumen ini mengukur **parameter** animasi:
berapa lama, tipe apa, seberapa besar. Sumber: 23 video bgas + v1/v2/v3/v5. 626 kejadian stiker.
Deteksi otomatis bisa salah (gerak kamera game, teks HUD). Pakai sebagai rentang, bukan angka pasti.

## Hasil ukur vs engine sebelumnya
| Hal | Referensi (terukur) | Engine sebelum | Yang diubah |
|---|---|---|---|
| Stiker muncul | 26/menit (tiap ~2,3 dtk) | paling rapat tiap 6 dtk | `stiker_jarak` 6,0 -> 2,4 |
| Lama masuk stiker | median **4 frame** (0,13 dtk); p95 6 | 0,32 dtk (10 frame) | `LAMA_MASUK` 0,32 -> 0,14 |
| Tipe masuk | **95% skala** (pop/melar/naik/jatuh), 5% pudar | wajib `pop` | bobot: pop 70, melar 10, naik 8, jatuh 7, balik 5 |
| Lama keluar stiker | **1-2 frame**; pudar hanya 4% | 0,26 dtk, sering pudar | `LAMA_KELUAR` 0,26 -> 0,10 + keluar `potong` |
| Tipe keluar | potong 40%, kecil 34%, geser/jatuh/putar masing-masing ~8% | kecil/pudar/jatuh sama besar | bobot mengikuti ukuran |
| Getar saat diam | **>=50% stiker diam total**; p75 12 px; p90 30 px | semua bergoyang 8 px terus | `getar` per stiker: 0 (50%), 6 (30%), 12 (15%), 20 (5%) px |
| Lebar stiker | median 248 px dari 1280 (p25 164, p75 368) | 190-240 (sutradara) / 300-400 (otomatis) | dipertahankan 190-240 |
| Bekukan | 8/menit; median **12 frame** (0,4 dtk); p95 37 | hanya sebelum wipe, 0,8 dtk | jenis wipe/multi/kill, 0,45 dtk, jarak min 4 dtk |
| Gepeng (bilah hitam) | 1,2/menit; median 14 frame (0,47 dtk) | tidak dipakai direktur otomatis | `ekstra`: squash acak per momen knock/kill |
| Kilat putih | 7,6/menit; meluruh median 11 frame | hanya momen besar | `ekstra`: flash a=.45 acak |
| Guncang | 8/menit (ANALISIS-EFEK); amplitudo p50 6 px, p90 27 px | hanya wipe/sakit/mati | `goyang.jenis` + multi, kill |

## Kenapa hasil sebelumnya terasa "itu-itu saja"
Bukan hardcode di kode, tapi dua hal:
1. **Pool bahan kecil buatan tangan.** `data/mood.json` hanya memasukkan 41 dari 248 stiker, 22 dari 112 klip,
   dan ~20 dari 1845 sound. Sisanya tidak pernah bisa terpilih.
2. **Direktur otomatis memakai sebagian kecil kemampuan engine.** Semua stiker wajib `pop`, hanya 3 jenis keluar,
   freeze hanya sebelum wipe, gepeng/kilat tidak dipakai, dan timing animasi 2,5x lebih lambat dari referensi.

## Yang diubah (2027-01-01)
- `tools/buat_pool.py` -> `data/pool.json`: pool besar dari label yang sudah ada.
  Stiker per momen 19-128 (label_visual: kaget/kill/menang/ketawa/sakit/mati/netral; "blokir" dilewati),
  sound per peran 16-170 (label momen manifest), klip reaksi 54-90 (kata kunci nama file).
- `engine/otomatis.py`: `Gilir` mengutamakan bahan yang belum pernah dipakai di video lain
  (`data/terpakai.json`, dicatat otomatis oleh `build.sh` lewat `otomatis.catat`).
- `engine/anim.py`: timing masuk/keluar mengikuti ukuran; getar jadi parameter per stiker (default 0 = diam);
  tambah keluar `potong`.
- `engine/sutradara.py` + `data/gaya.json`: bobot animasi terukur (`gaya.animasi`), freeze lebih sering & lebih pendek,
  satu efek tambahan acak per momen knock/kill (`gaya.ekstra`: squash/flash/punch/putar), semua sound dari pool besar.

## Yang belum bisa
- Deteksi otomatis stiker bisa ikut membaca banner/teks HUD sebagai "stiker".
- Lama tahan stiker sulit diukur otomatis (GIF bergerak & potongan adegan); dipakai rentang 1,2-1,7 dtk dari audit mata.
- Efek CanCut yang belum ada: cut-to-beat otomatis, filter warna duotone, subtitle kata per kata (lihat FITUR-CANCUT.md).
