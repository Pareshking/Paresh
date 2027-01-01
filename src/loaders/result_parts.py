"""The parts of a quarter's profit as the company filed them: data/reference/nse_result_parts.csv, one row per company and quarter, ₹ crore (S398).

Our quarters (screener_quarters.csv) come in whole crores and call five different things "other income": interest and dividends, one-offs, a business
sold or split off, the part of companies held in part, and the entries of power regulators. In the filings each stands on its own line
(docs/archive/S387_ONE_PROFIT/filings_1_jan.md). A filing is used only where it is the same quarter as ours: its profit and profit before tax
say so (`agree`); some hold the half year under the quarter's name, and some of our quarters are of the company alone where the filing is the group's.

    other    other income proper        once     one-offs before tax (a loss is negative)     gone     sold or split-off business, after tax
    assoc    part of companies held in part, after tax      regul    regulators' entries, after tax
    pbt      profit before tax, after the one-offs, without `assoc`      tax      net      owners    the owners' part of net (empty: not said)
"""
from __future__ import annotations

from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

from src.core.config import CRORE

FILE = Path(__file__).resolve().parents[2] / "data" / "reference" / "nse_result_parts.csv"
LINES = {       # ours: the filing's names, the first that is there
    "sales": ("RevenueFromOperations", "InterestEarned"), "other": ("OtherIncome",), "once": ("ExceptionalItemsBeforeTax", "ExceptionalItems"),
    "assoc": ("ShareOfProfitLossOfAssociatesAndJointVenturesAccountedForUsingEquityMethod", "ShareOfProfitLossOfAssociates"),
    "regul": ("NetMovementInRegulatoryDeferralAccountBalancesRelatedToProfitOrLossAndTheRelatedDeferredTaxMovement",),
    "gone": ("ProfitLossFromDiscontinuedOperationsAfterTax",), "pbt": ("ProfitBeforeTax", "ProfitLossFromOrdinaryActivitiesBeforeTax"), "tax": ("TaxExpense",),
    "net": ("ProfitLossForPeriod", "ProfitLossForThePeriod"), "owners": ("ProfitOrLossAttributableToOwnersOfParent", "ProfitLossAfterTaxesMinorityInterestAndShareOfProfitLossOfAssociates"),
}
PARTS = list(LINES)
COLUMNS = ["symbol", "quarter_end", "kind", "group", "filed", *PARTS]


def parts(lines: pd.DataFrame) -> pd.DataFrame:
    """One row per company and quarter of `lines` (scripts/collect_result_files.py). The quarter is the span of 80 to 100 days that ends on its
    date; where a filing gives the quarter a wrong first day, its first column (always the quarter) is taken."""
    want = {name: (ours, i) for ours, names in LINES.items() for i, name in enumerate(names)}
    d = lines[lines["line"].isin(list(want)) & (lines["part"] == "") & (lines["end"] == lines["quarter"]) & (lines["start"] != "")].copy()
    d["value"] = pd.to_numeric(d["value"], errors="coerce")
    d = d.dropna(subset=["value"])
    days = (pd.to_datetime(d["end"]) - pd.to_datetime(d["start"])).dt.days
    d["right"] = days.between(80, 100)
    d = d[d["right"] | ~d["file"].isin(d.loc[d["right"], "file"])]
    d["part_"], d["at"] = d["line"].map(lambda n: want[n][0]), d["line"].map(lambda n: want[n][1])
    d = d.reset_index(names="row").sort_values(["at", "row"], kind="stable").drop_duplicates(["file", "part_"])
    out = d.pivot(index="file", columns="part_", values="value").reindex(columns=PARTS) / CRORE
    one = lines.drop_duplicates("file").set_index("file")
    out.insert(0, "symbol", one["symbol"])
    out.insert(1, "quarter_end", pd.to_datetime(one["quarter"]))
    out.insert(2, "kind", pd.Series(one.index.str.extract(r"FILING_([A-Z_]*?)_\d")[0].to_numpy(), index=one.index))
    out.insert(3, "group", one["group"])
    out.insert(4, "filed", pd.to_datetime(one["sent"], errors="coerce").dt.strftime("%Y-%m-%d"))
    out = out.dropna(subset=["sales", "net", "pbt"]).reset_index(drop=True)
    out[PARTS] = out[PARTS].round(4)
    return out.drop_duplicates(["symbol", "quarter_end"], keep="last").sort_values(["symbol", "quarter_end"], ignore_index=True)[COLUMNS]


def near(a: pd.Series, b: pd.Series, by: float = 1.25, part: float = .01) -> pd.Series:
    """Within `by` ₹ crore or `part` of the figure: ours are rounded to whole crores, and some are restated by a little."""
    return (a - b).abs() <= np.maximum(by, part * b.abs())


def quarters_alone(filed: pd.DataFrame) -> pd.DataFrame:
    """The filings again as what they are when they held the half year or the nine months under the quarter's name: less the quarters of that
    financial year before it. Only rows with every quarter before; `agree` says which of the two a filing is."""
    year = filed["quarter_end"] - pd.offsets.DateOffset(months=3)
    d = filed.assign(year=year.dt.year, at=year.dt.quarter).sort_values(["symbol", "year", "at"])
    by = d.groupby(["symbol", "year"])
    whole = by["at"].transform("first").eq(1) & by.cumcount().add(1).eq(d["at"]) & (d["at"] > 1)
    less = d[PARTS] - by[PARTS].transform(lambda s: s.fillna(0).cumsum().shift(fill_value=0))
    return d.assign(**less)[whole].drop(columns=["year", "at"])


def agree(quarters: pd.DataFrame, filed: pd.DataFrame) -> pd.DataFrame:
    """The filings that are our quarter, by the index of `quarters`: the profit and, but for lenders, the profit before tax are the same. Ours adds
    to the latter what a filing keeps below it (`assoc`, `gone`, `regul`), not always. Sales are not asked: a brewer files them with the duty in
    them, ours are without."""
    out = None
    for of in (filed, quarters_alone(filed)):
        both = quarters[["symbol", "quarter_end", "basis", "sales_label", "sales", "pbt", "net_profit"]].reset_index(names="row").merge(of, on=["symbol", "quarter_end"], suffixes=("_ours", ""))
        lender = both["sales_label"].astype(str).str.lower().str.startswith("revenue")
        ours, pbt = both["pbt_ours"], both["pbt"]
        before = lender | ours.isna()
        for more in product((0, 1), repeat=3):
            before |= near(ours, pbt + sum(both[c].fillna(0) * k for c, k in zip(("assoc", "gone", "regul"), more)))
        # ours of the company alone, the filing of its group: the same only where sales and both profits are, to the crore (a subsidiary at rest)
        exact = near(both["net_profit"], both["net"], .6, 0) & near(ours, pbt, .6, 0) & near(both["sales_ours"], both["sales"], .6, 0)
        alone = both["basis"].eq("standalone") & both["group"].astype(bool) & ~exact
        got = both[before & ~alone & near(both["net_profit"], both["net"])].set_index("row")[PARTS + ["kind", "filed"]]
        out = got if out is None else pd.concat([out, got[~got.index.isin(out.index)]])
    return out.sort_index()


def read(path: Path = FILE) -> pd.DataFrame | None:
    """The file, None when it is not there."""
    return pd.read_csv(path, parse_dates=["quarter_end"]) if path.exists() else None
