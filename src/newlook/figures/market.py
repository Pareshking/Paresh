"""Market's figures: how the index stands, who bought and who sold, the shares inside it, and what past years say.

The market is the Nifty Total Market; what needs more years is the Nifty 500, and the page names it. The index alone is counted in
lib/index_past.py, its shares in lib/share_past.py, what stands on the Dashboard too in lib/market_figures.py, so that two pages never show two
figures for one thing. A reading of the last day that has not come is left at the day before: every part carries the day it is of (`to`), and
the page says so. What the site does not hold is None and stands in NOT_HELD.
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.core import disk_memo
from src.core.logger import logger
from src.engine.metrics import drawdown
from src.newlook.lib import beside_shares
from src.newlook.lib import book_figures as bf
from src.newlook.lib import index_past as ip
from src.newlook.lib import market_figures as mf
from src.newlook.lib import earned, names, past_prices, profits, signs, systems, version
from src.newlook.lib import share_past as sp
from src.newlook.lib.book_figures import iso, number, to_show
from src.newlook.lib.kept import Kept

MARKET, BROAD = "nifty_total_market", "nifty_500"
SIZES = (("Nifty 50", "nifty_50"), ("Next 50", "nifty_next_50"), ("150 middle-sized", "nifty_midcap_150"), ("250 small", "nifty_smallcap_250"),
         ("250 micro", "nifty_microcap_250"))
# What the page needs and the site's server does not hold: the file, its size, who would write it.
NOT_HELD = ()              # S389: whether the strongest shares inside each size led is counted by the monthly job (scripts/build_strong_by_size.py)
NSE = {"150 middle-sized": "Midcap 150", "250 small": "Smallcap 250", "250 micro": "Microcap 250"}
FILES = ("nse_indices_history.parquet", "nse_indices_recent.csv", "breadth_history.csv", "momentum_health.csv", "nsdl_fpi_daily.csv", "nse_dii.csv",
         "results_calendar.csv", "results_calendar_meta.json", "membership_history.json", "former_member_prices.parquet", "nse_market_caps.csv", "reference/screener_quarters.csv", "reference/nse_result_parts.csv", "reference/results_restated.csv",
         "reference/nse_classification.csv", "reference/nse/holidays.csv", "gold.csv", "fear_bonds_cash.csv", "at_limit_study.json", "strong_by_size.csv", "momentum_health_750.csv",
         "qualified_now.json", "reference/nse/index_weights.csv", "reference/nse/index_total_return.csv")
CALENDAR_OLD = 5            # days the calendar of results may be behind
STUDY_OLD = 45              # days the weekly count of stuck shares may be behind
PE_SINCE = pd.Timestamp("2021-04-01")       # from here NSE counts the profits of whole groups; before, of the parent companies alone
# The index and the kind of company that speak for a sector whose own index is younger or wider; the others use NSE's index of their name.
NARROWER = {"Healthcare": ("nifty_pharma", "Pharmaceuticals & Biotechnology", "medicine", "Nifty Pharma")}


def _version() -> str:
    return version.of("market", FILES)


KEPT = Kept("market", _version)
kept = KEPT.ready


def figures(site: Any) -> dict:
    return KEPT.figures(lambda: make(site))


# ── parts ─────────────────────────────────────────────────────────────────────

def until(s: pd.Series | None, day: pd.Timestamp) -> pd.Series:
    return pd.Series(dtype=float, index=pd.DatetimeIndex([])) if s is None else s.dropna().sort_index()[:day]


def at(s: pd.Series, day: pd.Timestamp | None, digits: int = 1) -> float | None:
    v = s[:day] if day is not None else s.iloc[:0]
    return to_show(v.iloc[-1], digits) if len(v) else None


def big_day(s: pd.Series, day: pd.Timestamp, limit: float = 3, gap: int = 365) -> dict | None:
    """The move of `day` when it is `limit` percent or more and no day of the year before moved as far the same way (16 days from 2015 to
    2026); `since`: the last day that did, None when none did since the closes begin. Such a day is the page's headline (S422)."""
    move = (s / s.shift(1) - 1).dropna() * 100
    if not len(move) or move.index[-1] != day or abs(move.iloc[-1]) < limit:
        return None
    now = move.iloc[-1]
    before = move.iloc[:-1]
    as_far = before[before <= now] if now < 0 else before[before >= now]
    since = as_far.index[-1] if len(as_far) else None
    if since is not None and (day - since).days < gap or since is None and (day - s.index[0]).days < gap:
        return None
    return {"pct": number(now), "since": iso(since), "begins": s.index[0].year}


def year_on_year(s: pd.Series, day: pd.Timestamp | None) -> float | None:
    if day is None or not len(s[:day - pd.DateOffset(years=1)]):
        return None
    return number((s[:day].iloc[-1] / s[:day - pd.DateOffset(years=1)].iloc[-1] - 1) * 100)


