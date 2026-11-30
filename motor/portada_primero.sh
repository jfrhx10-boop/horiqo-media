#!/bin/bash
# uso: portada_primero.sh video.mp4 portada.jpg salida.mp4
set -e
V="$1"; P="$2"; O="$3"
SR=$(ffprobe -v error -select_streams a:0 -show_entries stream=sample_rate -of csv=p=0 "$V")
CH=$(ffprobe -v error -select_streams a:0 -show_entries stream=channels -of csv=p=0 "$V")
CL=$([ "$CH" = "1" ] && echo mono || echo stereo)
T=$(mktemp -d)
# 3 fotogramas (0,1 s) con la portada + silencio
ffmpeg -v error -y -loop 1 -framerate 30 -i "$P" -f lavfi -i anullsrc=r=$SR:cl=$CL -t 0.1 \
  -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,format=yuv420p" \
  -c:v libx264 -crf 18 -preset veryfast -r 30 -c:a aac -ar $SR -ac $CH "$T/a.mp4"
ffmpeg -v error -y -i "$T/a.mp4" -i "$V" -filter_complex "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -r 30 -c:a aac -ar $SR -movflags +faststart "$T/o.mp4"
mv "$T/o.mp4" "$O"; rm -rf "$T"
