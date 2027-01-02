"""The market beside the lists, as the new pages show it: how far shares are below their highs, what is usual, how often it falls
this much, who leads. Everything from the prices, NSE's index levels and the dated member lists the site holds. Percent throughout.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.core.config import CRORE
from src.core.logger import logger
from src.engine.breadth import ema_warmup
from src.engine.metrics import drawdown
from src.engine.peer_index import on_or_before, window_return
from src.engine.rebalance_calendar import closes_month
from src.newlook.lib.book_figures import iso, number, to_show

# Left out of what the companies of an index earned and sold, on Market and Indices (the owner's decision of 25 November 2026, kept with its reason in
# scripts/screener_earnings.py, LEFT_OUT): its reported sales were 38% to 48% of the whole Nifty Microcap 250's in 2025 and alone set that figure.
NOT_ADDED = frozenset({"RAJESHEXPO"})
SINCE = pd.Timestamp("2021-10-29")          # the first day the site has the members of the Nifty Total Market for
WORDS = ("no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten")
# The four words for a fall and where each begins, in percent.
FALLS = {"one_day": (("ordinary", 0, 1.5), ("bad", 1.5, 3), ("rare", 3, 5), ("extreme", 5, None)),
         "four_days": (("ordinary", 0, 3), ("bad", 3, 5), ("rare", 5, 7), ("extreme", 7, None))}


# ── the files of the indices ──────────────────────────────────────────────────

def last_day(s: pd.Series) -> pd.Timestamp | None:
    return s.index[-1] if len(s) else None


def index_file(held, day: pd.Timestamp):
    """NSE's indices up to `day` (closes, price for profit, to book, yield), from the site's copy (src/ui/indices_data.py, `frames`). Without a row, and a
    line in the log, when the copy is not here or begins after the members of the Nifty Total Market are known: its long part is missing then, and a
    record, a usual day or a year counted on the few weeks that are left would be another figure under the same words."""
    if held is not None and len(held.close) and held.close.index[0] <= SINCE:
        return held.until(day)
    logger.warning("New look: NSE's index file %s; what is counted on it is left out.", "could not be read" if held is None else f"begins on {held.close.index[0].date()} only" if len(held.close) else "holds no row")
    from src.engine.indices_page import Frames
    return Frames(*(pd.DataFrame(index=pd.DatetimeIndex([]), dtype=float) for _ in range(4)), {}, {})


def the_500(long: pd.Series, own: pd.Series) -> pd.Series:
    """The closes of the Nifty 500: benchmarks.csv, which has them since June 1999, and NSE's index file for the days after its last one (the two are the
    same on every day both have, 3,682 of them). Empty without the long file: nothing is told of the years since 1999 from fewer of them."""
    if long.empty:
        logger.warning("New look: the closes of the Nifty 500 since 1999 (benchmarks.csv) could not be read; what is counted on them is left out.")
        return long
    return pd.concat([long, late]) if len(late := own[own.index > long.index[-1]]) else long


# ── the index ─────────────────────────────────────────────────────────────────

def index_today(close: pd.Series, day: pd.Timestamp) -> dict | None:
    """Where the index closed on `day`; None when its close is not in yet."""
    s = close.dropna()[:day]
    if s.empty or s.index[-1] != day or len(s) < 6:
        return None
    ago = s.index[s.index <= day - pd.DateOffset(years=1)]
    return {"close": number(s.iloc[-1], 2), "below_record_pct": to_show((s.iloc[-1] / s.max() - 1) * 100, 1), "record_date": iso(s.idxmax()),
            "one_day_pct": number((s.iloc[-1] / s.iloc[-2] - 1) * 100), "four_sessions_pct": number((s.iloc[-1] / s.iloc[-5] - 1) * 100),
            "one_year_pct": number((s.iloc[-1] / s[ago[-1]] - 1) * 100) if len(ago) else None}


def falls(close: pd.Series, sessions: int, pct: float) -> list[pd.Timestamp]:
    """The days on which the index stood `pct` percent or more below its close `sessions` before, each fall counted once."""
    f, out, last = (close / close.shift(sessions) - 1).to_numpy() * 100, [], -sessions
    for i, v in enumerate(f):
        if v <= -pct and i - last >= sessions:
            out.append(close.index[i])
            last = i
    return out


def _in_words(n: int) -> str:
    return WORDS[n] if n < 11 else str(n)


def _a_year(n: int, years: float) -> str:
    v = n / years
    return "about once a year" if round(v) == 1 else f"about {_in_words(round(v))} times a year" if v >= 1.5 else \
        f"{_in_words(n)} time{'' if n == 1 else 's'} in {round(years)} years"


def how_bad(near: pd.Series, long: pd.Series, near_name: str = "Nifty Total Market", long_name: str = "Nifty 500") -> dict:
    """What a fall of each size is called and how often one has come. The common ones from the index itself (`near`, since its first
    day); the rare ones need more years, so they are counted in the Nifty 500 since 2010, and say so."""
    near, far = near.dropna(), long.dropna()["2009-12-25":]
    years, far_years = (near.index[-1] - near.index[0]).days / 365.25, (far.index[-1] - far.index[0]).days / 365.25
    since, of = f"since {near.index[0]:%B %Y}", far.index[-1].year - 2010 + 1
    ends = "We cannot tell you what comes next."
    one, four = ({pct: falls(s, k, pct) for s, pct in ((near, first), (near, bad), (far, rare), (far, worst))}
                 for k, first, bad, rare, worst in ((1, 1, 1.5, 3, 5), (4, 2, 3, 5, 7)))
    in_years = lambda hits: len({d.year for d in hits})  # noqa: E731
    a_year = lambda pct: "fewer than one a year" if len(one[pct]) < far_years else "fewer than two a year" if len(one[pct]) < 2 * far_years \
        else f"{_a_year(len(one[pct]), far_years)}"  # noqa: E731
    say = {
        "one_day": (f"An ordinary day. Falls of 1% or more come {_a_year(len(one[1]), years)}.",
                    f"A bad day, but a familiar one. Falls of 1.5% or more have come {_a_year(len(one[1.5]), years)} {since}.",
                    f"A rare day. The {long_name} has fallen 3% or more on only {len(one[3])} days since 2010, {a_year(3)}. "
                    "Large falls and large rises often follow each other closely.",
                    f"An extreme day. The {long_name} has fallen 5% or more on only {len(one[5])} days since 2010, in {in_years(one[5])} of {of} years. {ends}"),
        "four_days": (f"An ordinary few days. A fall of 2% or more over four trading days comes {_a_year(len(four[2]), years)}.",
                      f"A bad few days. Falls of 3% or more over four trading days have come {_a_year(len(four[3]), years)} {since}.",
                      f"A rare fall. In the {long_name}, drops of 5% or more over four trading days have come "
                      f"{_a_year(len(four[5]), far_years).replace('two times', 'twice')} since 2010, and not at all in {of - in_years(four[5])} of the {of} years.",
                      f"An extreme fall. The {long_name} has dropped 7% or more over four trading days only {len(four[7])} times since 2010, "
                      f"in {in_years(four[7])} of {of} years. {ends}")}
    return {k: [{"label": label, "from_pct": lo, "below_pct": hi, "sentence": s} for (label, lo, hi), s in zip(FALLS[k], say[k])] for k in FALLS}


# ── the shares of the index ───────────────────────────────────────────────────

BANDS = (("60% or more below", 60, None), ("50 to 60%", 50, 60), ("40 to 50%", 40, 50), ("30 to 40%", 30, 40), ("20 to 30%", 20, 30),
         ("10 to 20%", 10, 20), ("5 to 10%", 5, 10))


AT_HIGH = .1                # a close no more than this many points under the year's highest one is at its high: the count of highs on Market and the Screener (S368)


def below_highs(prices: pd.DataFrame, members: pd.DataFrame, index: pd.Series) -> dict:
    """How far each member of the day stood below its own highest close of a year, by the site's one rule for it (the last 365 days, a share
    with HIGH_52W_MIN_OBSERVATIONS closes), today and on every day since `members` begins. `prices` holds the companies that left too."""
    from src.core.config import HIGH_52W_MIN_OBSERVATIONS
    from src.engine.calendar_momentum import rolling_year
    px = prices.reindex(columns=members.columns)
    high = rolling_year(px, HIGH_52W_MIN_OBSERVATIONS).max()
    d = ((px / high - 1) * 100).reindex(members.index).where(members)
    d = d[d.notna().any(axis=1)]
    middle = d.median(axis=1)
    counted = d.notna().sum(axis=1)
    deep = (d <= -20).sum(axis=1) / counted * 100
    own = index.dropna()
    gap = ((own / rolling_year(own, 1).max() - 1) * 100).reindex(middle.index) - middle
    today = d.iloc[-1].dropna()
    known = gap.dropna()
    wide = int((known >= gap.iloc[-1]).sum())         # 0 on a day without the index's close: then no gap is known
    rows = [[name, int(((today <= -lo) & (today > -hi)).sum() if hi else (today <= -lo).sum())] for name, lo, hi in BANDS]
    rows += [["under 5%", int(((today > -5) & (today < -AT_HIGH)).sum())], ["at its high", int((today >= -AT_HIGH).sum())]]
    return {
        "each": sorted(0.0 if v >= -AT_HIGH else to_show(-float(v)) for v in today), "rows": rows,
        "values": {"middle": to_show(-middle.iloc[-1]), "usual_middle": to_show(-middle.median()), "lo": to_show(-middle.quantile(.9), 1),
                   "hi": to_show(-middle.quantile(.1), 1), "as_far_on_pct_of_days": number((middle <= middle.iloc[-1]).mean() * 100),
                   "measured": len(today), "of": int(members.iloc[-1].sum()), "down_20_or_more": int((today <= -20).sum()),
                   "down_20_pct": to_show(deep.iloc[-1], 1), "usual_down_20_pct": to_show(deep.median(), 1), "down_40_or_more": int((today <= -40).sum()),
                   "within_10": int((today >= -10).sum()), "gap_points": number(gap.iloc[-1]), "gap_as_wide_days": wide or None, "gap_days": len(known),
                   "gap_one_day_in": _round_nice(len(known) / wide) if wide else None,
                   "gap_as_wide_pct_of_days": number(wide / len(known) * 100) if wide else None, "since": iso(middle.index[0])}}


def _round_nice(v: float) -> int:
    """One day in how many, as a person would say it: 7, 40, 100, 1,300."""
    return int(round(v)) if v < 10 else int(round(v, -1)) if v < 95 else int(round(v, -2))


def usual(series: pd.Series, digits: int = 2) -> dict | None:
    """A reading today beside its own past: the middle day, and the range that eight days in ten were in."""
    s = series.dropna()
    if s.empty:
        return None
    return {"now": to_show(s.iloc[-1], digits), "usual": to_show(s.median(), digits), "lo": to_show(s.quantile(.1), 1), "hi": to_show(s.quantile(.9), 1),
            "as_low_on_pct_of_days": number((s <= s.iloc[-1]).mean() * 100), "lower_on_pct_of_days": number((s < s.iloc[-1]).mean() * 100, 0),
            "lowest": to_show(s.min(), 1), "lowest_on": iso(s.idxmin()), "highest": to_show(s.max(), 1), "highest_on": iso(s.idxmax()),
            "days": len(s), "as_many_or_more": int((s >= s.iloc[-1]).sum()), "since": iso(s.index[0])}


def by_weeks(series: pd.Series) -> list[list]:
    """[date, value] at each week's last reading, the first day of the series added."""
    s = series.dropna()
    w = s.groupby(s.index.to_period("W-SUN")).tail(1)
    if len(w) and w.index[0] != s.index[0]:
        w = pd.concat([s.iloc[:1], w])
    return [[iso(d), number(v)] for d, v in w.items()]


