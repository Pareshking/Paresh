"""The stock page's figures (S388): one share, whichever the site knows: a ranked one of the four lists, another share of the exchange, a new
listing, one whose code changed, one that is gone. The first page whose figures hang on the address (`asks` in its page.json).

What all shares have in common is read once for a day's prices and kept in memory (`Ground`, about eight seconds); a share is then a matter of a
seventh of a second. The nightly job does both for every code beforehand (lib/night.py), and the site then needs neither. A share's own figures are the Screener's
and the Watchlist's (lib/shares.py, lib/price_to_profit.py, lib/paid.py), so that one share reads the same on every page. The sentences are made in lib/stock_words.py, one rule for all shares; nothing is typed for one company.
"""
from __future__ import annotations

import threading
import time
from collections import OrderedDict
from dataclasses import dataclass, field, replace
from functools import partial
from itertools import pairwise
from typing import Any

import numpy as np
import pandas as pd

from src.core import code_reload, disk_memo, once
from src.core import startup_metrics as metrics
from src.core.logger import logger
from src.engine import compute_gate, results_calendar
from src.engine.calendar_momentum import rolling_year
from src.engine.metrics import drawdown
from src.loaders import owner_kinds, price_limits, result_parts, results_days, results_told, share_counts
from src.newlook.figures import dashboard, screener, watchlist
from src.newlook.lib import changes, company, everybody, kept as keeping, names, night, paid, past_prices, price_to_profit, profits, record, rule_numbers, share_past, shares, stock_past, stock_words, systems, version
from src.newlook.lib.book_figures import iso, last_close
from src.newlook.lib.shares import num, shown

SHORT = screener.SHORT
MONTHS = screener.MONTHS
CLOSELY = pd.DateOffset(years=5)        # a point for every session of the last five years, before them one a week
NEWS = pd.DateOffset(months=12)         # how long the page names a share's code of before
FRESH = 60                              # fewer sessions have no ordinary day
# What the drawing shows and the site does not hold: (the file it needs, its size and who writes it; the shape in which the page takes it). The page
# says "Not here yet" in its place and draws the picture as soon as the figures stand in DATA (`page`), MONEY or W: static/newlook/pages/stock/page.js
# holds every picture, tried on the drawing's figures. A job for them is S389.
NOT_HELD = {
    "half": ("money in and out of the half year to September: filed with the results, not on the page the weekly job reads; no job writes it",
             'DATA.cash: one more row, the last, ["half-year April to September 2026", came in, into buildings and machines, from (+) or to (-) lenders and owners, True]'),
    "bank": ("money in the bank and in short investments at the end of each half year: filed with the results, not on that page; no job writes it",
             'W.bank: ["In the bank, 30 September", "\u20b9 312 Cr"] in the place of "we do not have it" (stock_words._money)'),
    "parts": ("sales and profit of the parts of a business (ITC's cigarettes): by hand for each company; not planned",
              "DATA.parts: [{part: [sales, profit before tax and interest]} of the last year, the same of the last quarter], in \u20b9 crore"),
    "makes": ("one plain sentence on what the company does: about 1,200 of them, by hand or drafted once and read; no file",
              'one sentence of text for each code; it goes before the size in W.intro, in the place of "NSE files it under ..."'),
}


class Later(dict):
    """What is worked out for a list when the first share of it is asked for: the wait of a first visit is that of one list, not of all."""

    def __init__(self, make):
        super().__init__()
        self.make = make

    def __missing__(self, k):
        self[k] = self.make(k)
        return self[k]


@dataclass
class Ground:
    """What every share's page rests on, for one day's prices."""
    all: everybody.Everybody
    have: dict[str, systems.System]
    px: pd.DataFrame                    # closes of the ranked shares, as the ranking reads them
    lines: dict[str, pd.DataFrame]      # list -> the closes the record's own averages of 200 days are counted on
    rupees: pd.DataFrame                # ₹ crore of each that changed hands, day by day (`day_by_day`)
    of: dict[str, dict]                 # a ranked share's row, of the largest list it stands in
    quarters: pd.DataFrame
    end: pd.Timestamp                   # the quarter the figures are of
    inputs: price_to_profit.Inputs
    paid: pd.DataFrame
    paid_to: pd.Timestamp | None
    sector: dict[str, str]
    fine: dict[str, dict]
    order: dict[str, dict[str, list]]   # list -> share -> the Screener's row of it
    middle: dict[str, float | None]     # sector -> times of profit of its middle company
    keeps: int | None                   # what the middle company of the main list keeps of \u20b9100 it sells, lenders left out
    short: dict[str, str]               # a share's short name
    broad: pd.Series                    # the Nifty 500, for the years before the market's own index began
    limits: price_limits.AtLimit        # the days a share closed at a price limit, and the exchange's own limits of today
    ahead: dict[str, list]              # a share's code -> [[day, what is announced for it]], the nearest first: meetings, dividends, splits
    moved: dict[str, dict]              # list -> months -> the middle share since the first day of the period (`middles`)
    sold: dict[str, list] = field(default_factory=dict)         # a share sold at this very close -> [the list, its size, why] (`sold_now`)
    companies: pd.DataFrame | None = None                       # yearly accounts and owners (lib/company.py); None while the job has not written them
    whose: dict[str, dict] = field(default_factory=dict)        # a share's code -> the kind of its owner, as filed (loaders/owner_kinds.py)
    told: pd.DataFrame = field(default_factory=lambda: results_told.NONE)       # the hour each result became known (loaders/results_told.py)
    weeks: dict[str, dict] = field(default_factory=dict)        # list -> stock_past.weekly, read when a share asks for it
    studies: dict = field(default_factory=dict)
    asked: str | None = None            # the day of a calendar of board meetings that is not of these days; "" without one
    splits_to: str | None = None        # the day to which splits are checked, when that is before today
    unsplit: bool = False               # nobody knows of a split
    same_day: dict = field(default_factory=dict)        # a split and free shares of one day (changes.of_one_day)
    worth: dict | None = field(default_factory=dict)            # the day a company's value is of, where it is not today's (shares.worth_on)
    filed: pd.DataFrame | None = None   # the parts of each quarter's profit as filed (loaders/result_parts.py)
    highs: dict[str, dict] = field(default_factory=dict)        # a ranked share's code -> the Screener's answer on its highest close ever (screener.highest)
    by_week: dict[str, str] = field(default_factory=dict)       # a share's code -> the last day whose money traded is the average of its week (`day_by_day`)
    totals: dict[str, dict] = field(default_factory=dict)       # a share's code -> {the day of an ownership filing: all shares in it, in crore} (loaders/share_counts.py)


def day_by_day(rupees: pd.DataFrame, sessions: pd.DatetimeIndex) -> tuple[pd.DataFrame, dict[str, str]]:
    """(`rupees` with a day's money on every day, {share: the last day that stands on the average of its week}).

    A long answer of the price history carries each WEEK's volume on the week's last session (loaders/screener_loader.day_volumes_of_weeks). In the
    first weeks of a share the store holds that total alone, in later ones the days and, on the last, still the total: TCS had 1,236, 1,015, 522 and 1,640
    crore from Monday to Thursday and "5,544" on Friday 26 September 2025. What the other days leave of a total is the last day's own; where a day
    is not known, each day of that week has its part of the total. Such weeks end for the whole store in the one in which fewer than half of the shares have a last day
    as large as the others together (or the one after it, for a share that has its first days then), for one share in its first such week."""
    if rupees.empty:
        return rupees, {}
    days = pd.DatetimeIndex(sessions)
    r = rupees.reindex(days[(days >= rupees.index[0]) & (days <= rupees.index[-1])].union(rupees.index))
    week, have = r.index.to_period("W"), r.notna()
    rows = lambda f: f.reindex(week).set_axis(r.index)  # noqa: E731   a figure of each week, on all its days
    n, total, last = have.groupby(week).sum(), r.groupby(week).sum(), r.groupby(week).last().fillna(0)
    several = n >= 2
    held = several & (last * 2 >= total)                        # the last day is as much as all others together
    wide = held.sum(axis=1) > several.sum(axis=1) / 2
    if not wide.any():
        return rupees, {}
    ends = wide[wide].index.max()
    run = rows(((n <= 1).mul(n.index <= ends + 1, axis=0) | held.mul(n.index <= ends, axis=0)).astype(int).cummin().astype(bool) & (n > 0))
    final = have & (have[::-1].groupby(week[::-1]).cumsum()[::-1] == 1)
    unknown = rows((~have).groupby(week).sum()) > 0
    own, part = rows(last * 2 - total), rows(last.div(r.groupby(week).size(), axis=0))
    until = {s: iso(r.index[int(np.flatnonzero(c)[-1])]) for s, c in zip(r.columns, (run & unknown).to_numpy().T, strict=True) if c.any()}
    first = rows(n.cumsum().eq(n) & (n > 0))                    # of its first week nobody knows on how many days it traded
    return r.where(~(run & final), own).where(~(run & unknown), part.where(~first)), until


def ground(site: Any) -> Ground:
    from src.engine.model_record import average_closes
    from src.loaders.nse_classification import fetch_levels_map, fetch_sector_map
    from src.ui.formats import to_session
    e = everybody.read(site, "the stock page")
    day, have = e.day, {k: y for k, y in e.lists.items() if y is not None}
    px = pd.concat([y.prices for y in have.values()], axis=1)
    px = to_session(px.loc[:, ~px.columns.duplicated()], day)
    vol = [y.volume for y in have.values() if y.volume is not None]
    vol = pd.concat(vol, axis=1) if vol else None
    of: dict[str, dict] = {}
    for k in everybody.LISTS:
        for t in (have[k].ranking.drop_duplicates("Symbol").to_dict("records") if k in have else []):
            of.setdefault(t["Symbol"], t)
    q = profits.read()
    held = fetch_sector_map()
    sector = {s: names.sector(held.get(s) or t.get("Industry")) for s, t in of.items()}
    inputs = price_to_profit.site_inputs(day, last_close(px, day), px)
    table = price_to_profit.table([s for s in px.columns if s in of], inputs)
    main = set(have["total_market"].ranking["Symbol"])
    by = pd.Series({s: sector[s] for s in table.index if s in main})
    middle = {k: shown(price_to_profit.middle(table.loc[g.index])) if len(g) >= 8 else None for k, g in by.groupby(by)}
    pay, to = paid.payments(day, lambda s: e.shares.new_code.get(s, s))
    if systems.without_nse():           # NSE's list of the last weeks alone is not a year
        logger.warning("New look: the dividends of a year are not told on the stock page: NSE's monthly list is not here.")
        pay = pay[:0]
    closes = everybody.indices(day).close
    broad = closes["nifty_500"].dropna() if "nifty_500" in closes else pd.Series(dtype=float)
    every = {s: e.shares.name(s) for s in [*of, *e.shares.others]}
    parts = result_parts.read(version.held(result_parts.FILE))
    rupees, by_week = day_by_day(shares.rupees_traded(px, None if vol is None else vol.loc[:, ~vol.columns.duplicated()]), e.sessions)
    return Ground(e, have, px, Later(lambda k: to_session(average_closes(have[k].deep, have[k].system), day)), rupees, of, q, profits.quarter_of(q, day), inputs, pay, to,
                  sector, fetch_levels_map(), {SHORT[k]: {r[0]: r for r in screener.in_order(y)} for k, y in have.items()}, middle,
                  _keeps(q, main), names.shorts(every), broad, price_limits.AtLimit(day, e.sessions), watchlist.ahead(day, e.changed[e.changed["status"] == "due"])[0], Later(lambda k: middles(have[k], {**{s: names.sector(v) for s, v in held.items()}, **sector}, e)),
                  sold_now(have, day), company.read(version.held(company.FILE)), owner_kinds.read(version.held(owner_kinds.FILE), day), results_told.by_meeting(results_told.read(day), results_days.read(day), parts), filed=parts, asked="" if results_calendar.load() is None else changes.old_calendar(day),
                  splits_to=None if (to_ := changes.checked_to(day)) in (None, day) else iso(to_), unsplit=to_ is None, same_day=changes.of_one_day(changes.rows_of(day)), worth=shares.worth_on(day),
                  highs=screener.highest(have, px, e.shares, day), by_week=by_week, totals=share_counts.totals())


