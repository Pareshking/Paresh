"""The figures of Indices: what each size, style, theme and sector of NSE did, what it costs in times of its profit, what its companies earned.

NSE's daily index files say the level, the price to profit, the price to book and the yield of each index; nothing of that is counted again here,
the page only sets it beside the same index's own past (lib/index_counts.py). What needs the shares inside an index (the middle share, who left,
lists drawn by chance) comes from the site's prices and lists of members, by the same functions as Market. The list an owner of the page trades is
not chosen here: the page has no switch (S372). Every date is that of the figure it stands beside.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from src.core import disk_memo
from src.core.logger import logger
from src.engine.metrics import drawdown
from src.newlook.figures import dashboard
from src.newlook.lib import earned, past_prices, price_to_profit, profits, systems, version
from src.newlook.lib import index_counts as ic
from src.newlook.lib import index_past as ip
from src.newlook.lib import market_figures as mf
from src.newlook.lib import share_past as sp
from src.newlook.lib.book_figures import iso, last_close, number, to_show
from src.newlook.lib.kept import Kept

MARKET, BROAD = "nifty_total_market", "nifty_500"
SIX = {"Nifty 50": "nifty_50", "Nifty 500": BROAD, "Total Market": MARKET, "Midcap 150": "nifty_midcap_150", "Smallcap 250": "nifty_smallcap_250", "Microcap 250": "nifty_microcap_250"}
EARN = SIX | {"Nifty Next 50": "nifty_next_50", "Nifty 1000": "nifty_1000"}
# What these are called and that they are sizes, should the list of names and groups not be here: then the page is about them alone.
KNOWN = {"nifty_50": "Nifty 50", "nifty_next_50": "Nifty Next 50", "nifty_100": "Nifty 100", "nifty_200": "Nifty 200", BROAD: "Nifty 500", "nifty_midcap_150": "Nifty Midcap 150", "nifty_smallcap_250": "Nifty Smallcap 250",
         "nifty_microcap_250": "Nifty Microcap 250", MARKET: "Nifty Total Market", "nifty_1000": "Nifty 1000"}
BY_YEAR = (("Nifty 50", "nifty_50"), ("Nifty 100", "nifty_100"), ("Nifty 500", BROAD), ("Midcap 150", "nifty_midcap_150"), ("Smallcap 250", "nifty_smallcap_250"), ("Microcap 250", "nifty_microcap_250"))
LONG = (3, 5, 10)           # years over which each size's change a year is told
OUT_OF_SCALE = 100          # a year's profit near nil gives a price of thousands of times: drawn at this edge
# What the page needs and the site's server does not hold: the file, its size, who would write it.
NOT_HELD = ()              # S389: the funds of each index come once a month from the exchange's own list (scripts/build_index_funds.py)
FUNDS_OLD, BUSY = 45, 10    # days the monthly list of funds may be behind; ₹ crore traded in one fund on a usual day
FILES = ("reference/nse/holidays.csv", "nse_indices_history.parquet", "nse_indices_recent.csv", "membership_history.json", "former_member_prices.parquet", "nse_market_caps.csv", "results_calendar.csv", "results_calendar_meta.json", "results_days.csv",
         "reference/screener_quarters.csv", "reference/nse_result_parts.csv", "reference/results_restated.csv", "reference/nse_classification.csv", "reference/nse_index_groups.csv", "reference/nse/index_weights.csv", "reference/nse/index_total_return.csv", "reference/nse/index_total_return_styles.csv", "index_funds.json", "share_changes.csv")
WEIGHTS_OLD = 62            # days a month end's weights are shown: the next sheet comes in the first days of a month


def _version() -> str:
    return version.of("indices", FILES)


KEPT = Kept("indices", _version)
kept = KEPT.ready


def figures(site: Any) -> dict:
    return KEPT.figures(lambda: make(site))


# ── parts ─────────────────────────────────────────────────────────────────────

def dividends_added(close: pd.DataFrame, start: pd.Timestamp, day: pd.Timestamp) -> dict[str, float]:
    """The points the dividends added to each size from `start` to `day`: the exchange's own index with dividends less the one of prices, over the same days.
    A size without it is left out. (Until S448 this was the published yield, averaged over a year in which the exchange counted it in three ways.)"""
    from src.loaders import index_total_return
    paid = index_total_return.read()
    out = {}
    for n, k in SIX.items():
        if k not in paid or k not in close:
            continue
        both = pd.DataFrame({"with": paid[k], "price": close[k]}).dropna()[start:day]
        if len(both) and both.index[0] <= start + pd.Timedelta(days=7) and both.index[-1] >= day - pd.Timedelta(days=index_total_return.LATE_DAYS):
            grown = (both.iloc[-1] / both.iloc[0] - 1) * 100
            out[n] = number(grown["with"] - grown["price"])
    return out


def told_from(day: pd.Timestamp) -> int:
    """The last year a sentence counts: the running one from July on. A year of a few days says nothing about years."""
    return day.year if day.month >= 7 else day.year - 1


def session_ends(days: pd.DatetimeIndex, rule: str) -> list[pd.Timestamp]:
    """The last trading day of each week or month."""
    return list(pd.Series(days, days).resample(rule).last().dropna())


def record_lines(ix: Any, keys: list[str], weeks: list, months: list) -> dict[str, dict]:
    """Price to profit, price to book and yield since the file begins: the six by week, every other index by month."""
    out = {}
    for k in keys:
        at, o = weeks if k in SIX.values() else months, {}
        for name, f in (("pe", ix.pe), ("pb", ix.pb), ("dy", ix.dy)):
            if k not in f:
                continue
            v = f[k].reindex(at)
            if name == "pe":
                last = f[k].dropna()
                o["cap"] = 3 * OUT_OF_SCALE if len(last) and last.iloc[-1] > .8 * OUT_OF_SCALE else OUT_OF_SCALE
                v = v.where(v > 0).clip(upper=o["cap"])
            if v.notna().sum() >= 2:
                first = int(v.notna().to_numpy().argmax())
                o[name] = [first, *ic.line(v.to_numpy()[first:])]
        if set(o) - {"cap"}:
            out[k] = o
    return out


def against_own_past(s: pd.Series, day: pd.Timestamp) -> list | None:
    """Percent above or below the average of ten month-ends (this one the tenth), the 200-day average and the highest close of a year."""
    s = s[:day]
    if s.empty or s.index[-1] != day or len(s) < 200:
        return None
    ends = s.resample("ME").last().iloc[-10:]
    return [number((s.iloc[-1] / v - 1) * 100, 6) for v in (ends.mean(), s.ewm(span=200, adjust=False).mean().iloc[-1], ic.past_year(s, day).max())]


def six_now(close: pd.DataFrame, base: dict, day: pd.Timestamp) -> tuple[dict, dict]:
    """(changes over a day, a week, a month, three months and a year with the three measures of the own past; a year of closes with the 200-day average)."""
    rows, years = {}, {}
    days = close.index[close.index >= base[12]]
    for n, k in SIX.items():
        s = close[k].dropna() if k in close else pd.Series(dtype=float, index=pd.DatetimeIndex([]))
        on = [close.index[-2], mf.on_or_before(close.index, day - pd.DateOffset(weeks=1)), base[1], base[3], base[12]]
        year = ic.past_year(s, day)
        rows[n] = {"d": [number(ic.change(s, d, day), 6) if d is not None else None for d in on], "now": against_own_past(s, day) or [None] * 3,
                   "ago": (against_own_past(s, base[1]) if base[1] is not None else None) or [None] * 3, "high": iso(year.idxmax()) if len(year) else None}
        years[n] = [[number(v, 2) for v in s.reindex(days)], [to_show(v, 1) for v in s.ewm(span=200, adjust=False).mean().reindex(days)]]
    return rows, years


def with_funds(keys, day: pd.Timestamp, path: Path | None = None) -> dict | None:
    """How many of the indices `keys` have an exchange-traded fund, how many have a busy one, and on which day; None without the monthly file."""
    try:
        held = json.loads((path or version.held("index_funds.json")).read_text(encoding="utf-8"))
        to, funds = pd.Timestamp(held["to"]), {k: v for k, v in held["funds"].items() if k in set(keys)}
        if not 0 <= (day - to).days <= FUNDS_OLD:
            return None
        return {"n": len(funds), "busy": sum(any(crore > BUSY for _, crore in v) for v in funds.values()), "to": iso(to)}
    except FileNotFoundError:
        return None
    except (OSError, ValueError, KeyError, TypeError) as exc:
        logger.warning("New look: the funds of the indices could not be read (%s); the page says that they were not counted.", type(exc).__name__)
        return None


def spoken_quarter(core: profits.Counted, sales: pd.DataFrame, who, quarter: pd.Timestamp) -> dict | None:
    """The quarter still coming in: how many of the list have reported, those with no such quarter a year before too, and what the middle one of the
    others earned."""
    end = quarter + pd.offsets.QuarterEnd(1)
    if end not in core.index:
        return None
    g = earned.grown(core, sales, who, end)
    return {"quarter": iso(end), "n": int(core.core.loc[end].reindex(list(who)).notna().sum()), "of": len(who), "middle": None if g is None else number(g["middle"], 0)}


def who_left(prices: pd.DataFrame, now: dict, history: dict, broad_history: dict, start: pd.Timestamp, day: pd.Timestamp) -> dict | None:
    """Who left the list in twelve months, how many of them had fallen (of those with a price) and what their middle share did; and what those that leave the Nifty 500 do in the year after."""
    from src.engine.membership import members_on
    was, today = members_on(history, start, canonical=True), now
    if not was or not today:
        return None
    gone, stayed = (sp.moved(prices, who, start, day) for who in (was - today, was & today))
    after = []
    near = lambda d: mf.on_or_before(prices.index, d)  # noqa: E731
    for y in range(2010, day.year - 1):
        a, b, z = (near(day - pd.DateOffset(years=day.year - q)) for q in (y, y + 1, y + 2))
        old, new = (members_on(broad_history, d, canonical=True) if d is not None else None for d in (a, b))
        if old and new and z is not None and z > b:
            left, kept_ = sp.moved(prices, old - new, b, z), sp.moved(prices, old & new, b, z)
            if len(left) >= 10:
                after.append(bool(left.median() > kept_.median()))
    return {"since": iso(start), "left": len(was - today), "stayed": len(was & today), "came": len(today - was), "fell": [int((gone < 0).sum()), len(gone)], "mid": [to_show(gone.median(), 1), to_show(stayed.median(), 1)],
            "after": [sum(after), len(after)]} if len(gone) and len(stayed) else None


def _shares(px: pd.DataFrame, broad: pd.Series, close: pd.DataFrame, histories: dict, day: pd.Timestamp, reach: pd.Timestamp | None) -> dict:
    """What the shares inside the lists did, year by year: ten years of the small and the large, and lists drawn by chance. Past years never change,
    but the running one does, so it is counted once for each set of prices."""
    from src.engine.membership import members_on
    from src.engine.pit_breadth import member_mask
    if reach is None or not all(histories.get(k) for k in ("nifty_smallcap_250", "nifty_50", BROAD)) or broad.empty:
        return {}
    days, out = px.index, {}
    masks = {k: member_mask(histories[k], days[days >= pd.Timestamp(histories[k]["baseline"]["date"])], [c for c in px.columns]) for k in ("nifty_smallcap_250", "nifty_50")}
    last = told_from(day)
    rows = [r for r in sp.year_by_size(px, {"small": masks["nifty_smallcap_250"], "large": masks["nifty_50"]}, {"small": close.get("nifty_smallcap_250"), "large": close.get("nifty_50")}, first=last - 9)
            if r["y"] <= last]
    out["hab"] = {k: [[r["y"], r["ix"], r["mid"], r["n"]] for r in rows if r["size"] == k and r["ix"] is not None and r["mid"] is not None] for k in ("small", "large")}
    who = {}
    for y in range(2010, day.year + 1):
        a, b = mf.on_or_before(days, pd.Timestamp(y - 1, 12, 31)), mf.on_or_before(days, pd.Timestamp(y, 12, 31))
        if a is None or b is None or b <= a:
            continue
        m = members_on(histories[BROAD], max(a, pd.Timestamp(histories[BROAD]["baseline"]["date"])), canonical=True)
        if m:
            who[y] = (a, b, sorted(m))
    out["blind"] = ic.blind(px, who, broad)
    return out


# ── everything ────────────────────────────────────────────────────────────────

def make(site: Any) -> dict:        # noqa: PLR0915 - the page from top to bottom
    from src.engine.index_universe import ever_members, index_history
    from src.engine.membership import members_on
    from src.loaders import benchmark_store, former_members, index_total_return, index_weights, results_days
    from src.loaders.nse_classification import fetch_sector_map
    from src.newlook.figures.market import results_ahead, shut
    from src.ui.indices_data import frames

    tm, held = systems.all_of(site, "total_market")["total_market"], frames()
    if held is None:
        raise ValueError("the index closes could not be read")
    ix = held.until(tm.as_of) if tm is not None else held
    if not ix.groups:
        logger.warning("New look, Indices: the names and groups of the indices are not here: the page is about the sizes alone.")
        ix.names, ix.groups = dict(KNOWN), dict.fromkeys(KNOWN, "Broad market")
    named = {k for k, g in ix.groups.items() if g in ic.KINDS}
    ix.close = ix.close[[k for k in ix.close.columns if k in named]].dropna(how="all")
    close, pe, names, groups = ix.close, ix.pe, ix.names, ix.groups
    days_all, day = close.index, close.index[-1]
    keys = list(close.columns)
    of = lambda *kinds: [k for k in keys if groups.get(k) in kinds]  # noqa: E731
    base = {m: mf.on_or_before(days_all, day - pd.DateOffset(months=m)) for m in (1, 3, 6, 12)}
    if base[12] is None:
        raise ValueError("the index file holds less than a year")
    year = days_all[days_all >= base[12]]
    broad = mf.the_500(benchmark_store.read()["nifty500"].dropna().sort_index()[:day], close[BROAD].dropna() if BROAD in close else close[MARKET].dropna()[:0])

    out: dict[str, Any] = {"as_of": iso(day), "days": [iso(d) for d in year], "base": {str(m): iso(d) for m, d in base.items()}, "file_first": iso(days_all[0]), "shut": shut(day)}
    out["list"] = ic.every(close, pe, ix.pb, ix.dy, names, groups, base, day)
    out["funds"] = with_funds([r[0] for r in out["list"]], day)
    out["year"] = {k: ic.line(close[k].reindex(year).to_numpy()) for k in keys}
    out["six"], out["size"] = six_now(close, base, day)
    from_ = {n: mf.on_or_before(days_all, day - pd.DateOffset(years=n)) for n in LONG}
    out["long"] = {"from": {str(n): iso(d) for n, d in from_.items() if d is not None},
                   "rate": {n: [number(ic.a_year(close[k].dropna(), from_[y], day, y), 6) if k in close else None for y in LONG] for n, k in SIX.items()}}
    out["yields"] = dividends_added(close, base[12], day)

    # what each costs in times of a year's profit, beside its own days
    weeks, months = session_ends(days_all, "W-FRI"), session_ends(days_all, "ME")
    since = days_all[days_all >= ic.GROUPS_WHOLE]
    out["wk"], out["mo"], out["d21"] = ([iso(d) for d in x] for x in (weeks, months, since))
    out["rec"] = record_lines(ix, keys, weeks, months)
    out["pe21"] = {k: ic.line(pe[k].reindex(since).to_numpy()) for k in SIX.values() if k in pe}
    use = {k: ic.usual(pe[k], base[12]) for k in keys if k in pe}
    out["use"] = {k: v for k, v in use.items() if v}
    out["pbuse"] = {k: v for k in keys if k in ix.pb and (v := ic.usual_book(ix.pb[k]))}
    out["place"] = {k: ic.place(pe[k], day, base[1], base[3]) for k in out["use"]}
    out["mark"] = {k: v for k in keys if k in pe and (v := ic.marks(close[k], pe[k], ix.pb[k], ix.dy[k], base[3]))}
    out["gap"] = {k: v for k in keys if k in pe and (v := ic.gap(close[k], pe[k]))}
    out["pf"] = {k: iso(p.index[0]) for k in keys if k in pe and len(p := pe[k][ic.GROUPS_WHOLE:].dropna())}
    weekly = pe.where((pe > 0) & (pe <= 200)).resample("W-FRI").last().iloc[-520:]
    old = [k for k in keys if k in weekly and close[k].first_valid_index() < day - pd.DateOffset(years=9, months=11) and pd.notna(close[k].get(day))]
    # rounded before it is packed: the last line of the file said 18.5 where the page said 18.6 (I7)
    out["file"] = {"weeks": [iso(min(d, day)) for d in weekly.index], "ix": [[names.get(k, k), *ic.line((weekly[k] + 1e-6).round(1).to_numpy())] for k in old]}

    # styles
    styles = of("Strategy")
    out["sty"] = ic.style(close, names, MARKET, year, [base[1], base[3], base[12]])
    out["like"] = ic.likeness(close, MARKET, base[12])
    out["calm"] = {"market": ic.fell_less(close, MARKET), "broad": ic.fell_less(close, BROAD)}
    out["lag"], out["cal"] = ic.behind(close, names, weeks), ic.by_year(close)
    out["waits"] = ic.longest_waits(close, names, styles, BROAD, day)
    out["clever"] = ic.clever(close, ix.dy, names, styles, BROAD, day, days_all[0], own=pd.concat([index_total_return.read_styles(), index_total_return.read()], axis=1, sort=True))
    pick = [k for k in of("Strategy", "Theme", "Sector")]
    out["best"] = {str(n): [r for r in ic.best_then_next(close, names, pick, BROAD, n) if r["led"] < told_from(day)] for n in (3, 5, 10)}

    # years
    whole = day.year - 1 if (day + pd.offsets.BDay(1)).year == day.year else day.year
    out["yrs"], out["last_whole"] = ic.size_years(close, BY_YEAR, day), whole
    out["fall"] = {"same": ic.middle_fall(out["yrs"], 2022, whole), "long": ic.middle_fall(out["yrs"], 2017, whole), "since_2000": ip.by_year(broad).get("usual") if len(broad) else None}
    out["ten"] = ic.ten_months(broad) if len(broad) else None
    if (ten := out["ten"]) is not None:
        days_deep = broad[ten["rows"][0]["month_end"]:]
        late = days_deep["2013":]
        under = drawdown(late)
        low = under.idxmin()
        ten["days"] = {"fall": number(under.min() * 100, 0), "from": iso(late[:low].idxmax()), "to": iso(low)}
    record = max((pd.Timestamp(w["from"]) for w in ip.waits(broad)), default=None) if len(broad) else None
    out["records"] = {"base": iso(record), "rows": ic.records(close, names, keys, record) if record is not None else {}}
    level = (close[MARKET] / pe[MARKET]).dropna() if MARKET in pe else pd.Series(dtype=float)
    held_in = {n: index_weights.latest(k, day) for n, k in (("Nifty 50", "nifty_50"), ("Nifty 500", BROAD), ("Total Market", MARKET))}
    out["weights"] = {n: [number(w["finance"], 0), number(w["ten"], 0), iso(w["on"])] for n, w in held_in.items() if w and day - w["on"] <= pd.Timedelta(days=WEIGHTS_OLD)}
    out["yp"] = [number(ic.change(level, base[12], day), 4), number(ic.change(level, record, day), 4)] if len(level) and record is not None else [None, None]

    # what the companies earned
    histories = {k: index_history(k) or {} for k in dict.fromkeys((*EARN.values(), BROAD))}
    if not histories[MARKET]:
        logger.warning("New look, Indices: who was in the indices is not known (membership_history.json): nothing is counted over their companies.")
    q = profits.read()
    quarter = profits.quarter_of(q, day)
    core, sales = earned.wide(q)
    kind = fetch_sector_map()
    ends = [d for d in core.index if quarter is not None and d <= quarter and profits.year_before(d) in core.index][-9:]
    out["qend"], out["ern"] = [iso(d) for d in ends], {}
    began = {n: pd.Timestamp(histories[k]["baseline"]["date"]) for n, k in EARN.items() if (histories[k].get("baseline") or {}).get("date")}
    out["ern_since"] = {n: iso(d) for n, d in began.items() if ends and d > ends[-1]}        # lists younger than the quarter
    for n, k in EARN.items():
        rows = {"all": [], "ex": []}
        for d in ends:
            who = members_on(histories[k], d, canonical=True) if histories[k] else None
            if not who and histories[k] and d == ends[-1]:      # a list younger than the quarter: its members of today, for this quarter only
                who = members_on(histories[k], day, canonical=True)
            who = who and who - mf.NOT_ADDED
            for part, cut in (("all", who), ("ex", None if who is None or not kind else {s for s in who if kind.get(s) != "Financial Services"})):
                g = earned.grown(core, sales, cut, d) if cut else None
                rows[part].append(None if g is None or g["n"] < .8 * len(cut) else [g["sum"], g["middle"], g["sold"], g["sold_middle"], g["n"], len(cut), g["more"]])
        if any(rows["all"]):
            out["ern"][n] = rows
    today = members_on(histories[MARKET], day, canonical=True) or set()
    out["why"] = earned.why(core, kind, members_on(histories[MARKET], ends[-1], canonical=True) or set(), ends[-1]) if ends and kind else None
    out["season"] = spoken_quarter(core, sales, today, quarter) if quarter is not None and today else None
    out["results"] = results_ahead(day, quarter, today)
    came = results_days.pace(results_days.read(day), today, quarter + pd.offsets.QuarterEnd(1)) if quarter is not None and today else None
    out["pace"] = came and {"quarter": iso(quarter + pd.offsets.QuarterEnd(1)), "half": iso(came["half"]), "most": iso(came["most"]), "n": came["n"], "of": came["of"]}

    # the shares inside the lists
    out.update(mid={}, hab=None, left=None, cost=None, blind={}, lists=ic.LISTS)
    if tm is None:
        return {"as_of": out["as_of"], "due": dashboard.calendar(day), "data": out}
    own = former_members.with_former_members(tm.deep, histories[MARKET])
    px, reach = past_prices.daily(own, set().union(*(ever_members(h) for h in histories.values() if h)), "2008-01-01")
    px = px[:day]
    for n, k in SIX.items():
        who = members_on(histories[k], base[12], canonical=True) if histories[k] else None
        r = sp.moved(px, who, mf.on_or_before(px.index, base[12]), px.index[-1]) if who else pd.Series(dtype=float)
        if who and len(r) >= .95 * len(who) and px.index[-1] == day:
            out["mid"][n] = [number(r.median(), 4), number((r > 0).mean() * 100, 4), len(r), len(who)]
    key = disk_memo.digest("newlook_indices_past", str(px.shape), iso(day), number(px.iloc[-1].sum(), 2), number(broad.iloc[-1], 2) if len(broad) else "", version.stamp(version.held("membership_history.json")), disk_memo.code_fingerprint())
    out.update(disk_memo.get("newlook_indices_past", key, lambda: _shares(px, broad, close, histories, day, reach)))
    if reach is not None:
        out["left"] = who_left(px, today, histories[MARKET], histories[BROAD], mf.on_or_before(px.index, base[12]), px.index[-1])
    out["cost"] = middle_cost(tm, today, px.index[-1])
    return {"as_of": out["as_of"], "due": dashboard.calendar(day), "data": out}


def middle_cost(tm: Any, members: set[str], day: pd.Timestamp) -> dict | None:
    """What the middle one of the companies costs in times of a year's profit without other income, and all of them added together, by the site's one
    recipe (lib/price_to_profit.py); how sure the middle one is: nine in ten of its values when the companies are drawn anew."""
    import numpy as np
    closes = last_close(tm.deep, day)
    x = price_to_profit.site_inputs(day, closes, tm.deep)
    rows = price_to_profit.table([s for s in tm.deep.columns if s in members], x)
    cost = price_to_profit.first_count(rows).dropna()
    caps = pd.to_numeric(x.shares_now, errors="coerce") * x.price
    both = cost.index.intersection(caps.dropna().index)
    if len(both) < max(100, .95 * len(rows)):        # most of those left out cost much or lose money: the middle of the rest would be too low
        logger.warning("New look, Indices: what %d of %d companies cost is not known; the middle one is not told.", len(rows) - len(both), len(rows))
        return None
    z = cost[both].to_numpy(float)
    paid = pd.to_numeric(rows["business_a_share"], errors="coerce").reindex(both) / pd.to_numeric(rows["price"], errors="coerce").reindex(both)
    rng = np.random.default_rng(1)
    drawn = np.percentile([np.median(rng.choice(z, len(z))) for _ in range(2000)], [5, 95], method="nearest")
    unclear = int(rows["why_without"].astype(str).reindex(both).str.startswith("not clear").sum())
    all_ = caps[both].sum() / (caps[both] * paid).sum()
    return {"middle": to_show(price_to_profit.middle(rows), 1), "together": to_show(all_, 1), "n": len(both), "losses": int(np.isinf(z).sum()), "low": number(drawn[0], 0), "high": number(drawn[1], 0), "unclear": unclear}
