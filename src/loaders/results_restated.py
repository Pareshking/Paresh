"""Quarters that a company counted anew later: data/reference/results_restated.csv, read from its own newer filing (S463, F118). Kept by hand.

Our results come quarter by quarter as they were filed first. A merger, a new accounting standard or an old error lets a company print last year's figures
anew beside this year's; ours then set two ways of counting side by side. Bosch, which bought a sister company in July 2026: of its year's profit
\u20b91,103 crore came from the two quarters to March without that company and the rest with it; counted alike those two made \u20b91,430 crore.

One row a case, \u20b9 crore, the lines named as in src/loaders/result_parts.py, with the filing (`source`) and its reason (`why`):

    quarters 1   the company prints that quarter itself: its figures take the place of ours (`put_in`)
    quarters 2   it prints the year and its first half only: what the two quarters to `quarter_end` made together. Each page shows them as filed first;
                 a year's profit is added up with the new sum (`of_the_year`)
    was          our own figure on the day of reading. A row counts only while ours still says that: once our source has the new figures it is silent
    told         the day of the filing: a count for an earlier day does not know it
    operating    as our file counts it, before interest, wear and tax; empty where the filing does not tell
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src.core.logger import logger
from src.loaders.result_parts import PARTS

FILE = Path(__file__).resolve().parents[2] / "data" / "reference" / "results_restated.csv"
BELOW = ["assoc", "regul", "gone"]      # what a filing keeps under the profit before tax and our file adds to it
EACH = 0.6                              # ours are whole crores


def read(path: Path = FILE) -> pd.DataFrame:
    """The file; no rows where it is not here or cannot be read: then every quarter stays as it was filed first."""
    try:
        return pd.read_csv(path, parse_dates=["quarter_end", "told"])
    except (OSError, ValueError, KeyError) as exc:
        if Path(path).exists():
            logger.warning("The quarters counted anew (%s) could not be read: %s.", Path(path).name, type(exc).__name__)
        return pd.DataFrame(columns=["symbol", "quarter_end", "quarters", "was", "told", *PARTS, "eps", "operating"])


def as_ours(r: pd.DataFrame) -> pd.DataFrame:
    """The lines of a filing by the names and in the sums of our own file (screener_quarters.csv)."""
    below = r[BELOW].fillna(0).sum(axis=1)
    pbt = r["pbt"] + below
    return pd.DataFrame({"sales": r["sales"], "pbt": pbt, "net_profit": r["net"], "other_income": r["other"] + r["once"].fillna(0) + below,
                         "tax_pct": (r["tax"] / pbt.abs() * 100).where(pbt != 0), "eps": r["eps"]}, index=r.index)


def put_in(q: pd.DataFrame, r: pd.DataFrame) -> pd.DataFrame:
    """Our quarters (`q`, one row a company and quarter, with the lines of the filings as `f_...` where held) with the ones a company counted anew, and for
    `of_the_year` the two together: `h_...`, half of their sum on each row, and `anew`, the day it was filed. Half is no figure of either and is not shown."""
    at = pd.Series(q.index, index=pd.MultiIndex.from_frame(q[["symbol", "quarter_end"]]))
    at, q = at[~at.index.duplicated(keep="last")], q.copy()
    q["anew"] = pd.NaT
    for x, own in zip(r.itertuples(index=False), as_ours(r).itertuples(index=False), strict=True):
        ends = [x.quarter_end - pd.offsets.QuarterEnd(k) for k in range(int(x.quarters))]
        if any((x.symbol, d) not in at.index for d in ends):
            continue
        rows = [at[(x.symbol, d)] for d in ends]
        if not abs(q.loc[rows, "net_profit"].sum() - x.was) <= EACH * len(rows):
            continue
        new = own._asdict()
        filed = {f"f_{c}": getattr(x, c) for c in PARTS} if "f_net" in q and x.sales == x.sales else {}
        if len(rows) == 1:
            new["operating_profit"] = x.operating
            q.loc[rows[0], [*new, *filed]] = [*new.values(), *filed.values()]
        else:
            half = {f"h_{k}": v / 2 for k, v in (new | filed).items()}
            for c in half:
                if c not in q:
                    q[c] = np.nan
            q.loc[rows, [*half]] = [list(half.values())] * len(rows)
            q.loc[rows, "anew"] = x.told
    return q


def of_the_year(rows: pd.DataFrame, day: pd.Timestamp) -> pd.DataFrame:
    """`rows` for a count of four quarters together on `day`: the two a company counted anew by what they make now, half on each."""
    if "anew" not in rows or not (now := rows["anew"].le(day)).any():
        return rows
    rows = rows.copy()
    for c in [c for c in rows if c.startswith("h_")]:
        own = c.removeprefix("h_")
        rows[own] = rows[c].where(now & rows["h_net_profit"].notna() & (rows[c].notna() | own.startswith("f_")), rows[own])
    return rows
