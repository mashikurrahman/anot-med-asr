#!/bin/bash
# pick.sh dir out width cols frame... : chosen frames side by side
cd $(dirname $0)/out; d=$1; o=$2; w=$3; c=$4; shift 4; rm -rf pk_$o; mkdir pk_$o; i=0; for f in "$@"; do ln -s ../$d/$(printf %05d $f).png pk_$o/$(printf %03d $i).png; i=$((i+1)); done
ffmpeg -v error -y -i pk_$o/%03d.png -vf "scale=$w:-1:flags=area,tile=${c}x$(( ($#+c-1)/c ))" -frames:v 1 q/$o.jpg
