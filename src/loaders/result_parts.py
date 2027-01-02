"""The parts of a quarter's profit as the company filed them: data/reference/nse_result_parts.csv, one row per company and quarter, ₹ crore (S398).
Written by scripts/collect_result_parts.py in the job "Results calendar"; read by the new pages' one profit rule (src/newlook/lib/profits.py) and by nothing else.

Our quarters (screener_quarters.csv) come in whole crores and call five different things "other income": interest and dividends, one-offs, a business
sold or split off, the part of companies held in part, and the entries of power regulators. In the filings each stands on its own line
(docs/archive/S387_ONE_PROFIT/filings_1_jan.md). A filing is used only where it is the same quarter as ours: its profit and profit before tax
say so (`agree`); some hold the half year under the quarter's name, and some of our quarters are of the company alone where the filing is the group's.

    other    other income proper        once     one-offs before tax (a loss is negative)     gone     sold or split-off business, after tax
    assoc    part of companies held in part, after tax      regul    regulators' entries, after tax
    pbt      profit before tax, after the one-offs, without `assoc`      tax      net      owners    the owners' part of net (empty: not said)
    lent, held    of the sales of a company that files as a financial one: interest on what it lent; dividends and gains in price of what it holds
    interest, dividend, paper    of `other`, from the cash flow of a half year and a year, so counted since 1 April and in those filings alone:
             interest earned, dividends, gains in the price of what it holds (`paper`; a loss is negative)
    days     empty: the figures are the quarter's. A number: the filing has one column alone and it is longer than a quarter, so many days; of 129
             such filings 112 held the year so far. They may be used where our own quarter says which it is (`agree`), and are never shown by themselves
"""
from __future__ import annotations

from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

from src.core.config import CRORE
from src.core.logger import logger

FILE = Path(__file__).resolve().parents[2] / "data" / "reference" / "nse_result_parts.csv"
LINES = {       # ours: the filing's names, the first that is there
    "sales": ("RevenueFromOperations", "InterestEarned"), "other": ("OtherIncome",), "once": ("ExceptionalItemsBeforeTax", "ExceptionalItems"),
    "assoc": ("ShareOfProfitLossOfAssociatesAndJointVenturesAccountedForUsingEquityMethod", "ShareOfProfitLossOfAssociates"),
    "regul": ("NetMovementInRegulatoryDeferralAccountBalancesRelatedToProfitOrLossAndTheRelatedDeferredTaxMovement",),
    "gone": ("ProfitLossFromDiscontinuedOperationsAfterTax",), "pbt": ("ProfitBeforeTax", "ProfitLossFromOrdinaryActivitiesBeforeTax"), "tax": ("TaxExpense",),
    "net": ("ProfitLossForPeriod", "ProfitLossForThePeriod"), "owners": ("ProfitOrLossAttributableToOwnersOfParent", "ProfitLossAfterTaxesMinorityInterestAndShareOfProfitLossOfAssociates"),
}
FLOWS = {"interest": "AdjustmentsForInterestIncome", "dividend": "AdjustmentsForDividendIncome", "paper": "AdjustmentsForFairValueGainsLosses"}
LENT, HELD = "InterestEarned", {"DividendIncome": 1, "NetGainOnFairValueChanges": 1, "NetLossOnFairValueChanges": -1}
PARTS, SINCE_APRIL, LIVES = [*LINES], [*FLOWS], ["lent", "held"]
FIGURES = PARTS + LIVES + SINCE_APRIL
COLUMNS = ["symbol", "quarter_end", "group", "filed", *FIGURES, "days"]
NAMES = {*(n for names in LINES.values() for n in names), *FLOWS.values(), LENT, *HELD}


def parts(lines: pd.DataFrame) -> pd.DataFrame:
    """One row per company and quarter of `lines` (scripts/collect_result_files.py); of a quarter filed twice the later, the group's before the company's
    own. The quarter is the span of 80 to 100 days that ends on its date; where a filing gives the quarter a wrong first day, its first column (always
    the quarter) is taken. With one column alone that is longer nobody can say whether it is the quarter or the year so far: `days` keeps its length.
    An insurer's filing has none of these lines: its row is empty, so that it is not asked for again."""
    d = lines[lines["line"].isin(NAMES) & (lines["part"] == "") & (lines["end"] == lines["quarter"]) & (lines["start"] != "")].copy()
    d["value"] = pd.to_numeric(d["value"], errors="coerce") / CRORE
    d = d.dropna(subset=["value"])
    first = lambda f: f.drop_duplicates(["file", "line"]).pivot(index="file", columns="line", values="value").reindex(columns=sorted(NAMES))  # noqa: E731
    flow = first(d)
    days = (pd.to_datetime(d["end"]) - pd.to_datetime(d["start"])).dt.days
    d["right"] = days.between(80, 100)
    unsaid = ~d["file"].isin(d.loc[d["right"], "file"])
    quarter = first(d[d["right"] | unsaid])
    profit = d.assign(days=days)[unsaid & d["line"].isin(LINES["net"])].groupby("file")["days"].agg(["size", "first"])

    out = pd.DataFrame({ours: quarter[list(names)].bfill(axis=1).iloc[:, 0] for ours, names in LINES.items()})
    out["lent"], out["held"] = quarter[LENT], sum(quarter[n].fillna(0) * k for n, k in HELD.items()).where(quarter[list(HELD)].notna().any(axis=1))
    for ours, name in FLOWS.items():        # a cash flow takes a gain in price off: it is written with a minus
        out[ours] = -flow[name] if ours == "paper" else flow[name].abs()
    one = lines.drop_duplicates("file").set_index("file")
    out = one[["symbol", "group"]].join(out)
    out["days"] = profit.loc[(profit["size"] == 1) & (profit["first"] > 100), "first"].reindex(out.index)
    out["quarter_end"], out["filed"] = pd.to_datetime(one["quarter"]), pd.to_datetime(one["sent"], errors="coerce").dt.strftime("%Y-%m-%d %H:%M")
    out.loc[out[["sales", "net", "pbt"]].isna().any(axis=1), FIGURES] = np.nan
    out[FIGURES] = out[FIGURES].round(4) + 0.0
    return latest(out.reset_index(drop=True))


