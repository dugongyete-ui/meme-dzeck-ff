#!/usr/bin/env bash
# bash build.sh video/video-09
# Aman diulang: tahap yang sudah jadi dilewati. Ada batas waktu? BUDGET=200 bash build.sh ... sampai "Selesai".
set -euo pipefail
cd "$(dirname "$0")"
V="${1:?pakai: bash build.sh video/<nama>}"; NAME="$(basename "$V")"; B="$PWD/$V/build"; export WORK="$B"
mkdir -p hasil "$B"
STAMP="$(cat "$V/config.py" $(ls "$V/momen.json" 2>/dev/null) engine/*.py data/*.json | md5sum | cut -c1-12)"
if [ "$(cat "$B/stamp" 2>/dev/null)" != "$STAMP" ]; then rm -rf "$B"; mkdir -p "$B"; echo "$STAMP" > "$B/stamp"; rm -f "hasil/$NAME"-*; fi
M="hasil/$NAME-1280x960.mp4"; C="hasil/$NAME-WA-12MB.mp4"
if [ ! -f "$M" ]; then
  OUT="$(python3 engine/render.py "$V" --render --budget "${BUDGET:-100000}" | tee /dev/stderr)"
  case "$OUT" in *SELESAI*) ;; *) echo "Belum selesai, jalankan lagi."; exit 0;; esac
  python3 engine/audio.py "$V"
  # Loudness otomatis, 2 langkah: (1) ukur rata-rata & puncak mix.wav, (2) dinormalisasi linear saat mux.
  # Target: rata-rata -14 LUFS, puncak -1 dBTP (tidak kliping). Cek hasil: bash tools/cek_loudness.sh hasil/<file>.mp4
  LN="I=-14:TP=-1:LRA=11"
  read -r MI MTP MLRA MTH OFF < <(ffmpeg -hide_banner -nostats -i "$B/mix.wav" -af "loudnorm=$LN:print_format=json" -f null - 2>&1 \
    | sed -n '/^{/,/^}/p' | python3 -c 'import json,sys; j=json.load(sys.stdin); print(j["input_i"], j["input_tp"], j["input_lra"], j["input_thresh"], j["target_offset"])')
  echo "loudness mix: $MI LUFS, puncak $MTP dBTP -> dinormalisasi ke -14 LUFS / -1 dBTP"
  ffmpeg -v error -y -f concat -safe 0 -i "$B/list.txt" -i "$B/mix.wav" -map 0:v -map 1:a \
    -af "loudnorm=$LN:measured_I=$MI:measured_TP=$MTP:measured_LRA=$MLRA:measured_thresh=$MTH:offset=$OFF:linear=true" \
    -c:v libx264 -preset veryfast -crf 19 -maxrate 11M -bufsize 16M \
    -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "$B/m.mp4"
  mv "$B/m.mp4" "$M"
  bash tools/cek_loudness.sh "$M"
  [ -n "${BUDGET:-}" ] && { echo "Master jadi. Jalankan sekali lagi untuk versi WA."; exit 0; }
fi
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$M")
KB=$(python3 -c "print(int(11.4*8000/$DUR-132))")
ffmpeg -v error -y -i "$M" -vf scale=960:720 -c:v libx264 -preset veryfast -b:v ${KB}k -maxrate $((KB*17/10))k -bufsize $((KB*3))k \
  -c:a aac -b:a 128k -movflags +faststart "$B/wa.mp4"
mv "$B/wa.mp4" "$C"
python3 tools/qa.py "$V"                                  # QA otomatis: angka gaya vs referensi + ketentuan (peringatan saja)
python3 -c "import sys; sys.path.insert(0,'engine'); import otomatis; otomatis.catat('$V')"
echo "Selesai: $M dan $C"