def three_ways(prices: pd.DataFrame, members: set[str], index: pd.Series, start: pd.Timestamp, end: pd.Timestamp) -> dict | None:
    """The index, its average share and its middle share from `start` to `end`: the members of the starting day. The index's own figures
    are None when its close of `end` has not come."""
    px = prices.reindex(columns=[s for s in members if s in prices.columns])
    a, b = px[:start].tail(10).ffill(), px[start:end].ffill()      # a company that left the exchange keeps its last price
    if a.empty or b.empty:
        return None
    moved = ((b.iloc[-1] / a.iloc[-1] - 1) * 100).dropna()
    index = index.dropna()[:end]
    own = window_return(index, start, end, as_percent=True) if len(index) and index.index[-1] == end else None
    beat = None if own is None else moved > own
    return {"since": iso(start), "index_pct": number(own), "average_share_pct": number(moved.mean()), "middle_share_pct": number(moved.median()),
            "beat_the_index": None if beat is None else int(beat.sum()), "of": len(moved),
            "beat_the_index_pct": None if beat is None else number(beat.mean() * 100, 0)}


# ── who leads ─────────────────────────────────────────────────────────────────

def month_ends(index: pd.DatetimeIndex, months: int = 12) -> list[pd.Timestamp]:
    """The day a year before the last one, each month's last session since, and the last one itself."""
    end = index[-1]
    year = on_or_before(index, end - pd.DateOffset(years=1))
    inside = index[index > year] if year is not None else index
    last = pd.Series(inside, index=inside).groupby(inside.to_period("M")).last()
    days = [*([year] if year is not None else []), *last[last < end].tolist(), end]
    return [pd.Timestamp(d) for d in days][-(months + 2):]


