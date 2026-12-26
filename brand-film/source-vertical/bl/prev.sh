#!/bin/bash
# prev.sh script outdir "times" [w h spp tile]
cd $(dirname $0); rm -rf ../out/$2; ../bvenv/bin/python $1 ${4:-270} ${5:-480} ${6:-6} ../out/$2 "[int(round(x*24)) for x in ($3)]" 2>&1 | grep -vE "^Fra|Saved|^$|CUEW|^[0-9:. ]+\| (render|main)"; cd ../out/$2; ffmpeg -v error -y -pattern_type glob -i '*.png' -vf tile=${7:-10x1} -frames:v 1 ../$2.jpg