def sold_now(have: dict[str, systems.System], day: pd.Timestamp) -> dict[str, list]:
    """{share: [{"k", "of", "why"}]} of what a list's rule sold at the close of `day`, from the record's own trades, as the Actions page has them."""
    out: dict[str, list] = {}
    for k in everybody.LISTS:
        if k not in have or screener.book_of(have[k]) is None:
            continue
        t = have[k].record["tradebook"]
        t = t[(pd.to_datetime(t["Period Start"]) == day) & t["Action"].astype(str).str.contains("SELL")]
        for s, why in t[["Symbol", "Reason / Signal"]].itertuples(index=False):
            out.setdefault(str(s), []).append({"k": SHORT[k], "of": len(have[k].ranking), "why": record.because(str(why))})
    return out


def averaged(g: Ground, s: str, p: pd.Series) -> pd.Series:
    """The closes the rule's own average of 200 days is counted on, in the largest list the share stands in: one figure on every page."""
    k = next((k for k in everybody.LISTS if s in g.order.get(SHORT[k], ())), None)
    x = g.lines[k] if k else None
    return x[s][x[s].first_valid_index():] if x is not None and s in x.columns else p


def _keeps(q: pd.DataFrame, main: set[str]) -> int | None:
    """Of each \u20b9100 sold in the last four quarters, what the middle company's business kept: every company of the main list whose profit does not count as filed."""
    x = q[q["symbol"].isin(main) & ~profits.as_reported(q)].copy()
    x["core"] = profits.without_other_income(x)
    x = x.groupby("symbol").tail(4)
    g = x.groupby("symbol").agg(sales=("sales", "sum"), core=("core", "sum"), n=("sales", "count"))
    g = g[(g["n"] == 4) & (g["sales"] > 0)]
    return int(round(float((g["core"] / g["sales"]).median() * 100))) if len(g) >= 100 else None


def middles(y: systems.System, sector: dict[str, str], e: everybody.Everybody) -> dict[int, dict]:
    """{months: {"first": True when it is of the members of the period's first day, "all": [change of the middle one, its deepest fall, how many],
    "sec": {sector: change}}}, by the rule of Market and Sectors (share_past.moved). A list whose members of that day are not known is counted as it is today."""
    from src.engine.index_universe import first_month
    from src.engine.pit_breadth import member_mask
    from src.engine.systems import membership_for
    day, history, out = e.day, membership_for(y.system), {}
    x = stock_past.daily(y, day - pd.DateOffset(months=13))
    days = e.sessions
    then = history is not None and (day - pd.DateOffset(years=1)).to_period("M") >= first_month(history)       # one way of counting for all five periods
    for m in MONTHS:
        a = days[days <= day - pd.DateOffset(months=m)][-1]
        who = list(x.columns[member_mask(history, pd.DatetimeIndex([a]), list(x.columns)).iloc[0].astype(bool).to_numpy()]) if then else [s for s in y.ranking["Symbol"] if s in x.columns]
        r = share_past.moved(x, who, a, day)
        if not then:                        # a share younger than the period has no change in it
            r = r[x[r.index][:a].tail(share_past.TEN).notna().any()]
        w = x.loc[a:day, r.index].ffill()
        by = r.groupby(r.index.map(lambda s: sector.get(s) or "Not given")).agg(["median", "count"])
        out[m] = {"first": bool(then), "from": iso(a), "all": [shown(r.median(), 2), shown(drawdown(w).min().median() * 100, 2), len(r)],
                  "sec": {k: shown(v, 2) for k, v, n in by.itertuples() if n >= 5}}
    return out


# ── which share ───────────────────────────────────────────────────────────────

def which(g: Ground, typed: str) -> dict:
    """{"s": the code its figures stand under, "code": today's code, "kind": "ranked", "listed", "gone" or "unknown", "into": where an old code leads}."""
    s, sh = str(typed or "").strip().upper(), g.all.shares
    back = {n: o for o, n in sh.new_code.items()}
    own = s if s in g.of else back.get(s) if back.get(s) in g.of else None
    if own is None:                                                     # an old code of a ranked or a listed share
        now = sh.old_codes.get(s)
        two = next((t for t in g.all.names.get("two", []) if t["typed"] == s), None)
        if two:
            return {"s": s, "code": s, "kind": "two", "into": two["into"]}
        if now:
            return which(g, now) | {"typed": s}
    if own is not None:
        return {"s": own, "code": sh.new_code.get(own, own), "kind": "ranked"}
    if s in sh.others:
        return {"s": s, "code": s, "kind": "listed"}
    return {"s": s, "code": s, "kind": "gone" if any(r[0] == s for r in sh.gone({})) or s in g.all.beside.columns or s in g.all.printed.columns else "unknown"}


def closes_of(g: Ground, s: str) -> pd.Series:
    """Every close the site has of it, splits and the like taken out: the ranking's own for the thirteen months its periods are counted in, before them
    NSE's long file, which has every session since 2008 (the ranking's own are one a week before October 2024, and another factor may stand in them: ITC's
    hotels). A share the long file lacks keeps its own."""
    from src.loaders import nse_long
    long = nse_long.load_columns([s], lately=True)
    old = long[s].dropna() if long is not None and s in long.columns else pd.Series(dtype=float, index=pd.DatetimeIndex([]))
    own = g.px[s].dropna() if s in g.px.columns else g.all.beside[s].dropna() if s in g.all.beside.columns else pd.Series(dtype=float, index=pd.DatetimeIndex([]))
    old, own = old[:g.all.day], own[:g.all.day]
    if old.empty or own.empty:
        return carried_on(g, s, old if own.empty else own)
    own = own[max(daily_from(own), g.all.day - pd.DateOffset(months=13)):]
    both = (own / old).dropna()
    step = float(both.iloc[:20].median()) if len(both) else 1.0
    return carried_on(g, s, pd.concat([old[:own.index[0] - pd.Timedelta(days=1)] * step, own]))


def carried_on(g: Ground, s: str, p: pd.Series) -> pd.Series:
    """Of a share on none of our lists whose closes stop early, with the closes NSE printed since (Himatsingka Seide); not across a split of those days."""
    if p.empty or p.index[-1] >= g.all.day or s in g.px.columns or s not in g.all.printed.columns:
        return p
    last, c = p.index[-1], g.all.changed
    if ((c["code"] == s) & (c["kind"] != "dividend") & (pd.to_datetime(c["date"]) > last)).any():
        return p
    more = g.all.printed[s].dropna()[:g.all.day]
    return pd.concat([p, more[more.index > last].astype(float)])


def daily_from(p: pd.Series) -> pd.Timestamp:
    """The day from which these closes are of every session: where half of the last ten steps are five days and more, they are one a week."""
    gap = p.index.to_series().diff().dt.days
    wide = gap.rolling(10, min_periods=5).median() >= 5
    return p.index[min(int(np.flatnonzero(wide.to_numpy())[-1]) + 1, len(p) - 1)] if wide.any() else p.index[0]


def lines_of(g: Ground, s: str, p: pd.Series) -> tuple[pd.Series, pd.Series]:
    """(average of 200 days, of 50), counted over daily closes only. The one of 200 days is the record's own, as on every page."""
    d, own = p[daily_from(p):], averaged(g, s, p)
    return past_prices.average_200(d, None if own is p else own), d.ewm(span=50, min_periods=30).mean()


# ── price and place ───────────────────────────────────────────────────────────

def price(g: Ground, s: str, p: pd.Series) -> dict:
    """The close, its change against its own ordinary days, its highs, and the line of the picture: [days since the first, close, average of 200 days, of
    50, the market's index, \u20b9 crore traded]."""
    day, market = g.all.day, g.all.index
    if not market.index[-1:].max() >= p.index[-1]:      # its file ends before the price does: no line of it, for it would stop on another day
        market = market[:0]
    e2, e5 = lines_of(g, s, p)
    move = (p.pct_change() * 100).dropna().tail(250)
    year = p[day - pd.DateOffset(years=1):]
    traded = g.rupees[s] if s in g.rupees.columns else pd.Series(dtype=float)
    weekly = set(p.groupby(p.index.to_period("W")).tail(1).index)
    ever = g.highs.get(s) or {}
    top = [ever["ev"], ever["evd"]] if ever.get("ev") is not None else [num(p.max(), 2), iso(p.idxmax())]      # the one count every page shows (S368); it may be older than this line
    since, ends = day - CLOSELY, {p.index[0], p.idxmax(), pd.Timestamp(top[1])}
    keep = [d for d in p.index if d > since or d in weekly or d in ends]
    # the day it was first this high; none (the last day) where its highest close is older than this line: it was this high before the line begins (SAIL)
    first = p.index[-1] if top[1] < iso(p.index[0]) else next(d for d in p.index if p[d] >= p.iloc[-1] * (1 - 1e-9))
    of = lambda v, k=2: [num(x, k) for x in v.reindex(keep).tolist()]  # noqa: E731
    today = float(move.iloc[-1]) if len(move) and p.index[-1] == day else None
    its = (market.pct_change() * 100).dropna().tail(250) if today is not None and market.index[-2:].equals(p.index[-2:]) else move[:0]         # of the same session as the share's own
    return {"close": num(p.iloc[-1], 2), "last": iso(p.index[-1]), "sessions": len(p), "from": iso(p.index[0]), "move": shown(today, 2),
            "ordinary": num(move.abs().median(), 1) if len(move) >= FRESH else None,
            "larger": None if today is None or len(move) < FRESH else int(round((move.abs() < abs(today)).mean() * 100)),
            "market": [shown(its.iloc[-1], 2), int(round((its.abs() < abs(its.iloc[-1])).mean() * 100))] if len(its) >= FRESH else None,
            "hi": [num(year.max(), 2), iso(year.idxmax())] if len(year) else None, "top": top, "ever": ever.get("evw"), "first": iso(first),
            "e200": shown(e2.iloc[-1], 2), "e50": shown(e5.get(p.index[-1]), 2),
            "px": [list(x) for x in zip([(d - p.index[0]).days for d in keep], of(p), of(e2), of(e5), of(market, 1), of(traded), strict=True)]}


