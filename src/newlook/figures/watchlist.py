"""The Watchlist's figures: a row for every share a reader may have on the list, each in a file of its own piece (lib/pieces.py), so that a
page with seven shares fetches seven rows and not two thousand. The list itself stays in the reader's browser.

Ranked shares have the full row: the Nifty Total Market, the smaller companies, and what only the Nifty 1000 list ranks. Every other listed share
has its close and the change of a week, where the site holds them. What the site does not hold is None here, and the page says so in its place: NOT_HELD.
"""
from __future__ import annotations

import json
from typing import Any

import numpy as np
import pandas as pd

from src.core import once
from src.core.logger import logger
from src.newlook.figures import dashboard
from src.newlook.lib import changes, everybody, listed, packed, past_prices, pieces, rule_numbers, systems, version
from src.newlook.lib.book_figures import iso, to_show, waiting
from src.newlook.lib.everybody import LISTS, ORDER
from src.newlook.lib.kept import Kept

# What the page needs and the site's server does not hold: the file, its size, who would write it.
NOT_HELD = ()             # S389: the closes of shares no list ranks, and the days results came a year ago (closes_beside.csv, results_days.csv)
FILES = ("reference/nse/holidays.csv", "nse_indices_history.parquet", "nse_indices_recent.csv", "results_calendar.csv", "results_calendar_meta.json", "corporate_actions_log.json",
         "track_record.json", "track_record_1000.json", "track_record_500.json", "track_record_nano.json", "record_books.json", "nse_prices/actions.parquet", "nse_prices/notes.json",
         "reference/nse/equity_l.csv", "reference/nse/symbolchange.csv", "reference/nse/namechange.csv", "reference/nse/corporate_actions_recent.json",
         "reference/nse/MANIFEST.json", "reference/nse/isin_history.csv", "price_limits.json", "at_limit.csv", "closes_beside.csv", "results_days.csv")
LATELY = 26                     # trading days that are kept day by day; before them, a week's last close
SPANS = range(3, 24)            # trading days for which "usual" is counted: a week with two holidays to a month
YEARS = 2                       # how long before a span the usual is counted over
ENOUGH = 100                    # changes of a share's own that "usual" needs
QUIET_WEEKS = 104


def _version() -> str:
    return version.of("watchlist", FILES)


KEPT = Kept("watchlist", _version)


def kept() -> tuple[dict, bool] | None:
    return pieces.ready(KEPT)


def figures(site: Any) -> dict:
    """`site.show`, when there is one, puts the Nifty Total Market's shares before a reader who has no figures yet, while the other lists
    and the closes of every other share are read (a new machine, or a change of this page's code)."""
    return pieces.figures(KEPT, lambda: make(site), lambda: make(site, first=True), getattr(site, "show", None))


# ── the days ──────────────────────────────────────────────────────────────────

def days_kept(sessions: pd.DatetimeIndex) -> tuple[list[pd.Timestamp], list[int]]:
    """(a week's last close for a year, from the same day a year ago, and each of the last LATELY trading days; which of them are the weeks')."""
    last = sessions[-1]
    first = sessions[sessions <= last - pd.DateOffset(years=1)]
    first = first[-1] if len(first) else sessions[0]
    ends = pd.Series(sessions, index=sessions.to_period("W-FRI")).groupby(level=0).last()
    weeks = sorted({first, last} | {d for d in ends if d > first})
    days = sorted(set(weeks) | set(sessions[-LATELY:]))
    return days, [days.index(d) for d in weeks]


# ── what is usual for a share ─────────────────────────────────────────────────

def usual(closes: pd.DataFrame, sessions: pd.DatetimeIndex) -> pd.Series:
    """For each share, two signs each for the tenth and the ninetieth of a hundred of its own changes over 3, 4, … 23 trading days, in the two
    years before the span began: eight in ten lie between them. Blank where the share has fewer than ENOUGH such changes."""
    s = sessions[-(252 * YEARS + max(SPANS) + 40):]
    v = closes.reindex(s).to_numpy(float)
    out = [""] * v.shape[1]
    for n in SPANS:
        e = len(s) - 1 - n
        a = max(n, int((s <= s[e] - pd.DateOffset(years=YEARS)).sum()) - 1)
        w = np.sort((v[a:e + 1] / v[a - n:e + 1 - n] - 1) * 100, axis=0)        # what is missing goes to the end
        have = np.isfinite(w).sum(axis=0)
        for i, m in enumerate(have):
            if m < ENOUGH:
                out[i] += "    "
                continue
            for q in (.1, .9):
                at = q * (m - 1)
                k = int(at)
                out[i] += packed.percent(float(w[k, i] + (at - k) * (w[min(k + 1, m - 1), i] - w[k, i])))
    return pd.Series(out, index=closes.columns)


