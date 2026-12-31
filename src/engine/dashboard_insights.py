"""The Dashboard's inferences (S149, owner 20 Nov 2026: "dashboard must be
insightful, not showing same data but inference from that data").

Pure functions over data the app already holds; the view
(src/ui/views/dashboard_home_view.py) only formats what these return.

- The market is Nifty Total Market, the 750 stocks this site ranks
  (data/benchmark_indices.csv). The frozen track-record months stay against
  the Nifty 500 as recorded; this module compares them with Total Market
  beside the record, never inside it.
- Momentum indices are NSE's (Nifty200 Momentum 30, Nifty500 Momentum 50,
  Midcap150 Momentum 50, Smallcap250 Momentum Quality 100, Total Market
  Momentum Quality 50), each checked nightly against an ETF.
- Trails (3 months ago, 1 month ago, now) are given for levels and ranks,
  never for returns, which are windows already. "Ago" is the session on or
  before the same date that many months back; month-end measures read the
  month-ends before those dates.
- Every claimed regularity is computed here from the data, not typed into the
  page, so it updates and a test can check it.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

# The one window return (S264 C02-004); every call here asks for a percent. And the one
# "on or before" date rule (S264 C04-037), read from here by Sectors and the pages.
from src.engine import metrics
from src.engine.peer_index import on_or_before, window_return
# The one calendar-month return, the track record's (S264 C05-042). It gives fractions and
# measures the first month from the series' first close unless asked not to (base=False), so
# it is not re-exported under this module's old name, whose copy gave percent without that month.
from src.engine.track_record import calendar_month_returns as _track_record_months

# ── Dates and returns ────────────────────────────────────────────────────────


def value_at(series: pd.Series | None, when: pd.Timestamp) -> float | None:
    if series is None:
        return None
    s = series.dropna().sort_index()
    if s.empty:
        return None
    d = on_or_before(s.index, when)
    return None if d is None else float(s.loc[d])


def as_of(close: pd.Series | None, end: pd.Timestamp) -> pd.Series:
    """The series if it has a close for `end`, else empty (S148, 21 Nov 2026).

    Every reader looks a close up "on or before" a date, so an index missing the
    page's session gave yesterday's figure under today's caption ("Indices, 19 Nov"
    showed Nifty 50 for 18 Nov). Empty reads as "–" everywhere instead."""
    if close is None:
        return pd.Series(dtype=float)
    s = close.dropna()
    return s if len(s) and s.index.max() >= pd.Timestamp(end) else s.iloc[0:0]


def trail_dates(end: pd.Timestamp) -> dict[str, pd.Timestamp]:
    end = pd.Timestamp(end)
    return {"3m": end - pd.DateOffset(months=3), "1m": end - pd.DateOffset(months=1), "now": end}


def long_trail_dates(end: pd.Timestamp) -> dict[str, pd.Timestamp]:
    """The stock page's longer trail: 6, 3, 2 and 1 months back and now, the ranking's own `RANK_HISTORY_MONTHS`
    (S239 item 5, owner 28 Nov 2026: "Restore the 9"; the 6M and 2M ranks went on 23 Nov)."""
    end = pd.Timestamp(end)
    return {**{f"{m}m": end - pd.DateOffset(months=m) for m in (6, 3, 2, 1)}, "now": end}


def month_end_before(index: pd.DatetimeIndex, when: pd.Timestamp) -> pd.Timestamp | None:
    """The last session of the month before `when`'s month."""
    first = pd.Timestamp(when).to_period("M").to_timestamp()
    return on_or_before(index, first - pd.Timedelta(days=1))


def first_fill(close: pd.Series | None, month: pd.Period | None) -> pd.Timestamp | None:
    """A system's first fill for `month` in `close` (S193 A12): the first session of `month`; from
    the January 2027 book the last session before it (S245).

    A system's first month has no book before it, so the record measures the book and the
    Nifty 500 from that close (backtester.py, "A system's first month has no old book").
    Every index set beside it in that month starts there too (owner, 23 Nov 2026).
    """
    if close is None or month is None:
        return None
    s = close.dropna()
    from src.engine import rebalance_calendar as rc
    if rc.last_session_fill(month):
        # S245: from the January 2027 book a month's book is bought at the last
        # close of the month before.
        before = s.index[s.index < month.start_time]
        return pd.Timestamp(before[-1]) if len(before) else None
    days = s.index[(s.index >= month.start_time) & (s.index <= month.end_time)]
    return pd.Timestamp(days[0]) if len(days) else None


