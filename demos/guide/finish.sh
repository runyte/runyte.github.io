#!/bin/sh
# Render one clip, then encode it for the web with a poster from the title card.
set -e
cd "$(dirname "$0")"
mkdir -p out
n=$1; slug=$(echo "$n" | tr _ -)
${PY:-python3} manual.py "$n"
ffmpeg -y -loglevel error -i "$n.mkv" -an -c:v libx264 -preset veryslow -crf 26 -tune animation -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart "out/$slug.mp4"
ffmpeg -y -loglevel error -ss 0.4 -i "$n.mkv" -frames:v 1 -vf scale=1280:-1 -c:v libwebp -quality 82 "out/$slug-poster.webp"
rm -f "$n.mkv"
echo "$slug $(stat -c %s out/$slug.mp4)"
