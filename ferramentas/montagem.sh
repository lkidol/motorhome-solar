#!/usr/bin/env bash
set -eo pipefail
cd "$(dirname "$0")/../site"
tmp=$(mktemp -d)
trap 'rm -f "$tmp/render" "$tmp/nomade.mp4"; rmdir "$tmp"' EXIT
g++ -std=c++17 -O3 -ffast-math ../ferramentas/montagem.cpp -o "$tmp/render"
"$tmp/render" | ffmpeg -v error -f rawvideo -s 1600x900 -pix_fmt rgb24 -r 30 -i - \
  -an -c:v libx264 -pix_fmt yuv420p -crf 21 -preset fast -movflags +faststart "$tmp/nomade.mp4"
mv "$tmp/nomade.mp4" video/nomade.mp4
ffmpeg -y -v error -i video/nomade.mp4 -vf scale=1024:576 -an -c:v libx264 \
  -crf 21 -preset fast -movflags +faststart video/nomade-m.mp4
