S=/tmp/claude-0/s/023438141657/scratchpad; cd $S/p7_work
export UMIYA_SCREENER_URL=http://127.0.0.1:8803/screener_prices.parquet UMIYA_NSE_LONG_URL=http://127.0.0.1:8803 NO_PROXY='*' PYTHONWARNINGS=ignore APP_PACK_OFF=1 PYTHONDONTWRITEBYTECODE=1 UMIYA_RANKING_DEMERGERS=0
one(){ tag=$1; rm -rf cache_$tag; mkdir -p cache_$tag; cp --update=none cache_new31/mcap_nse.parquet cache_new31/nse_long_close.parquet* cache_$tag/; UMIYA_DATA_DIR=$S/p7_work/cache_$tag UMIYA_RANKING_PAYOUTS=$3 nice -n 5 $S/venv/bin/python f4/rank_at.py $S/p7_work/new31 $tag $2 > f4/$tag.log 2>&1; echo $tag done $?; }
(one f4off 0.10 0; one f4p03 0.03 1) & (one f4p10 0.10 1; one f4p05 0.05 1) & wait
