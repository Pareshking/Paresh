"""Quarterly earnings growth for the broad indices (S171). The page reads ours (`ours`, bottom); NSE's, read from
`data/reference/nse_earnings_review.csv` (built by `scripts/nse_earnings_review.py`
from NSE's Corporate Earnings Review PDFs; every figure carries its PDF, page and quote).

The Indices page shows the latest quarter NSE published, from that quarter's own issue
only: a figure filled in from a later issue (a quarter NSE skipped) is history, not "latest".
"""
from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import pandas as pd

from src.core.logger import logger
from src.loaders.app_pack import resolve as _pack

PATH = Path(__file__).resolve().parents[2] / "data" / "reference" / "nse_earnings_review.csv"
INDICES = ("Nifty 50", "Nifty Next 50", "Nifty Midcap 150", "Nifty Smallcap 250", "Nifty 500")
MEASURES = ("pat_agg_yoy", "pat_median_yoy", "sales_agg_yoy", "sales_median_yoy")


@dataclass(frozen=True)
class Latest:
    quarter: str                      # "Q1FY27"
    published: pd.Timestamp
    pdf_url: str
    values: dict[str, dict[str, float | None]] = field(default_factory=dict)   # index -> measure -> % YoY
    reported: dict[str, tuple[int, int]] = field(default_factory=dict)        # index -> (companies counted, index size)


def quarter_label(q: str) -> str:
    """"Q1FY27" -> "Q1 FY27"."""
    return f"{q[:2]} {q[2:]}" if len(q) >= 4 else q


def _order(q: str) -> tuple[int, int]:
    return int(q[4:]), int(q[1])      # "Q1FY27" -> (27, 1)


@lru_cache(maxsize=4)
def _read(path: str, mtime: float) -> pd.DataFrame:
    return pd.read_csv(path)


def load(path: Path = PATH) -> pd.DataFrame | None:
    # Keyed on the file actually read: the R2 pack's copy when it has one (a new pack is a new
    # folder), so a refreshed pack is read without waiting for a pull to touch the repo's copy.
    # 28 Nov 2026: the weekly earnings run's pack was live at 06:23 UTC and the Indices page
    # still read 25 Nov's table, the cache being keyed on the repo file.
    read = Path(_pack(path))
    if not read.exists():
        return None
    # A copy: the cached frame is shared by every session, so a caller that changed it in place
    # would change what every later reader sees until the file changes (S264 C04-040).
    return _read(str(read), read.stat().st_mtime).copy()


def latest(df: pd.DataFrame | None = None) -> Latest | None:
    """The newest quarter with its own NSE issue, and its figures by index and measure."""
    df = load() if df is None else df
    if df is None or df.empty:
        return None
    own = df[df["issue"] == df["quarter"]]
    if own.empty:
        return None
    q = max(own["quarter"].unique(), key=_order)
    rows = own[own["quarter"] == q]
    vals = {i: {m: None for m in MEASURES} for i in INDICES}
    for r in rows.itertuples():
        if r.index in vals and r.measure in vals[r.index] and pd.notna(r.value_pct):
            vals[r.index][r.measure] = float(r.value_pct)
    return Latest(quarter=q, published=pd.Timestamp(rows["published"].iloc[0]),
                  pdf_url=str(rows["pdf_url"].iloc[0]), values=vals)


def quarter_end(q: str) -> pd.Timestamp:
    """"Q1FY27" -> 30 Jun 2026 (India's fiscal year starts in April)."""
    n, fy = int(q[1]), 2000 + int(q[4:])
    month, year = {1: (6, fy - 1), 2: (9, fy - 1), 3: (12, fy - 1), 4: (3, fy)}[n]
    return pd.Timestamp(year, month, 1) + pd.offsets.MonthEnd(0)


REVIEW_DUE_DAYS = 90   # NSE's issues for FY25 Q4 to FY27 Q1 came 57 to 88 days after their quarter ended


def overdue_review(today, df: pd.DataFrame | None = None) -> str | None:
    """The quarter after NSE's newest issue on file, once that issue is due and not held (S322 G6); else None.
    NSE skips some quarters: the warning then runs until the next issue is added."""
    last = latest(df)
    if last is None:
        return None
    n, fy = int(last.quarter[1]), int(last.quarter[4:])
    following = f"Q{n + 1}FY{fy:02d}" if n < 4 else f"Q1FY{fy + 1:02d}"
    return following if pd.Timestamp(today) >= quarter_end(following) + pd.Timedelta(days=REVIEW_DUE_DAYS) else None


