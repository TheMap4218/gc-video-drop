#!/bin/bash
# one-shot: deps, upscale, render.  usage: bash tools/render.sh [out.mp4]
set -e; cd "$(dirname "$0")/.."
OUT=${1:-renders/reel.mp4}
command -v ffmpeg >/dev/null || (sudo dnf install -y ffmpeg >/dev/null 2>&1 || sudo apt-get install -y ffmpeg >/dev/null 2>&1 || true)
if ls tools/art/*.jpg >/dev/null 2>&1; then
  pip3 install -q --break-system-packages torch torchvision --index-url https://download.pytorch.org/whl/cpu; pip3 install -q --break-system-packages spandrel pillow numpy
  python3 tools/upscale_assets.py && mkdir -p tools/art_done && mv tools/art/*.jpg tools/art_done/
fi
HYPERFRAMES_NO_TELEMETRY=1 npx --yes hyperframes@0.10.4 render . --fps 24 -o "$OUT"
echo RENDERED "$OUT"
