#!/bin/bash
# dumpall.sh DAY ISOCLOCK [pages]: words and pictures of every page
. /tmp/claude-0/s/737984279691/scratchpad/b19/denv.sh; cd $Q/b19; D=$1; C=$2; shift 2
P="$@"; [ -z "$P" ] && P="dashboard actions portfolio market screener indices sectors watchlist data guide backtest stock?stock=SAILIFE stock?stock=ITC"
: > x/dump_$D.txt; for p in $P; do timeout 280 node dump.cjs $D $C "$p" >> x/dump_$D.txt 2>&1; done; echo DONE >> x/dump_$D.txt