MARK = .10                 # a move of so much in a week is named in the headline; of a longer time the mark grows with its root


def quiet(closes: pd.DataFrame, mark: float = MARK) -> dict:
    """Of 100 weeks, in how many none of ten shares picked by chance moved `mark` or more: lately, in 2020, and with averages and new highs
    counted as well; and the middle size of a week's move. Exact for a chance pick: (the part of the shares that stood)^10, week by week."""
    ends = closes.groupby(closes.index.to_period("W-FRI")).tail(1)
    move = ends.pct_change(fill_method=None).abs()
    there = move.notna().sum(axis=1)
    big = move >= mark
    out: dict[str, float | None] = {}

    def of(flag: pd.DataFrame, rows) -> float | None:
        p = flag.loc[rows].sum(axis=1) / there[rows]
        p = p[there[rows] >= 100]
        return round(float(((1 - p) ** 10).mean() * 100)) if len(p) else None
    lately = ends.index[-QUIET_WEEKS:]
    out["now"] = of(big, lately)
    out["y2020"] = of(big, ends.index[ends.index.year == 2020])
    near = pd.DataFrame(False, index=ends.index, columns=ends.columns)
    for span in (50, 200):
        above = (closes > closes.ewm(span=span).mean()).reindex(ends.index)
        near |= above.ne(above.shift()) & ends.notna() & ends.shift().notna()
    top = closes.rolling(250, min_periods=200).max().reindex(ends.index)
    high = ends >= top
    near |= high & ~high.shift(fill_value=False)
    out["with_lines"] = of(big | near, lately)
    half = move.loc[lately].stack()
    out["half"] = round(float(half.median() * 100), 1) if len(half) else None
    return out


# ── the paper lists ───────────────────────────────────────────────────────────

def plans(lists: dict[str, systems.System | None]) -> tuple[dict[str, list], dict]:
    """({code: [its row for each paper list it is on]}, the rules in numbers), as the plan on Actions has them (src/ui/model_plan.py).
    A row: [which list, 1 if it leaves at the next check at the prices of today (2: its sale of the last check still waits, S390), why, the close below which it leaves, its place among those that
    pass]. Why: ["high", % below] · ["average"] · ["place", n] · ["off", where it is now] · ["close"], no close that day ·
    ["waits", the day it was to be sold]."""
    out: dict[str, list] = {}
    rules: dict = {}
    for i, name in enumerate(LISTS):
        y = lists.get(name)
        if y is None:
            continue
        rules = {"place": int(y.rules.buffer_n), "below_high": round((1 - y.rules.high_pct) * 100), "averages": 2 if y.rules.exit_ema != 50 else 1}
        if getattr(y, "unread", None) or getattr(y, "emptied", None):       # what it holds is not known, or it holds no share
            continue
        rank = y.ranking.drop_duplicates("Symbol").set_index("Symbol")
        off, late = dict(y.plan.off_list or {}), waiting(y) if y.plan.locked else {}
        for a in y.assessed.to_dict("records"):
            s, why, line = a["Symbol"], [], None
            if s in rank.index and a["status"] != "unknown":
                r = rank.loc[s]
                close, high = float(r["CMP"]), pd.to_numeric(r["52W High"], errors="coerce")
                lines = [close / (1 + float(r[c]) / 100) for c in (("% 50 EMA", "% 200 EMA") if rules["averages"] == 2 else ("% 50 EMA",))
                         if pd.notna(r.get(c))]
                if pd.notna(high):
                    line = max(high * y.rules.high_pct, min(lines, default=0))
                    if close < high * y.rules.high_pct:
                        why.append(["high", round((1 - close / high) * 100, 1)])
                if not a["EMA ok"]:
                    why.append(["average"])
                q = a["Qualified rank"]
                if not why and pd.notna(q) and q > y.rules.buffer_n:
                    why.append(["place", int(q)])
            if s in off:
                why.append(["off", "nifty_1000" if "Nifty 1000" in off[s] and not off[s].startswith("not in") else off[s]])
            leaves = s in y.plan.sells
            if late and s in late["locked"]:
                leaves, why = 2, [["waits", late["d"]]]
            elif leaves and not why:
                why.append(["close"])
            q = a.get("Qualified rank")
            out.setdefault(s, []).append([i, int(leaves), why, None if line is None else to_show(line), None if q is None or pd.isna(q) else int(q)])
    return out, rules


