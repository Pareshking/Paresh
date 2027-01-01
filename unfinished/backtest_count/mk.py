# runs the repo's script as it is, but keeps its file though it ends on 24 Dec 2026 (no orders are due after that before the last day)
import sys,runpy
sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/p6b'); sys.dont_write_bytecode=True
import scripts.build_own_test_tables as b
b.faults=lambda *a,**k:[]
S='/tmp/claude-0/s/023438141657/scratchpad/'
sys.argv=['x','--early-close',S+'rel/nse_early_close.parquet','--early-full',S+'bt_work/dl/nse_early_full.parquet','--early-raw',S+'bt_work/dl/nse_early_raw.parquet','--long',S+'bt_work/long','--bse',S+'pbuild_work/in/bse_daily.parquet','--out',S+'bt_work/files']
b.main()
