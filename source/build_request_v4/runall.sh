#!/bin/bash
set -e
cd "$(dirname "$0")"
for X in a b; do
  mkdir -p out_$X
  N=$(TAKE=$X python3 -c "from script4 import TOTAL,FPS;print(int(TOTAL*FPS))")
  Q=$(( (N+3)/4 ))
  for i in 0 1 2 3; do
    f0=$((i*Q)); f1=$(( (i+1)*Q )); [ $f1 -gt $N ] && f1=$N
    TAKE=$X python3 render4.py out_$X/c$i.mp4 $f0 $f1 > out_$X/log$i.txt 2>&1 &
  done
  wait
  (for i in 0 1 2 3; do echo "file 'c$i.mp4'"; done) > out_$X/list.txt
  ffmpeg -y -v error -f concat -safe 0 -i out_$X/list.txt -c copy out_$X/video.mp4
  TAKE=$X python3 music4.py out_$X/music.wav
  TAKE=$X python3 mix4.py out_$X/video.mp4 out_$X/music.wav ../vo4 out_$X/final.mp4
  echo "DONE $X"
done
echo ALLDONE
