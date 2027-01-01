#!/bin/bash
# mkday.sh NAME PORT THROUGH "UTC clock" [SIGMA] : a sandbox of s401-days with made-up closes to THROUGH and the night's job run on it
. /tmp/claude-0/s/737984279691/scratchpad/b19/denv.sh
N=$1; P=$2; D=$3; C=$4; SG=${5:-0.015}; L=$X/$N.log; mkdir -p $X/$N $X/cache_$N $X/tmp; export TMPDIR=$X/tmp; : > $L
(cd $Q/b19/days && tar --exclude=./.git --exclude=./docs -cf - .) | tar -xf - -C $X/$N
cp $Q/b19/days/.git $X/$N/.git
echo "sandbox" > $X/$N/.rehearsal-sandbox; cd $X/$N
python scripts/rehearse_january.py prepare --sandbox $X/$N --store $Q/b23/serve/screener_prices.parquet --closes $Q/b23/closes_31dec.parquet --long $Q/b23/serve3 --through $D --sigma $SG >> $L 2>&1; echo "prepare rc $?" >> $L
for f in nse_early_close.parquet nse_early_value.parquet nse_early_report.json; do ln -sf $Q/b3data/dl/$f serve/$f; done; ln -sf $Q/b23/two/out/own_test_tables.parquet serve/own_test_tables.parquet
(cd serve && exec setsid nohup python -I -m http.server $P --bind 127.0.0.1 > $X/serve_$N.log 2>&1 & echo $! > $X/serve_$N.pid); sleep 1
faketime "$C" python - >> $L 2>&1 <<PY
import sys; sys.path.insert(0,'.')
from pathlib import Path
import scripts.rehearse_january as r
o=r.night_steps; r.night_steps=lambda m,ref=None: o(m,None)
sys.exit(r.night(Path('$X/$N'),Path('$X/cache_$N'),'http://127.0.0.1:$P'))
PY
echo "night rc $? $(date)" >> $L