def strongest(prices: pd.DataFrame, membership: dict, top: int = 50) -> tuple[list[pd.Timestamp], pd.DataFrame]:
    """The strongest `top` shares at each month's end, by today's ranking recipe on the members of the day, whether or not they pass the
    buying rules: (days, a row of `date` and `symbol` for each)."""
    from src.engine.rank_history import snapshots
    days = month_ends(prices.index)
    snap = snapshots(prices, days, membership=membership)
    best = snap[snap["score"].notna() & snap["in_index"]].sort_values(["date", "score", "symbol"], ascending=[True, False, True]).groupby("date").head(top)
    return days, best[["date", "symbol"]]


def by_sector(days: list[pd.Timestamp], best: pd.DataFrame, sectors: dict[str, str]) -> pd.DataFrame:
    """How many of `best` each NSE sector had on each day: a table of sector by day."""
    return _count(days, best, best["symbol"].map(sectors).fillna("Not given"))


def by_index(days: list[pd.Timestamp], best: pd.DataFrame, lists: dict[str, dict | None]) -> tuple[pd.DataFrame, dict[str, float]]:
    """(how many of `best` were in each index on each day, a row for each name of `lists` in its order; how many of the last day's would be in
    each were they spread evenly over the companies). The members are those of the day itself: a share that has moved to another index since counts
    where it stood then. One in none of them, or on a day no list tells of, is counted under `UNPLACED`."""
    from src.engine.membership import members_on
    inside = {d: {n: members_on(h, d, canonical=True) or set() for n, h in lists.items() if h} for d in days}
    where = [next((n for n, members in inside[d].items() if s in members), UNPLACED) for d, s in zip(best["date"], best["symbol"])]
    count = _count(days, best, pd.Series(where, index=best.index, dtype=object))
    companies = {n: len(inside[days[-1]].get(n, ())) for n in lists}
    now, every = int((best["date"] == days[-1]).sum()), sum(companies.values())
    return (count.reindex([*lists, *([UNPLACED] if UNPLACED in count.index else [])]).fillna(0).astype(int),
            {n: c / every * now for n, c in companies.items()} if every else {})


