#!/bin/bash
# make_ep.sh <episode id> <output name>: builds with the second renderer (widescreen, every frame drawn);
# if that fails, falls back to the first renderer (square stills with short transitions).
cd /tmp/recap/src
if ./make_ep2.sh "$1" "$2"; then exit 0; fi
echo "renderer 2 failed on $1: falling back to renderer 1"; exec ./make_ep1.sh "$1" "$2"
