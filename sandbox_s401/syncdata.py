"""syncdata.py DIRS: the data files of the work tree that no made-up night writes, into the sandboxes."""
import sys, subprocess, shutil, filecmp, fnmatch
from pathlib import Path
T=Path('/tmp/claude-0/s/737984279691/scratchpad/b19/days'); X=T.parent/'x'
NO='at_limit.csv benchmark_indices.csv benchmarks.csv book_exposure.csv breadth_history.csv closes_beside.csv corporate_actions_log.json fear_bonds_cash.csv fii_dii_flows.csv former_member_prices.* gold.csv highest_close.json index_funds.json indices_sync_meta.json membership_history.json momentum_health* nsdl_fpi_daily.csv nse_all_time_highs.csv nse_dii.csv nse_fo_symbols.json nse_indices_recent.csv nse_market_caps.csv nse_prices/closes.parquet nse_total_market.csv nse_trading_days.json price_limits.json qualified_now.json record_books.json results_calendar_meta.json results_days.csv rule_on_past_prices.json signal_tests.json strong_by_size.csv track_record*.json nanocap_membership.json indices/ind_nanocap_list.csv'.split()
F=[f for f in subprocess.run(['git','ls-files','data'],cwd=T,capture_output=True,text=True).stdout.split('\n') if f and not any(fnmatch.fnmatch(f[5:],n) for n in NO)]
for d in sys.argv[1:]:
    new=[]
    for f in F:
        a,b=T/f,X/d/f
        if a.exists() and (not b.exists() or not filecmp.cmp(a,b,shallow=False)):
            b.parent.mkdir(parents=True,exist_ok=True)
            if b.is_symlink() or b.exists(): b.unlink()
            shutil.copy2(a,b); new.append(f[5:])
    print(d,len(new),new[:14])
