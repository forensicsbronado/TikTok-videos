#!/bin/bash
# usage: CASE=<number> bash build.sh "Output name.mp4"   (after audio.py and scenes.py)
set -e
python3 render.py audio
python3 render.py 0 & a=$!
python3 render.py 1 & b=$!
wait $a; wait $b
printf "file p0.mp4\nfile p1.mp4\n" > l
ffmpeg -v error -y -f concat -i l -i mix.wav -c:v copy -af loudnorm=I=-14:TP=-1.5 -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart "$1"
ffprobe -v error -show_entries format=duration,size -of compact "$1"
