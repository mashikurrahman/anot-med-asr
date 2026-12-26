#!/bin/bash
# cmp.sh old new [w h] : per-frame difference; frames outside the corrected section must be identical, and the joins must match the new frames
O=$1; N=$2; T=$(mktemp -d); for k in 0 1; do f=$O; [ $k = 1 ] && f=$N; ffmpeg -v error -i $f -map 0:v -f framemd5 - | grep -v "^#" | awk -F, '{print $NF}' > $T/$k & done; wait
python3 - $T/0 $T/1 <<'P'
import sys; a, b = [open(x).read().split() for x in sys.argv[1:3]]; d = [i for i, (x, y) in enumerate(zip(a, b)) if x != y]; g = []
for i in d:
    if g and i == g[-1][1] + 1: g[-1][1] = i
    else: g.append([i, i])
print('frames', len(a), len(b), '| changed ranges:', g, '| identical frames:', len(a) - len(d))
P
rm -r $T
