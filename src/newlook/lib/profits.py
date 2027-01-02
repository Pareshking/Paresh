"""A quarter's profit without other income: the site's one profit rule (user, 29 December 2026; docs/archive/S353_PAGES/profit_rule).

Net profit less the other income after the quarter's own tax; banks and other lenders, insurers and holding companies as reported (`as_reported`,
S448: in growth, in profit a share and in price to profit alike; HDFC Life grew by 0.3% in one column and by 15.4% in the next). Where that tax lies outside 0 to
60 in 100 (a credit, a one-off) the plain rule gives nonsense, so there it is the profit before tax without other income, less
25 in 100, unless that turns a filed profit into a loss which is unlike the company: then the net profit less three quarters of
the other income stands.

Where the company's filing is at hand as data (since March 2025, src/loaders/result_parts.py, S398) its own lines are counted instead: out go other
income proper, one-offs and a business sold or split off; the part of companies held in part and the regulators' entries of a power company stay,
they are the business. Our file adds all five up as other income.

Two quarters are set side by side by one way of counting: by the filings where both have one, else both by our file alone (`alike`, `Counted`), or the
change of the way would stand there as growth: in the quarters of 2025 the middle company's growth would read 1 point too high, the sum 3. And a
per cent is said only from a profit that bears it (S364): whole crores give it to 3 points from ₹30 crore, below that exact figures alone.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from src.core import once
from src.core.logger import logger
from src.loaders import result_parts, results_restated

QUARTERS = Path(__file__).resolve().parents[3] / "data" / "reference" / "screener_quarters.csv"
TRADES = "nse_classification.csv"   # beside it: which company is an insurer or a holding company
COLUMNS = {"symbol": "object", "quarter_end": "datetime64[ns]", "basis": "object", "sales_label": "object", "sales": "float64", "operating_profit": "float64", "pbt": "float64",
           "net_profit": "float64", "other_income": "float64", "tax_pct": "float64", "eps": "float64", "fetched": "datetime64[ns]"}
USUAL_TAX = 0.25
SOUND = (0, .6)                     # a quarter's tax that can be one on its profit
SMALL = 30                          # ₹ crore a year ago: below it a growth counted from whole crores is off by more than 3 points in one case of two
NEAR = pd.Timedelta(days=740)       # the quarters that say what is usual for a company


def read(path: Path = QUARTERS) -> pd.DataFrame:
    """The company results the site holds, one row per company and quarter, oldest first; beside them, as `f_...`, the parts of the profit from the
    company's own filing where it is the same quarter (nse_result_parts.csv in the same folder; no such columns without the file); a quarter
    the company counted anew since, as it counts it now (results_restated.csv, there too). No rows, and a line in the log, where the file is not here or holds its heading alone: then no quarter is known (`quarter_of`), and each page says so."""
    return once.of(("quarters", str(path)), lambda: _read(path)).copy(deep=False)


def _read(path: Path) -> pd.DataFrame:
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
    q = q if filed is None else q.join(result_parts.agree(q, filed).add_prefix("f_"))
    q = results_restated.put_in(q, results_restated.read(Path(path).with_name(results_restated.FILE.name)))
    return q.assign(whole=_whole(q, Path(path).with_name(TRADES)))


def _whole(q: pd.DataFrame, trades: Path) -> pd.Series:
    """Whether other income is a company's own business, by the one rule of price_to_profit.own_business; by the heading of its sales alone where the file of
    trades is not here."""
    from src.newlook.lib import price_to_profit     # it reads this module
    lender = _lender(q)
    try:
        kinds = pd.read_csv(trades).drop_duplicates("Symbol").set_index("Symbol")
    except (OSError, ValueError) as exc:
        logger.warning("New look: %s could not be read (%s): the profits of insurers and holding companies are counted without their other income.", trades.name, type(exc).__name__)
        return lender
    some = kinds.index[(kinds["Sector"] == "Financial Services") & ((kinds["Industry"] == "Insurance") | kinds["Basic_Industry"].isin(price_to_profit.HOLDS))]
    last = q[q["symbol"].isin(some) & ~lender].groupby("symbol").tail(4)
    last = last.join(filing_lines(last).add_prefix("w_")) if "f_net" in last else last
    own = {s for s, g in last.groupby("symbol") if price_to_profit.own_business(g["sales_label"].iloc[-1], kinds.loc[s], list(g.itertuples()) if "f_net" in g else ())}
    return lender | q["symbol"].isin(own)


def _lender(q: pd.DataFrame) -> pd.Series:
    return q["sales_label"].astype(str).str.lower().str.startswith("revenue")


def as_reported(q: pd.DataFrame) -> pd.Series:
    """Whose profit counts as filed, other income in it: a bank's or another lender's, an insurer's, a holding company's. Rows that are not from `read`: by the
    heading of their sales."""
    return q["whole"].eq(True) if "whole" in q else _lender(q)


def filing_lines(q: pd.DataFrame) -> pd.DataFrame:
    """What the lines of a filing (`f_...`) say of each row of `q`, NaN where there is none, in ₹ crore:

        before    the profit before tax without the one-offs, other income still in it      rate    the tax on it, a part of 1
        once      the one-offs and a business sold or split off, after the tax they took with them
        other     other income, before its tax      usual    the business with the usual tax: the second way where the quarter's own tax is odd

    A one-off takes its tax with it only where the quarter's tax says so: where it is nearer to the usual rate counted on the profit after the
    one-off than on the profit before it. A loss that brought no tax back bears none. A tax credit that a power company hands on to its customers
    stands in two lines, tax and regulator, and is one thing. The part of companies held in part stays in, and the regulators' entries."""
    n = {c: q[f"f_{c}"].fillna(0) for c in result_parts.PARTS}
    handed = (n["tax"] < 0) & (n["regul"] < 0) & (n["regul"].abs() > .5 * n["pbt"].abs())
    tax, base = n["tax"] - n["regul"].where(handed, 0), n["pbt"] + n["regul"].where(~handed, 0)
    before = base - n["once"]
    a, b = tax / base.where(base != 0), tax / before.where(before != 0)
    back = ((a - USUAL_TAX).abs() < (b - USUAL_TAX).abs()) & (n["once"] != 0)
    rate = a.where(back, b)
    rate = rate.mask((before <= 0) & (tax >= 0) | rate.between(-.02, 0), 0)
    out = pd.DataFrame({"before": before, "rate": rate, "once": n["once"] * (1 - rate.where(rate.between(*SOUND), USUAL_TAX)).where(back, 1) + n["gone"], "other": n["other"],
                        "usual": (before - n["other"]) * (1 - USUAL_TAX) + n["assoc"]})
    return out.where(q["f_net"].notna())


