#!/bin/bash
# draws every note page, caption and end-card frame of the vertical film (4 workers)
cd $(dirname $0); mkdir -p tex/page tex/floor tex/fc
for k in 0 1 2 3; do (node gen.mjs seq 774 1441 $k 4; node genC.mjs seq 1440 1921 $k 4 tex/anot-health-logo.svg) & done; wait
echo pages $(ls tex/page | wc -l) floor $(ls tex/floor | wc -l) endcard $(ls tex/fc | wc -l)