def foreign(nsdl: pd.DataFrame | None, dii: pd.DataFrame | None, sessions: pd.DatetimeIndex, since: str) -> dict | None:
    """Who bought and who sold, ₹ crore. Foreign investors by trading day (market_figures.by_trading_day), Indian institutions by NSE's months;
    of the running month what its days say. `since`: the month after the record."""
    if nsdl is None or dii is None:
        return None
    f = mf.by_trading_day(nsdl, sessions).set_index("day")[["equity_net", "exchange_net", "primary_net"]]
    f = f[f.index.notna()]
    m = f.groupby(f.index.to_period("M")).sum()
    own = dii[dii["kind"] == "month"]
    own = pd.Series(own["net"].to_numpy(float), index=pd.PeriodIndex(own["period"], freq="M")).sort_index()
    days = dii[dii["kind"] == "day"]
    days = pd.Series(days["net"].to_numpy(float), index=pd.to_datetime(days["period"])).sort_index()[:sessions[-1]]
    whole = [p for p in m.index if p in own.index]                  # months both have
    if not whole:
        return None
    now, last = m.index[-1], whole[-1]
    total = lambda s, ps: to_show(float(s.reindex(ps).sum()), 0)  # noqa: E731
    row = lambda ps: {"foreign": total(m["equity_net"], ps), "exchange": total(m["exchange_net"], ps), "new": total(m["primary_net"], ps), "indian": total(own, ps)}  # noqa: E731
    twelve = [p for p in whole if p > last - 12]
    young = days[days.index.to_period("M") == now]
    first = pd.Period(since, "M")
    trade = f["equity_net"].groupby(level=0).sum()
    twenty = lambda d: to_show(trade[trade.index.isin(sessions[sessions <= d][-21:])].sum(), 0)  # noqa: E731
    months = [p for p in m.index if p >= first]
    before = m["equity_net"][:last - 1]
    top = m["equity_net"].drop(index=last).max()          # the running month too: what it has by now is part of it
    sold = own[own < 0]
    ahead = sold[:last - 1]
    return {"to": iso(f.index[-1]), "rows": [[str(p), to_show(m.at[p, "exchange_net"], 0), to_show(m.at[p, "primary_net"], 0), to_show(m.at[p, "equity_net"], 0),
                                              to_show(own.get(p), 0)] for p in months],
            "now": {"month": str(now), **row([now]), "indian": to_show(young.sum(), 0) if len(young) and now not in own.index else total(own, [now]) if now in own.index else None,
                    "indian_to": iso(young.index[-1]) if len(young) and now not in own.index else None, "whole": bf.whole_month(f.index[-1])},
            "last": {"month": str(last), **row([last])}, "twelve": row(twelve), "record": {**row([p for p in whole if p >= first]), "from": str(first)},
            "indian_since": {"from": str(own.index[0]), **row(whole)}, "all": {"from": str(m.index[0]), **row(list(m.index))},
            "opposite": int(sum((m.at[p, "equity_net"] > 0) != (own[p] > 0) for p in twelve)),
            "times_the_next": number(float(m.at[last, "equity_net"]) / float(top)) if top > 0 else None, "largest": bool(m.at[last, "equity_net"] > before.max()),
            "sold_before": str(ahead.index[-1]) if len(ahead) else None, "twenty_one": {"now": twenty(f.index[-1]), "from": iso(sessions[sessions <= f.index[-1]][-21])},
            "by_report": to_show(nsdl[pd.to_datetime(nsdl["date"]).dt.to_period("M") == now]["equity_net"].sum(), 0), "of": twenty}


def earning(q: pd.DataFrame, history: dict, prices: pd.DataFrame, since: pd.Timestamp | None, day: pd.Timestamp) -> dict | None:
    """How many of the index's companies earned more than in the same quarter a year before, by quarter; what the middle one's profit did; and
    what became of the price by how much the profit of twelve months grew since the record. Profit without other income (lib/profits.py)."""
    from src.engine.membership import members_on
    end = profits.quarter_of(q, day)
    if end is None:
        return None
    ends = [pd.Timestamp(d) for d in sorted(q["quarter_end"].unique()) if pd.Timestamp(d) <= end]
    core = profits.wide(q)
    rows = []
    for d in ends:
        was = profits.year_before(d)
        if was not in core.index or d not in core.index:
            continue
        who = [s for s in earned.counted((members_on(history, d, canonical=True) or set()) - mf.NOT_ADDED, d) if s in core.core.columns]
        a, b = (x[who] for x in core.alike(d, was))
        both = a.notna() & b.notna()
        if both.sum() < 100:
            continue
        rows.append([iso(d), number((a > b)[both].mean() * 100, 0), number(((a / b - 1) * 100)[both & (b > 0)].median(), 4), int(both.sum())])
    twelve = core.four()
    base = None if since is None else max((d for d in twelve.index if d - pd.Timedelta(days=45) <= since), default=None)     # the quarter that ended with the record
    fifths = None
    if base is not None and end > base and base in twelve.index:
        who = members_on(history, since, canonical=True) or set()
        moved = sp.moved(prices, who, since, day)
        b, a = (x.reindex(moved.index) for x in twelve.alike(end, base))
        ok = (a > 0) & b.notna()
        if ok.sum() >= 200:
            group = pd.qcut((b / a - 1)[ok], 5, labels=False)
            fifths = {"rows": [number(v, 4) for v in moved[ok].groupby(group).median()], "of": int(ok.sum())}
    return {"rows": rows[-9:], "quarter": iso(end), "fifths": fifths, "core": twelve} if rows else None


def leading_sector(ind: list[list], closes: pd.DataFrame, pe: pd.DataFrame, twelve: profits.Counted | None, end: pd.Timestamp | None, members, ago, day) -> dict | None:
    """The sector whose middle share rose most: its index over twelve months, the profit behind it, and what the middle company of it earned."""
    from src.engine.sectors_page import headline_of, sector_map
    if not ind:
        return None
    raw = ind[0][0]
    try:
        key, kind, word, index = NARROWER.get(raw) or (headline_of(sector_map()).get(raw), None, None, None)
    except (OSError, ValueError, KeyError) as exc:
        logger.warning("New look, Market: the list of the sectors' indices not read (%s).", type(exc).__name__)
        return None
    if key not in closes or key not in pe:
        return None
    price, times = until(closes[key], day), until(pe[key], day)
    behind = (price / times).dropna()
    if price.index[0] > ago or not len(behind[:ago]) or price.index[-1] != day:
        return None
    a = price[ago:] / price[:ago].iloc[-1] * 100
    b = (behind[ago:] / behind[:ago].iloc[-1] * 100).reindex(a.index)
    middle = None
    if twelve is not None and end is not None and profits.year_before(end) in twelve.index:
        c = _read("reference/nse_classification.csv") if kind else None
        c = pd.DataFrame(columns=["Industry"]) if kind and c is None else c if c is None else c.drop_duplicates("Symbol").set_index("Symbol")      # then no company is of the kind
        who = [s for s in members if s in twelve.ours.columns and (c is None or (s in c.index and c.at[s, "Industry"] == kind))]
        x, y = (v[who] for v in twelve.alike(end, profits.year_before(end)))
        g = ((x / y - 1) * 100)[(y > 0) & x.notna()]
        middle = number(g.median(), 0) if len(g) >= 10 else None
    return {"name": names.sector(raw), "word": word or names.sector(raw).lower(), "index": index, "rows": [[iso(d), number(a[d]), number(b[d])] for d in a.index],
            "price": number(a.iloc[-1] - 100, 0), "profit": number(b.dropna().iloc[-1] - 100, 0), "middle": middle}


