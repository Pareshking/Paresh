#!/bin/bash
# checkday.sh DAY pages... : newlook_check on each page of the app that is up
. /tmp/claude-0/s/737984279691/scratchpad/b19/denv.sh; cd $Q/b19/days; D=$1; shift; : > $X/check_$D.txt
for p in "$@"; do echo "== $p" >> $X/check_$D.txt; timeout 240 node scripts/newlook_check.mjs http://127.0.0.1:8657 "$p" 2>&1 | tail -12 >> $X/check_$D.txt; done; echo DONE >> $X/check_$D.txt
