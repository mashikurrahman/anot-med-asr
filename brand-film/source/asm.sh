#!/bin/bash
# asm.sh framedir step fps out : joins every step-th frame with the mix
cd $(dirname $0)/out; ls $1/*.png | sort > $1.txt; $S/venv/bin/python - "$1" "$3" <<'PY'
import sys; d,f=sys.argv[1:]; L=[l.strip() for l in open(d+'.txt')]; open(d+'.ff','w').write(''.join(f"file '{l}'\nduration {1/float(f):.6f}\n" for l in L)); print(len(L),'frames')
PY
ffmpeg -v error -y -r $3 -f concat -safe 0 -i $1.ff -i ../audio/mix.wav -vf format=yuv420p -c:v libx264 -preset veryfast -crf 18 -r $3 -c:a aac -b:a 192k -shortest $4
