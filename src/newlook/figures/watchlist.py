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

from src.core.logger import logger
from src.newlook.lib import changes, listed, packed, past_prices, pieces, systems, version
from src.newlook.lib.book_figures import iso
from src.newlook.lib.kept import Kept

MARKET = "nifty_total_market"
LISTS = ("total_market", "nifty_1000", "smaller_companies")
ORDER = ("total_market", "smaller_companies", "nifty_1000")      # whose place a share shows that stands in two of them
# What the page needs and the site's server does not hold: the file, its size, who would write it.
NOT_HELD = {
    "limit": "each share's highest and lowest price of the day, or only the days at one price and at the limit: about 20 KB; the nightly NSE closes",
    "last_year": "the day each company's results came a year ago: about 40 KB for four quarters; the nightly results calendar, reading a year back once",
    "since": "the day a share went to delivery only: about 5 KB; the nightly NSE reference feeds, keeping the day a series changes",
    "beside": "the closes of the listed shares that no list ranks (about 1,000 of them): about 40 KB a day; the nightly NSE closes",
}
FILES = ("nse_indices_history.parquet", "nse_indices_recent.csv", "results_calendar.csv", "results_calendar_meta.json", "corporate_actions_log.json",
         "track_record.json", "track_record_1000.json", "track_record_nano.json", "record_books.json", "nse_prices/actions.parquet", "nse_prices/notes.json",
         "reference/nse/equity_l.csv", "reference/nse/symbolchange.csv", "reference/nse/namechange.csv", "reference/nse/corporate_actions_recent.json",
         "reference/nse/MANIFEST.json", "reference/nse/isin_history.csv")
LATELY = 26                     # trading days that are kept day by day; before them, a week's last close
SPANS = range(3, 24)            # trading days for which "usual" is counted: a week with two holidays to a month
YEARS = 2                       # how long before a span the usual is counted over
ENOUGH = 100                    # changes of a share's own that "usual" needs
WIDEST = .205                   # the exchange's widest limit of a day: a larger step in a price we cannot check is no change of the week
QUIET_WEEKS = 104


def _version() -> str:
    return version.of("watchlist", FILES)


KEPT = Kept("watchlist", _version)


def kept() -> tuple[dict, bool] | None:
    return pieces.ready(KEPT)


def figures(site: Any) -> dict:
    """`site.show`, when there is one, puts the Nifty Total Market's shares before a reader who has no figures yet, while the other two lists
    and the closes of every other share are read (a new machine, or a change of this page's code)."""
    def both() -> dict:
        if getattr(site, "show", None):
            site.show(make(site, first=True))
        return make(site)
    return pieces.figures(KEPT, both)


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