def place(g: Ground, s: str) -> dict:
    """Where it stands in each list that holds it, the five periods the place is made of, its sector, and how the rule sees it."""
    t, out = g.of[s], {"lists": []}
    for k in everybody.LISTS:
        if k not in g.have or s not in g.order[SHORT[k]]:
            continue
        y, r = g.have[k], g.order[SHORT[k]][s]
        u = y.ranking.set_index("Symbol").loc[s]
        room, line = screener.lines(u.to_dict(), y.rules)
        one = {"k": SHORT[k], "place": r[1], "of": len(y.ranking), "ago": [None if pd.isna(u.get(f"Rank (-{m}M)")) else int(u[f"Rank (-{m}M)"]) for m in (6, 3, 2, 1)],
               "among": r[4], "pass": int((y.ranking["Above 50 EMA"].astype(bool) & y.ranking["Near 52W High"].astype(bool)).sum()), "ranked": sum(v[4] is not None for v in g.order[SHORT[k]].values()), "held": r[5], "known": screener.book_of(y) is not None, "since": r[7], "score": r[6], "room": room, "line": line}
        if r[5]:
            b = y.series.table.set_index("Symbol").loc[s] if s in set(y.series.table["Symbol"]) else None
            one["bought"] = None if b is None else [num(b["Entry Price"], 2), shown(b["Return since Entry %"])]
        out["lists"].append(one)
    ix = everybody.market_moved(g.all.index, g.all.day, MONTHS)
    first = next(k for k in everybody.LISTS if k in g.have and s in g.order[SHORT[k]])
    r = g.have[first].ranking
    same = r[r["Symbol"].map(g.sector) == g.sector[s]]
    out["per"] = [[m, None if pd.isna(t[f"{m}M Return"]) else shown(t[f"{m}M Return"] * 100), shown(ix[m]), shown(same[f"{m}M Return"].median() * 100),
                   None if pd.isna(t[f"{m}M Return"]) else int((r[f"{m}M Return"] > t[f"{m}M Return"]).sum()) + 1, num(t[f"{m}M Sharpe"], 2), num(t[f"Max DD {m}M"]), num(r[f"Max DD {m}M"].median())] for m in MONTHS]
    ok = same["Above 50 EMA"].astype(bool) & same["Near 52W High"].astype(bool)
    out["sec"] = [g.sector[s], len(same), int((same["Rank"] < t["Rank"]).sum()) + 1, int(ok.sum())] if names.sector_or_none(g.sector[s]) else [None] * 4
    out["fails"] = [w for w, c in (("high", t["Near 52W High"]), ("average", t["Above 50 EMA"])) if not bool(c)]
    out["value"], out["size"] = num(t["Market Cap (Cr)"], 0), shares.size_of(t.get("Indices"))
    return out


def outgrown(g: Ground, s: str, decided: bool) -> list[dict]:
    """The lists whose record holds the share though it is not ranked in them any more: a smaller company that has come into the Nifty 1000, or one that left
    its index. The rule looks only at its own list, so it sells such a share at the next check."""
    out = []
    for k, y in g.have.items():
        if s in g.order[SHORT[k]] or (book := screener.book_of(y)) is None or s not in set(book["Symbol"]):
            continue
        b = y.series.table.set_index("Symbol").loc[s]
        out.append({"k": SHORT[k], "of": len(y.ranking), "held": True, "since": iso(b["Entry Date"]), "bought": [num(b["Entry Price"], 2), shown(b["Return since Entry %"])], "plan": _planned(y, s) if decided else None})
    return out


# ── results ───────────────────────────────────────────────────────────────────

def results(g: Ground, s: str) -> dict:
    """Its quarters as filed and without other income, and what lib/shares.py says of them, as on the Screener."""
    full = s in g.have["total_market"].ranking["Symbol"].values
    e = shares.earned([s], g.quarters, g.end, g.inputs, {s} if g.sector.get(s) == "Finance" else set())[s]
    e.pop("exact")
    q = g.quarters[g.quarters["symbol"] == s].drop_duplicates("quarter_end", keep="last").sort_values("quarter_end").tail(13).copy()
    q["core"] = profits.without_other_income(q) if len(q) else []
    e["q"] = [[iso(r.quarter_end), shown(r.sales, 2), shown(r.net_profit, 2), shown(r.core, 2), shown(r.other_income, 2), num(r.eps, 2), shown(r.pbt, 2)] for r in q.itertuples()]
    t = price_to_profit.table([s], g.inputs).loc[s]
    e["year"] = [num(t[c], 3) for c in ("profit_a_share", "business_a_share")]
    e["middle"], e["full"] = g.middle.get(g.sector.get(s)), int(full)
    return e


def own_factor(g: Ground, s: str, p: pd.Series, day, factor: float | None) -> float | None:
    """What a close from before a part was split off (or new shares were offered) counts in the line of this page: the step between our closes and the exchange's
    printed ones over that day. Where the two ways of measuring it differ, the page tells the one it draws (Vedanta: 0.362, by the exchange's two closes 0.351)."""
    x = g.all.printed[s].dropna() if s in g.all.printed.columns else None
    k = None if x is None else (p / x).dropna()
    a, b = (None, None) if k is None else (k[:pd.Timestamp(day) - pd.Timedelta(days=1)], k[pd.Timestamp(day):])
    if k is None or not len(a) or not len(b) or (b.index[0] - a.index[-1]).days > 10:
        return factor
    own = float(a.iloc[-1] / b.iloc[0])
    return own if own < 1.02 and (not factor or factor != factor or abs(own / factor - 1) < .15) else factor


MEASURED = ("demerger", "scheme", "rights")     # what of the price was left is measured; of a split and of free shares it is announced


def dividends(g: Ground, s: str, p: pd.Series) -> dict:
    d = g.paid[g.paid["code"] == s]
    c = g.all.changed[g.all.changed["code"] == s]
    y = paid.year(s, d, p, c, g.all.printed[s] if s in g.all.printed.columns else None, g.all.day, any(s in t["into"] for t in g.all.names.get("two", [])))
    measured = c.assign(factor=[own_factor(g, s, p, r.date, r.factor) if r.kind in MEASURED else r.factor for r in c.itertuples()]) if len(c) else c
    return {"today": paid.against_today(d, measured, g.all.day), "year": [shown(v, 2) if isinstance(v, float) else v for v in y], "each": [[iso(r.date), num(r.rupees, 2)] for r in d.itertuples()], "to": iso(g.paid_to) if g.paid_to is not None else None}


def changed(g: Ground, s: str) -> list[list]:
    c = g.all.changed[g.all.changed["code"] == s].sort_values("date")
    return [[iso(r.date), r.kind, num(r.factor, 6), r.status] for r in c.itertuples()]


# ── one share ─────────────────────────────────────────────────────────────────

def one(g: Ground, typed: str) -> dict:
    w = which(g, typed)
    s, sh = w["s"], g.all.shares
    out: dict[str, Any] = {"as_of": iso(g.all.day), "who": w}
    if w["kind"] in ("unknown", "two"):
        return out
    p = closes_of(g, s)
    first = sh.nse["first"].get(s)
    ren = sh.renamed
    w |= {"n": sh.name(s), "first": iso(first) if first is not None and pd.notna(first) else None, "series": sh.nse["series"].get(s) if s in sh.nse.index else None,
          "was": [[str(v) if not isinstance(v, pd.Timestamp) else iso(v) for v in r] for r in ren[(ren.iloc[:, 1] == w["code"])].to_numpy().tolist()][-1:] if len(ren) else []}
    if len(p):
        out["price"] = price(g, s, p)
    if w["kind"] == "ranked":
        out["place"] = place(g, s)
        out["ind"] = [v for c in ("NSE_Industry", "NSE_Basic_Industry") if (v := g.fine.get(c, {}).get(s))]
        out["pay"] = dividends(g, s, p)
    out["earn"] = results(g, s) if s in set(g.quarters["symbol"]) else None
    out["changed"] = changed(g, s)
    out["not_here"] = sorted(NOT_HELD)
    return out


# ── what the page draws ───────────────────────────────────────────────────────

SPANS = ((1, "1 month"), (3, "3 months"), (6, "6 months"), (12, "12 months"))
FRESH_DAYS = 126                        # a share needs so many sessions for a one-year high
BASE_CR = 40                            # a year's profit under so many crore is no measure for the next one
TAKEN = {"split": "the split", "bonus": "the free shares", "consolidation": "the putting together of shares", "demerger": "the part split off", "scheme": "the part split off", "rights": "the new shares"}
OLD_CHANGES = ("split", "bonus", "consolidation", "demerger", "rights", "scheme")


def own_business(g: Ground, s: str, label: str) -> str | None:
    q = g.quarters[g.quarters["symbol"] == s].tail(4)
    rows = q.join(profits.filing_lines(q).add_prefix("w_")).itertuples() if "f_net" in q else ()
    return price_to_profit.own_business(label, g.inputs.sector.loc[s] if s in g.inputs.sector.index else None, rows)


def quarters_of(g: Ground, s: str) -> tuple[list[dict], list[dict], dict]:
    """(the last thirteen quarters, the years, {factor, lender, grp, row}): each quarter as filed and without other income, whether it can be compared
    (`asfiled`: "tax" where its tax was under 0 or over 60 of 100 and the one profit rule counted 25, True where its business cannot be told at all; `odd`: it looks as if a one-off is in it), profit a share in today's shares.

    `told`: counted from the company's own filing, where a one-off stands on its own line; `alt` is the same quarter by our file alone, to stand beside
    one without a filing (profits.alike). `exact`: finer than whole crores, so that a small profit too has a per cent (S364)."""
    q = g.quarters[g.quarters["symbol"] == s].drop_duplicates("quarter_end", keep="last").sort_values("quarter_end").tail(price_to_profit.LAST).copy()
    if q.empty:
        return [], [], {"factor": 1.0, "lender": False, "group": False, "row": 0, "own": None, "end": None}
    last = price_to_profit.table([s], g.inputs).loc[s]
    factor = (last["last"] or {}).get("factor", 1.0) if isinstance(last["last"], dict) else 1.0
    unsplit = price_to_profit.UNREAD in f"{last['why_filed']}"         # a split we do not have: nobody knows of how many shares today's price is
    own = last["lender"] if isinstance(last["lender"], str) else own_business(g, s, q["sales_label"].iloc[-1])      # the table is empty for a company whose last quarter is old
    lender = own is not None
    q = price_to_profit.with_parts(q, g.inputs)
    usual, out = q["other_income"].median(), []
    year, each = q["net_profit"].rolling(4, min_periods=4).sum(), list(q.itertuples())
    a_share = price_to_profit.each_quarters_share(s, each, g.inputs, factor, unsplit)
    for i, r in enumerate(each):
        near = [v for v in year.iloc[i:i + 4] if v == v]            # the years this quarter is a part of
        odd = not lender and bool(near) and min(near) > 0 and r.net_profit > .5 * min(near) and (r.other_income - usual) > .25 * min(near)
        net = r.f_net if r.told else r.net_profit
        eps = None if r.eps != r.eps or unsplit else r.eps / factor
        sales = r.sales + (r.other_income if lender and r.other_income == r.other_income else 0)

        def without(x, mark, share, net=net, eps=eps, sales=sales) -> dict:
            if share and share * x < 0 < eps * net and abs(net) < 5 and not net % 1:
                mark = True                 # of a profit of one whole crore the number of shares is a guess (Sundrop, March 2024): as filed
            return {"x": shown(x, 2), "ex": num(share, 5), "mx": None if lender or not sales else shown(x / sales * 100, 3), "asfiled": True if lender else mark}
        ours = profits.as_filed(r.tax_pct, r.other_income, r.pbt)
        out.append({"e": iso(r.quarter_end), "a": None, "sales": shown(sales, 2), "net": shown(net, 2), "oi": 0 if lender else shown(r.other_income, 2) or 0, "eps": num(eps, 2),
                    "m": None if lender or not sales else shown(net / sales * 100, 3), "op": None if lender else shown(r.operating_profit, 2), "pbt": shown(r.pbt, 2),
                    **without(net if lender else r.ours, ours, eps if lender else a_share[i][0]), **({"exact": 1} if r.exact else {})})
        sure = {"odd": True, "like": True} if odd else {}
        if r.told and not lender:           # what stands before tax without other income: one-offs out, companies held in part and regulators' entries in
            out[-1] |= {"told": 1, "alt": {k: out[-1][k] for k in ("x", "ex", "mx", "asfiled")} | sure, **without(r.core, False if profits.SOUND[0] <= r.w_rate <= profits.SOUND[1] else "tax", a_share[i][1]),
                        "oi": shown(r.pbt - (r.w_before - r.w_other + (r.f_assoc if r.f_assoc == r.f_assoc else 0)), 2)}
        else:
            out[-1] |= sure
    out = [r for r in out if r["net"] is not None and r["sales"] is not None]
    row = 1 if out else 0
    while row < len(out) and (pd.Timestamp(out[-row]["e"]) - pd.Timestamp(out[-row - 1]["e"])).days < 95:
        row += 1
    return out, years_of(out, lender), {"factor": factor, "lender": lender, "group": str(q["basis"].iloc[-1]).lower().startswith("consol"), "row": row, "own": own, "end": pd.Timestamp(out[-1]["e"]) if out else None}


