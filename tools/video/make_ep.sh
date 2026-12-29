#!/bin/bash
# make_ep.sh <episode id> <output name>: builds with the second renderer (widescreen, every frame drawn).
# If that fails it STOPS. It no longer falls back to the first renderer by itself: that renderer's frames carry an old
# on-frame line the author has ruled out, and on 29 Dec 2026 a silent fallback (two builds had been started at once)
# produced a square file that was caught only because its frames were looked at. One build at a time.
cd /tmp/recap/src
if pgrep -f "^python3 render2.py" > /dev/null; then echo "another build is running: not starting a second one"; exit 2; fi
if ./make_ep2.sh "$1" "$2"; then exit 0; fi
echo "renderer 2 failed on $1: stopped (no fallback). Run ./make_ep1.sh by hand only if the author asks for the old look."; exit 1