def quiet(closes: pd.DataFrame, mark: float = .10) -> dict:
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
    A row: [which list, 1 if it leaves at the next check at the prices of today, why, the close below which it leaves, its place among those that
    pass]. Why: ["high", % below] · ["average"] · ["place", n] · ["off", where it is now] · ["close"], no close that day."""
    out: dict[str, list] = {}
    rules: dict = {}
    for i, name in enumerate(LISTS):
        y = lists.get(name)
        if y is None:
            continue
        rules = {"place": int(y.rules.buffer_n), "below_high": round((1 - y.rules.high_pct) * 100), "averages": 2 if y.rules.exit_ema != 50 else 1}
        rank = y.ranking.drop_duplicates("Symbol").set_index("Symbol")
        off = dict(y.plan.off_list or {})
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
                why.append(["off", "nifty_1000" if "Nifty 1000" in off[s] else off[s]])
            leaves = s in y.plan.sells
            if leaves and not why:
                why.append(["close"])
            q = a.get("Qualified rank")
            out.setdefault(s, []).append([i, int(leaves), why, None if line is None else round(line, 2), None if q is None or pd.isna(q) else int(q)])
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
    cal, reach = rc.load(), {"read": iso(rc.fetched_on())}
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
        reach["list"] = iso(pd.Timestamp(meta["fetched_at_utc"]).tz_localize(None).normalize() + pd.Timedelta(days=far))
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
        before = week_ago(y, seven)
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
            old = [_num(soon.max())] if (day - here.idxmax()).days >= 350 and len(soon) else []
            line = {c: None if pd.isna(r.get(c)) else round(float(r["CMP"]) / (1 + float(r[c]) / 100), 2) for c in ("% 200 EMA", "% 50 EMA")}
            month = pd.to_numeric(r.get("Rank (-1M)"), errors="coerce")
            out[s] = [young, close, line["% 200 EMA"], line["% 50 EMA"], _num(high), iso(here.idxmax()), group, int(r["Rank"]), int(before.get(s, 0)),
                      0 if pd.isna(month) else int(month), of_1000.get(s, 0) if group == 1 else 0, facts["plan"].get(s, 0), None, int(facts["delivery"].get(s, False)),
                      facts["coming"].get(s, 0), 0, 0, packed.closes(filled[:, i]), band[s], *old]
    return out


def beside_rows(shares: listed.Listed, closes: pd.DataFrame, sessions: pd.DatetimeIndex, waiting: dict[str, list]) -> dict[str, dict]:
    """The listed shares no list of this site ranks: close, the week's change, the day of the last close when that is not today's, its first
    day where no close is held."""
    day, seven = sessions[-1], sessions[sessions <= sessions[-1] - pd.Timedelta(days=7)][-1]
    week = closes.loc[seven:day]
    out = {}
    for s in shares.others:
        row: dict[str, Any] = {}
        p = closes[s].dropna() if s in closes.columns else closes.iloc[:0, 0]
        if p.empty:
            first = shares.nse["first"].get(s)
            if pd.notna(first) and first > day - pd.DateOffset(years=1):
                row["first"] = iso(first)
        else:
            row["close"] = _num(p.iloc[-1])
            if p.index[-1] != day:
                row["last"] = iso(p.index[-1])
            else:
                w = week[s].dropna()
                if w.index[0] == seven and (w.pct_change().abs().iloc[1:] <= WIDEST).all():
                    row["w"] = round((float(w.iloc[-1]) / float(w.iloc[0]) - 1) * 100, 1) + 0.0
        if s in waiting:
            row["why"] = waiting[s]
        if s in shares.nse.index and shares.nse["series"][s] in listed.FOR_DELIVERY:
            row["dl"] = 1
        out[s] = row
    return out


# ── everything ────────────────────────────────────────────────────────────────

def _everybodys(lists: dict[str, systems.System | None], day: pd.Timestamp, codes) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(daily closes since 2019 of the ranked shares, the last fourteen months of every share the site has a price for)."""
    from src.loaders import nse_long, price_source, screener_cache
    own = None
    for y in lists.values():
        if y is not None:
            more = y.prices if own is None else y.prices[[c for c in y.prices.columns if c not in own.columns]].reindex(own.index)
            own = more if own is None else pd.concat([own, more], axis=1)
    own = own[:day]
    ranked = past_prices.daily(own, [], "2019-01-01")[0]
    more = [s for s in dict.fromkeys(codes) if s not in ranked.columns]
    since = day - listed.GONE
    exchange = nse_long.load_columns(more, start=since)
    held = price_source.from_screener(screener_cache.configured()[0])
    held = None if held is None else held.close[since:day]
    beside = pd.DataFrame(index=ranked.index[ranked.index >= since]) if exchange is None or exchange.empty else exchange[:day].astype(float)
    if held is not None:        # the exchange's own closes first; the store's where it has none
        extra = held[[s for s in more if s in held.columns]]
        both = [s for s in extra.columns if s in beside.columns]
        index = beside.index.union(extra.index)
        beside = beside.reindex(index)
        for s in both:
            if beside[s].last_valid_index() is None or (extra[s].last_valid_index() or since) > beside[s].last_valid_index():
                beside[s] = extra[s].reindex(index)
        beside = pd.concat([beside, extra[[s for s in extra.columns if s not in both]].reindex(index)], axis=1)
    return ranked, beside