def from_the_filing(q: pd.DataFrame) -> pd.Series:
    """The profit without other income from the lines of the filing, NaN where there is none; with the usual tax where the quarter's own lies outside 0
    to 60 in 100."""
    f = filing_lines(q)
    return (q["f_net"] - f["once"] - f["other"] * (1 - f["rate"])).where(f["rate"].between(*SOUND), f["usual"])


def without_other_income(q: pd.DataFrame, only: pd.Series | None = None) -> pd.Series:
    """The rule, row by row of `q` (read). `only`: the rows asked for; the mend of an odd tax is worked out for those alone."""
    lender = as_reported(q)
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
    calm = out.where(~odd).to_numpy()
    odd = (odd if only is None else odd & only).to_numpy()
    own, name, ends = q.groupby("symbol").indices, q["symbol"].to_numpy(), q["quarter_end"].to_numpy()
    second, mended, filed_, out_ = second.to_numpy(), mended.to_numpy(), q["net_profit"].to_numpy(), out.to_numpy(copy=True)
    for i in np.flatnonzero(odd):
        rows = own[name[i]]
        near = calm[rows[np.abs(ends[rows] - ends[i]) <= NEAR.to_timedelta64()]]
        near = near[~np.isnan(near)]
        usual = float(np.median(near)) if len(near) >= 3 else np.nan
        a, b = second[i], mended[i]
        unlike = b < 0 < filed_[i] and a > 0 and usual > 0 and abs(a - usual) < abs(b - usual)
        out_[i] = a if unlike else b
    return pd.Series(out_, index=q.index, name=out.name)


def counted(q: pd.DataFrame, only: pd.Series | None = None) -> pd.DataFrame:
    """Each row of `q` (read) in two ways: `core`, the rule; `ours`, the rule on our file alone; `told`, whether `core` is from the filing; `exact`, whether
    its figures are finer than whole crores. A lender's profit as filed is exact where its filing says the same profit."""
    ours = without_other_income(q[[c for c in q.columns if not c.startswith("f_")]], only)
    fine = (q[["net_profit", "other_income", "pbt"]] % 1).fillna(0).ne(0).any(axis=1)
    if "f_net" not in q:
        return pd.DataFrame({"core": ours, "ours": ours, "told": False, "exact": fine})
    lender, told = as_reported(q), q["f_net"].notna()
    core = without_other_income(q, only).where(~(lender & told), q["f_net"])
    return pd.DataFrame({"core": core, "ours": ours, "told": told, "exact": fine | told})


