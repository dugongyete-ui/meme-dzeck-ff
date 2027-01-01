#!/usr/bin/env bash
# Cek loudness hasil render: rata-rata (LUFS) dan puncak sejati (dBTP).
# Target build.sh: rata-rata -14 LUFS, puncak -1 dBTP.   pakai: bash tools/cek_loudness.sh hasil/video-XX-1280x960.mp4
F="${1:?pakai: bash tools/cek_loudness.sh <file.mp4>}"
ffmpeg -hide_banner -nostats -i "$F" -af ebur128=peak=true -f null - 2>&1 | sed -n '/Summary:/,$p' | grep -E "I:|LRA:|Peak:"
