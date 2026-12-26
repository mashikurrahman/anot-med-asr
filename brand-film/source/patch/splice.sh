#!/bin/bash
# splice.sh hd|uhd : puts the corrected frames 229-797 into the published files; everything before and after is copied bit for bit wherever the cut allows it
set -e; cd $(dirname $0); B=/home/user/anot-med-asr/brand-film; F=../out/w4; X="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 12288"
C="out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int"; N="noise=alls=2:allf=t,format=yuv420p"; q() { ffmpeg -v error -y "$@"; }
mkdir -p $F; for f in $(seq 229 797); do n=$(printf %05d.png $f); if [ $f -le 412 ]; then ln -sf ../w3/$n $F/$n; else ln -sf ../w2/$n $F/$n; fi; done
hd() { V=$B/anot-health-brand-film_1080p.mp4; q -i $V -an -c copy -frames:v 229 h0.mp4; q -ss 33.25 -i $V -an -c copy h2.mp4
  q -framerate 24 -start_number 229 -i $F/%05d.png -vf "fillborders=3:3:3:3:smear,scale=$C,format=yuv444p,$N" -c:v libx264 -preset slow -crf 15 -profile:v high $X h1.mp4
  printf "file 'h0.mp4'\nfile 'h1.mp4'\nfile 'h2.mp4'\n" > h.txt; q -f concat -safe 0 -i h.txt -i $V -map 0:v -map 1:a -c copy -video_track_timescale 12288 -movflags +faststart new_1080p.mp4; }
uhd() { V=$B/anot-health-brand-film_4K.mp4; q -i $V -an -c copy -frames:v 227 u0.mp4; q -ss 36.25 -i $V -an -c copy u4.mp4
  q -i $V -an -vf "trim=start_frame=227:end_frame=229,setpts=PTS-STARTPTS" -c:v libx264 -preset medium -crf 10 -profile:v high $X u1.mp4
  q -framerate 24 -start_number 229 -i $F/%05d.png -vf "fillborders=3:3:3:3:smear,scale=3840:2160:$C,format=yuv444p,unsharp=5:5:0.35,$N" -c:v libx264 -preset medium -crf 17 -profile:v high $X u2.mp4
  q -i $V -an -vf "trim=start_frame=798:end_frame=870,setpts=PTS-STARTPTS" -c:v libx264 -preset medium -crf 12 -profile:v high $X u3.mp4
  for i in 0 1 2 3 4; do echo "file 'u$i.mp4'"; done > u.txt; q -f concat -safe 0 -i u.txt -i $V -map 0:v -map 1:a -c copy -video_track_timescale 12288 -movflags +faststart new_4K.mp4; }
$1
