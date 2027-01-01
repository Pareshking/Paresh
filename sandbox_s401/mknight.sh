#!/bin/bash
# mknight.sh FROM NAME PORT "UTC clock": the night's job for all ten pages and two shares on a copy of FROM whose closes lie where R2's are put on GitHub's machine
. /tmp/claude-0/s/737984279691/scratchpad/b19/denv.sh; cd $X; F=$1; N=$2; P=$3; C=$4
mkdir -p $N cache_$N; for f in $(ls -A $F | grep -v '^serve$'); do cp -a $F/$f $N/; done; cp -a cache_$F/. cache_$N/; rm -f cache_$N/*.log
for f in src static scripts; do cp -a ../days/$f/. $N/$f/; done
mv $N/data/nse_prices/closes.parquet cache_$N/nse_prices_closes.parquet; echo made-up-$N > cache_$N/nse_prices_closes.parquet.revision
mkdir -p vo_$N; bash ../rin.sh $N $P "$C" python scripts/newlook_night.py --out $X/vo_$N --jobs 1 --pages screener guide market dashboard data sectors portfolio actions watchlist indices > vo_$N.log 2>&1; echo "rc $? $(date)" >> vo_$N.log
bash ../rin.sh $N $P "$C" python scripts/newlook_night.py --one stock --names SAILIFE ITC --out $X/vo_$N > vo_$N.stock.log 2>&1; echo "rc $?" >> vo_$N.stock.log