# ── 1. The book this month ───────────────────────────────────────────────────


@dataclass
class BookMonth:
    book_mtd: float | None
    market_mtd: float | None
    book_ytd: float | None
    market_ytd: float | None
    months_ahead: int
    months: int
    behind_months: list[str]
    momentum_mtd: dict[str, float]            # name -> percent, month so far
    momentum_ytd: dict[str, float]
    ahead_of_momentum: int                     # momentum indices the book beat by 0.05 pts or more
    level_with_momentum: int
    level_months: list[str] = field(default_factory=list)   # within 0.05 pts of the market: shown equal at 0.1


def book_month(ledger_months: dict, book_mtd: float | None, market: pd.Series,
               momentum: dict[str, pd.Series], as_of: pd.Timestamp, year: int | None = None,
               first_month: pd.Period | None = None) -> BookMonth:
    """`ledger_months`: the track record's {"YYYY-MM": {"strategy": fraction, ...}}.
    `book_mtd`: percent. Months compared with the market's calendar month, except the
    system's `first_month`, which starts at its first fill for the market and momentum
    as it does for the book (S193 A12)."""
    as_of = pd.Timestamp(as_of)
    year = year or as_of.year
    # Percent per calendar month, month-end close over month-end close: the track record's
    # calendar_month_returns, without its first month (which it would measure from the series' first close).
    mkt_m = _track_record_months(market[market.index <= as_of].sort_index(), base=False) * 100
    start = pd.Timestamp(f"{year - 1}-12-31")
    month_open = as_of.to_period("M").to_timestamp() - pd.Timedelta(days=1)
    fill = first_fill(market, first_month)
    if fill is not None and as_of.to_period("M") == first_month:
        month_open = fill
    # The book's year to date compounds every ledger month; the months compared with the market are
    # those the market has a return for. One list for both dropped a book month from its own year to
    # date whenever the market file lacked that month (S264 C04-038).
    rows, book = [], []
    for key in sorted(ledger_months):
        p = pd.Period(key, freq="M")
        if p.year != year:
            continue
        s = ledger_months[key].get("strategy")
        if s is None:
            continue
        book.append(float(s) * 100)
        if p not in mkt_m.index:
            continue
        m = float(mkt_m.loc[p])
        if fill is not None and p == first_month:
            m = window_return(market, fill, p.end_time, as_percent=True)
            if m is None:
                continue
        rows.append((p, float(s) * 100, m))
    if book_mtd is not None:
        book.append(float(book_mtd))
        m_mtd = window_return(market, month_open, as_of, as_percent=True)
        if m_mtd is not None:
            rows.append((as_of.to_period("M"), float(book_mtd), m_mtd))
    # One tie rule for the market and the momentum indices: compared as the page prints them, to 0.1 pts, so a
    # month shown level is neither ahead nor behind (S264 C04-038 (b): a raw `b <= m` called it behind).
    ahead = sum(1 for _, b, m in rows if round(b - m, 1) >= 0.1)
    behind = [p.strftime("%b") for p, b, m in rows if round(b - m, 1) <= -0.1]
    level = [p.strftime("%b") for p, b, m in rows if abs(round(b - m, 1)) < 0.1]
    book_ytd = (float(np.prod([1 + b / 100 for b in book])) - 1) * 100 if book else None
    mom_mtd = {k: v for k, s in momentum.items() if (v := window_return(s, month_open, as_of, as_percent=True)) is not None}
    mom_ytd = {k: v for k, s in momentum.items() if (v := window_return(s, start, as_of, as_percent=True)) is not None}
    ahead_m = sum(1 for v in mom_mtd.values() if book_mtd is not None and round(book_mtd - v, 1) >= 0.1)
    level_m = sum(1 for v in mom_mtd.values() if book_mtd is not None and abs(round(book_mtd - v, 1)) < 0.1)
    return BookMonth(book_mtd, window_return(market, month_open, as_of, as_percent=True), book_ytd,
                     window_return(market, start, as_of, as_percent=True), ahead, len(rows), behind,
                     mom_mtd, mom_ytd, ahead_m, level_m, level)


