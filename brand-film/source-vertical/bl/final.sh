#!/bin/bash
# final.sh : every frame of the vertical film that is still missing (finished frames are skipped, so it can be stopped and resumed)
cd $(dirname $0); P=../bvenv/bin/python; O=../out/f1; W=1080; H=1920; export THR=2; g() { grep --line-buffered -E "DONE|PROGRESS|rror" | grep -v CUEW; }
($P shotA.py $W $H 4 $O "range(60,774)" 2>&1 | g; $P shotC.py $W $H 16 $O "range(1850,1920)" 2>&1 | g) &
($P shotB.py $W $H 4 $O "range(774,1440)" 2>&1 | g; $P shotC.py $W $H 4 $O "range(1440,1744)" 2>&1 | g; $P shotC.py $W $H 16 $O "range(1744,1850)" 2>&1 | g) & wait
echo FRAMES $(ls $O | wc -l) of 1860