def make(site: Any, first: bool = False) -> dict:
    """`first`: only the Nifty Total Market's own shares; what is said of the others is that they are still being read."""
    from src.engine.rebalance_calendar import next_rebalance
    from src.ui.indices_data import frames

    lists = {k: None for k in LISTS} | systems.all_of(site, *(systems.FIRST if first else ()))
    tm = lists["total_market"]
    if tm is None:
        raise ValueError("the prices of the Nifty Total Market's shares could not be read")
    day = tm.as_of
    for k in [k for k, y in lists.items() if y is not None and y.as_of != day]:
        logger.warning("New look: the %s list has prices to %s, the Watchlist to %s; its shares stand without a place.", k, iso(lists[k].as_of), iso(day))
        lists[k] = None
    held = frames()
    if held is None:
        raise ValueError("the index closes could not be read")
    index = held.until(day).close[MARKET].dropna()
    sessions = index.index[index.index <= day]
    if sessions[-1] != day:         # the index's file is a day behind the prices: the day is still a trading day
        logger.warning("New look: the index closes end on %s, the prices on %s.", iso(sessions[-1]), iso(day))
        sessions = sessions.append(pd.DatetimeIndex([day]))

    ranking = pd.concat([y.ranking for k in ORDER if (y := lists[k]) is not None]).drop_duplicates("Symbol")
    ranking = ranking.sort_values("Market Cap (Cr)", ascending=False, kind="stable")
    shares = listed.Listed(ranking.set_index("Symbol")["Company Name"], day)
    changed, printed = (pd.DataFrame(columns=changes.COLS), pd.DataFrame()) if first else changes.table(day)
    ranked, beside = _everybodys(lists, day, [] if first else [*shares.others, *(printed.columns if len(printed) else ())])

    last = {s: (p.index[-1], float(p.iloc[-1])) for s in printed.columns if s not in shares.ranked.index and len(p := printed[s].dropna())} if len(printed) else {}
    for s in beside.columns:
        p = beside[s].dropna()
        if len(p) and s not in shares.others and (s not in last or p.index[-1] > last[s][0]):
            last[s] = (p.index[-1], float(p.iloc[-1]))
    waiting = {r.code: [r.kind, iso(r.date)] for r in changed.itertuples() if r.status == "waiting"}
    gone = [[*g, waiting.get(g[0], 0)] for g in shares.gone(last)]
    names = shares.table(gone)

    plan, rules = plans(lists)
    coming, reach = ahead(day, changed[changed["status"] == "due"])
    delivery = shares.nse["series"].isin(listed.FOR_DELIVERY)
    back = {n: o for o, n in shares.new_code.items()}           # a file by the exchange's new code, a price still by the old one
    listed_on = {back.get(s, s): d for s, d in shares.nse["first"].items()}
    facts = {"plan": plan, "coming": {back.get(s, s): v for s, v in coming.items()}, "delivery": {back.get(s, s): v for s, v in delivery.items()}, "first": listed_on}
    rows: dict[str, Any] = dict(ranked_rows(lists, ranked, sessions, index, facts))
    if not first:
        rows |= beside_rows(shares, beside, sessions, waiting)
    for t in names["two"]:
        rows[t["typed"]] = {"to": t["into"]}
        p = printed[t["typed"]] if t["typed"] in printed.columns else printed.get(t["into"][0])
        p = None if p is None else p[:pd.Timestamp(t["date"]) - pd.Timedelta(days=1)].dropna()
        if p is not None and len(p):
            rows[t["typed"]] |= {"before": _num(p.iloc[-1]), "day": iso(p.index[-1])}
    for old, now in names["oc"].items():
        rows.setdefault(old, {"to": [now]})
    for now in names["nc"].items():
        rows.setdefault(now[1], {"to": [now[0]]})

    days, weeks = days_kept(sessions)
    known = set(rows)
    news = changed if first else changed[(changed["date"] > day - pd.DateOffset(years=1)) & (changed["date"] <= day) & changed["code"].isin(known)]
    check, fill = (pd.Timestamp(d) for d in next_rebalance(day))
    on = index.asof(day - pd.DateOffset(years=1))
    better = pd.to_numeric(tm.ranking["12M Return"], errors="coerce").dropna()
    young = [s for s in shares.ranked.index if s in ranked.columns and (p := ranked[s].first_valid_index()) is not None and p > day - pd.DateOffset(years=2, days=-7)]
    d = {
        "to": iso(day), "days": [iso(x) for x in days], "wk": weeks, "ix": [_num(index.asof(x)) for x in days], "nth": [int((sessions > x).sum()) for x in days],
        "n0": SPANS[0], "sizes": [0 if lists[k] is None else len(lists[k].ranking) for k in ORDER], "new2": young,
        "lists": [int(lists[k] is not None) for k in LISTS], "rules": rules, "check": iso(check), "fill": iso(fill),
        "after": iso(next_rebalance(fill + pd.Timedelta(days=1))[0]), "bought": iso(last_bought(day)), "holds": max((int(len(y.book)) for y in lists.values() if y is not None), default=0),
        "changed": [[r.code, iso(r.date), r.kind, changes.words(r.kind, r.factor, r.code, r.date), r.status, int(r.factor is not None and abs(r.factor - 1) < .005)] for r in news.itertuples()],
        "cal": reach, "codes": shares.code_changes, "year100": round(float((better * 100 > (index.asof(day) / on - 1) * 100).mean() * 100)) if len(better) and on == on else None,
        "quiet": quiet(ranked[[s for s in tm.ranking["Symbol"] if s in ranked.columns]]), "limit": None, "last_year": None, "part": int(first),
    }
    return {"as_of": iso(day), "D": d, "_with": {"NAMES": pieces.table("names", names)}, "_each": pieces.each("watchlist", rows)}