def trading_days(held: pd.DatetimeIndex, index: pd.DatetimeIndex, reach: pd.Timestamp | None) -> pd.DatetimeIndex:
    """The market's trading days. Without NSE's long file (`reach` None) the prices hold a day a week of the older years, and the trades reported on the others
    would be lost: then they are those of the Nifty 500."""
    return held if reach is not None else index[index < held[-1]].union(held)


def same_weeks(closes: dict[str, pd.Series], fall: dict | None) -> dict | None:
    """The fall of each index in the weeks of one `fall` (of index_past.waits): from the close it began at to its own lowest close before the new
    record. Each index's deepest fall is counted from its own record, and those may be years apart (S448)."""
    if not fall:
        return None
    parts = {n: s[fall["from"]:fall["to"]].dropna() for n, s in closes.items()}
    return {"from": fall["from"], **{n: to_show((p.min() / p.iloc[0] - 1) * 100, 1) for n, p in parts.items()}} if all(len(p) for p in parts.values()) else None


def by_sector(change: pd.Series, groups: dict[str, str]) -> list[list]:
    """sp.middles(); nothing while the sector of more than one company in fifty is not known (without nse_classification.csv): those that left the index
    would be missing, and the rest be told as all."""
    unknown = sum(s not in groups for s in change.index)
    if unknown > len(change) / 50:
        logger.warning("New look, Market: the sector of %d of %d companies is not known; the sectors are not told.", unknown, len(change))
        return []
    return sp.middles(change, groups)


def inside_sizes(table: pd.DataFrame | None, day: pd.Timestamp) -> dict | None:
    """In how many of 100 months the strongest fifth of each size beat the average share of that size: {"rows": [[size, of 100, months, since]],
    "to": month, "new": how many of the 100 strongest shares of the Nifty 500 change in a usual month}. None without the monthly file, or when it ends more than two months ago."""
    if table is None or "month" not in table:
        return None
    t = table.set_axis(pd.PeriodIndex(table["month"], freq="M"))
    codes = [k for _, k in SIZES]
    if t.empty or (day.to_period("M") - t.index[-1]).n > 2 or not set(codes) <= set(t):
        return None
    rows = [(n, t[k].dropna()) for n, k in SIZES]
    return {"rows": [[n, number((s > 0).mean() * 100, 4), len(s), str(s.index[0].year)] for n, s in rows], "to": str(t.index[-1]),
            "new": number(t["new_of_100"].median(), 0) if "new_of_100" in t else None} if all(len(s) for _, s in rows) else None


def strongest(health: pd.DataFrame, prices: pd.DataFrame, h500: dict, broad: pd.Series, day: pd.Timestamp) -> dict | None:
    """The 100 strongest shares of the Nifty 500, chosen anew at each month's end, beside the average share and the index: the site's monthly file,
    and the running month counted here by the same recipe."""
    from src.engine.membership import members_on
    from src.engine.rank_history import snapshots
    m = health.dropna(subset=["top", "ew", "nifty500"]).copy()
    m.index = pd.PeriodIndex(m["month"], freq="M")
    m = m.sort_index()
    if len(m) < 36:
        return None
    now, part = day.to_period("M"), None
    before = prices.index[prices.index < now.start_time]
    if h500 and len(broad) and now > m.index[-1] and len(before) and before[-1].to_period("M") == m.index[-1]:
        a = before[-1]
        recent = past_prices.one_block(prices[a - pd.DateOffset(months=15):a].dropna(axis=1, how="all"))
        snap = snapshots(recent, [a], membership=h500)
        snap = snap[snap["in_index"] & snap["score"].notna()].nlargest(100, "score")["symbol"].tolist()
        all_ = sp.moved(prices, members_on(h500, a, canonical=True) or (), a, day)
        i = broad[:day]
        if len(snap) == 100 and len(all_) > 400 and i.index[-1] == day:
            part = {"top": number(all_.reindex(snap).mean()), "ew": number(all_.mean()), "index": number((i.iloc[-1] / i[:a].iloc[-1] - 1) * 100),
                    "raw": (all_.reindex(snap).mean(), all_.mean(), (i.iloc[-1] / i[:a].iloc[-1] - 1) * 100)}
    top, average, index = (m[c].to_numpy(float) for c in ("top", "ew", "nifty500"))
    if part:
        raw = part.pop("raw")
        top, average, index = np.append(top, raw[0]), np.append(average, raw[1]), np.append(index, raw[2])
    label = [str(p) for p in m.index] + ([str(now)] if part else [])
    grow = lambda x, n: number((np.prod(1 + x[-n:] / 100) - 1) * 100)  # noqa: E731
    lead = {k: pd.Series(np.cumprod((1 + top / 100) / (1 + x / 100)), index=label) for k, x in (("average", average), ("index", index))}
    deep = {k: drawdown(pd.concat([pd.Series({"start": 1.0}), v]))[1:] * 100 for k, v in lead.items()}

    def worst(s: pd.Series) -> dict:
        low = int(s.to_numpy().argmin())
        start = max((i for i in range(low) if s.iloc[i] >= -1e-9), default=0)
        back = next((i for i in range(low, len(s)) if s.iloc[i] >= -1e-9), None)
        return {"pct": number(s.iloc[low]), "from": label[start], "on": label[low], "back": None if back is None else label[back], "months": None if back is None else back - start}
    year = {k: (1 + m[k] / 100).rolling(12).apply(np.prod, raw=True) * 100 - 100 for k in ("top", "bottom", "top50", "d2")}
    pairs = {"next": year["top50"] - year["d2"], "hundred": year["top50"] - year["top"], "weakest": year["top"] - year["bottom"]}
    whole = {k: x[:len(m)] for k, x in (("top", top), ("ew", average), ("index", index))}
    return {"to": label[-1], "month": str(m.index[-1]), "part": part, "rows": [[label[i], number(deep["average"].iloc[i]), number(deep["index"].iloc[i])] for i in range(len(label))],
            "months": len(m), "since": str(m.index[0].year), "beat_average": number((whole["top"] > whole["ew"]).mean() * 100, 0), "beat_index": number((whole["top"] > whole["index"]).mean() * 100, 0),
            "middle_month": number(np.median(whole["top"] - whole["ew"])), "worst_average": worst(deep["average"]), "worst_index": worst(deep["index"]),
            "before": {k: number(deep[k].iloc[len(m) - 1]) for k in deep}, "table": {n: {k: grow(x, n) for k, x in whole.items()} for n in (12, 3, 1)},
            "pairs": {k: {"now": number(v.iloc[-1]), "usual": number(v.median()), "lo": number(v.quantile(.1)), "hi": number(v.quantile(.9))} for k, v in ((k, v.dropna()) for k, v in pairs.items())},
            "fifty": mf.strong_lately(health)}


