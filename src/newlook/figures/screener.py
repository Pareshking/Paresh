"""The Screener's figures: a row for every share of the four lists, by which the page orders and filters in the reader's browser.

The places, the filters and what the file holds are the site's published ranking; the place among those that pass is exit_watch.qualified_ranks,
Best mix is ranking_view.best_mix_now: what today's Screener shows comes from the same functions.

Three parts, so that the first screen needs no more than it shows: the rows of the table and of its filters travel with the page; what an opened
row and the file say besides lies share by share in files of its own (lib/pieces.py), as do two rows that are no share: "~names", the search, and
"~months", the five periods from which a reader counts an order of his own.
"""
from __future__ import annotations

from collections import Counter
from typing import Any

import pandas as pd

from src.core import once
from src.core.logger import logger
from src.loaders import result_parts
from src.newlook.lib import everybody, listed, names, past_prices, pieces, price_to_profit, profits, rule_numbers, shares, systems, usual_counts, version
from src.newlook.lib.book_figures import iso, last_close
from src.newlook.lib.kept import Kept
from src.newlook.lib.shares import num, shown

# What the page needs and the site's server does not hold: the file, its size, who would write it.
NOT_HELD = {
    "shares": "splits and free shares of a company before its listing, for its growth a share over that year: in its offer document only, by hand; the "
              "number of its shares itself is held (src/loaders/share_counts.py)",
}
FILES = tuple(f for f in everybody.FILES) + (
    "track_record.json", "track_record_1000.json", "track_record_500.json", "track_record_nano.json", "record_books.json", "nanocap_membership.json", "membership_history.json",
    "reference/screener_quarters.csv", "reference/nse_result_parts.csv", "reference/results_restated.csv", "reference/nse_classification.csv", "nse_market_caps.csv", "reference/nse/holidays.csv", "price_limits.json", "at_limit.csv", "highest_close.json", "share_changes.csv", "nse_trading_days.json")
SHORT = {"total_market": "tm", "nifty_1000": "n1000", "nifty_500": "n500", "smaller_companies": "small"}      # the page's own words for the lists
MONTHS = (1, 3, 6, 9, 12)
SPLITS = pd.Timedelta(days=430)
SOON = pd.Timedelta(days=15)
# One bit for each step of a filter that can be tried on the closes of a month ago; the page asks for them by name.
STEPS = ["high2", "high5", "high10", "high20", "high10-20", "higho20", "freshhigh", "freshlow"] + [
    f"c{m}{v}" for m, vs in ((1, ("u10", "u25", "d")), (3, ("u10", "u25", "d")), (6, ("u25", "u50", "u100", "d")), (12, ("u25", "u50", "u100", "d"))) for v in vs] + [
    "ahead1", "ahead6", "ahead12", "traded5", "traded10", "traded30", "traded100", "rulepass", "rulefail", "rulehigh", "ruleaverage"]
# The steps of the page's filters: a share is judged on its unrounded figure (EDGE).
EDGES = {"below": (-2, -5, -10), "c1": (0, 10, 25), "c3": (0, 10, 25), "c6": (0, 25, 50, 100), "c12": (0, 25, 50, 100), "sales": (0, 10, 20, 50),
         "profit": (0, 10, 20, 50), "traded": (5, 10, 30, 100)}
# What the table and its filters read, for every share at once; the rest of a share's figures comes when its row is opened or the file is asked for.
OPEN = ("s", "n", "sec", "size", "c1", "c3", "c6", "c12", "ahead1", "ahead6", "ahead12", "below", "traded", "busy", "close", "value", "high", "low", "passes", "fails",
        "sales", "profit", "profit_why", "share", "share_why", "keeps", "keeps_before", "tiny", "times", "times_why", "loss_without_other", "marks",
        "stuck", "mix", "dd", "d50", "d200", "room", "full", "lender", "ind", "yn", "then", "pday", "bore", "np1", "np0", "past")


ODD_TAX = "not compared"


def _version() -> str:
    return version.of("screener", FILES)


KEPT = Kept("screener", _version)


def kept() -> tuple[dict, bool] | None:
    return pieces.ready(KEPT)


def figures(site: Any) -> dict:
    """`site.show`, when there is one, puts the Total Market list before a reader who has no figures yet, while the others are read."""
    return pieces.figures(KEPT, lambda: make(site), lambda: make(site, first=True), getattr(site, "show", None))


# ── one list ──────────────────────────────────────────────────────────────────

def book_of(y: systems.System) -> pd.DataFrame | None:
    """The shares the list holds, none when it has sold them all (`emptied`); None when they cannot be read, and the page says so."""
    if getattr(y, "unread", None):
        return None
    try:
        book = y.book
        return book if len(book) else book.reindex(columns=book.columns.union(["Symbol", "Entry Date"])) if y.emptied else None
    except Exception:  # noqa: BLE001 - the Screener's own figures stand without it
        logger.exception("New look: the %s list's shares could not be read.", y.system)
        once.amiss()
        return None


