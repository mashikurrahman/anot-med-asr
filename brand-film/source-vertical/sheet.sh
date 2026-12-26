#!/bin/bash
# sheet.sh dir out first last every cols : contact sheet of rendered frames
cd $(dirname $0)/out; n=0; L=""; for f in $(seq $3 $5 $4); do p=$1/$(printf %05d $f).png; [ -f $p ] && L="$L $p" && n=$((n+1)); done; rm -rf /tmp/claude-0/s/051638110813/scratchpad/sh_$2; mkdir -p /tmp/claude-0/s/051638110813/scratchpad/sh_$2; i=0; for p in $L; do ln -s $PWD/$p /tmp/claude-0/s/051638110813/scratchpad/sh_$2/$(printf %04d $i).png; i=$((i+1)); done; ffmpeg -v error -y -i /tmp/claude-0/s/051638110813/scratchpad/sh_$2/%04d.png -vf "tile=$6x$(( (n+$6-1)/$6 ))" -frames:v 1 $2.jpg; echo $n frames