def last_bought(day: pd.Timestamp) -> pd.Timestamp:
    """The close at which the lists of `day` were bought."""
    from src.engine.rebalance_calendar import next_rebalance
    fill, d = None, day - pd.Timedelta(days=70)
    while True:
        nxt = pd.Timestamp(next_rebalance(d)[1])
        if nxt > day:
            return fill if fill is not None else nxt
        fill, d = nxt, nxt + pd.Timedelta(days=1)


# ── what is announced ─────────────────────────────────────────────────────────

def ahead(day: pd.Timestamp, still_due: pd.DataFrame) -> tuple[dict[str, list], dict]:
    """({code: [[date, what], …] still to come, the nearest first}, how far each part of the calendar reaches)."""
    from src.engine import results_calendar as rc
    from src.loaders.nse_bundle import dividend_amount
    out: dict[str, set] = {}
    cal, reach = rc.load(), {"read": iso(rc.fetched_on())} | ({"old": old} if (old := changes.old_calendar(day)) else {})
    if cal is not None:
        c = cal[cal["date"] > day].sort_values(["date", "results"], ascending=[True, False]).drop_duplicates(["symbol", "date"])
        for s, d, r in c[["symbol", "date", "results"]].itertuples(index=False):
            out.setdefault(s, set()).add((iso(d), "results" if r == 1 else "board meeting"))
        reach["meet"] = iso(cal["date"].max())
    split = {"rights": "new shares offered", "demerger": "a part split off", "bonus": "free shares", "consolidation": "shares joined"}
    for r in still_due.itertuples():
        out.setdefault(r.code, set()).add((iso(r.date), split.get(r.kind, r.kind)))
    try:
        coming = json.loads((listed.NSE / "corporate_actions_recent.json").read_text(encoding="utf-8"))
        meta = json.loads((listed.NSE / "MANIFEST.json").read_text(encoding="utf-8"))
        for r in coming:
            d = pd.to_datetime(r.get("exDate"), format="%d-%b-%Y", errors="coerce")
            text = str(r.get("subject") or "")
            if pd.notna(d) and d > day and "dividend" in text.lower() and r.get("series") in listed.ORDINARY:
                paid = dividend_amount(text)
                out.setdefault(r["symbol"], set()).add((iso(d), f"dividend of \u20b9{paid:g}" if paid and paid > 0 else "dividend"))
        far = meta["files"]["corporate_actions_recent.json"]["days_ahead"]
        on = pd.Timestamp(meta["fetched_at_utc"]).tz_localize(None).normalize()
        reach["list"] = iso(on + pd.Timedelta(days=far))
        if on < day - changes.LATE:         # what was announced since is not in it
            reach["listed"] = iso(on)
            logger.warning("New look: NSE's list of coming actions (corporate_actions_recent.json) is of %s; the Watchlist says so.", on.date())
    except (OSError, ValueError, KeyError, TypeError) as exc:
        logger.warning("New look: NSE's list of coming actions not read (%s): no dividend is announced on the Watchlist.", type(exc).__name__)
    return {s: [list(e) for e in sorted(v)] for s, v in out.items()}, reach


# ── the rows ──────────────────────────────────────────────────────────────────

def week_ago(y: systems.System, day: pd.Timestamp) -> pd.Series:
    """Each share's place of `day`: today's members ranked on that day's closes by the ranking's own score."""
    from src.engine.rank_history import snapshots
    own = [s for s in y.ranking["Symbol"] if s in y.prices.columns]
    snap = snapshots(past_prices.one_block(y.prices[own]), [day])
    score = snap.set_index("symbol")["score"] if "symbol" in snap else snap.set_index("Symbol")["score"]
    return score.dropna().rank(ascending=False, method="first").astype(int)


def among_passing(y: systems.System) -> dict[str, int]:
    """Each share's place among those that pass the filters, as the Screener counts it (src/engine/exit_watch.py): a share on the list keeps its place until
    the rule's own selling limit. A share that does not pass is not in it."""
    from src.engine.exit_watch import qualified_ranks
    try:
        held = set() if getattr(y, "unread", None) or getattr(y, "emptied", None) else set(y.book["Symbol"])
    except Exception:  # noqa: BLE001 - the places stand without the list
        logger.exception("New look: the %s list's shares could not be read for the Watchlist.", y.system)
        once.amiss()
        held = set()
    return {s: int(n) for s, n in qualified_ranks(y.ranking.drop_duplicates("Symbol"), held=held, rules=y.rules).items()}