UNPLACED = "Index not known"


def _count(days: list[pd.Timestamp], best: pd.DataFrame, group: pd.Series) -> pd.DataFrame:
    return pd.crosstab(group.to_numpy(), best["date"].to_numpy()).reindex(columns=days).fillna(0).astype(int)


# ── foreign money ─────────────────────────────────────────────────────────────

def by_trading_day(nsdl: pd.DataFrame, sessions: pd.DatetimeIndex) -> pd.DataFrame:
    """The depository's rows with `day`, the day the shares were traded: it reports a trade one session later, so each reporting day is
    moved back one. Of the days it reports after our last session only the first is that session's: with our closes two sessions behind, the later ones
    were counted into it, and a new month's money into the old month (S415)."""
    f = nsdl.assign(date=pd.to_datetime(nsdl["date"])).sort_values("date")
    later = f["date"] > sessions[-1]
    f = f[~later | (f["date"] == f["date"].where(later).min())]
    at = np.searchsorted(sessions.values, f["date"].values) - 1
    return f.assign(day=sessions[np.maximum(at, 0)])[(at >= 0) & (sessions[np.maximum(at, 0)] >= f["date"].min())]


def foreign_money(nsdl: pd.DataFrame, sessions: pd.DatetimeIndex) -> dict | None:
    """What foreign investors bought less what they sold, ₹ crore, by the day they traded. New share sales are inside, and stand on their
    own too."""
    f = by_trading_day(nsdl, sessions)
    month = f.groupby(f["day"].dt.to_period("M"))[["equity_net", "primary_net", "exchange_net"]].sum()
    if month.empty:
        return None
    now = month.index[-1]
    before = month[(month.index >= pd.Period(f"{now.year}-01", "M")) & (month.index < now)]["equity_net"]
    earlier = month["equity_net"][:now - 1] if len(month) > 1 else month["equity_net"][:0]
    last = float(earlier.iloc[-1]) if len(earlier) else None
    return {"month": str(now), "to": iso(f["day"].iloc[-1]), "from_year": int(month.index[0].year), "months": len(month),
            "month_crore": to_show(month.at[now, "equity_net"], 0), "new_share_sales_crore": to_show(month.at[now, "primary_net"], 0),
            "on_the_exchange_crore": to_show(month.at[now, "exchange_net"], 0), "year_before_crore": number(before.sum(), 0) if len(before) else None,
            "months_before": len(before), "net_selling_months": int((before < 0).sum()), "rank": int((month["equity_net"] > month.at[now, "equity_net"]).sum()) + 1,
            "last_month": None if last is None else {"month": str(earlier.index[-1]), "crore": to_show(last, 0),
                                                     "largest_buying": bool(last == month["equity_net"][:now - 1].max() and last > 0),
                                                     "largest_selling": bool(last == month["equity_net"][:now - 1].min() and last < 0)}}


