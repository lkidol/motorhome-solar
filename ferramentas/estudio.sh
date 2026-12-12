#!/usr/bin/env bash
# Requer o site em localhost:3000, Chromium, Playwright, g++, Embree 4 e FFmpeg.
set -eo pipefail
cd "$(dirname "$0")/../site"
tmp=$(mktemp -d)
trap 'rm -f "$tmp/estudio" "$tmp/cena.bin"; rmdir "$tmp"' EXIT
if [ -z "$CENA" ]; then
  CENA="$tmp/cena.bin"
  python3 ../ferramentas/cena.py "$CENA"
fi
g++ -std=c++17 -O3 -ffast-math -march=native -fopenmp ../ferramentas/estudio.cpp -l:libembree4.so.4 -o "$tmp/estudio"
"$tmp/estudio" "$CENA" 2304 0 240 | ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s 2304x1296 -r 24 -i - \
  -vf 'scale=1600:900:flags=lanczos' -an -c:v libx264 -pix_fmt yuv420p -preset fast -crf 17 -movflags +faststart video/estudio.mp4
ffmpeg -y -v error -i video/estudio.mp4 -vf 'crop=1320:900:140*(1-between(n\,42\,69)+between(n\,129\,155)):0,scale=1056:720' \
  -an -c:v libx264 -crf 19 -movflags +faststart video/estudio-m.mp4
ffmpeg -y -v error -i video/estudio.mp4 -frames:v 1 -quality 90 video/estudio.webp
