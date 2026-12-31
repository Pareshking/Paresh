#!/usr/bin/env python3
"""data/results_day_study.json: how much more a share moves on its results day than on an ordinary one (S389, row 18)

Counted once, not every night: a season of results changes it by a few tenths. For each company of the Nifty 500 on that day and each quarter since
March 2019, the first session that could answer its results (the same day when they reached the exchange before 15:30, else the next one): its change
of close less the index's. Set against every other session of the same shares in the same years. Before 2019 the exchange's list holds later
paperwork instead of the results, so those years are left out.

The hours come from data/reference/nse/results_filed.parquet: the exchange's own list of filed results, read on 28 December 2026 (symbol as filed
then, end of the quarter, first time any version arrived). Read by the new Dashboard (figures/dashboard.py, "Dates to know").

    python scripts/build_results_day_study.py --long nse_long_close.parquet [--filed ...] [--out data/results_day_study.json]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

OUT = ROOT / "data" / "results_day_study.json"
FILED = ROOT / "data" / "reference" / "nse" / "results_filed.parquet"
FIRST, BROAD, BIG = pd.Timestamp("2019-03-31"), "nifty_500", .05
CLOSED = pd.Timedelta(hours=15, minutes=30)         # results from then on are answered by the next session


def answered(filed: pd.DataFrame, days: pd.DatetimeIndex) -> pd.DataFrame:
    """Each filing with the session that answers it (`on`); those before the first or after the last session are left out."""
    f = filed.copy()
    day = f["filed"].dt.normalize()
    late = (f["filed"] - day) >= CLOSED
    at = days.searchsorted(day.where(~late, day + pd.Timedelta(days=1)), side="left")
    f["on"] = [days[i] if 0 < i < len(days) else pd.NaT for i in at]
    return f.dropna(subset=["on"])


def study(close: pd.DataFrame, index: pd.Series, members: pd.DataFrame, filed: pd.DataFrame) -> dict:
    """`close`: adjusted closes, sessions by share; `index`: its closes; `members`: True where the share was in the index that day."""
    days = close.index[close.index >= FIRST]
    beside = close.pct_change(fill_method=None).sub(index.reindex(close.index).pct_change(fill_method=None), axis=0)
    beside = beside.where(members.reindex_like(beside).fillna(False).astype(bool)).loc[days]
    f = answered(filed[(filed["quarter"] >= FIRST) & filed["symbol"].isin(beside.columns)], beside.index)
    f = f.sort_values("filed").drop_duplicates(["symbol", "quarter"])
    row, col = beside.index.get_indexer(f["on"]), beside.columns.get_indexer(f["symbol"])
    f["move"] = beside.to_numpy()[row, col]
    f = f.dropna(subset=["move"])
    rest = beside.to_numpy(copy=True)
    rest[row, col] = float("nan")
    rest = pd.Series(rest.ravel()).dropna()
    by = f.groupby("quarter")["move"]
    seasons = pd.DataFrame({"reported": by.size(), "moved": by.apply(lambda m: 100 * float((m.abs() > BIG).mean()))})
    return {"from": f["on"].min().date().isoformat(), "to": f["on"].max().date().isoformat(), "results": int(len(f)), "more_than_pct": round(100 * BIG),
            "moved_results_day": round(100 * float((f["move"].abs() > BIG).mean()), 4), "moved_other_day": round(100 * float((rest.abs() > BIG).mean()), 4),
            "ahead_results_day": round(100 * float((f["move"] > 0).mean()), 4), "ahead_other_day": round(100 * float((rest > 0).mean()), 4),
            "seasons": [[q.date().isoformat(), int(r.reported), round(r.moved, 4)] for q, r in seasons.iterrows()]}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--long", type=Path, required=True)
    ap.add_argument("--filed", type=Path, default=FILED)
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args()
    from src.engine import index_universe as iu
    from src.engine.pit_breadth import member_mask
    from src.loaders import nse_identity, nse_indices
    history = iu.index_history(BROAD)
    close = pd.read_parquet(a.long)
    close.index = pd.DatetimeIndex(close.index)
    close = close[[c for c in close.columns if c in iu.ever_members(history)]].loc[str(FIRST.year - 1):].astype("float64")
    filed = pd.read_parquet(a.filed).astype({"symbol": "string"})
    now = nse_identity.resolve().dropna(subset=["new"]).set_index("old")["new"]
    filed["symbol"] = filed["symbol"].where(filed["symbol"].isin(close.columns), filed["symbol"].map(now))
    rows = nse_indices.read_compact()
    index = rows[rows["key"] == BROAD].set_index("date")["close"].sort_index()
    out = study(close, index, member_mask(history, close.index, list(close.columns)), filed.dropna(subset=["symbol"]))
    if out["results"] < 10_000:
        print(f"only {out['results']} results found: nothing written", file=sys.stderr)
        return 1
    a.out.write_text(json.dumps(out, separators=(",", ":")) + "\n", encoding="utf-8")
    print({k: v for k, v in out.items() if k != "seasons"})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