def _num(v, digits: int = 2) -> float | None:
    v = pd.to_numeric(v, errors="coerce")
    return None if pd.isna(v) else round(float(v), digits) + 0.0


def ranked_rows(lists: dict[str, systems.System | None], closes: pd.DataFrame, sessions: pd.DatetimeIndex, index: pd.Series, facts: dict) -> dict[str, list]:
    """The full rows. `facts`: what other files say of a share (plan, coming, delivery)."""
    day = sessions[-1]
    days, _ = days_kept(sessions)
    year0, on_days = days[0], closes.reindex(sessions, method=None)
    filled = on_days.ffill().reindex(days).to_numpy(float, copy=True)
    filled[-1] = on_days.loc[day].to_numpy(float)          # the last day stands as it is: a share without a close today has none
    band = usual(closes, sessions)
    big = lists.get("nifty_1000")
    of_1000 = {} if big is None else dict(zip(big.ranking["Symbol"], big.ranking["Rank"].astype(int)))
    seven = sessions[sessions <= day - pd.Timedelta(days=7)][-1]
    out: dict[str, list] = {}
    for group, name in enumerate(ORDER):
        y = lists.get(name)
        if y is None:
            continue
        before, among = week_ago(y, seven), among_passing(y)
        for r in y.ranking.drop_duplicates("Symbol").to_dict("records"):
            s = r["Symbol"]
            if s in out or s not in closes.columns:
                continue
            i, p = closes.columns.get_loc(s), closes[s].dropna()
            if p.empty:
                continue
            first = p.index[0]
            here = p[day - pd.DateOffset(years=1):]
            listed_on = facts["first"].get(s)
            young = 0 if first <= year0 else [iso(first), _num(p.iloc[0]), _num(index.asof(first)),
                                              int(listed_on is not None and pd.notna(listed_on) and (first - listed_on).days > 10)]
            close = _num(p.iloc[-1]) if p.index[-1] == day else None
            high, soon = here.max(), p[day + pd.Timedelta(days=15) - pd.DateOffset(years=1):]
            old = _num(soon.max()) if (day - here.idxmax()).days >= 350 and len(soon) else 0
            line = {c: None if pd.isna(r.get(c)) else to_show(float(r["CMP"]) / (1 + float(r[c]) / 100)) for c in ("% 200 EMA", "% 50 EMA")}
            month = pd.to_numeric(r.get("Rank (-1M)"), errors="coerce")
            out[s] = [young, close, line["% 200 EMA"], line["% 50 EMA"], _num(high), iso(here.idxmax()), group, int(r["Rank"]), int(before.get(s, 0)),
                      0 if pd.isna(month) else int(month), of_1000.get(s, 0) if group == 1 else 0, facts["plan"].get(s, 0), facts["limit"](s), facts["delivery"].get(s, 0),
                      facts["coming"].get(s, 0), 0, facts["last_year"].get(s, 0), packed.closes(filled[:, i]), band[s], old, among.get(s, 0),
                      0 if close is not None else iso(p.index[-1])]          # the day of its last close: the line of closes above is filled
    return out


def market_closes(index: pd.Series, days: list, sessions: pd.DatetimeIndex) -> list[float]:
    """The market's index at each of `days`. A file that ends one session before the last day stands with its day told; of one that ends sooner, a
    day it does not reach has none: the close of weeks ago would make the market stand still."""
    late = int((sessions > index.index[-1]).sum()) > 1
    return [float("nan") if late and x > index.index[-1] else float(index.asof(x)) for x in days]


def ahead_of_the_market(tm: Any, index: pd.Series, day: pd.Timestamp) -> int | None:
    """Of 100 shares that stood in the Nifty Total Market a year ago, how many did better than it since. The Dashboard's own count, on the same
    prices: today's shares would flatter it, because those that fell out are not among them (S403)."""
    from src.engine.membership import members_on
    from src.engine.systems import membership_for
    from src.loaders import former_members
    from src.newlook.lib import market_figures
    history, back = membership_for(tm.system) or {}, index.index[index.index <= day - pd.DateOffset(years=1)]
    members = members_on(history, back[-1], canonical=True) if len(back) else None
    if not members:
        return None
    own = former_members.with_former_members(tm.deep, history)
    px = past_prices.daily(own, members, back[-1] - pd.Timedelta(days=30))[0]
    year = market_figures.three_ways(px, set(members), index, back[-1], day)
    return None if year is None or year["beat_the_index_pct"] is None else int(year["beat_the_index_pct"])


# ── everything ────────────────────────────────────────────────────────────────

