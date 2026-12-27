#!/bin/bash
# make_ep2.sh <episode id> <output name>: the second renderer (widescreen, every frame drawn). Same inputs as make_ep.sh.
set -e; cd /tmp/recap/src; e=$1
cp /tmp/recap/eps/$e.json script.json; cp /tmp/recap/eps/$e.wav /tmp/recap/out/take.wav
for try in 1 2 3; do python3 split_words.py /tmp/recap/eps/$e.words.json 2>/dev/null > /tmp/recap/eps/$e.check.txt && break || echo "cutter crashed on $e, try $try"; done
grep -q 'take pitch' /tmp/recap/eps/$e.check.txt; python3 render2.py $2
cp /tmp/recap/out/$2.mp4 /tmp/recap/out/$2.srt /tmp/recap/out/$2.thumb.jpg /home/claude/
