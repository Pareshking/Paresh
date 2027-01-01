#!/bin/bash
cd /tmp/claude-0/s/737984279691/scratchpad/b19
for i in "$@"; do for f in src static scripts; do cp -a days/$f/. x/v$i/$f/; done; mkdir -p x/vo$i
bash rin.sh v$i 8772 "2027-01-04 15:30:00" python scripts/newlook_night.py --out $PWD/x/vo$i --jobs 1 --pages guide market dashboard data sectors portfolio actions watchlist indices screener > x/vo$i.log 2>&1; echo "rc $? $(date)" >> x/vo$i.log; done
