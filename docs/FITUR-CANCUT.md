# Fitur CanCut (thumanggors/cancut) — diambil 2026-12-31

Editor GUI Windows/Android (Rust egui+wgpu), tidak bisa jalan di Linux
headless kita. Yang diambil: daftar fiturnya sebagai referensi library.
Sumber: README + source src/ (clone depth 1).

## Klaim README
120 efek, 118 filter, 106 transisi; multi-track timeline, speed curve,
keyframe, object tracking, text-based editing; color wheels/HSL/curves/
LUT .cube; subtitle speech-to-text lokal 52 gaya; background removal,
face retouch, auto-reframe; 72 musik + 71 SFX bawaan; AI agent panel;
export 480p-8K H.264/HEVC.

## Dari source
- Perintah AI agent (commands.rs): add_clip, add_text, add_subtitles,
  auto_subtitle, auto_color, match_color, cut_to_beat, add_beats,
  close_gaps, arrange_clips, group_clips, merge_clips, background_blur,
  add_adjustment, anim_in.
- Filter warna (look.rs, 54+ resep): film_hangat, film_dingin, bioskop,
  duo_* (duotone), delapan_puluhan, disposable, inframerah, koran_lama,
  emas_hitam, dll — resep luma/mix sederhana, bisa ditiru ffmpeg eq/
  colorbalance/hue.
- Panel UI: Efek, Filter, Transisi, Stiker, Overlay, Teks, Subtitle,
  Musik, Efek suara, Layar bagi (split), Ketukan (beat), Edit lewat teks,
  Hapus latar, Rias wajah.
- Modul: matte (background removal), wajah/rupa (face), takarir
  (subtitle), tts, translate, musik/sound, analysis (beat/scene).

## Pemetaan ke engine kita
Sudah punya: timeline config, speed ramp, keyframe-ish (pts), split,
stiker/GIF/klip slot, teks hantaman, caption, flash/shake/squash/punch,
dissolve/mosaic/shatter, beat blur, deteksi kill, audit frame.
Belum punya / bisa ditambah dari CanCut:
1. cut_to_beat otomatis (potong mengikuti ketukan musik).
2. Resep filter warna duotone/film sebagai opsi config.
3. Background removal stiker (putih -> transparan) ala matte.
4. Auto color/match color antar adegan.
5. Subtitle gaya kata per kata (takarir) untuk caption.
Prioritas meme FF: 3, 1, 2.

## Update 2026-01-01: yang sudah ditambahkan
1. cut_to_beat otomatis: `engine/beat.py` mendeteksi tempo musik (BPM + titik ketukan); ujung adegan judul/jeda/
   klip reaksi/kartu/foto diajakan ke ketukan terdekat (`potong_ikuti_ketukan` di data/gaya.json).
2. Resep filter warna: `FILTERS` di engine/render.py - hangat, dingin, bioskop, duo_ungu, duo_hijau, delapan_puluhan,
   disposable, inframerah, koran_lama, emas_hitam. Dipilih acak tiap video (`filter_warna` di data/gaya.json),
   atau dipaksa dari config: `buat(..., filter="bioskop")`.
5. Subtitle kata per kata: teks momen & caption klip muncul kata demi kata (`caption_per_kata`, `teks_per_kata`
   di data/gaya.json; opsi `per_kata=True` pada efek text dan adegan insert).
Masih belum ada: 4 (auto color antar adegan).
3. Background removal stiker (2026-01-02): latar polos stiker dibuang saat dimuat (`potong_latar` di
   engine/render.py, sakelar `stiker_potong`), plus garis putih di pinggir potongan (`stiker_outline`).