def at_lowest(limits: Any, s: str) -> list[int] | None:
    """[on how many sessions running it closed at the lowest price allowed, how many of the last of them at one price all day, how many of all of them]"""
    n = limits.run(s, "L")
    whole = set(limits.days(s, "L", True)) if n else set()
    return [n, limits.run(s, "L", True), sum(d in whole for d in limits.days(s, "L")[-n:])] if n else None


def make(site: Any, first: bool = False) -> dict:
    """`first`: only the Nifty Total Market's own shares; what is said of the others is that they are still being read."""
    from src.engine.rebalance_calendar import next_rebalance

    from src.loaders import price_limits, results_days
    all_ = everybody.read(site, "the Watchlist", first)
    lists, day, sessions, index, shares, changed, printed = all_.lists, all_.day, all_.sessions, all_.index, all_.shares, all_.changed, all_.printed
    ranked, waiting, names, tm = all_.ranked, all_.waiting, all_.names, lists["total_market"]
    plan, rules = plans(lists)
    coming, reach = ahead(day, changed[changed["status"] == "due"])
    limits, known_to = price_limits.AtLimit(day, sessions), changes.known_to(day)
    delivery = {s: (limits.shares.get(s) or {}).get("delivery_since") or 1 for s in shares.nse.index[shares.nse["series"].isin(listed.FOR_DELIVERY)]}       # since when, where that is known
    back = {n: o for o, n in shares.new_code.items()}           # a file by the exchange's new code, a price still by the old one
    listed_on = {back.get(s, s): d for s, d in shares.nse["first"].items()}
    came = results_days.a_year_ago(results_days.read(day), day)
    facts = {"plan": plan, "last_year": {back.get(s, s): iso(d) for s, d in came.items()}, "coming": {back.get(s, s): v for s, v in coming.items()}, "delivery": {back.get(s, s): v for s, v in delivery.items()}, "first": listed_on,
             "limit": lambda s: at_lowest(limits, shares.new_code.get(s, s))}
    rows: dict[str, Any] = dict(ranked_rows(lists, ranked, sessions, index, facts))
    if not first:
        beside = everybody.beside_rows(shares, everybody.unranked(all_), sessions, waiting)
        rows |= {s: {**r, "nx": [list(x) for x in facts["coming"][s]]} if s in facts["coming"] else r for s, r in beside.items()}       # what is announced of them too: a split of 7 January
    everybody.send_on(rows, names, printed)

    days, weeks = days_kept(sessions)
    known = set(rows)
    news = changed if first else changed[(changed["date"] > day - pd.DateOffset(years=1)) & (changed["date"] <= day) & changed["code"].isin(known)]
    check, fill = (pd.Timestamp(d) for d in next_rebalance(day))
    young = [s for s in shares.ranked.index if s in ranked.columns and (p := ranked[s].first_valid_index()) is not None and p > day - pd.DateOffset(years=2, days=-7)]
    d = {
        "to": iso(day), "days": [iso(x) for x in days], "wk": weeks, "ix": [_num(v) for v in market_closes(index, days, sessions)], "ixto": iso(index.index[-1]), "nth": [int((sessions > x).sum()) for x in days],
        "n0": SPANS[0], "mark": round(MARK * 100), "sizes": [0 if lists[k] is None else len(lists[k].ranking) for k in ORDER], "new2": young,
        "lists": [int(lists[k] is not None and not lists[k].unread) for k in LISTS], "rules": rules, "rn": rule_numbers.rule_figures(day), "check": iso(check), "fill": iso(fill),
        "after": iso(next_rebalance(fill + pd.Timedelta(days=1))[0]), "bought": iso(last_bought(day)), "holds": max((int(len(y.book)) for y in lists.values() if y is not None and not y.unread), default=0),
        "changed": [[r.code, iso(r.date), r.kind, changes.words(r.kind, r.factor, r.code, r.date), r.status, int(r.factor is not None and abs(r.factor - 1) < .005)] for r in news.itertuples()],
        "cal": reach, "codes": shares.code_changes, "year100": ahead_of_the_market(tm, index, day) if (sessions > index.index[-1]).sum() <= 1 else None,
        "quiet": quiet(ranked[[s for s in tm.ranking["Symbol"] if s in ranked.columns]]), "limit": int(limits.known) or None, "last_year": int(bool(came)), "acts": int(changes.listed() and known_to is not None), "part": int(first),
        **({} if known_to in (None, day) else {"acts_to": iso(known_to)}),
    }
    return {"as_of": iso(day), "due": dashboard.calendar(day), "D": d, "_with": {"NAMES": pieces.table("names", names)}, "_each": pieces.each("watchlist", rows)}