def latest(rows: pd.DataFrame) -> pd.DataFrame:
    """One row per company and quarter: the group's before the company's own, of two the later one. A later one that tells the quarter nowhere, its dates
    being wrong (CG Power, March 2025, sent again with April to September 2024 on it), leaves the figures of the one before; its time stands, so that it is
    not asked for again. So does one whose only column is longer than a quarter (`days`), where the one before had the quarter (J&K Bank, September 2026:
    sent again two minutes later with April to September alone)."""
    d = rows.sort_values(["symbol", "quarter_end", "group", "filed"], na_position="first", kind="stable").reset_index(drop=True)
    d["days"] = pd.to_numeric(d["days"], errors="coerce") if "days" in d else np.nan          # the file as it was before 2 January 2027 has no such column
    told, whose = d[["sales", "net", "pbt"]].notna().any(axis=1), [d["symbol"], d["quarter_end"], d["group"]]
    sure = told & d["days"].isna()
    told &= sure | ~sure.groupby(whose).cummax()
    source = d.index.to_series().where(told).groupby(whose).ffill().dropna().astype(int)
    d.loc[source.index, [*FIGURES, "days"]] = d.loc[source, [*FIGURES, "days"]].to_numpy()
    return d.drop_duplicates(["symbol", "quarter_end"], keep="last").reset_index(drop=True)[COLUMNS]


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
    told, at = d[PARTS + LIVES].to_numpy(float), by.cumcount().to_numpy()
    before = np.zeros_like(told)            # of each quarter, the sum of the ones before it in its year, added in their order
    for k in range(1, int(at.max(initial=0)) + 1):
        rows = np.flatnonzero(at == k)
        one = np.nan_to_num(told[rows - 1], nan=0.0, posinf=np.inf, neginf=-np.inf)
        before[rows] = one if k == 1 else before[rows - 1] + one
    less = d[PARTS + LIVES] - before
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
        got = both[before & ~alone & near(both["net_profit"], both["net"])].set_index("row")[FIGURES]
        out = got if out is None else pd.concat([out, got[~got.index.isin(out.index)]])
    return out.sort_index()


def with_associates(rows: pd.DataFrame) -> pd.DataFrame:
    """A bank's form gives its profit before its part of the companies it holds in part; every other form's has that part in it, and so has ours. Kotak's
    profit grew by 26.7% without it and by 26.3% as the bank says it (September 2026). A bank's form is the one whose sales are interest alone; its
    profit must be what is left of the one before tax, so that a form that has the part in already does not get it twice."""
    short = rows["sales"].eq(rows["lent"]) & rows["assoc"].fillna(0).ne(0) & (rows["pbt"] - rows["tax"] - rows["net"]).abs().lt(.05)
    return rows.assign(net=rows["net"].where(~short, (rows["net"] + rows["assoc"]).round(4)))


def read(path: Path = FILE) -> pd.DataFrame | None:
    """The file without its empty rows; None when it is not there or holds nothing: then the one profit rule counts on our own file alone."""
    if not path.exists():
        return None
    try:
        rows = pd.read_csv(path, parse_dates=["quarter_end"]).dropna(subset=["sales", "net", "pbt"])
    except (OSError, ValueError, KeyError) as exc:
        logger.warning("The parts of the filed profits (%s) could not be read: %s.", path.name, type(exc).__name__)
        return None
    return None if rows.empty else with_associates(rows) if {"lent", "assoc", "tax"} <= set(rows.columns) else rows


def known(symbols, end: pd.Timestamp, path: Path = FILE) -> tuple[int, int]:
    """(Of how many of these companies the filing of the quarter has been read, one without these lines, an insurer's, too; how many of them file with
    NSE at all). The rest do so with BSE alone (Abbott India, MCX, Timex: NSE only permits their trading) or, as property trusts, on another form."""
    try:
        f = pd.read_csv(path, usecols=["symbol", "quarter_end"], parse_dates=["quarter_end"])
    except (OSError, ValueError):       # not here, or nothing in it
        return 0, len(set(symbols))
    of = set(symbols) & set(f["symbol"])
    return len(of & set(f.loc[f["quarter_end"] == end, "symbol"])), len(of)