def month_by_month(record: pd.DataFrame | None, prices: pd.DataFrame, members: pd.DataFrame, day: pd.Timestamp) -> dict | None:
    """The strongest fifth of the 750 less the average of all, by month (market_figures.strongest_fifth); the month the file does not hold yet is
    counted here as the file counts one, on the members of the last month's end."""
    from src.engine.system_momentum import month_so_far
    before = members.index[members.index < day.to_period("M").start_time]
    so_far = None
    if record is not None and len(before) and members.loc[before[-1]].any() and str(day.to_period("M")) not in set(record["month"]):
        a = before[-1]
        recent = past_prices.one_block(prices[a - pd.DateOffset(months=15):day].dropna(axis=1, how="all"))
        so_far = month_so_far(recent, list(members.columns[members.loc[a]]), day)
    return mf.strongest_fifth(record, so_far, day)


def by_size_and_year(prices: pd.DataFrame, masks: dict[str, pd.DataFrame], closes: pd.DataFrame, broad: pd.Series) -> dict:
    """The middle share of each size in each year, and of the 100 largest beside the other companies of the 500."""
    wide = lambda m: m.reindex(columns=prices.columns, fill_value=False).to_numpy(bool)  # noqa: E731
    a, b, c = masks["nifty_50"], masks["nifty_next_50"], masks[BROAD]
    large = pd.DataFrame(wide(a) | wide(b), index=a.index, columns=prices.columns)
    rest = pd.DataFrame(wide(c) & ~large.reindex(c.index).fillna(False).to_numpy(bool), index=c.index, columns=prices.columns)
    lists = {**{n: masks[k] for n, k in SIZES}, "All 500": c, "All 750": masks[MARKET], "Nifty 100": large, "The other 400": rest}
    levels = {n: until(closes.get(k), prices.index[-1]) for n, k in SIZES} | {"All 500": broad, "All 750": until(closes.get(MARKET), prices.index[-1]), "Nifty 100": until(closes.get("nifty_100"), prices.index[-1])}
    rows = sp.year_by_size(prices, lists, levels)
    of = {(r["y"], r["size"]): r for r in rows}
    pairs = []
    for y in sorted({r["y"] for r in rows}):
        x, z, i = of.get((y, "Nifty 100")), of.get((y, "The other 400")), of.get((y, "All 500"))
        if x and z and i:
            pairs.append([y, x["mid"], z["mid"], number(z["mid"] - x["mid"]), i["ix"], x["ix"]])
    return {"rows": [[r["y"], r["size"], r["n"], r["lo"], r["mid"], r["hi"], r["rose"], r["ix"]] for r in rows if r["size"] != "Nifty 100"], "pairs": pairs}


def shut(day: pd.Timestamp) -> list[str]:
    """The weekdays of the next weeks on which the exchange does not trade: from them the page knows whether its prices are late."""
    from src.loaders.nse_calendar import not_a_session
    return [iso(d) for d in pd.date_range(day, day + pd.Timedelta(days=60)) if d.weekday() < 5 and not_a_session(d.date())]


# "... for the quarter and nine months ended December 31, 2026": the month and, where the notice is not cut before it, the year
QUARTER_NAMED = r"(?i)\bend(?:ed|ing)\b.{0,12}?\b(mar|jun|sep|dec)[a-z]*(?:\W+\d{1,2}(?:st|nd|rd|th)?\b)?(?:\W+(20\d\d))?"
# or by its number in the business year, which begins in April: "the Third quart"
QUARTER_NUMBERED = r"(?i)\b(?:(first|second|third|fourth)\W+quart|q([1-4])\b)"
NUMBERED = {"first": 6, "second": 9, "third": 12, "fourth": 3, "1": 6, "2": 9, "3": 12, "4": 3}


