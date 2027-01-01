"""rank.py <copy> <tag> [systems]: rank each system exactly as precompute_systems / sync_data do; save table, frame, notes."""
import sys, os, json, time, logging
C, tag = sys.argv[1], sys.argv[2]; systems = sys.argv[3].split(',') if len(sys.argv) > 3 else ['750', '1000', 'nano']
os.chdir(C); sys.path.insert(0, C); logging.basicConfig(level=logging.WARNING)
W = '/tmp/claude-0/s/023438141657/scratchpad/s402_work/out/'; os.makedirs(W, exist_ok=True)
import pandas as pd
from scripts import precompute_systems as ps, sync_data
from src.loaders import extra_universe_loader as xl, ranking_store, price_source
from src.loaders.indices_loader import fetch_indices_data
from src.loaders.mcap_loader import fetch_market_caps
import src.core.config as cfg
cfg.PRICES_FILE = os.path.join(os.environ['UMIYA_DATA_DIR'], 'x_' + tag, 'prices.parquet'); os.makedirs(os.path.dirname(cfg.PRICES_FILE), exist_ok=True)
import src.loaders.ranking_store as rs
orig = rs.write_snapshot
def ws(out, df, terms):
    name = os.path.basename(out); df.to_parquet(W + f'{tag}__{name}'); json.dump({k: v for k, v in terms.items() if k != 'universe'}, open(W + f'{tag}__{name}.json', 'w'), default=str)
    orig(out, df, terms)
rs.write_snapshot = ws
o2 = sync_data.ranking_source
def src(symbols):
    s, f, a = o2(symbols); f['adj_close'].to_parquet(W + f'{tag}__frame_{cur}.parquet'); json.dump({'notes': list(s.notes), 'err': list(getattr(s, 'middle_errors', []))}, open(W + f'{tag}__notes_{cur}.json', 'w')); return s, f, a
sync_data.ranking_source = src
for cur in systems:
    t = time.time()
    if cur == '750':
        u = fetch_indices_data(['NIFTY TOTAL MARKET']); syms = u['Symbol'].unique().tolist()
        sync_data._precompute_rankings(syms, u, fetch_market_caps(syms, force_refresh=False))
    else:
        ps.run(cur)
    print(cur, round(time.time() - t, 1), 's', flush=True)