def moved_away(have: dict[str, systems.System]) -> dict[str, dict[str, int]]:
    """{list: {the list it is on now, "" for none: how many}}: shares a list's rule still holds that have left the list. No row of the page shows
    them there, so without this the count of its shares does not add up."""
    on = {k: set(y.ranking["Symbol"]) for k, y in have.items()}
    out: dict[str, dict[str, int]] = {}
    for k, y in have.items():
        book = book_of(y)
        for s in [] if book is None else sorted(set(book["Symbol"]) - on[k]):
            now = next((SHORT[o] for o in have if s in on[o]), "")
            out.setdefault(SHORT[k], {})[now] = out.get(SHORT[k], {}).get(now, 0) + 1
    return out


def in_order(y: systems.System) -> list[list]:
    """[code, place, place a month ago, three months ago, place among those that pass, on the list, score, on the list since] in the order of the places."""
    from src.engine.exit_watch import qualified_ranks
    r = y.ranking.sort_values("Rank", kind="stable")
    book = book_of(y)
    held = set() if book is None else set(book["Symbol"])
    since = {} if book is None else dict(zip(book["Symbol"], book["Entry Date"]))
    among = qualified_ranks(r, held=held, rules=y.rules)
    whole = lambda v: None if pd.isna(v) else int(v)  # noqa: E731
    return [[t["Symbol"], int(t["Rank"]), whole(t.get("Rank (-1M)")), whole(t.get("Rank (-3M)")), whole(among.get(t["Symbol"])), int(t["Symbol"] in held),
             num(t["Score"], 4), iso(since.get(t["Symbol"]))] for t in r.to_dict("records")]


def passed_before(y: systems.System) -> dict[str, list[int | None]]:
    """{share: its place among those that passed the filters one, two, three and six months ago}, None where it did not pass: for the file. The days and
    the places are those of the file before (ranking_view.qualified_trail, by dashboard_insights.rank_trails)."""
    from src.engine.dashboard_insights import long_trail_dates, on_or_before
    from src.engine.rank_history import snapshots
    px = past_prices.one_block(y.prices[[s for s in y.ranking["Symbol"] if s in y.prices.columns]].sort_index())
    days = [on_or_before(px.index, d) for k, d in long_trail_dates(px.index[-1]).items() if k != "now"][::-1]
    there = [d for d in days if d is not None]
    if not there:
        return {}
    at = snapshots(px, there).pivot(index="symbol", columns="date", values="rank").reindex(columns=pd.DatetimeIndex(days))
    return {s: [None if pd.isna(v) else int(v) for v in r] for s, r in zip(at.index, at.to_numpy())}


def old_prices(last: str | None, missing: Any) -> list[str]:
    """The marks of a share whose prices are not all there. `last`: the day of its last close, when that is older than the day of all others; `missing`:
    how many of its closes of twelve months are not there, in %: a mark from the step of src/engine/momentum.py on."""
    from src.engine.momentum import GAP_FLAG_PCT
    return ([f"last close {last}"] if last else []) + (["many closes are missing"] if pd.notna(missing) and float(missing) > GAP_FLAG_PCT else [])


def lines(t: dict, rules) -> tuple[float | None, str | None]:
    """(how far the price stands above the nearer of the two price lines that sell, in % of the price; which one)."""
    close, high = float(t["CMP"]), pd.to_numeric(t.get("52W High"), errors="coerce")
    at = [close / (1 + float(t[c]) / 100) for c in ("% 50 EMA", "% 200 EMA") if pd.notna(t.get(c))]
    if pd.isna(high) or not at:
        return None, None
    a, b = (1 - rules.high_pct * high / close) * 100, (1 - min(at) / close) * 100
    return (shown(a, 2), "high") if a <= b else (shown(b, 2), "averages")


# ── a month ago ───────────────────────────────────────────────────────────────

def own_days(px: pd.DataFrame, index: pd.Series, day: pd.Timestamp, months: tuple[int, ...]) -> dict[str, dict[int, float]]:
    """{share that did not trade on a day its change is counted from or to: the market's change between the share's own closes}, as on its own page: a
    change from the close of a week before is not set against the market's from the day itself."""
    px = px[:day]
    firsts = {m: px.index[max(px.index.searchsorted(day - pd.DateOffset(months=m), side="right") - 1, 0)] for m in months}
    out = {}
    for s in px.columns[px.loc[[*firsts.values(), px.index[-1]]].isna().any()] if len(px) and len(index) else []:
        p = px[s].dropna()
        if p.empty:
            continue
        last, end = p.index[-1], everybody.market_at(index, p.index[-1])
        start = {m: p[:last - pd.DateOffset(months=m)] for m in months}
        out[s] = {m: float(end / index.asof(a.index[-1]) - 1) * 100 if len(a) else float("nan") for m, a in start.items()}
    return out


