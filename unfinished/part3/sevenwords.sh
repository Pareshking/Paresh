#!/bin/bash
# the newest code into the seven days' copies, then each day's site, words, pictures, overlap (files on 8668, site on 8661: thirty.sh has 8669 and 8660)
S=/tmp/claude-0/s/023438141657/scratchpad; cd $S/past; export FILES=8668 NODE_PATH=$(npm root -g)
for d in ${*:-2025-04-07 2026-11-08 2026-02-01 2026-03-23 2025-05-12 2025-02-01 2024-06-03}; do
  echo "#### $d $(date -u +%T)"; rm -rf $d/src $d/static $d/scripts cache_$d/memo; git -C $S/wm0 archive b5/s415 src static scripts | tar -x -C $d
  nice -n 5 ./day.sh $d 8661 site 2>&1 | grep "==\|STOP"; nice -n 5 ./words.sh $d 8661 > out_$d/words.log 2>&1; grep -c "^drawn" out_$d/words.log; grep "NOT DRAWN\|errors [1-9]" -B3 out_$d/words.log | grep -v 404 | head -5
  nice -n 5 ./overlap.sh $d 8661 2>&1 | tail -1 | cut -c1-200; python3 later_words.py $d > out_$d/later_words.txt; tail -1 out_$d/later_words.txt; ./day.sh $d 8661 stop 2>&1 | grep STOP
done; echo ALL DONE
