#!/usr/bin/env bash
set -euo pipefail
p="projects/$1"
mkdir -p out
flags=()
chrome="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
if [[ -x "$chrome" ]]; then flags+=(--browser-executable="$chrome"); fi
if [[ "${3:-render}" != remix ]]; then
node_modules/.bin/remotion render src/index.ts Final "out/$1-picture.mp4" --props="$p/final.json" --muted --gl=angle --concurrency="${RENDER_JOBS:-3}" --timeout=180000 --crf=15 --image-format=png "${flags[@]}"
fi
work=$(mktemp -d "out/.mix-XXXXXX")
dry="$work/dry.mp4"
ffmpeg -v error -y -i "out/$1-picture.mp4" -i "$p/audio/mix.wav" -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-15:TP=-1.5:LRA=8,aresample=48000,apad" -shortest -c:a aac -b:a 192k -movflags +faststart "$dry"
if [[ "${2:-piano}" = dry ]]; then
  mv "$dry" "out/$1.mp4"
else
  .venv/bin/python scripts/underscore.py "$dry" music/last-bus.flac "$work/final.mp4" --voice "$p/audio/voice.wav"
  mv "$work/final.mp4" "out/$1.mp4"
  unlink "$dry"
fi
rmdir "$work"