def results_ahead(day: pd.Timestamp, quarter: pd.Timestamp | None, who: Any = None) -> str | None:
    """The first day for which a company (of `who`, when it is given) has announced its results of the quarter after `quarter`; it stays that day once it is past. Late results of
    the quarter before come in the same days: the company's notice says which it is, and one that names no quarter counts from the tenth day on. None when the
    calendar was asked for more than CALENDAR_OLD days ago: an earlier day may have been announced since."""
    from src.engine import results_calendar as rc
    cal = rc.load()
    if cal is None or quarter is None:
        return None
    if (on := rc.fetched_on()) is not None and on < day - pd.Timedelta(days=CALENDAR_OLD):
        logger.warning("New look, Market: the calendar of results (results_calendar.csv) is of %s; the first day is not told.", on.date())
        return None
    end = quarter + pd.offsets.QuarterEnd(1)
    cal = cal[(cal["results"] == 1) & (cal["date"] > end)]
    cal = cal if who is None else cal[cal["symbol"].isin(list(who))]
    told = cal.get("detail", pd.Series("", index=cal.index)).astype(str)
    named, nth = told.str.extract(QUARTER_NAMED), told.str.extract(QUARTER_NUMBERED)
    nth = nth[0].fillna(nth[1]).str.lower().map(NUMBERED)
    own = (named[0].str.lower() == f"{end:%b}".lower()) & (named[1].isna() | (named[1] == str(end.year))) | named[0].isna() & (nth == end.month)
    ahead = cal[own | (named[0].isna() & nth.isna() & (cal["date"] > end + pd.Timedelta(days=9)))]["date"]
    return iso(ahead.min()) if len(ahead) else None


# ── everything ────────────────────────────────────────────────────────────────

def drawn_days(count: pd.Series, record: pd.Timestamp | None) -> pd.DatetimeIndex:
    """The days a picture of many years draws: week ends, every day of the last 260, and the day of the highest close, whose count is named beside it."""
    days = ip.thinned(count).index
    return days.union([record]) if record is not None and record in count.dropna().index else days


def _past(px: pd.DataFrame, masks: dict[str, pd.DataFrame], broad: pd.Series, reach: pd.Timestamp | None) -> dict:
    """What past prices say of single shares since 2010: moves once a week, with NSE's long file, and is kept with it."""
    def count() -> dict:
        x, m = px[:reach], masks[BROAD][:reach]
        n = broad[:reach]
        return {"come": sp.come_back(x, m), "kept": sp.kept_for(x, m, n), "y2010": sp.since_2010(x, m, n), "flat": sp.flat_years(x, m, n)}
    return disk_memo.get("newlook_market_past", disk_memo.digest("market_past", version.long_file(), version.stamp(version.held("membership_history.json")),
                                                                  iso(reach), disk_memo.code_fingerprint()), count, slot="market_past")


