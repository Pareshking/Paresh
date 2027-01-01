#!/usr/bin/env python3
"""The long runs behind the Backtest page (S388): every single change on five review days and at two costs, and the random picks.

    python scripts/run_backtest_page_studies.py changes OUT.jsonl [--until 16:15]
    python scripts/run_backtest_page_studies.py luck OUT.jsonl [--until 16:15]

Each result is one line, written as it is made: a run that is stopped goes on where it was. `--until` is a UTC time of today after which
no new run begins. No rule is chosen here; what the lines mean is worked out by scripts/build_backtest_page_figures.py.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.engine.metrics import max_drawdown  # noqa: E402
from src.engine.owntest import account as ac  # noqa: E402
from src.engine.owntest import changes as ch  # noqa: E402
from src.engine.owntest import settings as st  # noqa: E402
from src.engine.owntest.results import monthly  # noqa: E402

DAYS, TIMES, PICKS = (0, 3, 6, 9, 12), (1.0, 2.0), {"filters": 1000, "none": 1000, "sales": 500}
NO_FILTERS = {"buyavg": "off", "buyhigh": "off", "keepavg": "off", "keephigh": "off"}


def facts(a: ac.Account) -> dict:
    line = a.line
    years = (line.index[-1] - line.index[0]).days / 365.25
    m = monthly(line)
    fall = lambda x: round(100 * max_drawdown(x), 3)
    return dict(a_year=round(100 * (float(line.iloc[-1] / line.iloc[0]) ** (1 / years) - 1), 4), fall=fall(line), fall_before=fall(line[:"2009-12-31"]), fall_since=fall(line["2009-12-31":]),
                cash=round(float(np.mean([q["cash"] for q in a.reviews])), 5), trades=sum(x.sold is not None for x in a.trades), reviews=len(a.reviews),
                first=str(m.index[0]), months=[round(float(x), 7) for x in m])


class Chance:
    """Random shares in the rules' place: `drop`, the chance a held one is let go; or as many sales as the rules made, at random."""

    def __init__(self, seed: int, drop: float = 0.0, sales: list[int] | None = None, may: np.ndarray | None = None):
        self.rng, self.drop, self.sales, self.may = np.random.default_rng(seed), drop, sales, may

    def score(self, m, s):
        return s if self.sales is not None else self.rng.random(len(s))

    def keep(self, m, held, place, room, n):
        if self.sales is not None:
            c = self.sales[m] if m < len(self.sales) else 0
            mixed = [int(j) for j in self.rng.permutation(np.array(held, int))]
            return [j for j in mixed[c:] if room.takes(j)][:n]
        return [j for j in held if j in place and self.rng.random() >= self.drop and room.takes(j)][:n]

    def new(self, m, j, units):
        return j not in units and (self.may is None or bool(self.may[m, j]))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("changes", "luck"))
    ap.add_argument("out")
    ap.add_argument("--until")
    ap.add_argument("--to", default=None, help="the last month YYYY-MM; the last whole month on file when it is left out")
    ap.add_argument("--end", default=None, help="count to this day in the middle of a month instead")
    a = ap.parse_args()
    from src.engine.owntest import files

    out = Path(a.out)
    have = {tuple(json.loads(x)["key"]) for x in out.read_text().splitlines() if x.endswith("}")} if out.exists() else set()
    p, base = files.panel(), {"to": str((pd.Period(a.to, "M") - st.FIRST_BOOK).n + 1)} if a.to else {}
    late = (lambda: datetime.now(UTC).strftime("%H:%M") >= a.until) if a.until else (lambda: False)
    t0, n = time.time(), 0

    def save(f, key, got):
        nonlocal n
        n += 1
        f.write(json.dumps({"key": list(key), **got}, separators=(",", ":")) + "\n")
        f.flush()
        if n % 50 == 0:
            print(f"{n} runs, {time.time() - t0:.0f} s, last {key}", flush=True)

    with out.open("a") as f:
        if a.what == "changes":
            todo = [("live", {}), *((k, ch.settings(k)) for k in ch.CHANGES)]
            sets = [(f"set {s}", s) for s in st.PRESETS if s != "live"]
            for k in DAYS:                                              # a day at a time: its scores are read once
                day = {"day": str(k)} if k else {}
                for name, c in [*todo, *sets]:
                    rules = (st.make({**base, **day}, c) if isinstance(c, str) else st.make({**base, **day, **c})).rules
                    for t in TIMES:
                        if (name, k, t) in have:
                            continue
                        if late():
                            print("the time is up")
                            return 0
                        save(f, (name, k, t), facts(ac.run(p, rules, end=a.end, tax=False, times=t)))
        else:
            rules, free = st.make(base).rules, st.make({**base, **NO_FILTERS}).rules
            live = ac.run(p, rules, end=a.end, tax=False)
            sales = [len(q["sold"]) for q in live.reviews]
            at, _, days = p.days(rules, a.end)
            may = ac.readings(p, rules, at, days).may
            drop = float(np.mean(sales)) / rules.shares
            for s in range(max(PICKS.values())):
                for name, many in PICKS.items():
                    if s >= many or (name, s) in have:
                        continue
                    if late():
                        print("the time is up")
                        return 0
                    pick = Chance(1000 + s, sales=sales, may=may) if name == "sales" else Chance(1000 + s, drop)
                    got = facts(ac.run(p, free if name == "none" else rules, end=a.end, tax=False, pick=pick))
                    save(f, (name, s), {k: got[k] for k in ("a_year", "fall", "trades")})
    print(f"done: {n} runs, {time.time() - t0:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