def by_ours(r: dict) -> dict:
    """A quarter or a year as our own file alone counts it."""
    return {k: v for k, v in r.items() if k not in ("told", "alt")} | r["alt"] if r.get("told") else r


def years_of(q: list[dict], lender: bool) -> list[dict]:
    """The years to March whose four quarters we have, and the last twelve months when they are not one; by the filings where all four have one."""
    by = {r["e"]: r for r in q}

    def year(name: str, w: list[dict]) -> dict:
        total = lambda k: None if any(r[k] is None for r in w) else sum(r[k] for r in w)  # noqa: E731
        sales, net, x = total("sales"), total("net"), total("x")
        eps, ex = total("eps"), total("ex")
        if None not in (eps, ex, net, x) and ex * x < 0 < eps * net:      # quarters over different numbers of shares do not add up: Sundrop, to March 2025, lost 1.25 crore and "earned" 31 paise a share
            ex = eps * x / net
        o = {"e": name, "sales": shown(sales, 2), "net": shown(net, 2), "x": shown(x, 2), "eps": num(eps, 2), "ex": num(ex, 5), "lend": None, "ok": True, "asfiled": lender,
             "m": None if lender or not sales else shown(net / sales * 100, 3), "mx": None if lender or not sales else shown(x / sales * 100, 3)}
        return o | ({"odd": True, "like": True} if any(r.get("odd") for r in w) else {}) | ({"exact": 1} if all(r.get("exact") for r in w) else {})

    def four(name: str, last: pd.Timestamp) -> dict | None:
        w = [by.get(iso(last - pd.offsets.QuarterEnd(k))) for k in (3, 2, 1, 0)]
        if any(r is None for r in w):
            return None
        ours = year(name, [by_ours(r) for r in w])
        return year(name, w) | {"told": 1, "alt": {k: ours[k] for k in ("x", "ex", "mx", "asfiled", "odd", "like") if k in ours}} if all(r.get("told") for r in w) else ours
    if not q:
        return []
    end = pd.Timestamp(q[-1]["e"])
    marches = [pd.Timestamp(r["e"]) for r in q if r["e"][5:7] == "03"]
    out = [four(f"Mar {d.year}", d) for d in marches]
    return [y for y in [*out, four("TTM", end) if end.month != 3 else None] if y]


def _parted(g: Ground, s: str) -> list[tuple[pd.Timestamp, float]]:
    """[(the day a part of the company left it, what of the price was left)], oldest first."""
    return [(pd.Timestamp(d), k or 1.0) for d, kind, k, status in changed(g, s) if kind in ("demerger", "scheme") and status == "ok" and (k is None or k < 1)]


def _own_years(g: Ground, s: str, y: list[dict], about: dict, c: dict | None, trade: str | None) -> list[dict]:
    """The years of the picture: those counted from the quarters, before them the company's own yearly accounts, and in each what its lenders took. A
    company whose year does not end in March stands with its own years. The years over twelve months before a large part left the company are
    left out: they are of another company, while the year before it is filed again without that part. So is every one where the accounts are of the whole group and the quarters of the company alone, or the other way round."""
    if c is None or c["years"].empty:
        return y
    rows = c["years"]
    group = str(rows["basis"].iloc[-1]).startswith("consol")
    if y and group != about["group"]:
        return y
    end, odd = rows["period_end"].iloc[-1], rows["months"].ne(12)
    tail = rows[(rows["period_end"].dt.month == end.month) & ~odd & (rows["period_end"] > (rows.loc[odd, "period_end"].max() if odd.any() else pd.Timestamp(0)))]
    left = [d for d, k in _parted(g, s) if k < price_to_profit.SPLIT]
    if left:
        tail = tail[tail["period_end"] > left[-1] - pd.DateOffset(months=12)]
    own = company.years(tail, about["lender"], about["factor"], profits.without_other_income, partial(price_to_profit.spread_over, s, g.inputs))
    if end.month != 3 and own:
        q_end = about.get("end")
        y = own + [r for r in y if r["e"] == "TTM" and q_end is not None and q_end > end]
    else:
        first = next((r["e"] for r in y), None)
        have = {r["e"] for r in y}
        older = [r for r in own if r["e"] not in have and (first is None or first == "TTM" or int(r["e"][-4:]) < int(first[-4:]))]
        y = older + y
    if trade:
        return y                    # not asked of it: interest is what its trade costs
    took = {company.name(r["period_end"]): company.lend(r) for _, r in rows[~odd].iterrows()} | ({"TTM": c["lend_now"]} if c["lend_now"] is not None else {})
    return [r | (took.get(r["e"]) or {"lend": None}) for r in y] if any(t and t["lend"] for t in took.values()) else y


LEAP = 1.3                              # all shares grew by so much from one quarter to the next: a split, free shares or a large issue
FEWER = share_counts.FEWER              # a year with fewer shares than this part of today's is of a company before it had its owners


def _owners_of(g: Ground, s: str, x: dict) -> list | None:
    """The number of all shares, in crore, on each day the owners were counted, in today's shares: the filing's own total of that day where it is held
    (each owner's part is a part of these), else the exchange's number. None while no file has them all, and where
    the number leaps while everybody's part stays (a split or free shares the site has no word of, Paushak's eight for one) or is another
    company's (Piramal Finance): the owners are then said of each 100."""
    held, steps, filed = g.inputs.counts.get(s), g.inputs.steps.get(s, ()), getattr(g, "totals", {}).get(s, {})
    if not held:
        return None
    out = []
    for r in x["each"]:
        n = [(r["on"], filed[r["on"]])] if r["on"] in filed else [(d, v) for d, v in held if d <= r["on"]]
        if not n:
            return None
        out.append(float(n[-1][1] * np.prod([k for d, k in steps if n[-1][0] < d <= g.all.day] or [1.0])))
    if min(out) < held[-1][1] / FEWER:                  # of a company before it had the shares its owners hold: no number of theirs
        return None
    for (a, b), (r, t) in zip(pairwise(out), pairwise(x["each"]), strict=True):
        leap = max(a, b) / min(a, b) if min(a, b) > 0 else np.inf
        if leap >= LEAP * LEAP * LEAP or leap >= LEAP and all(abs((u or 0) - (v or 0)) < 1 for u, v in zip(r["of"], t["of"], strict=True)):
            return None
    if (was := x["was"]) and was["of"][0] and x["now"]["of"][0]:
        a, b = out[x["each"].index(was)], out[-1]
        if abs(b / a - 1) >= .01 and abs(was["of"][0] - x["now"]["of"][0]) <= .02:     # of two days that are compared one file is of another day (SMS Pharma), or everybody got shares
            return None
    # the last count beside today's number, by NSE's own market value where no filing says it: a share just listed has only its last balance sheet, before its owners got more (Encube: 1 crore for 30)
    now = held[-1][1] if x["each"][-1]["on"] in filed else float(getattr(g.inputs, "shares_now", {}).get(s) or 0)
    return None if now > 0 and not .8 <= out[-1] / now <= 1.25 else out


def _of_todays_shares(y: list[dict], shares_now: float | None) -> list[dict]:
    """The years without a profit a share where there were hardly any shares yet: a business that left a larger one stood in a company of a few
    thousand rupees until its owners got theirs (SKF India Industrial: 121,310 rupees a share, with 5 crore shares since)."""
    if not shares_now:
        return y
    # of a profit under 5 Cr, written in whole crores, the number of shares cannot be worked out
    few = lambda r: r["eps"] and r["net"] and abs(r["net"]) >= 5 and abs(r["net"] / r["eps"]) < shares_now / FEWER  # noqa: E731
    return [r | {"eps": None, "ex": None} if few(r) else r for r in y]


def hundred(q: list[dict], lender: bool) -> list | None:
    """Where each \u20b9100 of the last four quarters' sales went: [[running costs, wear and interest, tax, what the business keeps], other income beside it, sales]."""
    w = q[-4:]
    if lender or len(w) < 4 or (pd.Timestamp(w[-1]["e"]) - pd.Timestamp(w[0]["e"])).days > 280 or any(r[k] is None for r in w for k in ("op", "pbt", "x")):
        return None
    sales, op, before, x, net = (sum(v) for v in zip(*[(r["sales"], r["op"], r["pbt"] - r["oi"], r["x"], r["net"]) for r in w]))
    if sales <= 0:
        return None
    return [[shown(v / sales * 100, 3) for v in (sales - op, op - before, before - x, x)], shown((net - x) / sales * 100, 3), num(sales, 0)]


def _sound(g: Ground, s: str, w: list[dict], since: pd.Timestamp, lender: bool) -> str | None:
    """Why a year's profit of these quarters is no measure; None when it is one."""
    if len(w) < 8 or any(r["ex"] is None for r in w):
        return "missing"
    old, new = w[:4], w[-4:]
    if min([k for d, k in g.inputs.parted.get(s, ()) if d > since], default=1.0) < .9:
        return "parted"
    if any(sum(r[k] for r in y) <= 0 for y in (old, new) for k in ("ex", "x")):
        return "loss"
    if not lender and any(r.get("odd") or r["asfiled"] for r in (*old, *new)):
        return "odd"
    if any(max(r["net"] for r in y) > .5 * sum(r["net"] for r in y) for y in (old, new)):
        return "quarter"
    many = [float(np.median([r["net"] / r["eps"] for r in y if r["eps"]] or [np.nan])) for y in (old, new)]
    if not many[1] / many[0] <= 1.1:
        return "shares"
    return None if sum(r["x"] for r in old) >= BASE_CR else "small"


def as_filed(rows: list[dict]) -> list[dict]:
    """The quarters or years as the page draws them: one with a one-off in it stands as filed, for its profit without other income cannot be told. The
    second way of counting (`alt`) goes with those alone that stand beside one without a filing: the year before, or the one before."""
    def shown_as(r: dict) -> dict:
        return r | {"x": r["net"], "ex": r["eps"], "mx": r["m"], "asfiled": True} if r.get("odd") else r
    out = []
    for i, r in enumerate(rows):
        before = [rows[i - k] for k in (1, 4) if i >= k]
        if r["e"][:4].isdigit():            # the same quarter a year before, also where one between them is missing (Usha Martin)
            before += [b for b in rows[:i] if b["e"] == f"{int(r['e'][:4]) - 1}{r['e'][4:]}"]
        alone = r.get("told") and any(not b.get("told") for b in before)
        out.append(shown_as(r) if alone or "alt" not in r else {k: v for k, v in shown_as(r).items() if k != "alt"})
    return out


def counted_anew(g: Ground, s: str, day: pd.Timestamp, q: list[dict]) -> str | None:
    """Where the two of its last four quarters end that the company has counted anew together (loaders/results_restated.py); None for nearly every company."""
    r = g.quarters[g.quarters["symbol"] == s]
    r = r.iloc[:0] if len(q) < 4 or "anew" not in r else r[r["anew"].le(day) & r["quarter_end"].ge(pd.Timestamp(q[-4]["e"]))]
    return iso(r["quarter_end"].max()) if len(r) == 2 else None