def history(index: str, measure: str, df: pd.DataFrame | None = None) -> pd.Series:
    """One figure per quarter, oldest first, indexed by quarter end. A quarter NSE skipped carries the next
    issue's figure for it; Q3 FY26 excludes Tata Motors (owner, 25 Nov 2026), as the file stores it."""
    df = load() if df is None else df
    if df is None or df.empty:
        return pd.Series(dtype=float)
    rows = df[(df["index"] == index) & (df["measure"] == measure)].dropna(subset=["value_pct"])
    # One figure per quarter. Two rows for one quarter used to keep the later one in file order without
    # a word; neither is known to be right, so the quarter is left out and the log says so (S264 C04-040;
    # no quarter has two in either file on 3 Dec 2026).
    twice = sorted(rows.loc[rows["quarter"].duplicated(), "quarter"].unique())
    if twice:
        logger.warning("%s %s: more than one figure for %s; left out.", index, measure, ", ".join(twice))
        rows = rows[~rows["quarter"].isin(twice)]
    out = pd.Series({quarter_end(q): float(v) for q, v in zip(rows["quarter"], rows["value_pct"])}, dtype=float)
    return out.sort_index()


# ── Ours: Screener's company results added up (S171 (2); owner, 25 Nov 2026: "We will use Screener data only") ──

OURS_PATH = PATH.parent / "screener_earnings.csv"     # built weekly by scripts/screener_earnings.py
# The rules that file is built by, read by the script and by the Indices page's words (S264 C08-054).
COMPLETE_SHARE = 0.90     # a quarter is complete, and joins the tables, once this share of the Nifty 500 has reported
PARTIAL_SHARE = 0.10      # the quarter still coming in shows "so far" from this share of an index (owner, 25 Nov 2026)
# Quarters Tata Motors is left out of: its demerger (1 Oct 2025) would distort them (owner, 25 Nov 2026; TODO S171).
EX_TATA = frozenset({"Q2FY26", "Q3FY26", "Q2FY27"})
TATA = frozenset({"TATAMOTORS", "TMPV", "TMCV"})     # Tata Motors before the demerger, and its two companies after
OUR_INDICES = INDICES[:4] + ("Nifty Microcap 250", "Nifty 500", "Nifty Total Market")   # the 750: S230
# In the latest-quarter tables only: today's members (owner, 25 Nov 2026: "Latest quarter only"; S230).
LATEST_INDICES = OUR_INDICES + ("Nifty 1000",)
# The profit the page shows: "pat" is net profit as companies report it; "pat_xoi" leaves out other income after tax
# for companies other than banks and lenders (the one-off gains sit there: Vodafone Idea Mar 2026, Tata Motors Sep 2025).
PROFIT = "pat_xoi"


def _measure(m: str) -> str:
    """The page's measure name ("pat_agg_yoy") as the Screener file stores it."""
    return m.replace("pat_", f"{PROFIT}_", 1) if m.startswith("pat_") else m


def _done(df: pd.DataFrame, complete: bool = True) -> pd.DataFrame:
    """Complete quarters (COMPLETE_SHARE, nine in ten Nifty 500 companies, reported), or the one still coming in."""
    if "complete" not in df.columns:
        return df if complete else df.iloc[0:0]
    flag = df["complete"].astype(str).str.lower().isin(("true", "1"))
    return df[flag] if complete else df[~flag]


# All companies, or without financials (NSE's macro sector "Financial Services"; S231, decided by benchmark, owner
# to confirm): scripts/screener_earnings.py writes both; a file from before the switch holds "all" only.
SCOPES = {"all": "All companies", "ex_financials": "Without financials"}


def _scoped(df: pd.DataFrame, scope: str) -> pd.DataFrame:
    if "scope" not in df.columns:
        return df if scope == "all" else df.iloc[0:0]
    return df[df["scope"].fillna("all") == scope]


def partial(df: pd.DataFrame | None = None, scope: str = "all") -> Latest | None:
    """The quarter still coming in, "so far" (owner, 25 Nov 2026: "Show partial one"): each company that has reported
    against its own quarter a year earlier; None between results seasons."""
    df = load(OURS_PATH) if df is None else df
    if df is None or df.empty:
        return None
    rest = _done(_scoped(df, scope), complete=False)
    return ours(rest.assign(complete=True), scope) if len(rest) else None


def ours(df: pd.DataFrame | None = None, scope: str = "all") -> Latest | None:
    """The newest complete quarter of our calculation, with the date its pages were read."""
    df = load(OURS_PATH) if df is None else df
    if df is None or df.empty:
        return None
    df = _done(_scoped(df, scope))
    if df.empty:
        return None
    q = max(df["quarter"].unique(), key=_order)
    rows = df[df["quarter"] == q]
    vals = {i: {m: None for m in MEASURES} for i in LATEST_INDICES}
    for i in LATEST_INDICES:
        for m in MEASURES:
            hit = rows[(rows["index"] == i) & (rows["measure"] == _measure(m))]["value_pct"].dropna()
            if len(hit):
                vals[i][m] = float(hit.iloc[0])
    rep = {}
    if {"used", "size"} <= set(rows.columns):
        for i in LATEST_INDICES:
            hit = rows[(rows["index"] == i) & (rows["measure"] == "sales_agg_yoy")]
            if len(hit) and pd.notna(hit["size"].iloc[0]):
                rep[i] = (int(hit["used"].iloc[0]), int(hit["size"].iloc[0]))
    return Latest(quarter=q, published=pd.Timestamp(rows["as_of"].iloc[0]), pdf_url="", values=vals, reported=rep)


