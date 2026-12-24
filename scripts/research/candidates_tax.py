"""Stage three of the 7 Dec 2026 search: after tax and turnover for the short-listed rule sets (read-only research).

`src.engine.after_tax.run` (the share-lot replay the Backtest page's after-tax figure uses: STCG 20.8%, LTCG 13% above
Rs 1.25 lakh, today's rates for every year, Rs 1 crore, sold at the end) on the Nifty 500 from Jan 2010, the record's
settings with each candidate's on top (strategy_search.kwargs).

    python scripts/research/candidates_tax.py <nse_long_close.parquet> LABEL [LABEL ...]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import strategy_search as ss  # noqa: E402
from _engine_run import HOLD_RULE_KEYS, record_kwargs  # noqa: E402
from candidates_check import parse  # noqa: E402
from score_skip_engine import turnover  # noqa: E402
from src.engine import after_tax  # noqa: E402


def main(path, labels):
    import logging
    logging.disable(logging.WARNING)
    close = pd.read_parquet(path)
    bench = pd.read_csv(ROOT / "data/benchmarks.csv", parse_dates=["date"]).set_index("date")["nifty500"]
    out = {}
    for lab in ["record"] + labels:
        c = ss.NAMED["record"] if lab == "record" else parse(lab)
        kw = ss.kwargs(c)
        rule = {k: kw.pop(k) for k in HOLD_RULE_KEYS}
        res, (pre, post) = after_tax.run(close, bench, "nifty_500", pd.Timestamp(ss.START), rule,
                                         settings=record_kwargs(**kw))
        turn = {"avg_turnover": turnover(res)}   # in the stats; a "metrics" key never existed, so this was {} (S311, C14-018)
        out[ss.label(c) + (" (record)" if lab == "record" else "")] = {"before tax": pre, "after tax": post,
                                                                       "turnover": turn}
        print(lab, pre, post, turn, flush=True)
    text = json.dumps(out, indent=1, default=str)
    print(text)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
