#!/bin/bash
# final3.sh : everything that is still missing (existing frames are skipped, so it can be resumed)
cd $(dirname $0); P=../bvenv/bin/python; O=../out/f2; G="grep --line-buffered -E DONE|PROGRESS|Error|error"
$P shotB.py 1920 1080 4 $O "range(774,1440)" 2>&1 | $G
$P shotA.py 1920 1080 4 $O "range(0,774)" 2>&1 | $G
$P shotC.py 1920 1080 4 $O "range(1440,1920)" 2>&1 | $G
