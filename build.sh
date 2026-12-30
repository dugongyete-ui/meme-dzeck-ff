#!/usr/bin/env bash
# Bikin video dari nol:   bash build.sh video/video-02
# Kalau lingkungan membatasi waktu per perintah, set BUDGET=240 dan jalankan berulang sampai selesai.
set -euo pipefail
cd "$(dirname "$0")"
V="${1:-video/video-02}"; NAME="$(basename "$V")"; B="${WORK:-$PWD/$V/build}"; export WORK="$B"
mkdir -p hasil "$B"
OUT="$(python3 engine/render.py "$V" --render --budget "${BUDGET:-100000}" | tee /dev/stderr)"
case "$OUT" in *SELESAI*) ;; *) echo "Render belum selesai: jalankan perintah yang sama lagi."; exit 0;; esac
python3 engine/audio.py "$V"
M="hasil/$NAME-1280x960.mp4"; C="hasil/$NAME-WA-12MB.mp4"
ffmpeg -v error -y -f concat -safe 0 -i "$B/list.txt" -i "$B/mix.wav" -map 0:v -map 1:a \
  -af "volume=1.0dB,alimiter=limit=0.91:level=false" -c:v libx264 -preset veryfast -crf 19 -maxrate 11M -bufsize 16M \
  -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "$M"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$M")
KB=$(python3 -c "print(int(11.6*8000/$DUR-132))")
ffmpeg -v error -y -i "$M" -vf scale=960:720:flags=lanczos -c:v libx264 -preset fast -b:v ${KB}k -maxrate $((KB*17/10))k -bufsize $((KB*3))k \
  -c:a aac -b:a 128k -movflags +faststart "$C"
echo "Selesai: $M dan $C"
