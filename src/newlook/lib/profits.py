"""A quarter's profit without other income: the site's one profit rule (user, 29 December 2026; docs/archive/S353_PAGES/profit_rule).

Net profit less the other income after the quarter's own tax; banks and lenders as reported. Where that tax lies outside 0 to
60 in 100 (a credit, a one-off) the plain rule gives nonsense, so there it is the profit before tax without other income, less
25 in 100, unless that turns a filed profit into a loss which is unlike the company: then the net profit less three quarters of
the other income stands.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

QUARTERS = Path(__file__).resolve().parents[3] / "data" / "reference" / "screener_quarters.csv"
USUAL_TAX = 0.25
NEAR = pd.Timedelta(days=740)       # the quarters that say what is usual for a company


def read(path: Path = QUARTERS) -> pd.DataFrame:
    """The company results the site holds, one row per company and quarter, oldest first."""
    q = pd.read_csv(path, parse_dates=["quarter_end", "fetched"])
    return q.drop_duplicates(["symbol", "quarter_end"], keep="last").sort_values(["symbol", "quarter_end"], ignore_index=True)


def without_other_income(q: pd.DataFrame, only: pd.Series | None = None) -> pd.Series:
    """The rule, row by row of `q` (read). `only`: the rows asked for; the mend of an odd tax is worked out for those alone."""
    lender = q["sales_label"].astype(str).str.lower().str.startswith("revenue")
    tax, other = q["tax_pct"], q["other_income"]
    plain = q["net_profit"] - other * (1 - tax / 100)
    out = plain.where(~lender & other.notna() & tax.notna(), q["net_profit"])
    odd = ~lender & other.notna() & tax.notna() & ~tax.between(0, 60) & q["pbt"].notna()
    if not odd.any():
        return out
    second = q["net_profit"] - other * (1 - USUAL_TAX)
    mended = (q["pbt"] - other) * (1 - USUAL_TAX)
    calm = out.where(~odd)
    odd = odd if only is None else odd & only
    own = {s: g for s, g in q[q["symbol"].isin(q.loc[odd, "symbol"].unique())].groupby("symbol")["quarter_end"]}
    for i in q.index[odd]:
        ends = own[q.at[i, "symbol"]]
        near = calm[ends.index[(ends - q.at[i, "quarter_end"]).abs() <= NEAR]].dropna()
        usual = float(near.median()) if len(near) >= 3 else np.nan
        a, b = second[i], mended[i]
        unlike = b < 0 < q.at[i, "net_profit"] and a > 0 and usual > 0 and abs(a - usual) < abs(b - usual)
        out[i] = a if unlike else b
    return out


def year_before(end: pd.Timestamp) -> pd.Timestamp:
    return end - pd.DateOffset(years=1) + pd.offsets.MonthEnd(0)


def quarter_of(q: pd.DataFrame, day, enough: float = 0.6) -> pd.Timestamp | None:
    """The newest quarter that most companies had to file by `day` (45 days after it ends, 60 after March) and are in the file."""
    day = pd.Timestamp(day)
    n = q["symbol"].nunique()
    for end in sorted(q["quarter_end"].unique(), reverse=True):
        end = pd.Timestamp(end)
        if end + pd.Timedelta(days=60 if end.month == 3 else 45) <= day and (q["quarter_end"] == end).sum() >= enough * n:
            return end
    return None


def growth(q: pd.DataFrame, end: pd.Timestamp) -> pd.DataFrame:
    """Each company's quarter to `end` beside the same quarter a year before: filed and without other income, ₹ crore;
    `growth` in %, None where there was no profit a year ago. Index: the symbol."""
    q = q.assign(core=without_other_income(q, q["quarter_end"].isin([end, year_before(end)])))
    now, was = (q[q["quarter_end"] == d].set_index("symbol") for d in (end, year_before(end)))
    both = now.index.intersection(was.index)
    out = pd.DataFrame({"filed_now": now.loc[both, "net_profit"], "filed_was": was.loc[both, "net_profit"],
                        "now": now.loc[both, "core"], "was": was.loc[both, "core"]})
    out["growth"] = ((out["now"] / out["was"] - 1) * 100).where(out["was"] > 0)
    return out.dropna(subset=["now", "was"])
