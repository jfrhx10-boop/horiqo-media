#!/bin/bash
# Prepara el motor de vídeos de horiqo en una sesión nueva.
set -e
M=$(cd "$(dirname "$0")" && pwd)
mkdir -p /home/claude/videos /home/claude/horiqo-logo /usr/share/fonts/opentype/inter 2>/dev/null || sudo mkdir -p /usr/share/fonts/opentype/inter
cp -r "$M"/*.py "$M"/people "$M"/cut "$M"/audio "$M"/sfx /home/claude/videos/
cp "$M"/icon.svg /home/claude/horiqo-logo/
cp "$M"/fonts/*.otf /usr/share/fonts/opentype/inter/ 2>/dev/null || sudo cp "$M"/fonts/*.otf /usr/share/fonts/opentype/inter/
mkdir -p /home/claude/videos/npm && cp "$M"/package.json /home/claude/videos/npm/ && (cd /home/claude/videos/npm && npm install --silent)
pip install --break-system-packages -q pillow numpy cairosvg rembg onnxruntime 2>/dev/null || true
mkdir -p /home/claude/videos/{out,final,stills,covers4}
echo "Motor listo en /home/claude/videos"