def fitted(px: pd.DataFrame, rupees: pd.DataFrame, index: pd.Series, day: pd.Timestamp) -> dict[str, set[str] | None]:
    """{share: the steps of the filters it fitted at the closes of `day`}, by the tests of today; None with fewer than 63 closes then."""
    from src.core.config import HIGH_52W_MIN_OBSERVATIONS
    from src.engine.momentum import MIN_OBSERVATIONS
    q = px[:day]
    last, count = q.ffill().iloc[-1], q.notna().sum()
    seen = q.apply(pd.Series.last_valid_index)
    above = last > q.ewm(span=50).mean().iloc[-1]
    below = (last / q[day - pd.DateOffset(years=1):].max() - 1) * 100
    below = below.where(count >= HIGH_52W_MIN_OBSERVATIONS)
    fresh = [f.any() for f in shares.new_ones(q)]
    was = {m: q[:day - pd.DateOffset(months=m)].ffill().iloc[-1] for m in (1, 3, 6, 12)}
    moved = {m: (last / was[m] - 1) * 100 for m in was}
    ix = everybody.market_moved(index, day, (1, 6, 12))
    own = own_days(q, index, day, (1, 6, 12))
    usual = shares.usual_day(rupees[:day])
    out: dict[str, set[str] | None] = {}
    for s in px.columns:
        if count[s] < MIN_OBSERVATIONS or seen[s] is None or seen[s] < day - pd.Timedelta(days=10):
            out[s] = None
            continue
        b, o = below[s], set()
        near, up = bool(b >= -20), bool(above[s])
        if pd.notna(b):
            o |= {f"high{v}" for v in (2, 5, 10) if b >= -v} | ({"high20"} if near else {"higho20", "rulehigh"}) | ({"high10-20"} if b <= -10 and near else set())
            o |= {k for k, f in (("freshhigh", fresh[0]), ("freshlow", fresh[1])) if f[s]}
        o |= {"rulepass" if near and up else "rulefail"} | (set() if up else {"ruleaverage"})
        for m, vs in ((1, (10, 25)), (3, (10, 25)), (6, (25, 50, 100)), (12, (25, 50, 100))):
            g = moved[m][s]
            if pd.notna(g):
                o |= ({f"c{m}d"} if g < 0 else set()) | {f"c{m}u{v}" for v in vs if g >= v} | ({f"ahead{m}"} if m != 3 and g > own.get(s, ix)[m] else set())
        o |= {f"traded{v}" for v in (5, 10, 30, 100) if usual.get(s, 0) >= v}
        out[s] = o
    return out


# ── the rows ──────────────────────────────────────────────────────────────────

def _first_day(s: str, sh: listed.Listed, first: pd.Timestamp, day: pd.Timestamp) -> str | None:
    """That a share was listed within the year, by the exchange's own date; one whose prices (from `first` on) reach further back was traded elsewhere before."""
    on = sh.nse["first"].get(s)
    ago = day - pd.DateOffset(years=1)
    if on is None or pd.isna(on):               # a trust stands on another list of the exchange: its first price tells
        return f"listed {iso(first)}" if first > ago else None
    if on <= ago:
        return None
    return ("listed " if first >= on - pd.Timedelta(days=3) else "listed here, traded elsewhere before ") + iso(on)


