#!/bin/bash
# overlap.sh DAY PORT: words on each other, or cut off, in the pictures of every page at 1440 and 390 -> out_DAY/overlap.txt
S=/tmp/claude-0/s/023438141657/scratchpad; cd $S/audit2; NEXT=$(date -d "$1 + 1 day" +%F); export TMPDIR=$S/past/tmp/$1 NODE_PATH=$(npm root -g); unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY
PAGES=${PAGES:-"dashboard: market:market actions:actions screener:screener portfolio:portfolio indices:indices sectors:sectors watchlist:watchlist data:data guide:guide $(awk '{print "stock_"$1":?stock="$1}' $S/past/out_$1/stocks.txt)"}
for p in $PAGES; do n=${p%%:*}; a=${p#*:}; for w in 1440 390; do echo "-- $n $w"; nice node $S/past/look.js http://127.0.0.1:$2 "/$a" w=$w now="${NEXT}T08:00:00+05:30" js=$S/past/overlap.js 2>&1 | grep -v "^errors\|^drawn" | cut -c1-220; done; done > $S/past/out_$1/overlap.txt
