#!/bin/bash
# master.sh framedir outbase : 1080p and 4K masters
set -e; cd $(dirname $0)/out; T="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart -c:a aac -b:a 320k -ar 48000 -shortest"
C="out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int"; N="noise=alls=2:allf=t,format=yuv420p"
ffmpeg -v error -y -framerate 24 -i $1/%05d.png -i ../audio/mix.wav -vf "fillborders=3:3:3:3:smear,scale=$C,format=yuv444p,$N" -c:v libx264 -preset slow -crf 15 -profile:v high $T $2_1080p.mp4
ffmpeg -v error -y -framerate 24 -i $1/%05d.png -i ../audio/mix.wav -vf "fillborders=3:3:3:3:smear,scale=3840:2160:$C,format=yuv444p,unsharp=5:5:0.35,$N" -c:v libx264 -preset medium -crf 17 -profile:v high $T $2_4K.mp4
ls -la $2_*.mp4