def of_the_value(caps: pd.Series, members: list[str], flow: dict | None) -> dict | None:
    """What foreign investors bought or sold beside what the members of the index are worth, ₹ crore: {"worth": of all of them together, "now", "twelve":
    of every ₹1,000 of it how many rupees, in the running month and in the twelve whole ones}. None when one in fifty has no value."""
    worth = caps[~caps.index.duplicated()].reindex(members)
    if flow is None or not len(members) or worth.isna().mean() > .02:
        return None
    all_ = float(worth.sum()) / CRORE
    return {"worth": to_show(all_, 0), "of": int(worth.notna().sum()), "now": number(flow["now"]["foreign"] / all_ * 1000, 4), "twelve": number(flow["twelve"]["foreign"] / all_ * 1000, 4)}


def without_a_close(ranking: pd.DataFrame) -> dict:
    """{"old": how many shares have no close of the day and stand at their last one, "gap": of how many more than one close in ten of the last twelve
    months is missing}: the marks of the ranking itself (src/engine/momentum.py), as today's pages count them."""
    from src.engine.momentum import CARRIED_MARK, GAP_FLAG_PCT
    return {"old": int(ranking["Data Gap"].astype(str).str.contains(CARRIED_MARK, regex=False).sum()),
            "gap": int((pd.to_numeric(ranking["FFill %"], errors="coerce") > GAP_FLAG_PCT).sum()), "of": len(ranking)}


# ── strong shares, lately and by the market's weather ─────────────────────────

YEAR_COUNTS = 11            # months: the first year of the file, 2010, has eleven


