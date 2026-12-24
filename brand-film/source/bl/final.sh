#!/bin/bash
# final.sh : full-HD render of the whole film; frames that exist are skipped, so it can be resumed
cd $(dirname $0); P=../bvenv/bin/python; O=../out/f1
$P shotA.py 1920 1080 4 $O "range(0,774)" 2>&1 | grep --line-buffered -E "DONE|PROGRESS|Error|error"
$P shotB.py 1920 1080 4 $O "range(774,1440)" 2>&1 | grep --line-buffered -E "DONE|PROGRESS|Error|error"
$P shotC.py 1920 1080 4 $O "range(1440,1920)" 2>&1 | grep --line-buffered -E "DONE|PROGRESS|Error|error"