def rows(lists: dict[str, systems.System | None], all_: everybody.Everybody, px: pd.DataFrame, rupees: pd.DataFrame, index: pd.Series, month: pd.Timestamp) -> tuple[dict[str, dict], dict]:
    """({share: every figure of it}, {"end": the quarter, "ix": the market's changes, "edge": figures that rounding would tip over a step, ...})."""
    from src.engine.breadth import new_extreme_counts
    from src.loaders.nse_classification import fetch_levels_map, fetch_sector_map
    from src.ui.views.ranking_view import best_mix_now
    day, sh = all_.day, all_.shares
    of: dict[str, dict] = {}
    for k in everybody.LISTS:
        if lists.get(k) is not None:
            for t in lists[k].ranking.drop_duplicates("Symbol").to_dict("records"):
                of.setdefault(t["Symbol"], t)
    tm = lists["total_market"]
    main, px = set(tm.ranking["Symbol"]), px[[s for s in of if s in px.columns]]
    year = px[day - pd.DateOffset(years=1):]
    high, low = (shares.last_day(f) for f in shares.new_ones(px))
    many = new_extreme_counts(px)["high"]
    usual_move, usual, quiet = shares.ordinary_day(px), shares.usual_day(rupees), shares.quietest(rupees, day)
    spark, ends = shares.small_line(year)
    later = year.iloc[shares.LATELY:].max()
    then = fitted(px, rupees, index, month)
    q = profits.read()
    end = profits.quarter_of(q, day)
    sector = fetch_sector_map()
    sector = {**sector, **{s: t.get("Industry") for s, t in of.items() if not sector.get(s)}}
    short = {s: names.sector(sector.get(s)) for s in of}
    inputs = price_to_profit.site_inputs(day, last_close(px, day), px)
    money = shares.earned([s for s in of], q, end, inputs, {s for s in of if short[s] == "Finance"})
    not_compared(money, q, end)
    held = fetch_levels_map()
    levels = {s: [v for c in ("NSE_Industry", "NSE_Basic_Industry") if (v := held.get(c, {}).get(s))] for s in of}
    fine = sorted({v for vs in levels.values() for v in vs})
    nth = {v: i for i, v in enumerate(fine)}
    mix = best_mix_now(tm.prices, tm.ranking, tm.system)
    ix = everybody.market_moved(index, day, (1, 3, 6, 12))
    own = own_days(px, index, day, (1, 3, 6, 12))
    rules, out, edge = tm.rules, {}, {}
    back = {n: o for o, n in sh.new_code.items()}
    large = all_.changed[(all_.changed["kind"] == "dividend") & (all_.changed["status"] == "ok") & (all_.changed["date"] > day - pd.DateOffset(years=1)) & (all_.changed["date"] <= day)]
    paid = {back.get(s, s): iso(d) for s, d in zip(large["code"], large["date"])}            # the fall of that day stands in our closes, as Data says (its first fault)
    delivery = {back.get(s, s) for s, v in sh.nse["series"].items() if v in listed.FOR_DELIVERY}
    groups = group_too(result_parts.read(version.held(result_parts.FILE)))
    there = px.notna().to_numpy()                # of each share's closes the first, the last and how many
    spans = {s: (px.index[a], px.index[len(px) - 1 - z], int(n)) for s, a, z, n in zip(px.columns, there.argmax(axis=0), there[::-1].argmax(axis=0), there.sum(axis=0)) if n}
    for s, t in of.items():
        if s not in spans:
            continue
        m, below, mk, (first, last, closes) = money[s], shown(t["% High"]), own.get(s, ix), spans[s]
        young, ret = below is None, {k: None if pd.isna(t[f"{k}M Return"]) else float(t[f"{k}M Return"]) * 100 for k in MONTHS}
        p = px[s].dropna() if young else None
        room, line = lines(t, rules)
        exact = {"below": t["% High"], **{f"c{k}": ret[k] for k in (1, 3, 6, 12)}, **m.pop("exact"), "traded": usual.get(s)}
        fails = [w for w, ok in (("high", t["Near 52W High"]), ("average", t["Above 50 EMA"])) if not bool(ok)]
        gone = [k for d, k in inputs.parted.get(s, ()) if d > day - SPLITS]
        full = s in main
        b = dict(m, s=s, alone=int(not m["grp"] and any((c, pd.Timestamp(m["tq"] or end)) in groups for c in {s, sh.new_code.get(s, s)})), n=sh.name(s), sec=short[s], size=shares.size_of(t.get("Indices")), below=below, close=num(t["CMP"], 2), value=num(t["Market Cap (Cr)"], 0),
                 **{f"c{k}": shown(ret[k]) for k in MONTHS}, **{f"vs{k}": None if ret[k] is None else shown(ret[k] - mk[k]) for k in (1, 3, 6, 12)},
                 **{f"ahead{k}": None if ret[k] is None or mk[k] != mk[k] else int(ret[k] > mk[k]) for k in (1, 6, 12)}, traded=a_day(usual.get(s)), busy=int(t["Volume"] == "High"),
                 high=None if young else high.get(s), low=None if young else low.get(s), yn=shares.since_first(p) if young else "", passes=int(not fails), fails=fails,
                 full=int(full), stuck=0, since=None, last=None, mix=int(mix.rank[s]) if full and s in mix.rank.index else None, dd=num(t["Max DD 12M"]), d50=shown(t["% 50 EMA"], 2), d200=shown(t.get("% 200 EMA"), 2),
                 room=room, line=line, past=int(room is not None and room < 0), ind=[nth[v] for v in dict.fromkeys(levels[s])],
                 then=None if then[s] is None else sum(1 << i for i, k in enumerate(STEPS) if k in then[s]), pday=None if last == day else iso(last),
                 # what an opened row and the file say besides
                 day=num(usual_move.get(s)), hdate=str(t["52W High Date"])[:10] if not young else None, hi=num(t["52W High"], 2), sess=closes, sp=spark[s][0], lo=spark[s][1],
                 e50=shown(t["CMP"] / (1 + t["% 50 EMA"] / 100), 2), e200=None if pd.isna(t.get("% 200 EMA")) else shown(t["CMP"] / (1 + t["% 200 EMA"] / 100), 2),
                 **{f"sh{k}": shown(t[f"{k}M Sharpe"], 3) for k in MONTHS}, **{f"dd{k}": num(t[f"Max DD {k}M"]) for k in (1, 3, 6, 9)}, filled=num(t["FFill %"]), nh1=None if young else int(many.at[s, "1M"]),
                 nh3=None if young else int(many.at[s, "3M"]), per=int(t["Horizons Scored"]), pers=num(t.get("Persistence")), top=num(p.max(), 2) if young else None, tdate=iso(p.idxmax()) if young else None,
                 quiet=None, quiet1=None, below20=None, score=num(t["Score"], 4))
        if s in quiet:
            v = min(quiet[s][0], float(usual.get(s)) if pd.notna(usual.get(s)) else quiet[s][0])
            b["quiet"], b["quiet1"] = a_day(v) if v < .1 else num(v, 1 if v < 9.95 else 0), int(quiet[s][1])
        if not young and pd.notna(later.get(s)):
            soon = (float(t["CMP"]) / max(float(later[s]), float(t["CMP"])) - 1) * 100
            b["below20"] = shown(soon) if soon - float(t["% High"]) >= 5 else None
        if not full:            # the profit of a share outside the 750 is not checked: its growth alone is said
            b |= {k: None for k in ("share", "share_why", "bore", "keeps", "keeps_before", "kbx", "tiny", "times", "timesx", "times_why", "times_wo", "times_kind", "q8", "profit_why", "other", "other_was")} | {"loss_without_other": False}
        b["marks"] = old_prices(b["pday"], t["FFill %"]) + shares.flags(b, place_from=int(t["Horizons Scored"]), listed=_first_day(s, sh, first, day),
                                                                         split_off=min(gone) if gone else None, delivery=s in delivery, full=full) + ([f"a very large dividend of {paid[s]}"] if s in paid else [])
        for k, steps in EDGES.items():
            v, e = b[k], exact[k]
            if v is not None and e is not None and pd.notna(e) and any((v >= x) != (e >= x) for x in steps) or (v is not None and v == 0 and e is not None and e < 0):
                edge.setdefault(k, {})[s] = round(float(e), 4)
        out[s] = b
    grew = {} if end is None else _a_year_before(q, profits.year_before(end), main)
    told = set() if end is None else main & set(q.loc[q["quarter_end"] == end, "symbol"])      # whose own filings are counted line by line: said until it is all of them
    n, of_all = result_parts.known(told, end) if told else (0, 0)
    filed = {"filed": [n, of_all]} if n < of_all else {}
    if mix.why:
        logger.info("New look: Best mix is not on the Screener (%s).", mix.why)
    return out, {"end": end, "ix": {str(k): num(v) for k, v in ix.items()}, "edge": edge, "fine": fine, "spark": ends, "filed": filed, "grew": [sum(a >= 20 and b >= 20 for a, b in grew.values()), len(grew)]}


