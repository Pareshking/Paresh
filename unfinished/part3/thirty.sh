#!/bin/bash
# thirty days drawn by chance (seed 423, sessions from 23 July 2024 to 24 December 2026: thirty.txt), by machine only; the copies are deleted
cd /tmp/claude-0/s/023438141657/scratchpad/past
for d in $(cat ${1:-thirty.txt}); do [ -f out_$d/done ] && continue
  echo "#### $d $(date -u +%T)"; nice -n 8 ./day.sh $d 8660 cut night figs check stop 2>&1 | grep -v "^/\|^[0-9.]*M" | cut -c1-260; ./day.sh $d 8660 drop >/dev/null 2>&1; touch out_$d/done
done; echo ALL DONE
