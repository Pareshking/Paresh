"""Is "leave out the most traded" really "leave out the largest companies"? (S329). Read-only research.

    python scripts/research/full_large.py OUT DIR nifty_500

Asked AFTER the full backtest showed the rule adding on the broad lists and costing inside the Midcap 150, Smallcap 250 and Microcap 250
(24 Dec 2026, 22:35 UTC), so its answer is a lead, not a finding. Four forms on 200 random rule sets with no traded-value rule of their
own, and on the best mix: not in the most traded 20%; not a member of the Nifty 100 on the day; neither; and only those that are both left out.
"""
from __future__ import annotations

import logging
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import full_report as fr  # noqa: E402
import full_test as ft  # noqa: E402
import strategy_lab as sl  # noqa: E402


def main(out: Path, folder: str, key: str, sets: int = 200, days=(0, 2, 4)) -> None:
    from src.engine import index_universe as iu
    from src.engine.backtester import _index_mask
    ft.F = f = ft.Field(folder, key)
    lab, hist, memo = f.lab, iu.index_history("nifty_100"), {}
    large = np.zeros(lab.px.shape, bool)
    for i in range(lab.start - 1, f.end):
        m = _index_mask(hist, lab.cols, lab.dates[i], memo)
        if m is not None:
            large[i] = m.to_numpy(bool)
    print(key, "members in the Nifty 100 on an average day:", round((large & lab.member)[lab.start:f.end].sum(1).mean(), 1), "; of the most traded 20%, share that is in the Nifty 100:",
          f"{(large & lab.member & (lab.pct_value > .8))[lab.start:f.end].sum() / (lab.member & (lab.pct_value > .8))[lab.start:f.end].sum():.0%}")
    busy = lab.pct_value > .8
    forms = {"not the most traded 20%": ~busy, "not in the Nifty 100": ~large, "neither": ~busy & ~large,
             "only the Nifty 100 of the most traded left out": ~(busy & large)}
    month = lambda e: np.log(e).resample("ME").last().diff()   # noqa: E731

    def table(rules: list, days) -> pd.DataFrame:
        gaps = {nm: [] for nm in forms}
        for s in rules:
            plain = [month(ft.simulate(s, k)) for k in days]
            for nm, gate in forms.items():
                gaps[nm].append(sum(month(ft.simulate(s, k, gate=gate)) - p for k, p in zip(days, plain, strict=True)) / len(days))
        rows = {}
        for nm, g in gaps.items():
            each = pd.concat(g, axis=1).dropna()
            m = each.mean(axis=1)
            draw = m.to_numpy()[fr.resamples(len(m))].mean(1) * 1200
            rows[nm] = {"adds, points a year": 1200 * m.mean(), "t": 1200 * m.mean() / draw.std(ddof=0), "positive in % of histories": 100 * (draw > 0).mean(), "sets it helps %": 100 * (each.mean() > 0).mean(),
                        "2010-17": 1200 * m.loc[:"2017"].mean(), "2018-26": 1200 * m.loc["2018":].mean(), "since 2022": 1200 * m.loc["2022":].mean()}
        return pd.DataFrame(rows).T.round(2)
    plain = {"no most traded": 0.0}
    print("\non the best mix without its traded-value rule, five review days\n", table([{**ft.MIX, **plain}], range(5)).to_string())
    print("% a year after tax:", {nm: round(100 * np.mean([sl.cagr(ft.simulate({**ft.MIX, **plain}, k, gate=g)) for k in range(5)]), 1) for nm, g in {"as it is": None, **forms}.items()}, flush=True)
    print(f"\non {sets} random rule sets, {len(days)} review days\n", table([{**s, **plain} for s in ft.draws(2000)[:sets]], days).to_string(), flush=True)


if __name__ == "__main__":
    warnings.filterwarnings("ignore")
    logging.disable(logging.WARNING)
    pd.set_option("display.width", 250, "display.max_columns", 60)
    main(Path(sys.argv[1]), sys.argv[2], sys.argv[3])