def group_too(filed: pd.DataFrame | None) -> set[tuple[str, pd.Timestamp]]:
    """(share, quarter) of every quarter of which the whole group's accounts are filed: where ours are of the company alone, the opened row says so."""
    return set() if filed is None else set(filed.loc[filed["group"].astype(bool), ["symbol", "quarter_end"]].itertuples(index=False, name=None))


def a_day(crore) -> float | int | None:
    """What is traded a day, ₹ crore. Under ten lakh as it is, and the page says it in lakh: "0.0" would say that nothing is."""
    return num(crore, 4) if crore is not None and 0 < crore < .1 else shown(crore)


def not_compared(money: dict[str, dict], q: pd.DataFrame, end: pd.Timestamp | None) -> None:
    """Takes out of `money` (shares.earned) the growth of a profit whose quarter, or the one a year before, bore a tax under 0 or over 60 of 100: the
    one profit rule counts the usual 25 for it, so what is left is no profit to compare. The stock page says "not compared" of the same quarters.
    A loss as filed stays one. Beside it stand the two profits as filed."""
    if end is None:
        return
    two = q[q["quarter_end"].isin([end, profits.year_before(end)])]
    for s in profits.odd_tax(q, end)["symbol"].unique():
        m = money.get(s)
        if m is None or not (m["profit_why"] is None or (m["np1"] is not None and m["profit_why"] in ("loss now", "loss a year ago"))):
            continue
        filed = two[two["symbol"] == s].drop_duplicates("quarter_end", keep="last").set_index("quarter_end")["net_profit"]
        m |= {"profit": None, "profit_why": ODD_TAX, "share": None, "share_why": ODD_TAX, "bore": None, "np1": shown(filed.get(end)), "np0": shown(filed.get(profits.year_before(end))),
              "exact": m["exact"] | {"profit": None}}


def quarters_of(row: dict[str, dict]) -> list[list]:
    """[the newest quarter a year's profit is counted to, of how many shares], oldest first: those with a price in years of profit. In the weeks of
    results a company that has reported is counted to its new quarter, while `end` is still the one before."""
    return sorted([d, n] for d, n in Counter(b["tq"] for b in row.values() if b["times"] is not None and b["tq"]).items())


