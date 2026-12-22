#!/bin/bash
# final Blender renders (Cycles, CPU) for every shot + alternate cameras
cd "$(dirname "$0")"
PY=${BPY:-/tmp/claude-0/s/343804824573/scratchpad/bvenv/bin/python}
for s in s1_wide s1_tools s2_find s2_shrine s3_trail s3_reveal s4_fields s4_temple s5_night s5_annadanam s6_close; do
  start=$(date +%s)
  $PY scenes.py $s final > /dev/null 2>&1
  echo "$s done in $(( $(date +%s) - start ))s" >> render.log
done
echo ALLDONE >> render.log
