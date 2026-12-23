#!/bin/sh
# Usage : ./build.sh ASSETS SORTIE.mp4
# ASSETS : p1..p5.png, s0..s2.png, logo.png, polices Poppins, v{scène}_{ligne}.wav
set -e
D=$(cd "$(dirname "$0")" && pwd); A=$1; OUT=$2
export PROJET="${PROJET:-$D}"
python3 "$D/timeline.py" "$A" "$PROJET"
node "$D/render.js" "$A" "$A/muet.mp4"
python3 "$D/audio.py" "$A" "$A/mix.wav"
ffmpeg -v error -y -i "$A/muet.mp4" -i "$A/mix.wav" -c:v copy -af loudnorm=I=-15:TP=-1.5:LRA=9 -ar 48000 -ac 2 -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