@dataclass
class Counted:
    """`counted` for many companies: a row a quarter, a column a company."""
    core: pd.DataFrame
    ours: pd.DataFrame
    told: pd.DataFrame

    @property
    def index(self) -> pd.Index:
        return self.core.index

    def alike(self, end: pd.Timestamp, was: pd.Timestamp) -> tuple[pd.Series, pd.Series]:
        """The quarters to `end` and to `was`, each company's two by one way of counting."""
        both = self.told.loc[end] & self.told.loc[was]
        return self.core.loc[end].where(both, self.ours.loc[end]), self.core.loc[was].where(both, self.ours.loc[was])

    def four(self) -> Counted:
        """The last four quarters together."""
        add = lambda f: f.rolling(4, min_periods=4).sum()  # noqa: E731
        return Counted(add(self.core.where(self.told)), add(self.ours), add(self.told.astype(float)).eq(4))


def wide(q: pd.DataFrame) -> Counted:
    q = q[["symbol", "quarter_end"]].join(counted(q))
    return Counted(*(q.pivot(index="quarter_end", columns="symbol", values=c).sort_index() for c in ("core", "ours")),
                   q.pivot(index="quarter_end", columns="symbol", values="told").sort_index().eq(True))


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


def as_filed(tax, other, before) -> bool | str:
    """Whether a quarter or a year (its tax in 100, other income, profit before tax) has no profit of its business to be compared: "tax" where the tax was under
    0 or over 60 of 100 and the rule counted the usual 25, True where a line it needs is missing and only the filed profit is known."""
    if not all(v is not None and v == v for v in (tax, other)):
        return True
    return False if SOUND[0] <= tax / 100 <= SOUND[1] else "tax" if before is not None and before == before else True


def odd_tax(q: pd.DataFrame, end: pd.Timestamp | None) -> pd.DataFrame:
    """The rows of the quarter to `end` and of the same one a year before whose tax was under 0 or over 60 of 100, those as filed left out: the one profit rule
    counts the usual 25 for it, so what is left is a fair part of a year's profit but no profit to compare. Of such a company no page gives a per cent
    (Stock, Screener, Dashboard: "not compared"); the middle of many keeps it."""
    if end is None:
        return q.iloc[:0]
    two = q[q["quarter_end"].isin([end, year_before(end)]) & ~as_reported(q)]
    rate = two["tax_pct"] / 100
    if "f_net" in two:
        rate = filing_lines(two)["rate"].fillna(rate)
    return two[rate.notna() & ~rate.between(*SOUND)]


def growth(q: pd.DataFrame, end: pd.Timestamp | None) -> pd.DataFrame:
    """Each company's quarter to `end` beside the same quarter a year before, by one way of counting: filed and without other income, ₹ crore. Index: the
    symbol. `growth` in %, none where there was no profit a year ago or it was too small for whole crores (`small`). No rows without a quarter.

    `about` has the small ones too, for the middle of many, never for one company: they grow fastest, so a middle without them is another figure (of the
    smaller companies' list 38 in place of 62 in December 2026), while their roundness moves it little: of 20 companies, six of them small, by less than
    1.4 points in nine draws of ten, of 20 small ones by 2."""
    if end is None:
        return pd.DataFrame(columns=["filed_now", "filed_was", "now", "was", "small", "about", "growth"], dtype=float)
    q = q.join(counted(q, q["quarter_end"].isin([end, year_before(end)])))
    now, was = (q[q["quarter_end"] == d].set_index("symbol") for d in (end, year_before(end)))
    both = now.index.intersection(was.index)
    now, was = now.loc[both], was.loc[both]
    told = now["told"] & was["told"]
    out = pd.DataFrame({"filed_now": now["net_profit"], "filed_was": was["net_profit"], "now": now["core"].where(told, now["ours"]), "was": was["core"].where(told, was["ours"])})
    out["small"] = (out["was"] < SMALL) & ~(now["exact"] & was["exact"])
    out["about"] = ((out["now"] / out["was"] - 1) * 100).where(out["was"] > 0)
    out["growth"] = out["about"].where(~out["small"])
    return out.dropna(subset=["now", "was"])