def with_the_index(health: pd.DataFrame | None, broad: pd.Series) -> pd.DataFrame | None:
    """The monthly file of the strongest shares with the index filled in where it has none: the job of 1 January had December's shares, and not
    yet the index's close of the 31st, so the page stopped in November (S436). From the index's own closes, whole months only, the file's recipe."""
    if health is None or not len(broad) or not {"month", "nifty500"} <= set(health):
        return health
    last = broad.groupby(broad.index.to_period("M")).last()
    made = last.pct_change(fill_method=None) * 100
    made = made[(made.index < broad.index[-1].to_period("M")) | closes_month(broad.index[-1])]
    made = made[[p - 1 in last.index for p in made.index]]
    return health.assign(nifty500=health["nifty500"].fillna(pd.Series(pd.PeriodIndex(health["month"], freq="M"), index=health.index).map(made).astype(float)))


def strong_lately(health: pd.DataFrame) -> dict | None:
    """The 50 strongest shares of the Nifty 500 beside the index, before costs, from the site's monthly file (momentum_health.csv):
    years ahead since 2010 (a running year apart), the last two years, and how far behind its best lead at each month's end."""
    m = health.dropna(subset=["top50", "nifty500"]).copy()
    if len(m) < 25:
        return None
    m["p"] = pd.PeriodIndex(m["month"], freq="M")
    m = m.set_index("p").sort_index()
    grow = lambda s: (float(np.prod(1 + s / 100)) - 1) * 100  # noqa: E731
    years = pd.DataFrame({c: m[c].groupby(m.index.year).apply(grow) for c in ("top50", "nifty500")})
    every = years["top50"] - years["nifty500"]
    running = int(every.index[-1]) if (m.index.year == every.index[-1]).sum() < YEAR_COUNTS and len(every) > 2 else None
    lead = every.drop(running) if running else every                 # a year of one or two months is no year won or lost
    two = m.iloc[-24:]
    ratio = ((1 + m["top50"] / 100) / (1 + m["nifty500"] / 100)).cumprod()
    behind = drawdown(ratio) * 100
    spells, since = [], None
    for p, v in behind.items():
        if v < -1e-9 and since is None:
            since = p
        if v >= -1e-9 and since is not None:
            spells.append((since, p - 1, (p - since).n, float(behind[since:p].min())))
            since = None
    longest = max(spells, key=lambda s: s[2]) if spells else None
    return {"since": int(years.index[0]), "years": len(lead), "years_ahead": int((lead > 0).sum()), "to": str(m.index[-1]), "from": str(two.index[0]),
            "two_years_lead": number(grow(two["top50"]) - grow(two["nifty500"]), 4), "last_years": [[int(y), number(lead[y])] for y in lead.index[-2:]], "running": [running, number(every[running])] if running else None,
            "behind": [[str(p), number(v)] for p, v in behind.items()],
            "longest": None if longest is None else {"from_": str(longest[0]), "to": str(longest[1]), "months": longest[2], "deepest_pct": number(longest[3], 0)},
            "now_pct": number(behind.iloc[-1], 0)}


def strongest_fifth(record: pd.DataFrame | None, so_far: float | None, day: pd.Timestamp) -> dict | None:
    """The strongest fifth of the Nifty Total Market's shares less the average of all of them, in points, month by month since December 2021: the
    site's own monthly file (src/engine/system_momentum.py: chosen at each month's end among the members of that day), and `so_far`, the month after
    its last one. {"rows": [[month, lead]], "part": the last row is of a month that is not over, "lo", "hi": eight whole months in ten lie between
    them, "usual": the middle one, "led": in how many of the whole months it led, "of", "windows": {months: lead}}."""
    from src.engine.rebalance_calendar import closes_month
    if record is None or not {"month", "top", "ew"} <= set(record):
        return None
    m = record.dropna(subset=["top", "ew"]).copy()
    m.index = pd.PeriodIndex(m["month"], freq="M")
    m = m.sort_index()
    now = day.to_period("M")
    if len(m) < 24 or (now - m.index[-1]).n > 2:
        return None
    lead = (m["top"] - m["ew"]).astype(float)
    late = now > m.index[-1]
    joins = so_far is not None and (now - m.index[-1]).n == 1
    part = joins and not closes_month(day)
    rows = [[str(p), number(v, 4)] for p, v in lead.items()] + ([[str(now), number(so_far, 4)]] if joins else [])
    of = pd.Series([float(v) for v in lead] + ([float(so_far)] if joins and not part else []))
    grow = lambda s: float(np.prod(1 + s.astype(float) / 100)) * 100  # noqa: E731
    return {"rows": rows, "part": bool(part), "late": bool(late and not joins), "month": str(m.index[-1]), "lo": number(of.quantile(.1), 4), "hi": number(of.quantile(.9), 4),
            "usual": number(of.median(), 4), "led": int((of > 0).sum()), "of": len(of), "windows": {n: number(grow(m["top"].iloc[-n:]) - grow(m["ew"].iloc[-n:]), 4) for n in (12, 3, 1)}}