def compare(g: Ground, s: str, p: pd.Series, q: list[dict], now: float | None, lender: bool) -> dict:
    """What is paid for a year's profit today and a year ago, or two: {"when", "ago", "p": [price then, now], "e": [a year's profit of a share], "t": times,
    "g": [change of each in %]}; {"why": ...} when no year can stand beside today's. `now`: today's times by the site's one count."""
    if now is None or not len(p):
        return {"why": "price"}
    day, why = g.all.day, []
    for years, when in ((1, "a year"), (2, "two years")):
        w, a = q[-4 - 4 * years:], day - pd.DateOffset(years=years)
        before = p[:a]
        if before.empty or (a - before.index[-1]).days > 10:
            why.append("price")
            continue
        reason = "missing" if len(w) < 4 + 4 * years or (pd.Timestamp(w[-1]["e"]) - pd.Timestamp(w[0]["e"])).days > 91.4 * len(w) else _sound(g, s, w[:4] + w[-4:] if years == 2 else w, a - pd.Timedelta(days=370), lender)
        e = [sum(r["ex"] for r in y) for y in (w[:4], w[-4:])] if reason is None else None
        if e and sum(bool(r.get("told")) for r in w[:4]) < 3 and abs(sum(by_ours(r)["ex"] or 0 for r in w[-4:]) / e[1] - 1) > .05:
            reason, e = "odd", None         # the years are counted in two ways (the filings begin in March 2025), and here the way tells
        if e and abs(float(p.iloc[-1]) / e[1] / now - 1) > .03:         # today's count goes another way (outside owners): then has no such count
            reason = "owners"
        why.append(reason)
        if reason is None:
            p0, p1 = float(before.iloc[-1]), float(p.iloc[-1])
            e1 = p1 / now
            t = [p0 / e[0], now]
            return {"when": when, "ago": when + " ago", "p": [num(p0, 2), num(p1, 2)], "e": [num(e[0], 5), num(e1, 5)], "t": [round(v) for v in t],
                    "g": [round((p1 / p0 - 1) * 100), round((e1 / e[0] - 1) * 100), round((t[1] / t[0] - 1) * 100)], "why1": why[0]}
    return {"why": why[0]}


def times_by_day(g: Ground, p: pd.Series, q: list[dict], now: float, codes: set[str] = frozenset()) -> list[list]:
    """[day, the price in times of the last four quarters' profit a share]. A quarter counts from the session that answered its results, or, where we do not
    have that hour, from the last lawful day of filing (price_to_profit._due): counted from there alone, the line jumped on its last day, which takes the newest."""
    day, t = g.all.day, g.told[g.told["symbol"].isin(codes)]
    known = dict(zip(t["quarter"], results_told.answered(t["told"], p.index)))
    due = [min(d for d in (price_to_profit._due(end), known.get(end)) if d == d and d is not None) for end in (pd.Timestamp(r["e"]) for r in q)]
    out = []
    for d in p.index[p.index > day - pd.DateOffset(months=14)]:
        w = [r for r, at in zip(q, due) if at <= d][-4:]
        if len(w) < 4 or any(r["ex"] is None for r in w) or sum(r["ex"] for r in w) <= 0:
            continue
        out.append([iso(d), shown(float(p[d]) / sum(r["ex"] for r in w), 3)])
    if out and out[-1][0] == iso(day):
        out[-1][1] = shown(now, 3)
    return out if len(out) >= 60 else []


def usual_months(g: Ground, s: str, new: bool) -> tuple[list[list], list]:
    """([month, \u20b9 crore traded on its middle day], [today's usual day, a year ago's]): the first and the last bar are twenty sessions, as everywhere."""
    v = g.rupees[s].dropna() if s in g.rupees.columns else pd.Series(dtype=float)
    use = shown(shares.usual_day(g.rupees[[s]]).get(s), 3) if len(v) else None
    if not use:
        return [], [None, None]
    day, a = g.all.day, g.all.day - pd.DateOffset(years=1)
    w = v[a.replace(day=1):]
    tr = [[str(m), shown(x.median(), 3)] for m, x in w.groupby(w.index.to_period("M"))]
    before = v[:a].tail(shares.LATELY)
    was = shown(before.median(), 3) if len(before) >= 15 else tr[0][1] if new else None
    if was is not None and not new:
        tr[0] = [str(a.to_period("M")), was]
    tr[-1] = [str(day.to_period("M")), use]
    return tr, [use, was]


def notes_of(g: Ground, s: str, w: dict, p: pd.Series, whole: bool, first: pd.Timestamp | None = None, came: bool = False) -> list[list]:
    """[day, the day in words, what happened]: the listing, splits, free shares, parts split off, a new code. `came`: it was traded on another exchange before."""
    out = []
    if whole and p.index[0] > pd.Timestamp("2008-02-01"):
        cost = f"{stock_words.price(round(float(p.iloc[0]), 2))} in today\u2019s shares."
        began = [iso(p.index[0]), f"{'It came to the NSE' if came else 'Listed'}, first close {cost}"]
        if first is not None and first < p.index[0]:          # our closes begin later: the day is the exchange's, the close is said to be of another
            began = [iso(p.index[0]), f"{'It came to the NSE' if came else 'Listed'}. The first close we have is of {stock_words.day(p.index[0])}, {cost}", stock_words.day(first, True)]
        out.append(began)
    text = {"split": "A split", "bonus": "Free shares", "consolidation": "Shares put together", "demerger": "A part became a company of its own", "scheme": "A part became a company of its own", "rights": "New shares offered to the owners"}
    def told(kind: str, factor: float | None) -> str:
        many = changes.shares(factor) if kind in ("split", "bonus") else None
        return text.get(kind, kind) + (f": {stock_words.number(many.denominator)} share{'s' if many.denominator > 1 else ''} became {stock_words.number(many.numerator)}" if many else "")
    for d, kind, factor, status in changed(g, s):
        if kind in OLD_CHANGES and status == "ok" and pd.Timestamp(d) >= p.index[0]:
            factor = own_factor(g, s, p, d, factor) if kind in MEASURED else factor
            two = getattr(g, "same_day", {}).get((s, d), [])             # a split and free shares on one day are two lines, each with its own terms (Bosch)
            two = two if two and factor and abs(two[0][1] * two[1][1] / factor - 1) < .01 else []
            out.append([d, ".<br>".join(told(*k) for k in two or [(kind, factor)]) + (f". {'Together older' if two else 'Older'} prices count \u00d7 {factor:.3f}." if factor and factor == factor else ".")])
    if w["was"]:
        out.append([iso(w["was"][3]), f"A new code: before it {w['was'][0]}" + (f", {w['was'][1]}" if w["was"][1] and w["was"][1] != w["was"][0] else "") + "."])
    out = sorted(out)[-6:]
    bonus = next((n for n in out if text["bonus"] in n[1]), None)          # the exchange's own word for them, once
    if bonus:
        bonus[1] = bonus[1].replace(text["bonus"], text["bonus"] + " (a bonus issue)", 1)
    return [[d, *(on or [stock_words.day(d, True)]), t] for d, t, *on in out]


def renamed(g: Ground, code: str, s: str) -> list | None:
    """[the old code, the old name where it is another one, the last day of the old code] of the last twelve months."""
    from src.loaders import nse_identity
    c = nse_identity.symbol_changes()
    c = c[(c["new"] == code) & (c["old"] != c["new"]) & (c["date"] > g.all.day - NEWS) & (c["date"] <= g.all.day)].sort_values("date")
    if c.empty:
        return None
    old, at = str(c["old"].iloc[-1]), c["date"].iloc[-1]
    b = g.all.shares._names_before
    b = b[(b["code"].isin([code, old])) & (b["date"] > at - pd.Timedelta(days=60)) & (b["date"] <= g.all.day)]["old"]
    name = names.full("", b.iloc[-1]) if len(b) else ""
    return [old, name if name and name != g.all.shares.name(s) else "", iso(at - pd.Timedelta(days=1)), iso(at)]


def sells_below(p: pd.Series, e2: pd.Series, e5: pd.Series) -> pd.Series:
    """Where the rules from January 2027 sell, day by day: 20% under the one-year high, or the lower of the two averages when that is higher."""
    e2, e5 = e2.reindex(p.index), e5.reindex(p.index)
    high = rolling_year(p, FRESH_DAYS).max() * .8
    low = np.minimum(e2, e5)
    return high.where(~(low > high), low)


def meetings(g: Ground, codes: set[str], end: pd.Timestamp | None) -> tuple[str | None, str | None]:
    """(the day the results of the quarter that ended on `end` were told, the day announced for the next ones). The first is the exchange's own hour for that
    quarter; without it the board meeting of the calendar, and only one before the next quarter's end: a later one passed later results."""
    from src.engine import results_calendar
    cal = results_calendar.load()
    c = cal[cal["symbol"].isin(codes) & (cal["results"].astype(int) == 1)]["date"] if cal is not None else pd.Series(dtype="datetime64[ns]")
    if end is None:             # no quarter of it is here: its next day may be announced all the same (Eimco Elecon)
        nxt = c[c > g.all.day]
        return None, iso(nxt.min()) if len(nxt) else None
    t = g.told[g.told["symbol"].isin(codes) & (g.told["quarter"] == end)]["told"]
    was, nxt = c[(c <= g.all.day) & (c > end) & (c <= end + pd.offsets.QuarterEnd(1))], c[c > g.all.day]
    return iso(t.min()) if len(t) else iso(was.min()) if len(was) else None, iso(nxt.min()) if len(nxt) else None


NEW_COMPANY = pd.Timedelta(days=21)


def next_due(newest: pd.Timestamp | None, listed: pd.Timestamp | None, elsewhere: bool | None) -> pd.Timestamp | None:
    """The last day for the results of the quarter after `newest`, the last one it reported. None: nobody knows, or the usual day had passed before it was
    `listed` (then it may have told that quarter in its offer document, and the next one is due later).

    A company just listed has more time for its first results: until the usual day "or within 21 days from the date of its listing, whichever is later".
    SEBI (Listing Obligations and Disclosure Requirements) Regulations, 2015, regulation 33(3)(j), in force since 15 July 2023; the usual days, 45 after a
    quarter and 60 after the year, are clauses (a) and (d). Read on 1 January 2027 in SEBI's own text, amended up to 15 October 2026:
    www.sebi.gov.in/sebi_data/attachdocs/oct-2026/1792664915776.pdf, pages 71 to 73. Go Digit, listed on 23 May 2024, told its year on 11 June, in time: the
    page said "was due by 30 May". The clause is for a public offer: one that was traded on another exchange before (`elsewhere`) has the usual day;
    where nobody knows that (`elsewhere` None) the day is not named while the two differ."""
    due = price_to_profit._due(newest + pd.offsets.QuarterEnd(1)) if newest is not None else None
    if due is None or listed is None or pd.isna(listed):
        return due
    later = max(due, pd.Timestamp(listed) + NEW_COMPANY)
    return None if listed > due or elsewhere is None and later > due else due if elsewhere else later


def told_since(g: Ground, codes: set[str], end: pd.Timestamp | None) -> list | None:
    """[the last quarter the company reported, the day it did] where that is a later one than the last quarter we hold (`end`): FACT told three since."""
    t = g.told[g.told["symbol"].isin(codes) & (g.told["quarter"] > end)] if end is not None else g.told.iloc[:0]
    return None if t.empty else [iso(t["quarter"].max()), iso(t.loc[t["quarter"] == t["quarter"].max(), "told"].min())]


