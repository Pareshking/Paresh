"""Count the Ultra Nano list's members the ranking has no row for, as the line at the top of every page does (r12, 27 Dec).

Usage, from a checkout of the code under test:
    python -I banner_calc.py <checkout> <sandbox> [<sandbox> ...]

Each sandbox holds data/indices/ind_nanocap_list.csv and serve/rankings_nano.parquet. From 10% of the list
(src.ui.site_notice.SHARE, owner 9 Dec 2026) every Ultra Nano page shows the amber band "Data not available for N of
M stocks"; under it, the grey line. r12 read 91 of 522 (band) at 30 Dec with #903's names unpriced and 46 (grey) with
them priced; the band starts at 53 of 522.
"""
import sys

import pandas as pd

sys.path.insert(0, sys.argv[1])
from src.ui import site_notice as sn  # noqa: E402

for sb in sys.argv[2:]:
    lst = pd.read_csv(f"{sb}/data/indices/ind_nanocap_list.csv")
    col = next(c for c in lst.columns if c.strip().lower() == "symbol")
    members = lst[col]
    ranked = pd.read_parquet(f"{sb}/serve/rankings_nano.parquet")
    missing = sn.unranked(members, ranked)
    total = len(sn.members_of(members))
    share = len(missing) / total
    print(sb, "members", total, "ranked", len(ranked), "unranked", len(missing), f"{share:.1%}",
          "band" if share >= sn.SHARE else "grey")
    print("  first:", missing[:8])
