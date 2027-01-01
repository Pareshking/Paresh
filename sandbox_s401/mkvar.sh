#!/bin/bash
# mkvar.sh FROM NAME SHIFT DAY [files]: a copy of FROM (its served prices linked) with files missing, old and empty
. /tmp/claude-0/s/737984279691/scratchpad/b19/denv.sh; cd $X; F=$1; N=$2; S=$3; D=$4; shift 4
mkdir -p $N cache_$N memo_$N; rsync -a --exclude serve $F/ $N/ 2>/dev/null || cp -a $F/. $N/; cp -a cache_$F/. cache_$N/; rm -f cache_$N/*.log
python $X/../variant.py $X/$N $S $D "$@"
