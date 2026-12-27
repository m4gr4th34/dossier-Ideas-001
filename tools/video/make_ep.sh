#!/bin/bash
# make_ep.sh <episode id> <output name>: stills, cuts, checks and build for one episode from /tmp/recap/eps/<id>.{json,wav,words.json}
set -e; cd /tmp/recap/src; e=$1
cp /tmp/recap/eps/$e.json script.json; cp /tmp/recap/eps/$e.wav /tmp/recap/out/take.wav
rm -f /tmp/recap/out/frames/*.png; python3 frames.py; cp /tmp/recap/out/sheet.png /tmp/recap/eps/sheet_$e.png
for try in 1 2 3; do python3 split_words.py /tmp/recap/eps/$e.words.json 2>/dev/null > /tmp/recap/eps/$e.check.txt && break || echo "cutter crashed on $e, try $try"; done
grep -q 'take pitch' /tmp/recap/eps/$e.check.txt; python3 build.py $2
cp /tmp/recap/out/$2.mp4 /tmp/recap/out/$2.srt /home/claude/
