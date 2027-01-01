"""What the companies of a list earned and sold in a quarter, beside the same quarter a year before: the whole list added together, and its middle
company. Profit without other income (lib/profits.py, the site's one rule). Market and Indices both count with this, so that they cannot differ."""
from __future__ import annotations

import pandas as pd

from src.engine.earnings_review import TATA
from src.newlook.lib import profits
from src.newlook.lib.book_figures import number

# Tata Motors was split on 1 October 2025: beside a year before, these quarters compare one company with two.
SPLIT = {"2025-09-30", "2025-12-31", "2026-09-30"}


def wide(q: pd.DataFrame) -> tuple[profits.Counted, pd.DataFrame]:
    """(profit without other income, sales) by quarter end and company."""
    return profits.wide(q), q.pivot(index="quarter_end", columns="symbol", values="sales").sort_index()


def _beside(f: profits.Counted | pd.DataFrame, end: pd.Timestamp, who: list[str]) -> tuple[pd.Series, pd.Series]:
    was = profits.year_before(end)
    a, b = (x.reindex(who) for x in (f.alike(end, was) if isinstance(f, profits.Counted) else (f.loc[end], f.loc[was])))
    ok = a.notna() & b.notna()
    return a[ok], b[ok]


def counted(who, end: pd.Timestamp) -> list[str]:
    """The companies of the list that can be set beside a year before."""
    return sorted(s for s in who if not (f"{end:%Y-%m-%d}" in SPLIT and s in TATA))


def grown(core: profits.Counted, sales: pd.DataFrame, who, end: pd.Timestamp) -> dict | None:
    """Growth in percent: `sum` and `middle` of profit, `sold` and `sold_middle` of sales; how many were counted, and how many of 100 earned more.
    The middle one is of the companies with a profit a year ago."""
    was = profits.year_before(end)
    if end not in core.index or was not in core.index:
        return None
    a, b = _beside(core, end, counted(who, end))
    if not len(a):
        return None
    x, y = _beside(sales, end, counted(who, end))
    each = ((a / b - 1) * 100)[b > 0]
    return {"sum": number((a.sum() / b.sum() - 1) * 100, 4) if b.sum() > 0 else None, "middle": number(each.median(), 4), "sold": number((x.sum() / y.sum() - 1) * 100, 4) if y.sum() > 0 else None,
            "sold_middle": number(((x / y - 1) * 100)[y > 0].median(), 4), "n": len(a), "more": number((a > b).mean() * 100, 1)}


def why(core: profits.Counted, sectors: dict[str, str], who, end: pd.Timestamp, two: int = 2) -> dict | None:
    """The two sectors that lift the sum most (it is lowest without them): how many companies, by how much they grew, their part of the rise, and
    what the sum is without them. None when the sum did not rise."""
    a, b = _beside(core, end, counted(who, end))
    rise = a.sum() - b.sum()
    if not len(a) or rise <= 0 or b.sum() <= 0:
        return None
    of = pd.Series({s: sectors.get(s) for s in a.index})
    now, was = a.groupby(of).sum(), b.groupby(of).sum()
    without = ((a.sum() - now) / (b.sum() - was)).where(b.sum() - was > 0).dropna().sort_values()
    on = of.isin(without.index[:two])
    if len(without) <= two or b[on].sum() <= 0 or b[~on].sum() <= 0:
        return None
    return {"sectors": list(without.index[:two]), "n": int(on.sum()), "grew": number((a[on].sum() / b[on].sum() - 1) * 100, 0), "part": number((a[on].sum() - b[on].sum()) / rise * 100, 0),
            "rest": number((a[~on].sum() / b[~on].sum() - 1) * 100, 0)}
