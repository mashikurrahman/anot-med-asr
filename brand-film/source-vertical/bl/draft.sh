#!/bin/bash
# draft.sh dir w h step : small motion check of the whole vertical film, two workers
cd $(dirname $0); P=../bvenv/bin/python; export THR=2
($P shotA.py $2 $3 4 ../out/$1 "range(60,774,$4)" 2>&1 | grep -E "DONE|rror" | tail -1) &
(for x in "shotB 774 1440" "shotC 1440 1920"; do set -- "$1" "$2" "$3" "$4" $x; $P $5.py $2 $3 4 ../out/$1 "range($6,$7,$4)" 2>&1 | grep -E "DONE|rror" | tail -1; done) & wait