def _a_year_before(q: pd.DataFrame, end: pd.Timestamp, main: set[str]) -> dict[str, tuple[float, float]]:
    """{share of the Total Market list: (growth of its sales, of its profit without other income) in the quarter to `end`}, where it has both."""
    q = q[q["symbol"].isin(main)]
    now, then = (q[q["quarter_end"] == d].drop_duplicates("symbol", keep="last").set_index("symbol")["sales"] for d in (end, profits.year_before(end)))
    g = profits.growth(q, end)
    sold = ((now / then.where(then > 0) - 1) * 100).reindex(g.index)
    earned = g["about"]                                 # of small profits too: one count of 750 is not moved by their roundness
    return {s: (float(sold[s]), float(earned[s])) for s in g.index[sold.notna() & (g["now"] > 0) & (g["was"] > 0)]}


# ── everything ────────────────────────────────────────────────────────────────

def highest(lists: dict, px: pd.DataFrame, sh: listed.Listed, day: pd.Timestamp) -> dict[str, dict]:
    """{share: {"ev": the highest close, "evd": its day, "evw": why it is not certain that this is the highest ever, "ath": how far the close stands below
    it in %}}. `evw`: "2008-01", our closes begin then and it may have stood higher before; "step", it rests on our own measure of a part split off, a
    rights issue or a large payout; "day", our records do not agree, so no figure either; None, it is certain.

    From the one count every page shows (S368), which stands in the list itself (closes_beside.with_highs). A share it has not, or all of them without
    its file: the site's list of highs and
    our closes must agree, and our closes must reach back to its first day of trading, which is known only of shares listed since they begin (`px`,
    autumn 2016)."""
    from src.loaders import nse_long
    from src.newlook.lib import data_checks
    whole = pd.concat([y.ranking for y in lists.values() if y is not None]).drop_duplicates("Symbol")
    long = nse_long.load_columns(whole["Symbol"].tolist())
    if long is None or long.empty:
        long = px.iloc[:, :0]
    long = long[:day]
    late = px[px.index > long.index[-1]] if len(long) else px.iloc[:0]                          # the exchange's long file is a day or more behind on most evenings
    long = pd.concat([long, late.reindex(columns=long.columns).dropna(how="all")])
    nothing = {"ev": None, "evd": None, "evw": "day", "ath": None}
    out: dict[str, dict] = {}
    for s, high, on, below, source in zip(whole["Symbol"], whole["ATH"], whole["ATH Date"], whole.get("% ATH", whole["ATH"]), whole.get("ATH Source", whole["ATH"])):
        if str(source).startswith("counted"):
            out[s] = {"ev": num(high, 2), "evd": on, "evw": source.partition(":")[2] or None, "ath": num(min(0.0, below))}
    rest = whole[~whole["Symbol"].isin(out)]
    out |= dict.fromkeys(data_checks.high_faults(rest, long)[0], nothing)
    for s, high, close in zip(rest["Symbol"], pd.to_numeric(rest["ATH"], errors="coerce"), rest["CMP"]):
        p = (long if s in long.columns else px)[s].dropna() if s in long.columns or s in px.columns else pd.Series(dtype=float)
        since, own = sh.nse["first"].get(s), px[s].first_valid_index() if s in px.columns else None
        if s in out:
            continue
        if p.empty or not abs(high / float(p.max()) - 1) <= data_checks.APART:
            out[s] = nothing
        else:
            sure = since is not None and pd.notna(since) and since > px.index[0] and p.index[0] <= since + SOON and own >= since - SOON
            if s not in long.columns and p.idxmax() < day - pd.DateOffset(years=1):           # one close a week before the last year: the highest day is not known
                out[s] = nothing
                continue
            top = max(float(p.max()), float(high))
            out[s] = {"ev": num(top, 2), "evd": iso(p.idxmax()), "evw": None if sure else iso(p.index[0])[:7], "ath": num(min(0.0, close / top - 1) * 100)}
    return out


def wait(lists: dict, row: dict, px: pd.DataFrame) -> list[list]:
    """[code, closes so far, the day of the close that gives it a place, where it has traded every day since its first] of the members too young for one."""
    from src.engine.momentum import MIN_OBSERVATIONS
    out = {}
    for y in lists.values():
        for s in [] if y is None else [c for c in y.prices.columns if c not in row]:
            p = px[s] if s in px.columns else pd.Series(dtype=float)
            have, first = int(p.notna().sum()), p.first_valid_index()
            if 0 < have < MIN_OBSERVATIONS:
                day = px.index[-1]
                for _ in range(MIN_OBSERVATIONS - have):
                    day = next_session(day)
                out[s] = [s, have, iso(day) if p[first:].notna().all() else None]
            elif not have:
                out[s] = [s, 0, None]
    return list(out.values())


