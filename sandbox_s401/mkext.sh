#!/bin/bash
# mkext.sh FROM NAME PORT THROUGH "UTC clock" [momentum] [SIGMA]: a copy of the sandbox FROM carried on to THROUGH, and the night's job on it
. /tmp/claude-0/s/737984279691/scratchpad/b19/denv.sh
F=$1; N=$2; P=$3; D=$4; C=$5; M=${6:-0}; SG=${7:-0.015}; L=$X/$N.log; : > $L; export TMPDIR=$X/tmp
mkdir -p $X/$N $X/cache_$N; cp -a $X/$F/. $X/$N/; for f in src static scripts app.py; do rsync -a --delete $Q/b19/days/$f $X/$N/ 2>/dev/null || { [ -d $Q/b19/days/$f ] && cp -a $Q/b19/days/$f/. $X/$N/$f/ || cp -a $Q/b19/days/$f $X/$N/$f; }; done
cd $X/$N; python ${PREP:-scripts/rehearse_january.py} prepare --sandbox $X/$N --store $X/$F/serve/screener_prices.parquet --closes $X/$F/data/nse_prices/closes.parquet --long $X/$F/serve --through $D --sigma $SG >> $L 2>&1; echo "prepare rc $?" >> $L
[ -n "$AFTER" ] && { python $AFTER $X/$N $D >> $L 2>&1; echo "after rc $?" >> $L; }
python $Q/b19/nightfiles.py $X/$N $D >> $L 2>&1
(cd serve && exec setsid nohup python -I -m http.server $P --bind 127.0.0.1 > $X/serve_$N.log 2>&1 & echo $! > $X/serve_$N.pid); sleep 1
faketime "$C" python - >> $L 2>&1 <<PY
import sys; sys.path.insert(0,'.')
from pathlib import Path
import scripts.rehearse_january as r
o=r.night_steps; r.night_steps=lambda m,ref=None: o(m,None)
sys.exit(r.night(Path('$X/$N'),Path('$X/cache_$N'),'http://127.0.0.1:$P', momentum=bool($M)))
PY
echo "night rc $? $(date)" >> $L