def group_filed(g: Ground, codes: set[str], end: pd.Timestamp) -> bool:
    """Whether the whole group's accounts of a quarter are filed, which ours has of the company alone (Vedanta Power)."""
    t = g.filed
    return t is not None and bool((t["symbol"].isin(codes) & (t["quarter_end"] == end) & t["group"].astype(bool)).any())


UNIT = 20       # sales so many times the company's usual, or so small a part of them, are in another unit: of 9,294 filings four were, each a hundredth


def in_the_usual_unit(its: pd.DataFrame) -> pd.DataFrame:
    """The filings of one company without those typed in another unit: India Motor Parts sent June 2026 with every figure a hundredth, so its sums agree
    and only its other quarters tell (sales of 2.34 crore after 196.69)."""
    usual = its.loc[its["sales"] > 0, "sales"].median()
    return its[~((its["sales"] > 0) & ((its["sales"] > UNIT * usual) | (its["sales"] * UNIT < usual)))]


def newest_filed(g: Ground, codes: set[str], end: pd.Timestamp) -> dict | None:
    """The company's newest quarter in its own filings where our quarters do not have it (`end`: the last of ours): its profit and its sales, and those of the
    same quarter a year before, in \u20b9 crore. Our quarters are written later than the filings, and of some companies not at all (TCI Express). A filing
    that does not say whether its figures are the quarter's or the year's so far (`days`) tells nothing here, nor does one in another unit."""
    if g.filed is None:
        return None
    its = g.filed[g.filed["symbol"].isin(codes)]
    its = in_the_usual_unit(its[its["days"].isna()] if "days" in its else its)
    t = its[its["quarter_end"] > end]
    if t.empty:
        return None
    r = t.sort_values(["quarter_end", "filed"]).iloc[-1]
    b = its[its["quarter_end"] == r["quarter_end"] - pd.DateOffset(years=1)]
    b = b.assign(other=b["group"] != r["group"]).sort_values("other", kind="stable")          # the company alone now, its whole group then (Jai Balaji): said with it
    was = b.iloc[0] if len(b) else None
    return {"e": iso(r["quarter_end"]), "at": str(r["filed"])[:10], "group": bool(r["group"]), "net": float(r["net"]), "sales": float(r["sales"]),
            "then": None if was is None or not was["other"] else "the whole group" if was["group"] else "the company alone", "net0": None if was is None else float(was["net"]), "sales0": None if was is None else float(was["sales"])}


def too_young(g: Ground, s: str) -> list | None:
    """[the list, its closes so far, the day of the close that gives it a place] of a member of one of our lists without enough closes for a place."""
    k = next((k for k, y in g.have.items() if s in y.prices.columns), None)
    found = [w for w in screener.wait({k: g.have[k]}, g.of, g.px[[s]]) if w[0] == s] if k and s not in g.of else []
    return [SHORT[k], *found[0][1:]] if found else None


def told_of(g: Ground, s: str, p: pd.Series) -> list[list]:
    """The last eight results with the hour they became known: [quarter "2026-09", "2026-10-29 14:42", the session that answered, the change of the
    close in it, %], oldest first. A session the share did not trade in, or one after a week without a close, is left out."""
    t = g.told[g.told["symbol"] == s]
    t = t[t["hour"]] if "hour" in t else t          # of a day without its hour nobody knows which session answered it
    if t.empty or not len(p):
        return []
    days = pd.DatetimeIndex(g.all.sessions)
    days, daily = days[days <= g.all.day], p[daily_from(p):]
    move, gap = (daily.pct_change() * 100), daily.index.to_series().diff().dt.days
    on = results_told.answered(t["told"], days)
    return [[f"{q:%Y-%m}", f"{at:%Y-%m-%d %H:%M}", iso(d), num(move[d], 4)] for q, at, d in zip(t["quarter"], t["told"], on)
            if d == d and d in move.index and move[d] == move[d] and gap[d] <= 7][-8:]


def next_check(day: pd.Timestamp) -> tuple[pd.Timestamp, pd.Timestamp | None]:
    """(the next check, the day the lists made at the check of `day` are bought): the second only when the check was made at these very closes."""
    from src.engine.rebalance_calendar import next_rebalance
    check, fill = (pd.Timestamp(d) for d in next_rebalance(day))
    if check != day:
        return check, None
    return pd.Timestamp(next_rebalance(fill + pd.Timedelta(days=1))[0]), fill


def first_check(day: pd.Timestamp, more: int) -> pd.Timestamp:
    """The first check a share can pass that still needs `more` sessions."""
    from src.engine.rebalance_calendar import next_rebalance
    d = day
    for _ in range(max(1, more)):
        d = screener.next_session(d)
    return pd.Timestamp(next_rebalance(d)[0])


def _weeks(g: Ground, k: str) -> dict:
    long = next(n for n, v in SHORT.items() if v == k)
    if k not in g.weeks:
        try:
            g.weeks[k] = stock_past.weekly(g.have[long])
        except Exception:  # noqa: BLE001 - the picture of the weeks is left out, the page stands
            logger.exception("New look: the weekly places of the %s list could not be counted.", long)
            _amiss()
            g.weeks[k] = {"days": [], "of": [], "place": {}}
    return g.weeks[k]


def priced(g: Ground, s: str, p: pd.Series) -> Ground:
    """The ground with this share's own close, where it is on none of our lists: the count of its times of a profit said "no price" of it (India Glycols)."""
    if not len(p) or p.index[-1] != g.all.day or s in g.inputs.price.index:
        return g
    return replace(g, inputs=replace(g.inputs, price=pd.concat([g.inputs.price, pd.Series({s: float(p.iloc[-1])})])))


