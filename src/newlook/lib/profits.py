"""A quarter's profit without other income: the site's one profit rule (user, 29 December 2026; docs/archive/S353_PAGES/profit_rule).

Net profit less the other income after the quarter's own tax; banks and lenders as reported. Where that tax lies outside 0 to
60 in 100 (a credit, a one-off) the plain rule gives nonsense, so there it is the profit before tax without other income, less
25 in 100, unless that turns a filed profit into a loss which is unlike the company: then the net profit less three quarters of
the other income stands.

Where the company's filing is at hand as data (since March 2025, src/loaders/result_parts.py, S398) its own lines are counted instead: out go other
income proper, one-offs and a business sold or split off; the part of companies held in part and the regulators' entries of a power company stay,
they are the business. Our file adds all five up as other income.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src.core.logger import logger
from src.loaders import result_parts

QUARTERS = Path(__file__).resolve().parents[3] / "data" / "reference" / "screener_quarters.csv"
COLUMNS = {"symbol": "object", "quarter_end": "datetime64[ns]", "basis": "object", "sales_label": "object", "sales": "float64", "operating_profit": "float64", "pbt": "float64",
           "net_profit": "float64", "other_income": "float64", "tax_pct": "float64", "eps": "float64", "fetched": "datetime64[ns]"}
USUAL_TAX = 0.25
NEAR = pd.Timedelta(days=740)       # the quarters that say what is usual for a company


def read(path: Path = QUARTERS) -> pd.DataFrame:
    """The company results the site holds, one row per company and quarter, oldest first; beside them, as `f_...`, the parts of the profit from the
    company's own filing where it is the same quarter (nse_result_parts.csv in the same folder; no such columns without the file). No rows, and a line
    in the log, where the file is not here or holds its heading alone: then no quarter is known (`quarter_of`), and each page says so."""
    try:
        q = pd.read_csv(path, parse_dates=["quarter_end", "fetched"])
    except (OSError, ValueError) as exc:
        logger.warning("New look: %s could not be read (%s): no company's results are known.", Path(path).name, type(exc).__name__)
        return pd.DataFrame(columns=list(COLUMNS)).astype(COLUMNS)
    if q.empty:
        logger.warning("New look: %s holds no row: no company's results are known.", Path(path).name)
        return q.reindex(columns=list(COLUMNS)).astype(COLUMNS)
    q = q.drop_duplicates(["symbol", "quarter_end"], keep="last").sort_values(["symbol", "quarter_end"], ignore_index=True)
    filed = result_parts.read(Path(path).with_name(result_parts.FILE.name))
    return q if filed is None else q.join(result_parts.agree(q, filed).add_prefix("f_"))


def from_the_filing(q: pd.DataFrame) -> pd.Series:
    """The profit without other income from the lines of the filing (`f_...`), NaN where there is none.

    A one-off takes its tax with it only where the quarter's tax says so: where it is nearer to the usual rate counted on the profit after the
    one-off than on the profit before it. A loss that brought no tax back bears none. A tax credit that a power company hands on to its customers
    stands in two lines, tax and regulator, and is one thing. Where the tax is still outside 0 to 60 in 100: the usual rate."""
    n = {c: q[f"f_{c}"].fillna(0) for c in result_parts.PARTS}
    handed = (n["tax"] < 0) & (n["regul"] < 0) & (n["regul"].abs() > .5 * n["pbt"].abs())
    tax, base = n["tax"] - n["regul"].where(handed, 0), n["pbt"] + n["regul"].where(~handed, 0)
    before = base - n["once"]
    a, b = tax / base.where(base != 0), tax / before.where(before != 0)
    back = ((a - USUAL_TAX).abs() < (b - USUAL_TAX).abs()) & (n["once"] != 0)
    rate = a.where(back, b)
    rate = rate.mask((before <= 0) & (tax >= 0) | rate.between(-.02, 0), 0)
    core = n["net"] - n["gone"] - n["once"] * (1 - rate).where(back, 1) - n["other"] * (1 - rate)
    usual = (before - n["other"]) * (1 - USUAL_TAX) + n["assoc"]
    return core.where(rate.between(0, .6), usual).where(q["f_net"].notna())


def without_other_income(q: pd.DataFrame, only: pd.Series | None = None) -> pd.Series:
    """The rule, row by row of `q` (read). `only`: the rows asked for; the mend of an odd tax is worked out for those alone."""
    lender = q["sales_label"].astype(str).str.lower().str.startswith("revenue")
    tax, other = q["tax_pct"], q["other_income"]
    plain = q["net_profit"] - other * (1 - tax / 100)
    out = plain.where(~lender & other.notna() & tax.notna(), q["net_profit"])
    odd = ~lender & other.notna() & tax.notna() & ~tax.between(0, 60) & q["pbt"].notna()
    if "f_net" in q:
        filed = from_the_filing(q).where(~lender)
        out, odd = filed.fillna(out), odd & filed.isna()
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


def growth(q: pd.DataFrame, end: pd.Timestamp | None) -> pd.DataFrame:
    """Each company's quarter to `end` beside the same quarter a year before: filed and without other income, ₹ crore;
    `growth` in %, None where there was no profit a year ago. Index: the symbol. No rows without a quarter."""
    if end is None:
        return pd.DataFrame(columns=["filed_now", "filed_was", "now", "was", "growth"], dtype=float)
    q = q.assign(core=without_other_income(q, q["quarter_end"].isin([end, year_before(end)])))
    now, was = (q[q["quarter_end"] == d].set_index("symbol") for d in (end, year_before(end)))
    both = now.index.intersection(was.index)
    out = pd.DataFrame({"filed_now": now.loc[both, "net_profit"], "filed_was": was.loc[both, "net_profit"],
                        "now": now.loc[both, "core"], "was": was.loc[both, "core"]})
    out["growth"] = ((out["now"] / out["was"] - 1) * 100).where(out["was"] > 0)
    return out.dropna(subset=["now", "was"])
