#!/bin/bash
# check.sh old new : length, clean decode, black or frozen parts, timing, sound and untouched parts against the published file
O=$1; N=$2; T=$(mktemp -d); p() { ffprobe -v error "$@"; }
echo "== $N"; p -show_entries stream=codec_name,profile,level,width,height,pix_fmt,r_frame_rate,color_space,duration,nb_frames -of compact $N; p -show_entries format=duration,size -of compact $N
(ffmpeg -v error -xerror -i $N -map 0:v -f null - 2>$T/dec; echo "decode errors: $(wc -l <$T/dec)"; head -3 $T/dec) &
(ffmpeg -hide_banner -i $N -an -vf "scale=480:270,blackdetect=d=.2:pix_th=.05,freezedetect=n=-70dB:d=.5" -f null - 2>&1 | grep -E "black_start|freeze_(start|dur)" ; echo "black/frozen check done") &
(for f in $O $N; do ffmpeg -v error -i $f -map 0:a -c copy -f md5 -; done | uniq | sed 's/^/sound (one line = identical): /') &
(for f in $O $N; do p -select_streams v -show_entries packet=pts,dts,duration -of csv=p=0 $f > $T/$(basename $f).t; done; python3 - $T/$(basename $N).t <<'P'
import sys; r = [tuple(map(int, l.strip().strip(',').split(',')[:3])) for l in open(sys.argv[1])]; pts = sorted(x[0] for x in r); d = [x[1] for x in r]
print('packets', len(r), '| even spacing:', {b - a for a, b in zip(pts, pts[1:])}, '| first', pts[0], '| decode order rising:', all(b > a for a, b in zip(d, d[1:])))
P
) & wait; rm -r $T