def page(g: Ground, typed: str) -> dict:        # noqa: C901, PLR0912, PLR0915 - the page from top to bottom
    """Everything the page of one share reads: what is drawn (DATA), its sentences (W) and the small tables, under one name, `co`."""
    from src.loaders.nse_classification import fetch_sector_map
    w = which(g, typed)
    s, sh, day = w["s"], g.all.shares, g.all.day
    base = {"as_of": iso(day), "due": dashboard.calendar(day), "co": s, "typed": w.get("typed", s), "kind": w["kind"], "code": w["code"], "rn": {**rule_numbers.rule_figures(day), "drawn": past_prices.DRAWN}}
    if w["kind"] == "two":
        t = next(t for t in g.all.names["two"] if t["typed"] == s)
        return base | {"two": [t["name"], stock_words.day(t["date"], True), [[c, sh.name(c), g.all.names and lab] for c, lab in zip(t["into"], t.get("lab") or t["into"])]]}
    if w["kind"] == "unknown":
        return base
    p = closes_of(g, s)
    g = priced(g, s, p)
    w["was"] = renamed(g, w["code"], s)
    pr = price(g, s, p) if len(p) else None
    sec = names.sector_or_none(g.sector.get(s) or fetch_sector_map().get(s))
    ranked = w["kind"] == "ranked"
    first = sh.nse["first"].get(s) if s in sh.nse.index else None
    whole = bool(len(p)) and first is not None and pd.notna(first) and abs((p.index[0] - first).days) <= 12
    if pr and s not in g.highs:         # on none of our lists: the Screener has no answer for it, its first day of trading has
        pr["ever"] = None if whole else pr["from"][:7]
    new = whole and len(p) < 250
    at = place(g, s) if ranked else {"lists": [], "sec": [sec, None, None, None], "fails": [], "value": None}
    check, fill = next_check(day)
    out = outgrown(g, s, fill is not None)
    held = [x for x in at["lists"] if x["held"]] + out
    q, y, about = quarters_of(g, s)
    c = company.of(g.companies, [s, w["code"]], day)
    # what its business is: said by its quarters; without any (254 of 1,538 companies on 1 January 2027), by its yearly accounts and the exchange's list
    own = about["own"] or own_business(g, s, c["years"]["sales_label"].iloc[-1] if c and len(c["years"]) else "")
    if not q and c and len(c["years"]):
        about |= {"own": own, "lender": own is not None, "group": str(c["years"]["basis"].iloc[-1]).startswith("consol")}
    trade = company.trade(own, g.fine.get("NSE_Basic_Industry", {}).get(s), company.handles(s, g.quarters[g.quarters["symbol"] == s].tail(4)))
    count = g.inputs.counts.get(s)
    y = _of_todays_shares(_own_years(g, s, y, about, c, trade), at["value"] / float(p.iloc[-1]) if at["value"] and len(p) else count[-1][1] if count else None)
    many = _owners_of(g, s, c["owners"]) if c and c["owners"] else None
    e = shares.earned([s], g.quarters, g.end, g.inputs, {s} if sec == "Finance" else set())[s] if q else None
    if e:
        e.pop("exact")
        e["lender"] = about["lender"]
    now = None if not e else e["times"] if about["lender"] or e["times_kind"] else e["timesx"]
    exact = price_to_profit.table([s], g.inputs).loc[s] if q else None
    if now is not None:
        now = float(exact["filed"] if about["lender"] or e["times_kind"] else exact["without"])
    paid_ = compare(g, s, p, q, now, about["lender"] or bool(e and e["times_kind"])) if q else {}
    d: dict[str, Any] = {"d0": iso(p.index[0]) if len(p) else None, "px": [], "per": [], "bars": [], "week": [], "stuck": [], "cash": [], "own": [], "rd": [], "mv": [], "parts": None,
                         "q": as_filed(q), "y": as_filed(y), "tr": [], "times": [], "five": [], "other": [], "of": None, "place": None, "score": None, "sec": at["sec"], "cap": at["value"] if g.worth is not None else None, **{k: about[k] for k in ("group", "row")},
                         "mid": g.middle.get(sec), "limited": None, "hi": None, "ath": None, "first": None, "use": [None, None]}
    MONEY = []
    if c and c["money"] and trade is None:
        m = c["money"]
        d["cash"], d["window"] = m["each"], [m["n"], stock_words.period(m)]
        MONEY = [["Came in from the business", num(m["came"], 0)], *([["Into buildings and machines", num(m["spent"], 0)]] if m["spent"] is not None else []),
                 *([["Lenders and new shares brought", num(m["brought"], 0)]] if m["show_brought"] and m["spent"] is not None else [])]
    if c and c["owners"]:
        d["own"], d["counted"] = company.counts(c["owners"], many), many is not None
    if len(p):
        d |= _drawn(g, s, p, pr, bool(held), at, sec, whole)
        if len(p) < FEW:                # two or three closes are no line yet
            d["px"] = []
        d["tr"], d["use"] = usual_months(g, s, new)
        d["rd"] = told_of(g, s, p)
        hours = {r[0]: r[1] for r in d["rd"]}
        for r in d["q"]:
            r["a"] = hours.get(r["e"][:7], "")[:10] or None
        if now is not None and not any(r.get("odd") or (r["asfiled"] and not about["lender"]) for r in q[-9:]) and paid_.get("why") != "owners" and paid_.get("t"):
            d["times"] = times_by_day(g, p, q, now, {s, w["code"]})
    if ranked:
        _placed(g, s, at, d)
    day_end = pd.Timestamp(q[-1]["e"]) if q else None
    rep, nxt = meetings(g, {s, w["code"]}, day_end)
    last_ = day_end if day_end is not None else g.end - pd.Timedelta(days=100)         # without any quarter here, what it reported of late
    later, filed = told_since(g, {s, w["code"]}, last_), newest_filed(g, {s, w["code"]}, last_)
    if filed and later and later[0] == filed["e"]:       # one quarter, one day: the day it was told, not the day our file of it came (CEINSYS: 12 November, not 8 December)
        filed["at"] = later[1]
    if filed and (later is None or filed["e"] > later[0]):          # of what it announced and what it filed, the later quarter (Rajratan: June told, September filed)
        later = [filed["e"], filed["at"]]
    newest = pd.Timestamp(later[0]) if later else day_end
    older = first is not None and pd.notna(first) and len(p) > 0 and not whole and p.index[0] < first
    due = next_due(newest, first, older or (None if pr and whole and s not in g.highs else pr is not None and stock_words.came_over(whole, pr)))
    young = None if ranked or w["kind"] == "gone" else too_young(g, s)
    ty = {k: y_ for k, y_ in g.have.items()}
    for x in at["lists"]:
        _at_check(ty[next(n for n, v in SHORT.items() if v == x["k"])], s, x, fill is not None)
    year = e and g.paid is not None and ranked
    limited = s in sh.nse.index and sh.nse["series"].get(s) in everybody.listed.FOR_DELIVERY
    now_ = g.limits.shares.get(s) or {}
    if limited and now_.get("series") in price_limits.DELIVERY and now_.get("delivery_since"):
        d["limited"], limited = now_["delivery_since"], False           # the page writes the sentence, with its day
    stuck = _stuck(g, s, p)
    if stuck:                       # the page draws the number of its shares where the times paid would stand: a stuck price says little
        d["shares"] = [[f"{e_:%b %Y}", round(n, 2)] for e_, n in share_counts.by_quarter(g.inputs.counts.get(s), day, g.inputs.steps.get(s, ()))]
    d["stuck"] = [iso(x) for x in g.limits.days(s, "L", True) if len(p) and x >= p.index[0]]
    ago = p[:day - pd.DateOffset(years=1) + pd.Timedelta(days=30)] if len(p) else p
    stands = None
    if len(p) and p.index[0] < day - pd.DateOffset(years=1) - pd.Timedelta(days=7):
        stands = [(day + pd.Timedelta(days=k), (float(p.iloc[-1]) / float(ago[:day + pd.Timedelta(days=k) - pd.DateOffset(years=1)].iloc[-1]) - 1) * 100) for k in (14, 28)]
    # whether it had no price on the last session a year ago: its year then begins earlier than the market's on every other page (Reliance Infrastructure)
    year_ago = pd.DatetimeIndex(g.all.sessions)
    year_ago = year_ago[year_ago <= day - pd.DateOffset(years=1)][-1:]
    missed = bool(len(year_ago)) and len(p) > 0 and p.index[0] <= year_ago[0] and year_ago[0] not in p.index
    done = [r for r in changed(g, s) if r[1] in OLD_CHANGES and r[3] == "ok" and pd.Timestamp(r[0]) > day - pd.DateOffset(years=1)]
    since = max(day - pd.DateOffset(years=1), p.index[0]) if len(p) else day
    size = at.get("size")
    levels = [v for c in ("NSE_Basic_Industry", "NSE_Industry") if (v := g.fine.get(c, {}).get(s))]
    f = stock_words.SimpleNamespace(
        name=_called(g, s, w["code"]), full=sh.name(s), who=w, day=iso(day), on=bool(held), left=out, sold=g.sold.get(s, []), unread=[k for k in everybody.OWN_SHARES if k not in g.have], amiss=[v for k, v in SHORT.items() if k not in g.have], new=bool(new and len(p) < FRESH_DAYS), whole_life=whole, price=pr, lists=at["lists"], sector=sec,
        d=d, pay=dividends(g, s, p) if year or (ranked and len(p)) else None, earn=e, paid=paid_, each=exact["each"] if exact is not None and isinstance(exact.get("each"), dict) else {}, check=check, fill=fill, decided=fill is not None, rn=rule_numbers.rule_figures(day), fails=at["fails"], hundred=hundred(q, about["lender"]),
        field=levels[0] if levels else None, was=w["was"], studies=g.studies, still=g.studies.get("still"), keeps=g.keeps, main=len(g.have["total_market"].ranking), limited=bool(limited), stuck=stuck, stands=stands, at_limit=_at_limit(g, w["code"], p) if len(p) else None,
        company=c, trade=trade, hours=len(g.told) > 0, state=g.fine.get("NSE_Basic_Industry", {}).get(s) == "Public Sector Bank", whose=g.whose.get(w["code"]) or g.whose.get(s), stored=g.companies is not None, many=many, parted=[at for at, _ in _parted(g, s)],
        first_check=first_check(day, FRESH_DAYS - len(p)) if len(p) < FRESH_DAYS else None, reported=rep, next_result=nxt, asked=g.asked, no_limits=not g.limits.known, worth_on=(g.worth or {}).get(s), splits_to=g.splits_to, ahead=g.ahead.get(w["code"], []), due=due, later=later, filed=filed if filed and later[0] == filed["e"] else None, missed=missed, group_too=bool(q) and not about["group"] and group_filed(g, {s, w["code"]}, day_end),
        anew=counted_anew(g, s, day, q),
        traded=int(g.rupees[s].tail(shares.LATELY).notna().sum()) if s in g.rupees.columns else None,
        missing=int(len(g.all.sessions[g.all.sessions >= since].difference(p.index))) if len(p) else 0, taken=" and ".join(TAKEN.get(r[1], "a change of its shares") + " of " + stock_words.month(r[0]) for r in done[-3:]) or ("" if g.inputs.unknown is None and not g.unsplit else None), unlisted=s not in g.all.printed.columns,
        notes=notes_of(g, s, w, p, whole, pd.Timestamp(first) if whole else None, stock_words.came_over(whole, pr)) if len(p) else [], young=young, traded_since=first if first is not None and pd.notna(first) and len(p) and first < p.index[0] else None,
        codes=[w["code"], sec, {"Outside the 750": "smaller companies" if any(x["k"] == "small" for x in at["lists"]) else "Nifty 1000"}.get(size, stock_words.SIZE.get(size) or (f"Nifty {size}" if size and not size.startswith("Nifty") else size)) if ranked else
               {"gone": "no longer listed"}.get(w["kind"], "no place yet, too young" if young else "on none of our lists" if g.have.keys() >= set(everybody.OWN_SHARES) else "a list of ours is not here"), *([f"until {stock_words.day(w['was'][2])} {w['was'][0]}"] if w["was"] else [])])
    words, rules = stock_words.words(f)
    third = g.studies.get("twice") if at["lists"] and at["lists"][0]["k"] == "tm" else None
    lists = {x["k"]: [x["pass"], x["of"]] for x in at["lists"]}
    mid = round(d["mid"]) if about["lender"] is False and d["mid"] else None
    return base | {
        "DATA": {s: d}, "W": {s: words}, "HUNDRED": {s: f.hundred} if f.hundred else {}, "PAID": {s: paid_} if paid_.get("t") else {}, "MONEY": {s: MONEY} if MONEY else {},
        "MIDDLE": {s: [stock_words.middle_of(sec, "company"), mid, ""]} if mid else {}, "RULES": {s: rules},
        "META": {"check": iso(check), "checks": stock_words.day(check), "ttm": stock_words.month(q[-1]["e"]) if q else None, "lists": lists, "main": at["lists"][0]["k"] if at["lists"] else None, "plan": held[0]["k"] if held else None, "twice": third, "since": g.studies.get("since"),
                 "new_rules": bool(day >= pd.Timestamp(rule_numbers.LATER_SIGNAL)), "limited": bool(limited)}}


def _stuck(g: Ground, s: str, p: pd.Series) -> dict | None:
    """Of a share that stood at its lowest allowed price all of the last day: since when, what changed hands, and what a usual day before that was."""
    n = g.limits.run(s, "L", True) if len(p) and p.index[-1] == g.all.day else 0
    if not n:
        return None
    since = pd.DatetimeIndex(g.all.sessions)
    since = since[since <= g.all.day][-n]
    v = g.rupees[s].dropna() if s in g.rupees.columns else pd.Series(dtype=float, index=pd.DatetimeIndex([]))
    before = v[:since - pd.Timedelta(days=1)].tail(shares.LATELY)
    study = price_limits.study()
    return {"since": iso(since), "days": n, "traded": shown(v.get(g.all.day), 2), "usual": shown(before.median(), 2) if len(before) >= 15 else None, "free": study.get("one_price")}


AT_LIMIT = 10                           # so many sessions back a close at a price limit is told


def _at_limit(g: Ground, code: str, p: pd.Series) -> dict:
    """The closes at a price limit of its last ten sessions: {"L": [[day, one price all day]], "H": the same at the highest, "of": how many sessions,
    "run": the last of each side running, "now": "L", "H", "" (at neither) or None while nobody knows it of the last day}. Of a day whose own list is not here yet its close
    and the limit the exchange named the evening before tell it (price_limits.by_close); whether it had one price all day is then not known (None). A
    limit named on an earlier evening tells nothing of it (S430)."""
    x, days = g.limits, pd.DatetimeIndex(g.all.sessions)
    days = days[days <= g.all.day]
    last = days[-AT_LIMIT:].intersection(p.index)
    e = x.of(code)
    e = e[e["date"].isin(last)].drop_duplicates("date", keep="last").sort_values("date")
    out = {side: [[iso(r.date), int(r.all_day)] for r in e[e["side"] == side].itertuples()] for side in ("L", "H")}
    now = None
    if len(p) > 1 and p.index[-1] == g.all.day:
        if x.known:
            now = (x.on(code, g.all.day) or ("", 0))[0]
        elif x.limits_of is not None and x.limits_of == x.as_of == days[-2] == p.index[-2] and code in x.shares:
            now = price_limits.by_close(float(p.iloc[-2]), float(p.iloc[-1]), x.shares[code]["band"])
            if now:
                out[now].append([iso(g.all.day), None])
    at = [iso(d) for d in last]
    whole = lambda a: len(a) > 2 and [d for d, _ in a] == at[at.index(a[0][0]):at.index(a[0][0]) + len(a)]  # noqa: E731
    return out | {"of": len(last), "run": {k: whole(out[k]) for k in ("L", "H")}, "now": now}


def _called(g: Ground, s: str, code: str) -> str:
    """The share's short name; its full one where the short one is only its code."""
    short, full = g.short.get(s) or g.all.shares.name(s), g.all.shares.name(s)
    return full if short.upper() in (s, code) and len(full) <= 40 and full.split()[0].lower() != short.lower() else short