def make(site: Any) -> dict:        # noqa: PLR0915 - the page from top to bottom
    from src.engine import market_questions as mq
    from src.engine.index_universe import ever_members, index_history
    from src.engine.pit_breadth import load as breadth
    from src.engine.pit_breadth import member_mask
    from src.loaders import benchmark_store, former_members, index_total_return, other_prices, price_limits
    from src.loaders.nse_classification import fetch_sector_map
    from src.ui.indices_data import frames

    tm = systems.all_of(site, "total_market")["total_market"]
    if tm is None:
        raise ValueError("the prices of the Nifty Total Market's shares could not be read")
    day = tm.as_of
    index = mf.index_file(frames(), day)
    closes, pe = index.close, index.pe
    market, broad = until(closes.get(MARKET), day), mf.the_500(until(benchmark_store.read()["nifty500"], day), until(closes.get(BROAD), day))
    histories = {k: index_history(k) or {} for k in (MARKET, BROAD, *(k for _, k in SIZES))}
    if not all(histories.values()):
        logger.warning("New look, Market: who was in the indices is not known (membership_history.json): nothing is counted over their companies.")
    own = former_members.with_former_members(tm.deep, histories[MARKET])
    px, reach = past_prices.daily(own, set().union(*(ever_members(h) for h in histories.values())), "2008-01-01", filed=True)
    masks = {k: member_mask(h, px.index[px.index >= pd.Timestamp(h["baseline"]["date"])] if h else px.index, [c for c in px.columns if c in ever_members(h)])
             for k, h in histories.items()}
    today, sessions = masks[MARKET].iloc[-1], px.index
    ago = {m: mf.on_or_before(sessions, day - pd.DateOffset(months=m)) for m in (1, 3, 6, 12)}
    record = max((pd.Timestamp(w["from"]) for w in ip.waits(broad)), default=None) if len(broad) else None      # the record that began the last long wait
    q = profits.read()

    # the index
    out: dict[str, Any] = {"as_of": iso(day), "to": {"market": iso(mf.last_day(market)), "broad": iso(mf.last_day(broad))}}
    out["index"] = mf.index_today(market, market.index[-1]) if len(market) else None
    out["index500"] = None if not len(broad) else {"close": number(broad.iloc[-1], 2), "below": number((broad.iloc[-1] / broad.max() - 1) * 100), "one_day": number((broad.iloc[-1] / broad.iloc[-2] - 1) * 100)}
    out["moved"] = sp.of_the_day(px, today, day)
    out["big_day"] = big_day(broad, day)
    out["wait"] = None if not len(broad) else {"rows": ip.below_record(broad), "waits": ip.waits(broad), "record": iso(broad.idxmax()), "since": iso(broad.index[0]),
                   "others": {n: iso(until(closes.get(k), day).idxmax()) for n, k in SIZES if k in closes and len(until(closes.get(k), day))}}
    for name, count in (("year", ip.by_year), ("falls", ip.ten_falls), ("quick", ip.quick_falls), ("years_kept", ip.years_kept), ("start", ip.by_start), ("saving", ip.saving), ("loss", ip.seen_a_loss)):
        out[name] = count(broad) if len(broad) else None
    out["base"] = iso(record)

    # price against profit
    times = {k: until(pe.get(k), day) for k in (MARKET, BROAD, *(k for _, k in SIZES))}
    behind = {k: (until(closes.get(k), day) / v).dropna() for k, v in times.items() if len(v)}
    p, e, t = market, behind.get(MARKET, until(None, day)), times[MARKET]
    since = p[record:].index.intersection(e.index)
    out["profit"] = None if record is None or not len(since) else {"to": iso(t.index[-1]), "rows": [[iso(d), number(p[d] / p[since[0]] * 100), number(e[d] / e[since[0]] * 100), number(t[d])] for d in since],
                     "earlier": ip.profits_in_waits(broad, behind[BROAD]) if BROAD in behind else {"waits": 0, "grew": 0, "fell": 0}}
    out["dear"] = None if not all(len(times[k]) for _, k in SIZES) else {"to": iso(min(times[k].index[-1] for _, k in SIZES)), "rows": [[n, *(number(v) for v in (r.iloc[-1], r.median(), r.quantile(.1), r.quantile(.9)))] for n, k in SIZES
                                                                                for r in [times[k][PE_SINCE:]] if len(r) > 250]}

    # how many shares rise
    b_tm, b_500 = (f[:day] if (f := breadth(u)) is not None else pd.DataFrame(columns=["above_200", "above_50"], index=pd.DatetimeIndex([]), dtype=float) for u in ("total_market", "nifty500"))
    above, can = sp.above_average(px)
    recent = px[day - pd.DateOffset(months=27):][[c for c in px.columns if c in today.index[today]]]
    hi, lo, _ = mq._hl_flags(recent) if len(recent.columns) else (recent, recent, None)
    b_tm, b_500 = (sp.to_day(sp.unrounded(f, px, masks[k]), px, masks[k], day) for f, k in ((b_tm, MARKET), (b_500, BROAD)))
    px = past_prices.on_ours(px, own)           # the counts above are the file's; the changes of the shares from here on are those of every page
    line = lambda f, i, cut: [[iso(d), to_show(i[d], 1), to_show(f.at[d, "above_200"], 1), to_show(f.at[d, "above_50"], 1)] for d in cut if d in i.index]  # noqa: E731
    wide = drawn_days(b_500["above_200"], record) if len(b_500) else []
    out["breadth"] = {
        "to": iso(b_tm.index[-1]) if len(b_tm) else None, "market": line(b_tm, market, b_tm.index[b_tm.index >= day - pd.DateOffset(months=36, days=7)]), "broad": line(b_500, broad, wide),
        "band": {k: {v: mf.usual(f[f"above_{v}"]) for v in ("200", "50")} for k, f in (("market", b_tm), ("broad", b_500)) if len(f)},
        "then": {v: {k: at(until(b_tm[f"above_{v}"], day), d) for k, d in (("month", ago[1]), ("year", ago[12]), ("record", record), ("before", b_tm.index[-2] if len(b_tm) > 1 else None))}
                 for v in ("200", "50")} if len(b_tm) else {}, "spells": sp.spells(b_tm["above_200"], 40, 55) if len(b_tm) else None}
    hl = b_tm.dropna(subset=["hl252_highs", "hl252_lows"]) if "hl252_highs" in b_tm else pd.DataFrame()
    net = b_tm["net_new_highs"].dropna() if "net_new_highs" in b_tm else pd.Series(dtype=float, index=pd.DatetimeIndex([]))
    weeks = net.groupby(net.index.to_period("W-SUN")).tail(1)
    out["highs"] = None if not len(hl) else {
        "to": iso(hl.index[-1]), "days": [[iso(d), int(a), int(b)] for d, a, b in hl[["hl252_highs", "hl252_lows"]].itertuples()][-260:], "weeks": [[iso(d), number(v)] for d, v in weeks.items()],
        "now": [int(hl["hl252_highs"].iloc[-1]), int(hl["hl252_lows"].iloc[-1])], "usual": [number(hl["hl252_highs"].median(), 0), number(hl["hl252_lows"].median(), 0)],
        "week": number(net.iloc[-1]), "week_usual": number(weeks.median(), 0), "most_highs": [iso(hl["hl252_highs"].idxmax()), int(hl["hl252_highs"].max())],
        "most_lows": [iso(hl["hl252_lows"].idxmax()), int(hl["hl252_lows"].max())]}

    # one share against the others
    members = {m: masks[MARKET].columns[masks[MARKET].loc[d]] for m, d in ago.items()}
    twelve = sp.moved(px, members[12], ago[12], day)
    out["mine"] = sp.one_hundred(twelve)
    out["since_record"] = sp.spread(sp.moved(px, masks[MARKET].columns[masks[MARKET].loc[mf.on_or_before(sessions, record)]], record, day)) if reach is not None and record is not None and record >= mf.SINCE else None
    out["windows"] = {str(m): mf.three_ways(px, set(members[m]), market, d, day) for m, d in ago.items()}
    out["beat_usual"] = sp.usual_beat(px, masks[MARKET], market) if reach is not None else None
    money, sheet = (bf.market_money(closes), bf.weighed(market.index[-1])) if len(market) else (None, None)
    out["weights"] = None if money is None else {**{n: bf.whole_numbers(money)[n] for n in money if n in ("Nifty 50", "250 micro", "Microcap 250")}, "on": iso(sheet[0]) if sheet else None}
    past = _past(px, masks, broad, reach) if reach is not None and len(broad) and histories[BROAD] else {}
    out.update(come=past.get("come"), kept_for=past.get("kept"), y2010=past.get("y2010"), flat=past.get("flat"))
    # without NSE's long file the prices are not daily: what needs every day of many years is not counted
    gap = sp.gap_by_day(px, masks[BROAD], broad) if reach is not None and len(broad) else pd.DataFrame()
    out["gap"] = {"to": iso(gap.index[-1]), "usual": to_show(gap["gap"].median(), 2), "rows": [[iso(d), to_show(g["middle"], 1), to_show(g["index"], 1), to_show(g["gap"], 2)] for d, g in gap.loc[ip.thinned(gap["gap"]).index].iterrows()],
                  "cases": sp.gaps(gap, px, masks[BROAD], broad)} if len(gap) else None

    # sizes
    level = {k: until(closes.get(k), day) for _, k in SIZES}
    quarter = profits.quarter_of(q, day)
    start = None if quarter is None else mf.on_or_before(sessions, quarter)
    rel = lambda s, d: None if s.empty or s.index[-1] != day or s.index[0] > d else (float(s.iloc[-1]) / float(s[:d].iloc[-1]) - 1) * 100  # noqa: E731
    out["sizes"] = {
        "from": iso(start), "days": int((sessions > start).sum()) if start is not None else None,
        "since": [[n, number(rel(level[k], start)), number(rel(behind[k], start)) if k in behind else None] for n, k in SIZES] if start is not None else [],
        "against": [[n, *(None if rel(level[k], d) is None or rel(market, d) is None else number(rel(level[k], d) - rel(market, d)) for d in ago.values()), *(number(rel(level[k], d)) for d in ago.values())] for n, k in SIZES],
        "above": [[n, *(number(v, 0) for v in (s.iloc[-1], s[:ago[1]].iloc[-1], s.median(), s.quantile(.1), s.quantile(.9))), int(s.index[0].year)] for n, k in SIZES
                  for s in [sp.share_of(above, can, masks[k])] if len(s)] if reach is not None else [],
        "month_ago": iso(ago[1])}
    base = market[ago[12]:]
    lines = [sp.points_ahead(level[k], base, ago[12]) for n, k in SIZES if n != "Next 50"]
    out["sizes"]["year"] = [[iso(d), *(number(s.get(d)) for s in lines)] for d in base.index]
    small, large = until(closes.get("nifty_smallcap_100"), day), until(closes.get("nifty_100"), day)
    lead = [s.groupby(s.index.year).last().pct_change().dropna() for s in (small, large)]
    ahead = (lead[0] - lead[1]).dropna() * 100
    if len(ahead) and not (day.month == 12 and bf.whole_month(day)):
        ahead = ahead[ahead.index < day.year]           # a year that is not over has no winner yet
    run = longest = 0
    for i, v in enumerate(ahead):
        run = run + 1 if i and (v > 0) == (ahead.iloc[i - 1] > 0) else 1
        longest = max(longest, run)
    out["sizes"]["turns"] = {"years": len(ahead), "small": int((ahead > 0).sum()), "from": int(ahead.index[0]), "longest": longest} if len(ahead) else None
    out["small_year"] = {d: (None if year_on_year(level["nifty_smallcap_250"], x) is None or year_on_year(large, x) is None else number(year_on_year(level["nifty_smallcap_250"], x) - year_on_year(large, x)))
                         for d, x in (("now", large.index[-1] if len(large) else None), ("month", ago[1]), ("year", ago[12]))}
    small12 = sp.moved(px, masks["nifty_smallcap_250"].columns[masks["nifty_smallcap_250"].loc[ago[12]]], ago[12], day)
    out["small"] = {"index": number(rel(level["nifty_smallcap_250"], ago[12])), "middle": number(small12.median(), 0), "fell": number((small12 < 0).mean() * 100, 0)}
    try:
        caps = pd.read_csv(version.held("nse_market_caps.csv")).set_index("Symbol")["MarketCap"]
        out["sizes"]["ten"] = sp.ten_made(caps, sp.moved(px, masks[MARKET].columns[masks[MARKET].loc[start]], start, day)) if start is not None else None
        out["sizes"]["ten_small"] = sp.ten_made(caps, small12)
    except (OSError, ValueError, KeyError) as exc:
        logger.warning("New look, Market: the values of the companies could not be read (%s).", type(exc).__name__)
        out["sizes"].update(ten=None, ten_small=None)
        caps = pd.Series(dtype=float)
    out["by_year"] = by_size_and_year(px, masks, closes, broad) if reach is not None else {"rows": [], "pairs": []}
    waits = {n: ip.waits(s, days=0) for n, k in (("Nifty 100", "nifty_100"), ("150 middle-sized", "nifty_midcap_150"), ("250 small", "nifty_smallcap_250")) for s in [until(closes.get(k), day)["2016-04-01":]] if len(s)}
    volume, codes = tm.volume, {"Nifty 100": ("nifty_50", "nifty_next_50"), "150 middle-sized": ("nifty_midcap_150",), "250 small": ("nifty_smallcap_250",)}
    out["deep"] = [[n, min(x["deepest"] for x in w), max(w, key=lambda x: x["months"])["months"], int(max(w, key=lambda x: x["months"])["to"] is None),
                    None if volume is None else sp.traded(tm.deep, volume, [c for k in codes[n] for c in masks[k].columns[masks[k].iloc[-1]]])] for n, w in waits.items() if w]
    worst = {n: min(w, key=lambda x: x["deepest"]) for n, w in waits.items() if w}
    out["deep_on"], out["deep_from"] = {n: w["on"] for n, w in worst.items()}, {n: w["from"] for n, w in worst.items()}
    out["deep_same"] = same_weeks({n: until(closes.get(k), day) for n, k in (("Nifty 100", "nifty_100"), ("250 small", "nifty_smallcap_250"))}, worst.get("Nifty 100"))

    # sectors, by the site's own list of today
    groups = fetch_sector_map()
    ind = by_sector(twelve, groups)
    earn = earning(q, histories[MARKET], px, record if reach is not None else None, day)
    sums = earn.pop("core") if earn else None
    in_first = [s for s in members[12] if ind and groups.get(s) == ind[0][0]]
    out["leads"] = leading_sector(ind, closes, pe, sums, quarter, in_first if ind and ind[0][0] not in NARROWER else members[12], ago[12], day)
    fresh = sp.lately_new(hi, lo, list(today.index[today]), groups) if len(recent.columns) else {}
    out["sectors"] = {"rows": [[names.sector(k), m, n] for k, m, n in ind], "fresh": {names.sector(k): v for k, v in fresh.items()}}
    out["earning"] = earn
    out["results_next"] = results_ahead(day, quarter, today.index[today])

    # who bought, who sold
    nsdl, dii = (_read(n) for n in ("nsdl_fpi_daily.csv", "nse_dii.csv"))
    traded = trading_days(sessions, broad.index, reach)
    fl = foreign(nsdl, dii, traded, str((record.to_period("M") + 1) if record is not None else "2024-10"))
    twenty = fl.pop("of") if fl else None
    if fl:
        fl["of_value"] = mf.of_the_value(caps, list(today.index[today]), fl)
    out["flow"] = fl

    # what changed
    ten = lambda d: None if d is None or not len(market) else number(mq.ten_month_today(market, d))  # noqa: E731
    then = {"now": mf.last_day(market) or mf.last_day(broad), "month": ago[1], "year": ago[12]}
    out["changed"] = {"month_ago": iso(ago[1]), "year_ago": iso(ago[12]), "ten": {k: ten(d) for k, d in then.items()},
                      "times": {k: at(t, d) for k, d in then.items()}, "profit": {k: year_on_year(e, d) for k, d in then.items()}, "small": out.pop("small_year"),
                      "flow": None if twenty is None else {"now": fl["twenty_one"]["now"], "month": twenty(ago[1]), "year": twenty(ago[12])}, "year_change": number(rel(market, ago[12])) if rel(market, ago[12]) is not None else None}

    # gold, bonds and cash beside the shares; what became of shares stuck at their lowest price allowed (S389). None where the file is not there or old
    prices = {k: other_prices.series(k, day) for k in ("gold", "bonds", "cash")}
    out["beside"] = beside_shares.figures(broad, until(index.dy.get(BROAD), day), record, day, **prices, months=list(then.values()),
                                            own=index_total_return.read()[BROAD]) if len(broad) else None
    stuck = price_limits.study()
    out["stuck"] = stuck if stuck and pd.Timestamp(stuck["to"]) >= day - pd.Timedelta(days=STUDY_OLD) else None
    out["deep"] = [[*r, ((out["stuck"] or {}).get("worst_day") or {}).get("of_100", {}).get(r[0])] for r in out["deep"]]

    health = mf.with_the_index(_read("momentum_health.csv"), broad)
    out["strong"] = strongest(health, px, histories[BROAD], broad, day) if health is not None else None
    if out["strong"]:
        out["strong"]["inside"] = inside_sizes(_read("strong_by_size.csv"), day)
    out["fifth"] = month_by_month(_read("momentum_health_750.csv"), px, masks[MARKET], day)
    out["signs"] = signs.seven(broad, b_500, nsdl, health, signs.passing(px, histories[BROAD], day), traded, day) if len(broad) else None
    out["gaps"] = mf.without_a_close(tm.ranking)
    out["weather"] = mf.strong_by_weather(health, broad) if health is not None else None
    if out["quick"]:
        out["quick"]["most_fall"] = _fell_with(px, masks[BROAD], broad.pct_change())
    out["shut"] = shut(day)
    return {"as_of": iso(day), "data": nse_names(out)}


