#!/bin/bash
# words.sh DAY PORT: every page of the site that stands on PORT, its words (folds opened) and its pictures at 1440 and 390, into out_DAY/look/. One browser.
S=/tmp/claude-0/s/023438141657/scratchpad; O=$S/past/out_$1/look; mkdir -p $O; cd $S/audit2; NEXT=$(date -d "$1 + 1 day" +%F); export TMPDIR=$S/past/tmp/$1; unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY
B=http://127.0.0.1:$2; PAGES=${PAGES:-"dashboard: market:market actions:actions screener:screener portfolio:portfolio indices:indices sectors:sectors watchlist:watchlist data:data guide:guide $(awk '{print "stock_"$1":?stock="$1}' $S/past/out_$1/stocks.txt)"}
for p in $PAGES; do n=${p%%:*}; a=${p#*:}; for w in ${WIDTHS:-1440 390}; do echo "-- $n $w"; nice node $S/past/look.js $B "/$a" w=$w now="${NEXT}T${READ:-08:00}:00+05:30" out=$O/$n-$w text=1 pics=1 2>&1 | cut -c1-500; done; done