def _drawn(g: Ground, s: str, p: pd.Series, pr: dict, on: bool, at: dict, sec: str, whole: bool) -> dict:
    """The line of the picture, the periods it has, and the share beside its sector and the market."""
    last, index = p.index[-1], g.all.index
    end = everybody.market_at(index, last)
    out = {"px": pr["px"], "first": pr["first"], "ath": None if pr["ever"] == "day" else [*pr["top"], pr["ever"]], "hi": pr["hi"] or pr["top"], "e200": pr["e200"], "e50": pr["e50"], "c0": num(p.iloc[0], 2), "ch": shown((p.iloc[-1] / p.iloc[0] - 1) * 100, 2),
           "ordinary": [pr["ordinary"], pr["move"], pr["larger"]] if pr["ordinary"] else None}
    m0 = index.asof(p.index[0])
    out["mk"] = shown((end / m0 - 1) * 100, 2) if m0 == m0 and end == end else None
    if on:
        line, days = sells_below(p, *lines_of(g, s, p)), [p.index[0] + pd.Timedelta(days=r[0]) for r in pr["px"]]
        out["px"] = [[*r, num(line.get(d), 2)] for r, d in zip(pr["px"], days)]
    if p.index[0] < index.index[0] - pd.Timedelta(days=30) and len(g.broad):
        out["n5"] = [num(g.broad.get(p.index[0] + pd.Timedelta(days=r[0])), 1) for r in pr["px"]]
    if s in g.by_week:
        out["tw"] = g.by_week[s]
    k = at["lists"][0]["k"] if at["lists"] else None
    long = next((n for n, v in SHORT.items() if v == k), "total_market")
    t, moved = g.of.get(s) if k else None, g.moved[long] if long in g.have else {}
    per = []
    for i, m in enumerate(MONTHS):
        a = p[:last - pd.DateOffset(months=m)]
        if a.empty or (last - pd.DateOffset(months=m) - a.index[-1]).days > 10:
            continue
        a, mine = a.index[-1], at["per"][i] if t else None
        if t and mine[1] is None:
            continue
        mk = index.asof(a)
        ch = float(t[f"{m}M Return"]) * 100 if t else (float(p.iloc[-1]) / float(p[a]) - 1) * 100
        n = float(end / mk - 1) * 100 if mk == mk and end == end else None
        mids = moved.get(m)
        deep = shown(t[f"Max DD {m}M"], 2) if t else shown(drawdown(p[a:]).min() * 100, 2)
        per.append([m, iso(a), shown(ch, 3), shown(n, 3), None if n is None else shown(ch - n, 2), mine[4] if t else None, mine[5] if t else None, deep, *(mids["all"] if t and mids else [None, None, None])])
    out["per"] = per
    out["first_day"] = bool(moved.get(12, {}).get("first"))
    by = {r[0]: r for r in per}
    out["bars"] = [[name, by[m][1], by[m][2], (moved.get(m) or {"sec": {}})["sec"].get(sec), by[m][3]] for m, name in SPANS if m in by]
    return out


def _placed(g: Ground, s: str, at: dict, d: dict) -> None:
    x = at["lists"][0]
    name = {"tm": "the Nifty Total Market", "n1000": "the Nifty 1000", "small": "the smaller companies", "n500": "the Nifty 500"}
    d |= {"of": x["of"], "place": x["place"], "score": x["score"], "five": [*x["ago"], x["place"]], "other": [[name[o["k"]], o["place"], o["of"]] for o in at["lists"][1:]], "pass": x["pass"], "ranked": x["ranked"], "list": x["k"]}
    w = _weeks(g, x["k"])
    row = w["place"].get(s)
    if row:
        if begun := stock_past.since(w, s, g.have[next(n for n, v in SHORT.items() if v == x["k"])]):
            d["begun"] = begun
        d["week"] = [[a, v if v > 0 else None, n, "" if v > 0 else stock_past.WHY[-v - 1]] for a, v, n in zip(w["days"], row, w["of"])]
        if d["week"] and d["week"][-1][0] == iso(g.all.day):           # today's place is the list's own
            d["week"][-1][1:3] = [x["among"], x["ranked"]]
        while d["week"] and d["week"][0][3] in (stock_past.WHY[0], stock_past.WHY[1]) and len(d["week"]) > 2:      # before it stood in the list
            d["week"].pop(0)


def _at_check(y: systems.System, s: str, x: dict, decided: bool) -> None:
    """The prices of the rules for this share, and what the plan of the check made at these closes does with it."""
    t = y.ranking.set_index("Symbol").loc[s]
    c, high = float(t["CMP"]), pd.to_numeric(t.get("52W High"), errors="coerce")
    e5, e2 = ((c / (1 + float(t[k]) / 100)) if pd.notna(t.get(k)) else None for k in ("% 50 EMA", "% 200 EMA"))
    x["at"] = {"high": shown(y.rules.high_pct * high, 2) if high == high else None, "averages": shown(min(v for v in (e5, e2) if v), 2) if e5 or e2 else None, "e50": shown(e5, 2), "e200": shown(e2, 2)}
    x["buffer"], x["plan"] = int(y.rules.buffer_n), _planned(y, s) if decided else None


def _planned(y: systems.System, s: str) -> str | None:
    """What the plan of the check made at these closes does with the share."""
    try:
        return "sell" if s in set(y.plan.sells) else "buy" if s in set(y.plan.buys) else None
    except Exception:  # noqa: BLE001 - the sentence then speaks of the next check only
        logger.exception("New look: the plan of the %s list could not be read for the stock page.", y.system)
        _amiss()
        return None


# ── kept for the day ──────────────────────────────────────────────────────────

FILES = tuple(dict.fromkeys((*screener.FILES, "results_calendar.csv", "results_calendar_meta.json", "nse_indices_history.parquet",
                                                   "reference/nse/corporate_actions_recent.json", "at_limit_study.json", "results_told.csv", "results_days.csv", company.FILE, owner_kinds.FILE)))
FEW = 5                                 # so many closes make a line
HELD = 60                               # shares whose figures stay in memory
_LOCK = code_reload.PERSISTENT.setdefault("newlook_locks", {}).setdefault("stock", threading.Lock())       # one ground is made at a time; the memory outlives an update, so the lock does
_MADE = code_reload.PERSISTENT.setdefault("newlook_locks", {}).setdefault("stock made", threading.Lock())  # the ground and the pages made of it change together


def _version() -> str:
    return version.of("stock", FILES)


def _memory() -> dict:
    """The ground of the day and the shares asked for, in memory: {"key", "ground", "made"}. Another key, or other code, begins anew."""
    return code_reload.PERSISTENT.setdefault("newlook_stock", {"key": None, "ground": None, "made": OrderedDict()})


def _key() -> str:
    return disk_memo.digest(_version(), keeping.form())


def _asked() -> str:
    import streamlit as st
    from streamlit.runtime.scriptrunner import get_script_run_ctx
    if st.runtime.exists() and get_script_run_ctx(suppress_warning=True) is None:       # counted ahead (lib/ahead.py): no reader and no address
        return ""
    return str(st.query_params.get("stock", "") or "").strip().upper()


def _make(m: dict, code: str) -> dict:
    """Under a lock of its own: who reads the last ground does not wait for the making of the next one, which holds `_LOCK` for half a minute."""
    with _MADE:
        g, made = m["ground"], m["made"]
        if code not in made:
            made[code] = page(g, code)
            while len(made) > HELD:
                made.popitem(last=False)
        made.move_to_end(code)
        return made[code]


def kept() -> tuple[dict, bool] | None:
    """The share's figures before app.py has loaded anything: at once for every share while the ground of what the site holds is in memory, or
    when the nightly job made its pages of exactly what the site holds (lib/night.py). Else its page of the evening before, by the same code."""
    m, key = _memory(), _key()
    if _stands(m, key):
        with _LOCK:
            return _make(m, _asked() or largest(m["ground"])), True
    for ask in (False, True):           # R2 is asked at once only when there is nothing to show meanwhile
        data = _by_night(m, key, ask)
        old = _of_before(m) if data is None else None
        if data is not None or old is not None:
            return (data, True) if old is None else (old, False)
    return None


def newer() -> str:
    """As lib/kept.py's Kept.newer."""
    m, key = _memory(), _key()
    waits = night.coming("stock", key)
    if _by_night(m, key, hold=not waits) is not None:
        return keeping.HERE
    return keeping.COMING if waits or night.coming("stock", key) else ""


def _of_before(m: dict) -> dict | None:
    data = night.last_share(keeping.code(), _asked())
    g = m["ground"]
    if data is None and g is not None and m.get("form") == keeping.form():      # as lib/kept.py: the code of the new pages is the same, whatever else changed
        try:
            data = _make(m, _asked() or largest(g))
        except Exception:  # noqa: BLE001 - only the head start is lost
            logger.info("New look: the last figures of a share could not be shown.", exc_info=True)
    return data


def _by_night(m: dict, key: str, ask: bool = True, hold: bool = True) -> dict | None:
    data = night.share(key, _asked(), ask, hold)
    if data is not None:
        metrics.note("newlook_stock", "of the night")
    if data is not None and m["ground"] is not None and _LOCK.acquire(blocking=False):      # an earlier evening's: some 250 MB nobody needs now
        try:
            with _MADE:
                m.update(key=None, ground=None, made=OrderedDict())
        finally:
            _LOCK.release()
    return data


def largest(g: Ground) -> str:
    """The share a bare address shows: the first of the list, as today's page does."""
    return str(g.have["total_market"].ranking.sort_values("Rank")["Symbol"].iloc[0])


def codes(g: Ground) -> list[str]:
    """Every code this page has something to say of: today's, former ones, those of companies that left (`which`)."""
    sh = g.all.shares
    return sorted({*g.of, *sh.new_code, *sh.new_code.values(), *sh.old_codes, *(t["typed"] for t in g.all.names.get("two", [])), *sh.others,
                   *(r[0] for r in sh.gone({})), *g.all.beside.columns, *g.all.printed.columns})


def _amiss() -> None:
    """Something of the ground could not be read for a share: the whole ground is made again, in five minutes the first time."""
    once.amiss()
    m = _memory()
    if m.get("until", float("inf")) == float("inf"):
        m["until"] = time.monotonic() + keeping.stand_for("newlook_stock")


def _stands(m: dict, key: str) -> bool:
    """Whether the ground held is that of `key`, and not one made while something could not be read, whose time is over (lib/kept.py)."""
    return m["ground"] is not None and m["key"] == key and time.monotonic() < m.get("until", float("inf"))


def figures(site: Any) -> dict:
    """The asked share's figures of what the site holds now. A reader who has nothing yet sees the page without its three sentences on the past of all
    shares (`_studies`, six of its twenty seconds) under the line that the rest is on its way, and then the whole, as on the pages of lib/kept.py."""
    m, key, code, show, early = _memory(), _key(), _asked(), getattr(site, "show", None), []
    work = None
    _LOCK.acquire()                     # two readers at once wait for one ground, they do not make two
    try:
        if _stands(m, key):
            return _make(m, code or largest(m["ground"]))
        data = _by_night(m, key)
        if data is not None:
            return data
        # in a thread of its own, which keeps the ground also when this reader has left, and only then lets the next one in
        work = keeping.Apart(lambda: _first_share(site, m, key, code, None if show is None else early), _LOCK.release)
    finally:
        if work is None:
            _LOCK.release()
    while show is not None and not work.done(.25):
        if early:
            show(early[0])
            show = None
    return work.result()


def _first_share(site: Any, m: dict, key: str, code: str, early: list[dict] | None) -> dict:
    with compute_gate.turn("New look: the ground of the stock page"):
        with once.together():           # let go of before the studies, which need the most memory
            g = ground(site)
            if early is not None:
                try:
                    early.append(page(g, code or largest(g)))
                except Exception:  # noqa: BLE001 - this share's page fails; the ground stands, and the next one's may not
                    logger.exception("New look: the stock page could not be shown before its studies.")
            whole = once.whole()
        with once.together():
            g.studies = _studies(g)
            whole = whole and once.whole()
        with _MADE:
            m.update(key=key, form=keeping.form(), ground=g, made=OrderedDict(), until=float("inf") if whole else time.monotonic() + keeping.stand_for("newlook_stock"))
        metrics.note("newlook_stock", "made here")
        logger.info("New look: the ground of the stock page is read.")
        return _make(m, code or largest(g))


def _studies(g: Ground) -> dict:
    from src.newlook.lib import usual_counts
    try:
        out = dict(stock_past.studies())
        usual = usual_counts.asked(g.have["total_market"])
        if usual:
            out["still"] = [usual["still"][usual_counts.AFTER.index(m)] for m in (1, 12)]
        return out
    except Exception:  # noqa: BLE001 - three sentences less
        logger.exception("New look: the studies of the stock page could not be read.")
        once.amiss()
        return {}
