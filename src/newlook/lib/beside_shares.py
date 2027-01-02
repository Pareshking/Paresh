"""Gold, government bonds and cash beside the Nifty 500: one sum on the day of the record, equal monthly payments, one payment a year since 2008.

The four series are closes by day. Gold is a fund's price, its split taken out; bonds are an index of government bonds of four to eight years, its
interest counted in; cash is an index of money lent overnight. None carries a fund's costs but gold. The Nifty 500 is its price: dividends are left
out. `with_dividends` is the exchange's own level with them (S461); where that is not held, an estimate: each day's share of the yearly dividend
the exchange printed that day.
"""
from __future__ import annotations

import pandas as pd

from src.newlook.lib import index_past as ip
from src.newlook.lib.book_figures import iso, number, to_show
from src.newlook.lib.index_counts import own_level

SINCE = 2008                # the first whole year gold's price is held
LATE = 7                    # days a series may be behind the shares


def with_dividends(close: pd.Series, dividend_yield: pd.Series) -> pd.Series:
    """The close with each day's part of the yearly dividend added, % a year as printed; days without one carry the last."""
    y = dividend_yield.reindex(close.index).ffill().bfill()             # before the first one printed (2012): that one
    days = pd.Series(close.index, index=close.index).diff().dt.days.fillna(0)
    return (1 + close.pct_change(fill_method=None).fillna(0) + y / 100 * days / 365).cumprod()


def change(s: pd.Series, start, end) -> float | None:
    a, b = s[:start], s[:end]
    old = pd.Timedelta(days=LATE)
    if a.empty or b.empty or pd.Timestamp(start) - a.index[-1] > old or pd.Timestamp(end) - b.index[-1] > old:
        return None
    return float(b.iloc[-1] / a.iloc[-1] - 1) * 100


def by_first_year(series: dict[str, pd.Series], day: pd.Timestamp) -> list[list]:
    """[first year, lakh paid in, what it became in each series in lakh]: one lakh at the first close of each year from then on. A series whose first
    close of this year has not come gets this year's lakh at its last one: paid in, and worth a lakh."""
    worth = {}
    for name, s in series.items():
        first = s[f"{SINCE}-01-01":].groupby(s[f"{SINCE}-01-01":].index.year).first()
        first.loc[day.year] = first.get(day.year, s[:day].iloc[-1])
        worth[name] = (s[:day].iloc[-1] / first)[::-1].cumsum()[::-1]
    return [[int(y), day.year - int(y) + 1, *(number(w[y]) for w in worth.values())] for y in next(iter(worth.values())).index if all(y in w.index for w in worth.values())]


def figures(broad: pd.Series, dividend_yield: pd.Series | None, record, day: pd.Timestamp, gold: pd.Series, bonds: pd.Series, cash: pd.Series, months=(),
            own: pd.Series | None = None) -> dict | None:
    """None when gold's price is not held up to the day. `months`: the days whose twelve months the table of changes shows. `own`: the exchange's own
    level of the Nifty 500 with dividends."""
    if gold.empty or day - gold.index[-1] > pd.Timedelta(days=LATE):
        return None
    broad = broad.dropna()[:day]
    of = {"gold": gold, "bonds": bonds, "cash": cash, "index": broad}
    three = {k: (ip.saving(s, (3,)) if len(s) else {}).get("3") for k, s in of.items()}
    late = {k: s.empty or day - s.index[-1] > pd.Timedelta(days=LATE) for k, s in of.items()}
    rows = by_first_year({"index": broad, "gold": gold}, day)
    whole = own_level(own, broad[f"{SINCE}-01-01":])
    guessed = whole is None
    if guessed and dividend_yield is not None and dividend_yield.notna().any():
        whole = with_dividends(broad, dividend_yield)
    return {"record": {k: None if record is None else to_show(change(s, record, day), 1) for k, s in of.items()},
            "monthly": {k: v["now"] if v and not late[k] else None for k, v in three.items()},
            "years": rows, "with_dividends": None if whole is None or not rows else by_first_year({"index": whole, "gold": gold}, day)[0][2], "estimated": guessed,
            "under": [to_show((gold.iloc[-1] / gold.max() - 1) * 100, 1), iso(gold.idxmax())], "to": iso(gold.index[-1]),
            "twelve": [number(change(gold, d - pd.DateOffset(years=1), d)) for d in months]}