def nse_names(x: Any) -> Any:
    """The sizes by the exchange's own names, wherever they come from (account A, 2 January 2027): "250 small" is the Smallcap 250."""
    if isinstance(x, dict):
        return {NSE.get(k, k): nse_names(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [nse_names(v) for v in x]
    return NSE.get(x, x) if isinstance(x, str) else x


def _fell_with(prices: pd.DataFrame, members: pd.DataFrame, change: pd.Series, limit: float = -.02) -> int | None:
    """On days on which the index fell 2% or more: of 100 companies how many fell, in the middle case."""
    days = [d for d in change.index[change <= limit] if d in members.index and members.loc[d].any()]
    if len(days) < 20:
        return None
    at_ = prices.index.get_indexer(days)
    px = prices[members.columns].to_numpy(float)
    m = members.loc[days].to_numpy(bool)
    with np.errstate(invalid="ignore"):
        r = px[at_] / px[at_ - 1] - 1
    ok = m & np.isfinite(r)
    enough = ok.sum(axis=1) * 2 >= m.sum(axis=1)            # a day on which most of the companies have a price of the day before too
    if enough.sum() < 20:
        return None
    return int(number(np.median(((r < 0) & ok)[enough].sum(axis=1) / ok[enough].sum(axis=1)) * 100, 0))


def _read(name: str) -> pd.DataFrame | None:
    """None too when the file holds its heading and no row: the part of the page that reads it says that its figures are not here yet."""
    try:
        held = pd.read_csv(version.held(name))
    except (OSError, ValueError) as exc:
        logger.warning("New look, Market: %s not read (%s).", name, type(exc).__name__)
        return None
    if held.empty:
        logger.warning("New look, Market: %s holds no row.", name)
        return None
    return held