# ── 3. Momentum's losing streak ─────────────────────────────────────────────


def losing_streak(spreads: pd.DataFrame, month_so_far: float | None) -> int:
    """Months in a row, newest first, that momentum trailed (month so far included)."""
    d = spreads.dropna(subset=["top", "nifty500"]).sort_values("month")
    leads = list((d["top"] - d["nifty500"]).astype(float))
    if month_so_far is not None:
        leads.append(month_so_far)
    n = 0
    for v in reversed(leads):
        if v < 0:
            n += 1
        else:
            break
    return n


# ── 3. Signals with trails ───────────────────────────────────────────────────


@dataclass
class Signal:
    key: str
    side: str                          # "for", "against", "neutral"
    now: float | None
    trail: list[float | None]          # 3m, 1m, now
    percentile: float | None = None
    since: str | None = None
    extra: dict = field(default_factory=dict)


def percentile_of(history: pd.Series, value: float | None) -> tuple[float | None, str | None]:
    """Today's percentile in its record (`metrics.percentile`, strictly below) and the month the record starts."""
    h = history.dropna()
    if value is None or h.empty:
        return None, None
    return metrics.percentile(h, value), f"{h.index[0]:%b %Y}"


def trail_of(series: pd.Series, as_of: pd.Timestamp) -> list[float | None]:
    return [value_at(series, d) for d in trail_dates(as_of).values()]


def month_end_trail(monthly: pd.Series, as_of: pd.Timestamp) -> list[float | None]:
    """For a month-end measure indexed by month-end date: the month-ends before
    3 months ago, 1 month ago, and the latest one."""
    s = monthly.dropna().sort_index()
    if s.empty:
        return [None, None, None]
    out = []
    for key, d in trail_dates(as_of).items():
        if key == "now":
            out.append(float(s.iloc[-1]))
        else:
            me = month_end_before(s.index, d)
            out.append(None if me is None else float(s.loc[me]))
    return out


# ── 4. Money flows ───────────────────────────────────────────────────────────


@dataclass
class Flows:
    as_of: pd.Timestamp
    mtd: float
    month_rank: int                    # 1 = largest month in the record
    months_in_record: int
    prior_record: tuple[str, float] | None
    last20: float
    last20_is_record: bool
    streak: int                        # sessions of net buying in a row, newest first
    before: float                      # net over the 11 months before this one
    before_selling_months: int
    monthly: list[tuple[str, float]]   # last 12 months, ₹ thousand crore
    trail20: list[float | None]
    since: pd.Timestamp | None = None  # first session in the record
    month_from: pd.Timestamp | None = None   # first session of the month so far

    @property
    def month_span(self) -> str:
        """The month so far's days, as the domestic tile names them: "1 to 20 Nov"."""
        a = self.month_from if self.month_from is not None else self.as_of
        return f"{a:%-d %b}" if a == self.as_of else f"{a:%-d} to {self.as_of:%-d %b}"


def cut_at(frame: pd.DataFrame | None, end: pd.Timestamp | None, col: str = "date") -> pd.DataFrame | None:
    """Rows dated on or before `end`: a file that runs ahead of the page's session (NSDL's ended on 23 Nov
    under a page of 20 Nov prices) is read to that session only (S193 E)."""
    if frame is None or end is None or col not in getattr(frame, "columns", ()):
        return frame
    return frame[pd.to_datetime(frame[col], errors="coerce") <= pd.Timestamp(end)]


def by_trading_day(nsdl: pd.DataFrame | None, sessions) -> pd.DataFrame | None:
    """NSDL's rows dated by the day of the trades. Its `date` is the reporting day: custodians report the previous
    session's trades (scripts/nsdl_fpi.py), so "bought in December" by that date held 30 November's trading.

    Each row takes the last session before its date, among `sessions` and the file's own reporting days (business
    days themselves, so a row past the prices' end is not counted as the last priced session's). A row with no
    session before it keeps its date."""
    if nsdl is None or nsdl.empty or "date" not in nsdl:
        return nsdl
    days = pd.DatetimeIndex(pd.to_datetime(nsdl["date"]))
    known = pd.DatetimeIndex(sessions).normalize().union(days).unique().sort_values()
    at = known.searchsorted(days) - 1
    return nsdl.assign(date=[known[i] if i >= 0 else d for i, d in zip(at, days)])