def next_session(day: pd.Timestamp) -> pd.Timestamp:
    from src.engine.rebalance_calendar import _next_session
    return _next_session(day)


def year_ago(px: pd.DataFrame, day: pd.Timestamp) -> pd.Timestamp:
    before = px.index[px.index <= day - pd.DateOffset(years=1)]
    return before[-1] if len(before) else px.index[0]


def weights() -> list[int]:
    from src.core.config import DEFAULT_LOOKBACK_WEIGHTS
    return [round(w * 100 / sum(DEFAULT_LOOKBACK_WEIGHTS)) for w in DEFAULT_LOOKBACK_WEIGHTS]


def list_made(day: pd.Timestamp) -> dict:
    """{"on": the day the smaller companies' list in force was made, "floor": what a company had to be worth, \u20b9 crore, "rule": 1 when it chooses outside
    the Nifty 1000, as since January 2027, 0 outside the 750}. Where the file cannot be read no floor is told: outside the 750 they are in any case."""
    import json
    out = {"on": None, "floor": None, "rule": 0}
    try:
        held = json.loads(version.held("nanocap_membership.json").read_text(encoding="utf-8"))
        on = max(m for m in held["months"] if pd.Timestamp(m) <= day)
        m = held["months"][on]
        return {"on": on, "floor": round(m.get("floor_cr") or held["floor_cr"]), "rule": int(m.get("rule") == "ultra_nano")}
    except (OSError, ValueError, KeyError) as exc:
        logger.warning("New look: the smaller companies' list not read (%s).", type(exc).__name__)
        return out


def by_month(y: systems.System) -> pd.DataFrame:
    """The five terms the score is the weighted mean of, share by share in the order of the places: what an order of a reader's own is counted from.
    As the engine makes them: a share still too young for a place counts in the mean and the spread of a period it has."""
    from src.engine.calendar_momentum import _compute_period_z_scores, winsorised_z
    from src.engine.momentum import MomentumEngine
    r = y.ranking.sort_values("Rank", kind="stable").set_index("Symbol")
    raw = pd.DataFrame({m: pd.to_numeric(r[f"{m}M Sharpe"], errors="coerce").astype(float) for m in MONTHS})
    young = [c for c in y.prices.columns if c not in raw.index]
    if young:
        e = MomentumEngine(y.prices.tail(300), weights=[.2] * 5)        # all of them: the engine leaves out a day on which few closed
        _compute_period_z_scores(e)
        raw = pd.concat([raw, pd.DataFrame({m: e.period_metrics[m]["sharpe"] for m in MONTHS}).reindex(young).astype(float)])
    return pd.DataFrame({m: winsorised_z(raw[m]) for m in MONTHS}).loc[r.index]


def others_by_equal_months(z: pd.DataFrame, top: int = 20) -> int:
    """How many of the strongest twenty would be others if the five periods counted the same."""
    return top - len(set(z.mean(axis=1).nlargest(top).index) & set(z.index[:top]))


def falling_days(px: pd.DataFrame, by: float = -.01) -> list[int]:
    """[on how many days of the last year the middle share fell more than 1%, how many of 100 fell with it]."""
    move = px[px.index[-1] - pd.DateOffset(years=1):].ffill(limit=2).pct_change(fill_method=None).iloc[1:]
    move = move.loc[:, move.notna().sum() >= 200]
    bad = move.median(axis=1) < by
    return [int(bad.sum()), round(float((move.loc[bad] < 0).mean(axis=1).mean() * 100)) if bad.any() else 0]