def strong_by_weather(health: pd.DataFrame, index: pd.Series) -> dict | None:
    """The strongest fifth of the Nifty 500 beside its average share in the month after a month that ended above, or below, the
    index's 200-day average, since 2010."""
    s = index.dropna().sort_index()
    above = (s > s.ewm(span=200, min_periods=ema_warmup(200)).mean())[ema_warmup(200) - 1:]      # the site's average: recent days count more
    above = above.groupby(above.index.to_period("M")).last()
    m = health.dropna(subset=["top", "ew"])
    lead = pd.Series((m["top"] - m["ew"]).to_numpy(), index=pd.PeriodIndex(m["month"], freq="M"))
    before = above.reindex(lead.index - 1).to_numpy()
    good, poor = lead[before == True], lead[before == False]  # noqa: E712
    if len(good) < 24 or len(poor) < 24:
        return None
    return {"after_above": number(good.mean(), 4), "after_below": number(poor.mean(), 4), "months": [len(good), len(poor)], "since": int(lead.index[0].year)}


# ── putting money in ──────────────────────────────────────────────────────────

def _yearly_rate(flows: list[tuple[float, float]], worth: float) -> float:
    """The yearly rate at which `flows` (years before the end, amount) grew to `worth`."""
    lo, hi = -0.9, 1.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if sum(a * (1 + mid) ** t for t, a in flows) > worth:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2 * 100


def day_you_invest(close: pd.Series, first_year: int = 2000) -> dict | None:
    """₹1 lakh a year in the index since `first_year`: on each year's highest close, in twelve monthly parts, on its lowest close.
    Whole years only; worth at the last close."""
    s = close.dropna()[f"{first_year}-01-01":]
    from src.engine.rebalance_calendar import closes_month
    last_year = s.index[-1].year if s.index[-1].month == 12 and closes_month(s.index[-1]) else s.index[-1].year - 1
    s_all, end, worth = s, s.index[-1], float(s.iloc[-1])
    s = s[:f"{last_year}-12-31"]
    years = sorted(set(s.index.year))
    if len(years) < 10:
        return None
    lakh, rate = {}, {}
    ago = lambda d: (end - d).days / 365.25  # noqa: E731
    by_year = {y: s[s.index.year == y] for y in years}
    ways = {"worst_day": [(by_year[y].idxmax(), 1.0) for y in years], "best_day": [(by_year[y].idxmin(), 1.0) for y in years],
            "first_day": [(by_year[y].index[0], 1.0) for y in years],
            "monthly": [(g.index[0], 1 / 12) for y in years for _, g in by_year[y].groupby(by_year[y].index.month)]}
    for k, put in ways.items():
        value = sum(a * worth / float(s_all[d]) for d, a in put)
        lakh[k] = number(value, 4)
        rate[k] = number(_yearly_rate([(ago(d), a) for d, a in put], value))
    return {"years": len(years), "from_year": years[0], "lakh": lakh, "pct_a_year": rate}


def after_a_fall(close: pd.Series, pct: float = 3, sessions: int = 4, first: str = "2000-01-01") -> dict | None:
    """How often the index was higher a year after a fall of `pct` or more in four trading days, beside any day."""
    s = close.dropna()[first:]
    later = s.shift(-250) / s - 1
    hits = [d for d in falls(s, sessions, pct) if pd.notna(later[d])]
    every = later.dropna()
    if len(hits) < 20:
        return None
    return {"falls": len(hits), "higher_pct": number((later[hits] > 0).mean() * 100, 0), "any_day_pct": number((every > 0).mean() * 100, 0)}