def flows_summary(nsdl: pd.DataFrame, end: pd.Timestamp | None = None) -> Flows | None:
    """NSDL FPI equity, ₹ crore (data/nsdl_fpi_daily.csv: date, equity_net), to `end` (the page's session)
    when given."""
    if nsdl is None or nsdl.empty or "equity_net" not in nsdl:
        return None
    s = pd.Series(pd.to_numeric(nsdl["equity_net"], errors="coerce").values,
                  index=pd.to_datetime(nsdl["date"])).dropna().sort_index()
    if end is not None:
        s = s[s.index <= pd.Timestamp(end)]
    if s.empty:
        return None
    as_of = s.index[-1]
    mo = s.groupby(s.index.to_period("M")).sum()
    cur = as_of.to_period("M")
    mtd = float(mo.get(cur, 0.0))
    ranked = mo.sort_values(ascending=False)
    rank = int(list(ranked.index).index(cur)) + 1
    prior = ranked.drop(cur)
    prior_record = (prior.index[0].strftime("%b %Y"), float(prior.iloc[0])) if len(prior) else None
    r20 = s.rolling(20).sum()
    streak = 0
    for v in s.iloc[::-1]:
        if v > 0:
            streak += 1
        else:
            break
    prev11 = mo[(mo.index < cur) & (mo.index >= cur - 11)]
    last12 = mo[mo.index > cur - 12]
    return Flows(as_of, mtd, rank, len(mo), prior_record, float(r20.iloc[-1]),
                 bool(r20.iloc[-1] >= r20.max()), streak, float(prev11.sum()), int((prev11 < 0).sum()),
                 [(p.strftime("%b"), float(v) / 1000) for p, v in last12.items()],
                 trail_of(r20, as_of), s.index[0], s.index[s.index.to_period("M") == cur][0])


@dataclass
class FlowEvidence:
    months: int
    threshold: float                   # ₹ crore a month that starts the top quarter
    after_heavy: float                 # next-month momentum lead after top-quarter months, pts
    after_rest: float
    hit_heavy: float                   # share of those next months with a positive lead, %
    hit_rest: float
    halves: list[tuple[str, float, float]]
    corr_same: float                   # monthly flows vs the Nifty 500, same month
    corr_next: float
    large_minus_broad: float           # Nifty 50 less Nifty 500 in top-quarter months, pts
    first: str
    last: str
    heavy_months: int = 0              # months in the top quarter
    tested: int = 0                    # months with a next month to test (S193 B row 24)
    tested_heavy: int = 0              # top-quarter months among them: the after_heavy sample


