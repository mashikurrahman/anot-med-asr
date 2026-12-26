#!/bin/bash
# draft.sh dir w h step : whole film
cd $(dirname $0); P=../bvenv/bin/python; for x in "shotA 0 774" "shotB 774 1440" "shotC 1440 1920"; do set -- "$1" "$2" "$3" "$4" $x; $P $5.py $2 $3 4 ../out/$1 "range($6,$7,$4)" 2>&1 | grep -E "DONE|PROGRESS|Error|error"; done
