#!/bin/bash
# the seven other days of S423 one after the other, without a browser; the copies stay for the words and pictures
cd /tmp/claude-0/s/023438141657/scratchpad/past
for d in ${*:-2025-04-07 2024-06-03 2025-02-01 2026-02-01 2026-11-08 2025-05-12 2026-03-23}; do
  echo "#### $d $(date -u +%T)"; nice -n 8 ./day.sh $d 8660 cut night figs check stop 2>&1 | grep -v "^/\|^[0-9.]*M" | cut -c1-260
done; echo ALL DONE