def flow_evidence(nsdl: pd.DataFrame, spreads: pd.DataFrame, bench: pd.DataFrame) -> FlowEvidence | None:
    """Does heavy foreign buying in a month tell us about momentum next month?
    Monthly NSDL FPI equity net against data/momentum_health.csv (top 100 less
    the Nifty 500, `month` labels the month the return belongs to) and
    data/benchmarks.csv. Only completed months; in-sample."""
    if nsdl is None or spreads is None or bench is None:
        return None
    s = pd.Series(pd.to_numeric(nsdl["equity_net"], errors="coerce").values,
                  index=pd.to_datetime(nsdl["date"])).dropna().sort_index()
    cur = s.index[-1].to_period("M")
    mo = s.groupby(s.index.to_period("M")).sum()
    mo = mo[mo.index < cur]
    m = spreads.dropna(subset=["top", "nifty500"]).copy()
    m["p"] = pd.PeriodIndex(m["month"], freq="M")
    lead = pd.Series((m["top"] - m["nifty500"]).astype(float).values, index=m["p"])
    b = bench.sort_index()
    b_m = b[["nifty500", "nifty50"]].groupby(b.index.to_period("M")).last().pct_change() * 100
    d = pd.DataFrame({"fpi": mo}).join(lead.rename("lead")).join(b_m)
    d["lead_next"] = d["lead"].shift(-1)
    d = d.dropna(subset=["fpi", "lead", "nifty500", "nifty50"])
    if len(d) < 24:
        return None
    q = float(d["fpi"].quantile(0.75))
    nxt = d.dropna(subset=["lead_next"])
    hi, lo = nxt[nxt["fpi"] >= q], nxt[nxt["fpi"] < q]
    mid = nxt.index[len(nxt) // 2]
    halves = []
    for _name, part in (("first half", nxt[nxt.index < mid]), ("second half", nxt[nxt.index >= mid])):
        qq = float(part["fpi"].quantile(0.75))
        halves.append((f"{part.index[0]:%Y}-{part.index[-1]:%Y}",
                       float(part[part["fpi"] >= qq]["lead_next"].mean()),
                       float(part[part["fpi"] < qq]["lead_next"].mean())))
    heavy_all = d[d["fpi"] >= q]
    return FlowEvidence(
        len(d), q, float(hi["lead_next"].mean()), float(lo["lead_next"].mean()),
        float((hi["lead_next"] > 0).mean() * 100), float((lo["lead_next"] > 0).mean() * 100),
        halves, float(d["fpi"].corr(d["nifty500"])), float(d["fpi"].corr(d["nifty500"].shift(-1))),
        float((heavy_all["nifty50"] - heavy_all["nifty500"]).mean()),
        f"{d.index[0]:%b %Y}", f"{d.index[-1]:%b %Y}", int(len(heavy_all)), int(len(nxt)), int(len(hi)))


# ── 5. Size, and momentum within each size ──────────────────────────────────

# (size, its size index, its momentum index, the index that momentum index picks from).
# Large is the Nifty 100, SEBI's top 100 and the Indices page's large caps (owner, 21 Nov 2026);
# its momentum index, Nifty200 Momentum 30, is read against the Nifty 200 it picks from.
SIZES = (
    ("Large", "nifty100", "nifty200_mom30", "nifty200"),
    ("Mid", "midcap150", "midcap150_mom50", "midcap150"),
    ("Small", "smallcap250", "smallcap250_mq100", "smallcap250"),
    ("Micro", "microcap250", None, "microcap250"),
)
WINDOWS = (1, 3, 6)


def size_table(closes: dict[str, pd.Series], market: pd.Series, as_of: pd.Timestamp
               ) -> list[tuple[str, list[float | None], list[float | None]]]:
    """(size, [size less market, 1M 3M 6M], [momentum less its size index])."""
    out = []
    for size, parent, mom, mom_parent in SIZES:
        vs, prem = [], []
        for m in WINDOWS:
            start = as_of - pd.DateOffset(months=m)
            p, mk = window_return(closes.get(parent), start, as_of, as_percent=True), window_return(market, start, as_of, as_percent=True)
            vs.append(None if p is None or mk is None else p - mk)
            q = window_return(closes.get(mom), start, as_of, as_percent=True) if mom else None
            mp = window_return(closes.get(mom_parent), start, as_of, as_percent=True)
            prem.append(None if q is None or mp is None else q - mp)
        out.append((size, vs, prem))
    return out


def momentum_gap(closes: dict[str, pd.Series], as_of: pd.Timestamp, months: int = 12) -> dict[str, float]:
    """{size: momentum index less the index it picks from, over `months`}, for the section's heading when neither
    of its findings holds (S203 dash.size.4: "over 12M", a window the table, 1M to 6M, does not show)."""
    start = as_of - pd.DateOffset(months=months)
    out = {}
    for size, _parent, mom, mom_parent in SIZES:
        q = window_return(closes.get(mom), start, as_of, as_percent=True) if mom else None
        mp = window_return(closes.get(mom_parent), start, as_of, as_percent=True)
        if q is not None and mp is not None:
            out[size] = q - mp
    return out


# ── 6. The book by industry status ──────────────────────────────────────────


def industry_bucket(rel_6m: float, rel_1m: float) -> str:
    if rel_6m > 0 and rel_1m > 0:
        return "strong"
    if rel_6m <= 0 and rel_1m <= 0:
        return "weak"
    return "turning"


# ── 2. Ranks then and now ───────────────────────────────────────────────────


def rank_trail_word(trail: list[int | None], cut: int) -> tuple[str, str]:
    """(word, tone) for a holding's rank trail [3m, 1m, now]; None = did not pass."""
    a, b, c = trail
    if c is None:
        # "Out": the site's one word for a stock failing the filters (src/ui/missing_words.OUT; S203, S193 E R1).
        return ("Fell out of the filters", "down") if (a is not None or b is not None) else ("Out", "down")
    if b is None:
        if a is not None and c > a:
            return f"Faded from #{a}", "down" if c > cut else "watch"
        return ("Back in, past the cut-off" if c > cut else "Back in", "watch" if c > cut else "up")
    if c > cut and c < b:
        return "Climbing, not fast enough", "flat"
    if c - b >= 15:
        return "Sliding fast", "down" if c > cut else "watch"
    if c - b >= 8:
        return "Slipping", "watch"
    if b - c >= 15:
        return "Rising fast", "up"
    return "Steady", "flat"


# ── v7 additions (S150) ─────────────────────────────────────────────────────


@dataclass
class Turnover:
    top: int
    new: int                                         # names in today's top `top` that were not there a month ago
    climbers: list[tuple[str, int | None, int | None, int]]   # (symbol, 3M ago, 1M ago, now), best now first
    fallers: list[tuple[str, int, int | None]]                # (symbol, 1M ago, now), best a month ago first


def leadership_turnover(ranks: pd.DataFrame, top: int = 40, show: int = 6) -> Turnover | None:
    """`ranks`: index symbol, columns "3m", "1m", "now" (NaN = not ranked that day)."""
    if ranks is None or ranks.empty or not {"1m", "now"} <= set(ranks.columns):
        return None
    now, m1 = ranks["now"], ranks["1m"]
    m3 = ranks["3m"] if "3m" in ranks else pd.Series(np.nan, index=ranks.index)
    in_now = now <= top
    was = m1 <= top
    new = ranks[in_now & ~was.fillna(False)].sort_values("now")
    gone = ranks[was & ~in_now.fillna(False)].sort_values("1m")
    iv = lambda v: None if pd.isna(v) else int(v)  # noqa: E731
    climbers = [(str(s), iv(m3[s]), iv(m1[s]), int(now[s])) for s in new.index[:show]]
    fallers = [(str(s), int(m1[s]), iv(now[s])) for s in gone.index[:max(show // 2, 3)]]
    return Turnover(top, int(len(new)), climbers, fallers)


def typical_stock(prices: pd.DataFrame, market: pd.Series, as_of: pd.Timestamp,
                  windows=(1, 3, 6, 12)) -> dict[str, list[float | None]] | None:
    """The 750 three ways against the market, percent: equal-weighted,
    median stock, and the share of stocks ahead of the market."""
    from src.engine import market_questions as mq, peer_index as pi
    if prices is None or prices.empty or market is None or market.empty:
        return None
    px = prices.loc[:as_of]
    ew = pi.equal_weight_level(px)
    out = {"market": [], "equal_weight": [], "median": [], "beat_share": []}
    for m in windows:
        start = as_of - pd.DateOffset(months=m)
        mk = window_return(market, start, as_of, as_percent=True)
        e_ = window_return(ew, start, as_of, as_percent=True)   # percent, as the market's beside it (S264 C04-037)
        d0, d1 = on_or_before(px.index, start), on_or_before(px.index, as_of)
        # Each stock's last close in the week to each date, as Market reads it (S193 A11, owner 25 Nov 2026).
        r = ((mq.last_close_in_week(px, d1) / mq.last_close_in_week(px, d0) - 1) * 100).dropna() \
            if d0 is not None and d1 is not None else pd.Series(dtype=float)
        out["market"].append(mk)
        out["equal_weight"].append(e_)
        out["median"].append(float(r.median()) if len(r) else None)
        out["beat_share"].append(float((r > mk).mean() * 100) if len(r) and mk is not None else None)
    return out


def size_breadth(prices: pd.DataFrame, lists: dict[str, list[str]], as_of: pd.Timestamp
                 ) -> list[tuple[str, list[float | None]]]:
    """Share above the 200D EMA by size list: 3 months ago, 1 month ago, now."""
    from src.engine import market_questions as mq
    out = []
    for name, syms in lists.items():
        cols = [s for s in syms if s in prices.columns]
        if not cols:
            continue
        out.append((name, trail_of(mq._share_above_ema(prices[cols], 200), as_of)))
    return out


def fpi_share_of_value(flows: Flows, market_value_cr: float | None) -> tuple[float, float] | None:
    """(this month, the 11 months before) as % of the ranked list's market value (the chosen system's)."""
    if flows is None or not market_value_cr:
        return None
    return flows.mtd / market_value_cr * 100, flows.before / market_value_cr * 100


def rank_trails(prices: pd.DataFrame, symbols, snap: pd.DataFrame | None = None,
                now: pd.Series | None = None, when=trail_dates) -> tuple[dict, dict]:
    """Each stock's rank 3 months ago, a month ago and now, under today's rule.

    One definition for every page (S151, S154): `rank_history.snapshots`, the rank
    among the stocks that pass the rule's filters on that date; None is "Out".
    `now`, when given, is today's place among the qualified from the ranking the plan
    trades on (`exit_watch.qualified_ranks`), so the trail's last point is the plan's
    rank on every page (Actions redesign, 20 Nov 2026). Returns (dates, {symbol: [3m, 1m, now]}).
    """
    from src.engine.rank_history import snapshots
    px = prices.sort_index()
    dates = {k: on_or_before(px.index, d) for k, d in when(px.index[-1]).items()}
    if snap is None:
        snap = snapshots(px, [d for d in dates.values() if d is not None])
    ranks = {}
    for sym in symbols:
        row = []
        for d in dates.values():
            hit = snap[(snap["date"] == d) & (snap["symbol"] == sym)]["rank"]
            row.append(None if hit.empty or pd.isna(hit.iloc[0]) else int(hit.iloc[0]))
        if now is not None:
            q = now.get(sym)
            row[-1] = None if q is None or pd.isna(q) else int(q)
        ranks[sym] = row
    return dates, ranks


@dataclass
class LagEpisode:
    peak: pd.Timestamp          # month-end of the relative line's best before the fall
    low: pd.Timestamp           # month-end of the fall's deepest point
    depth: float                # % below the peak at the low
    recovered: pd.Timestamp | None
    months_to_recover: int | None


@dataclass
class MomentumLag:
    """How far this ranking's top 100 sits below its best against the Nifty 500, and its past
    falls (owner, 21 Nov 2026: what the Dashboard takes from the Indices page). Descriptive: no
    forecast; a recovery time rests on as many episodes as are listed."""
    now: float                  # % below the best so far, at the last completed month
    best: pd.Timestamp          # month-end of that best
    as_of: pd.Timestamp
    episodes: list[LagEpisode]  # deepest first


def momentum_lag(spreads: pd.DataFrame, min_depth: float = 10.0) -> MomentumLag | None:
    """The relative line top 100 / Nifty 500 from momentum_health.csv's monthly returns, and
    every fall from a peak deeper than `min_depth` %, with the month it got back."""
    d = spreads.dropna(subset=["top", "nifty500"]).sort_values("month")
    if len(d) < 13:
        return None
    when = pd.DatetimeIndex(pd.to_datetime(d["month"]) + pd.offsets.MonthEnd(0))
    rel = pd.Series(((1 + d["top"].to_numpy() / 100).cumprod() / (1 + d["nifty500"].to_numpy() / 100).cumprod()),
                    index=when)
    # The line starts at 1.0 on the month-end before its first month, so a fall in that first month
    # is a fall from a peak too (S264 C04-038; the line started at the first month's end).
    rel = pd.concat([pd.Series([1.0], index=[when[0] - pd.offsets.MonthEnd(1)]), rel])
    dd = metrics.drawdown(rel) * 100
    eps, i, n = [], 0, len(rel)
    while i < n:
        if dd.iloc[i] < 0:
            j = i
            while j < n and dd.iloc[j] < 0:
                j += 1
            seg = dd.iloc[i:j]
            if -seg.min() >= min_depth:
                peak = rel.index[i - 1] if i > 0 else rel.index[0]
                low = seg.idxmin()
                rec = rel.index[j] if j < n else None
                months = None if rec is None else (rec.year - peak.year) * 12 + rec.month - peak.month
                eps.append(LagEpisode(peak, low, float(seg.min()), rec, months))
            i = j
        else:
            i += 1
    best = rel[: rel.index[-1]].idxmax()
    return MomentumLag(float(dd.iloc[-1]), pd.Timestamp(best), rel.index[-1], sorted(eps, key=lambda e: e.depth))
