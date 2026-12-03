#!/bin/bash
# Build one episode end to end: voice -> ep.py -> mix -> video.
# Usage: bash make.sh b07   (run inside /home/claude/apt13)
set -e
cd /home/claude/apt13
D=$1; N=${D#b}
python3 tl.py $D
python3 gen.py $D
cd $D
python3 ep.py mix
python3 ep.py part 0 2 & python3 ep.py part 1 2 & wait
printf "file p0.mp4\nfile p1.mp4\n" > pl.txt
ffmpeg -v error -y -f concat -i pl.txt -c copy v.mp4
ffmpeg -v error -y -i v.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -shortest apartman-13-bolum-$N.mp4
ffprobe -v error -show_entries format=duration,size -of csv=p=0 apartman-13-bolum-$N.mp4
