#!/bin/bash
# master.sh framedir outbase : 1080p and 4K masters
set -e; cd $(dirname $0)/out; T="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart -c:a aac -b:a 320k -ar 48000 -shortest"
V="noise=alls=2:allf=t,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
ffmpeg -v error -y -framerate 24 -i $1/%05d.png -i ../audio/mix.wav -vf "$V" -c:v libx264 -preset slow -crf 15 -profile:v high $T $2_1080p.mp4
ffmpeg -v error -y -framerate 24 -i $1/%05d.png -i ../audio/mix.wav -vf "scale=3840:2160:flags=lanczos,unsharp=5:5:0.35,$V" -c:v libx264 -preset medium -crf 17 -profile:v high $T $2_4K.mp4
ls -la $2_*.mp4
