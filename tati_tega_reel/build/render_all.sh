#!/bin/bash
# renders every still (final) and the animated sequences (mid res) one after another
cd "$(dirname "$0")"
PY=${BPY:-/tmp/claude-0/s/343804824573/scratchpad/bvenv/bin/python}
for s in s1_fire s1_macro s3_plant s5_peel s6_plate s3_cut s5_wash s5_sapling s2_split; do
  [ -f ../renders/$s.png ] && [ "$FORCE" != 1 ] && continue
  $PY shots.py $s final > /dev/null 2>&1 && echo "done $s"
done
$PY shots.py s1_fire final --blink > /dev/null 2>&1 && echo "done s1_fire_blink"
for f in $(seq 0 35); do $PY shots.py s4_grow mid $f > /dev/null 2>&1; done; echo "done s4_grow"
for f in $(seq 0 7); do $PY shots.py s5_dig mid $f > /dev/null 2>&1; done; echo "done s5_dig"
echo ALLDONE
