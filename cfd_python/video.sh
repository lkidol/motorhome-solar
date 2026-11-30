#!/usr/bin/env bash
# Pipeline completo do vídeo 3D do escoamento (qualitativo; o Cd de projeto é o do Fluent, ~0,365).
#   cfd_python/video.sh            # vídeo final: 300 quadros, 1920x1080, 30 fps (~45 min de simulação em 4 núcleos)
#   cfd_python/video.sh --teste    # grade grossa e 60 quadros, para conferir o pipeline
# Requisitos: Python com cfd_python/requirements.txt, Node com playwright, three em site/node_modules
# (npm ci --prefix site) e ffmpeg. Saída: cfd_python/resultados/escoamento_3d.mp4 (ou escoamento_3d_teste.mp4).
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; RAIZ="$(dirname "$AQUI")"
PY="${PYTHON:-python3}"; FPS=30
TESTE=""; SUF=""
if [[ "${1:-}" == "--teste" ]]; then TESTE="--teste"; SUF="_teste"; fi
VID="$AQUI/resultados/video"; REND="$VID/render"; MP4="$AQUI/resultados/escoamento_3d${SUF}.mp4"

[[ -d "$RAIZ/site/node_modules/three" || -n "${THREE_DIR:-}" ]] || npm ci --prefix "$RAIZ/site"

cd "$AQUI"                                   # video_sim.py importa lbm_aero do mesmo diretório
"$PY" video_sim.py $TESTE
"$PY" video_prep.py $TESTE
rm -rf "$REND"
node video_render.js "$REND"
ffmpeg -y -loglevel error -framerate "$FPS" -i "$REND/f%04d.png" \
       -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -movflags +faststart "$MP4"
echo "vídeo: $MP4"
