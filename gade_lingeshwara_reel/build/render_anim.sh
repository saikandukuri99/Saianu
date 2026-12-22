#!/bin/bash
# clean backgrounds + animated people layers (Blender, Cycles CPU)
# args: shot[:mode] ...   mode = both (default) | bg | people
cd "$(dirname "$0")"
PY=${BPY:-/tmp/claude-0/s/343804824573/scratchpad/bvenv/bin/python}
for arg in "$@"; do
  s=${arg%%:*}; m=both; [[ $arg == *:* ]] && m=${arg##*:}
  start=$(date +%s)
  $PY anim.py $s final $m > logs_$s.txt 2>&1
  echo "$s $m done in $(( $(date +%s) - start ))s" >> anim.log
done
echo BATCHDONE >> anim.log
