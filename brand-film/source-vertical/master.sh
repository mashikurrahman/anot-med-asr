#!/bin/bash
# master.sh framedir outfile : vertical master, 1080 x 1920, starts at frame 60 (2.5 s into the wide film's soundtrack)
set -e; cd $(dirname $0)/out; [ -f mixv.wav ] || ffmpeg -v error -y -ss 2.5 -i ../audio/mix.flac -af "afade=t=in:d=0.012" mixv.wav
ffmpeg -v error -y -framerate 24 -start_number 60 -i $1/%05d.png -i mixv.wav -vf "fillborders=3:3:3:3:smear,scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv444p,noise=alls=2:allf=t,format=yuv420p" -c:v libx264 -preset slow -crf 15 -profile:v high -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart -c:a aac -b:a 320k -ar 48000 -shortest $2
ls -la $2