def ours_history(index: str, measure: str, df: pd.DataFrame | None = None, scope: str = "all") -> pd.Series:
    """Our figure each quarter, oldest first, indexed by quarter end."""
    df = load(OURS_PATH) if df is None else df
    if df is None or df.empty:
        return pd.Series(dtype=float)
    return history(index, _measure(measure), _done(_scoped(df, scope)))


# ── One company's quarters, for the Stock page's results table ───────────────

QUARTERS_PATH = PATH.parent / "screener_quarters.csv"   # built weekly by scripts/screener_earnings.py
RESULT_ROWS = 8


@dataclass(frozen=True)
class Quarter:
    end: pd.Timestamp
    label: str                          # "Q2 FY27"
    values: dict[str, float | None]     # sales, profit (operating, or before tax for a lender), net_profit, eps
    growth: dict[str, float | None]     # the same keys, % on the same quarter a year earlier; None on a base <= 0
    shares_changed: bool = False        # the two quarters' EPS are on different share counts: no EPS per cent (S379)


# Net profit over EPS is the share count a quarter's EPS was worked on. Between a fifth and a half more is mostly true:
# new shares were issued (Shriram Finance 1.25 times, Sammaan Capital 1.40, by our dated counts), and a smaller growth per
# share is then the right figure. Past a half the two quarters are seldom alike (28 of 1,129 shares, quarter to Sep 2026).
SHARE_COUNT_GAP = 1.5


def _shares_changed(now: dict, base: dict) -> bool:
    """Whether EPS a year apart stands on different share counts (S379: ICICI Prudential AMC's EPS read -62% while
    its net profit rose 6%). False where a count cannot be read: a figure missing or nil."""
    counts = []
    for row in (now, base):
        profit, eps = row.get("net_profit"), row.get("eps")
        if profit is None or eps is None or pd.isna(profit) or pd.isna(eps) or not profit or not eps or profit / eps <= 0:
            return False
        counts.append(float(profit) / float(eps))
    return max(counts) / min(counts) > SHARE_COUNT_GAP


@dataclass(frozen=True)
class Results:
    symbol: str
    lender: bool                        # Screener's first row is "Revenue": banks and lenders
    basis: str                          # "consolidated", "standalone" or "consolidated and standalone"
    read: pd.Timestamp
    quarters: list[Quarter]             # newest first


def _label_of(d: pd.Timestamp) -> str:
    n = {6: 1, 9: 2, 12: 3, 3: 4}[d.month]
    return f"Q{n} FY{(d.year + (0 if n == 4 else 1)) % 100:02d}"


def _yoy(now, base) -> float | None:
    if now is None or base is None or pd.isna(now) or pd.isna(base) or base <= 0:
        return None
    return (float(now) / float(base) - 1) * 100


def company(symbol: str, df: pd.DataFrame | None = None, rows: int = RESULT_ROWS) -> Results | None:
    """The last `rows` quarters, newest first, each with its year-earlier quarter on the same basis; the run stops at
    the first quarter without one, so the table has no gaps and one basis; a new listing (fewer than five quarters)
    shows the quarters it has, its growth "–". A lender's
    "Financing Profit" (revenue less interest and every expense, provisions included, before other income) is no
    operating profit a reader knows, so a lender shows profit before tax in its place."""
    df = load(QUARTERS_PATH) if df is None else df
    if df is None or df.empty:
        return None
    mine = df[df["symbol"] == symbol]
    if mine.empty:
        return None
    lender = str(mine["sales_label"].iloc[-1]).lower().startswith("revenue")
    by = {pd.Timestamp(r["quarter_end"]): r for r in mine.to_dict("records")}
    keys = {"sales": "sales", "profit": "pbt" if lender else "operating_profit", "net_profit": "net_profit",
            "eps": "eps"}
    out = []
    for d in sorted(by, reverse=True):
        base = by.get(d - pd.DateOffset(years=1) + pd.offsets.MonthEnd(0))
        if base is not None and base["basis"] != by[d]["basis"]:
            break                       # one basis in the table: stop at the first quarter compared across bases
        if base is None and len(by) >= 5:
            break                       # a year-earlier quarter we should have and do not: no gaps in the table
        base = base or {}               # a new listing: its quarters, growth "–" until a year has passed
        now = by[d]
        val = {k: (None if pd.isna(now.get(c)) else float(now.get(c))) for k, c in keys.items()}
        growth = {k: _yoy(now.get(c), base.get(c)) for k, c in keys.items()}
        changed = growth["eps"] is not None and _shares_changed(now, base)
        if changed:
            growth["eps"] = None
        out.append(Quarter(end=d, label=_label_of(d), values=val, growth=growth, shares_changed=changed))
        if len(out) == rows:
            break
    if not out:
        return None
    bases = sorted({str(by[q.end]["basis"]) for q in out})
    return Results(symbol=symbol, lender=lender, basis=" and ".join(bases), read=pd.Timestamp(mine["fetched"].max()),
                   quarters=out)