def make(site: Any, first: bool = False) -> dict:
    """`first`: only the Total Market list."""
    from src.engine.rebalance_calendar import next_rebalance
    from src.loaders import closes_beside, price_limits
    from src.ui.formats import to_session
    from src.ui.views.ranking_view import month_ago
    all_ = everybody.read(site, "the Screener", first)
    lists, day, index, sh = all_.lists, all_.day, all_.index, all_.shares
    have = {k: y for k, y in lists.items() if y is not None}
    px = pd.concat([y.prices for y in have.values()], axis=1)
    px = to_session(px.loc[:, ~px.columns.duplicated()], day)
    vol = pd.concat([y.volume for y in have.values() if y.volume is not None], axis=1) if any(y.volume is not None for y in have.values()) else None
    rupees = shares.rupees_traded(px, None if vol is None else vol.loc[:, ~vol.columns.duplicated()])[day - pd.DateOffset(years=1, days=60):]
    month, three = month_ago(px, 1), month_ago(px, 3)
    row, told = rows(lists, all_, px, rupees, index, month)
    for s, e in highest(lists, px, sh, day).items():
        if s in row:
            row[s] |= e
    limits = price_limits.AtLimit(day, [d for d in all_.sessions if d <= day])
    for s, b in row.items():                    # one price all day, the lowest allowed: since when, and what still changed hands
        n = limits.run(s, "L", True)
        if n:
            b |= {"stuck": 1, "since": iso(pd.DatetimeIndex(all_.sessions)[pd.DatetimeIndex(all_.sessions) <= day][-n]), "last": a_day(rupees[s].get(day)) if s in rupees else None}
    order = {SHORT[k]: [q for q in in_order(y) if q[0] in row] for k, y in have.items()}
    for k, y in have.items():                   # the places two and six months ago, and those among the shares that passed: in each list its own, for the file
        for s, *ago in zip(y.ranking["Symbol"], *(y.ranking.get(f"Rank (-{m}M)", pd.Series(float("nan"), index=y.ranking.index)) for m in (2, 6))):
            if s in row:
                row[s].setdefault("ago", {})[SHORT[k]] = [None if pd.isna(v) else int(v) for v in ago]
        before = passed_before(y)
        for s in y.ranking["Symbol"]:
            if s in row:
                row[s]["ago"][SHORT[k]] += before.get(s, [None] * 4)
    main = [q[0] for q in order["tm"]]
    terms = {SHORT[k]: by_month(y) for k, y in have.items()}
    eight = pd.Series([row[s]["q8"] for s in main], dtype=float).dropna()
    check, fill = (pd.Timestamp(d) for d in next_rebalance(day))
    sold = fill
    decided = check == day                      # the check was made at these very closes: the next one is a month on
    if decided:
        check = pd.Timestamp(next_rebalance(fill + pd.Timedelta(days=1))[0])
    end, r = told["end"], lists["total_market"].rules
    minus = pd.DatetimeIndex([d for d in all_.sessions if d <= day])
    one = [minus[minus > day - pd.DateOffset(months=m)][0] for m in (1, 3)]
    young, made = wait(lists, row, px), list_made(day)
    after = {s: iso(d) for s, d in sh.nse["first"].items() if s in sh.others and made["on"] and pd.notna(d) and d > pd.Timestamp(made["on"])}
    names_ = {**all_.names, "wait": [[w[0], sh.name(w[0]), *w[1:]] for w in young], "new": after}
    numbers = rule_numbers.rule_figures(day)
    meta = {
        "need": numbers["minhigh"], "rn": numbers, "ever": int(closes_beside.highest(day) is not None), "nh": [iso(d) for d in one], "fell": falling_days(px[[s for s in main if s in px.columns]]), "asof": iso(day), "next": iso(next_session(day)),
        "check": iso(check), "decided": iso(fill) if decided else None, "sessions": [iso(d) for d in minus[-21:]], "month": iso(month), "three": iso(three), "year": iso(year_ago(px, day)), "quarter": iso(end),
        "hl": [iso(px.index[-shares.LATELY]), iso(day)], "ix": told["ix"], "weights": weights(), "steps": STEPS, "mid8": int(eight.median()) if len(eight) else None,
        "signs": shares.SIGNS, "spark": told["spark"], "study": usual_counts.asked(lists["total_market"]) if not first else None, "listed": len(sh.nse) - int(sh.nse.index.str.contains("-RE").sum()),
        "trusts": sum(s not in sh.nse.index for s in main), "nowhere": len(sh.others) - sum(w[0] in sh.others for w in young), "wait": len(young), "old": {k: len({n for n in all_.names["oc"].values() if n in {q[0] for q in v}}) for k, v in order.items()},
        "small": made, "madeon": made["on"], "limits": int(limits.known), "equal": {k: others_by_equal_months(z) for k, z in terms.items()}, "grew": told["grew"], **told["filed"], "tq": quarters_of(row), "nc": {o: n for o, n in sh.new_code.items() if o in row}, "rule": {"keep": int(r.buffer_n), "high": round((1 - r.high_pct) * 100), "averages": 2 if r.exit_ema != 50 else 1, "until": None},
        "nobook": [SHORT[k] for k, y in have.items() if book_of(y) is None], "away": moved_away(have), "sold": iso(sold), "part": int(first),
        **({} if (worth := shares.worth_on(day)) is not None and "" not in worth else {"worth_on": worth[""] if worth else 0}),
    }
    card = [f for f in next(iter(row.values())) if f not in OPEN and f not in ("more", "one_quarter", "score")]
    each: dict[str, Any] = {s: [b[f] for f in card] for s, b in row.items()}
    each["~months"] = {k: [[None if v != v else round(v, 6) for v in z[m]] for m in MONTHS] for k, z in terms.items()}
    each["~names"] = names_
    return {"as_of": iso(day), "DATA": {"meta": meta, "f": list(OPEN), "card": card, "r": [[b[f] for f in OPEN] for b in row.values()], "lists": order, "edge": told["edge"], "fine": told["fine"]},
            "_each": pieces.each("screener", each, own=False)}
