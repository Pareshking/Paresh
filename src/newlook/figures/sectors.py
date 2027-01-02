"""The figures of Sectors: which sector's middle company is ahead of the middle one of all 750, how many of its companies are above their average,
what its largest company does to it, what its companies earn, and whether such a lead lasted.

The groups are the exchange's own (Sector and Industry), by today's label. A company's change between two days, the average of 200 days and the
list of members are Market's functions, so the two pages show one figure for one thing; a company that left keeps its last price, as there.
What the site does not hold is None and stands in NOT_HELD.
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.core import disk_memo
from src.core.config import CRORE
from src.core.logger import logger
from src.engine.exit_watch import Rules
from src.newlook.figures import dashboard
from src.newlook.lib import index_counts as ic
from src.newlook.lib import index_past as ip
from src.newlook.lib import market_figures as mf
from src.newlook.lib import lifting, names, past_prices, price_to_profit, profits, systems, version
from src.newlook.lib import sector_counts as sc
from src.newlook.lib import share_past as sp
from src.newlook.lib.book_figures import iso, last_close, number, to_show
from src.newlook.lib.kept import Kept

MARKET, BROAD = "nifty_total_market", "nifty_500"
TEN_INDICES = ["nifty_auto", "nifty_fmcg", "nifty_it", "nifty_metal", "nifty_pharma", "nifty_realty", "nifty_media", "nifty_energy", "nifty_psu_bank", "nifty_financial_services"]
LATE = 5                    # trading days an index may be behind the shares
VOLUME = {"Low": 0, "Normal": 1, "High": 2}
# What the page needs and the site's server does not hold: the file, its size, who would write it.
NOT_HELD = ()              # S389: the founders' part of each company is written at night
FILES = ("reference/nse/holidays.csv", "nse_indices_history.parquet", "nse_indices_recent.csv", "membership_history.json", "former_member_prices.parquet", "nse_market_caps.csv", "track_record.json",
         "record_books.json", "reference/screener_quarters.csv", "reference/nse_result_parts.csv", "reference/results_restated.csv", "reference/nse_classification.csv", "reference/nse_index_groups.csv", "reference/nse_sector_index_map.csv",
         "reference/nse_finer_index_stocks.csv", "reference/nse/equity_l.csv", "reference/nse/founders.csv", "share_changes.csv",
         "reference/nse/namechange.csv", "reference/nse/symbolchange.csv", "reference/nse/isin_history.csv", "nse_prices/notes.json")      # the last four: also_known


def _version() -> str:
    return version.of("sectors", FILES)


KEPT = Kept("sectors", _version)
kept = KEPT.ready


def figures(site: Any) -> dict:
    return KEPT.figures(lambda: make(site))


# ── parts ─────────────────────────────────────────────────────────────────────

def plain(raw) -> str | None:
    """A label as the page's tables of names know it: without commas."""
    return raw.replace(",", "").strip() if isinstance(raw, str) and raw.strip() else None


def nearly_all(members: Any, known: Any, what: str) -> bool:
    """Whether `what` is known of all but one in fifty of the companies of a year ago. Without nse_classification.csv or nse_market_caps.csv it is not known
    of those that left the index, and the rest would be told as all."""
    unknown = len(set(members) - set(known))
    if unknown * 50 > len(members):
        logger.warning("New look, Sectors: %s of %d of %d companies of a year ago is not known; what hangs on it is not told.", what, unknown, len(members))
    return unknown * 50 <= len(members)


def groups_of() -> dict[str, dict[str, str]]:
    """{"sector" | "industry": {share: its group}}: the site's one map of sectors, and the finer industry of the same list."""
    from src.loaders.nse_classification import fetch_sector_map
    c = _held("reference/nse_classification.csv", ["Symbol", "Industry"]).drop_duplicates("Symbol").set_index("Symbol")
    return {"sector": {s: plain(v) for s, v in fetch_sector_map().items() if plain(v)}, "industry": {s: plain(v) for s, v in c["Industry"].items() if plain(v)}}


def on_the_list(tm: systems.System) -> list[str] | None:
    """The shares of the list; None, and a line in the log, when it could not be made (without nse_tv_classification.csv): the page marks them only."""
    try:
        return sorted(tm.book["Symbol"])
    except (OSError, ValueError, KeyError) as exc:
        logger.warning("New look, Sectors: the list could not be made (%s); its shares are not marked.", type(exc).__name__)
        return None


def _held(name: str, columns: list[str], **how) -> pd.DataFrame:
    """A file of data/; without rows, and a line in the log, when it is not here or cannot be read: what it says is left out then."""
    try:
        held = pd.read_csv(version.held(name), **how)
        if len(held) and set(columns) <= set(held):
            return held
        fault = "no rows"
    except (OSError, ValueError) as exc:
        fault = type(exc).__name__
    logger.warning("New look, Sectors: %s not read (%s).", name, fault)
    return pd.DataFrame(columns=columns)


def story_year(day: pd.Timestamp) -> int:
    """The calendar year the page tells: the running one, in its first three months the last whole one."""
    return day.year if day.month > 3 else day.year - 1


def share_rows(r: pd.DataFrame) -> dict[str, list]:
    """Each share of the ranking: its place now, one and three months ago, price, returns over 1, 3, 6 and 12 months, deepest fall of three months,
    from its high, from its 50-day average, volume, the two filters (1: above the average, 2: near the high), market value."""
    out = {}
    pc = lambda v: to_show(v * 100, 3)  # noqa: E731
    whole = lambda v: None if pd.isna(v) else int(v)  # noqa: E731
    for q in r.to_dict("records"):
        out[q["Symbol"]] = [whole(q["Rank"]), whole(q["Rank (-1M)"]), whole(q["Rank (-3M)"]), number(q["CMP"], 2), pc(q["1M Return"]), pc(q["3M Return"]), pc(q["6M Return"]), pc(q["12M Return"]),
                            to_show(q["Max DD 3M"], 3), to_show(q["% High"], 3), to_show(q["% 50 EMA"], 3), VOLUME.get(q["Volume"]),
                            int(bool(q["Above 50 EMA"])) + 2 * int(bool(q["Near 52W High"])), number(q["Market Cap (Cr)"], 0)]
    return out


def part_of(value: pd.Series, one: str) -> float | None:
    """How much of the value of a group is that of `one`, in %: on the day the values are of."""
    w = value.dropna()
    return number(w[one] / w.sum() * 100, 0) if one in w and w.sum() > 0 else None


def sector_indices(ix: Any, days: pd.DatetimeIndex, base: dict[int, pd.Timestamp], day: pd.Timestamp) -> dict[str, list]:
    """On `day`, the last one the indices reached (a line stands still for the days after it; the page says so). The exchange's index or indices of each sector: name, first day, change over 1, 3, 6, 12 months, from its high of a year, since its first day,
    whether it speaks for the whole sector, the sector, the industry it holds, and its year day by day."""
    table = _held("reference/nse_sector_index_map.csv", ["sector", "index_key", "role"])
    finer = _held("reference/nse_finer_index_stocks.csv", ["level", "index_key", "labels"])
    industry = finer[finer["level"] == "NSE_Industry"].drop_duplicates("index_key").set_index("index_key")["labels"]
    out = {}
    for sector, k, role in table[["sector", "index_key", "role"]].itertuples(index=False):
        s = ix.close[k].dropna() if k in ix.close else pd.Series(dtype=float)
        if s.empty or s.index[-1] != day:
            continue
        first, year = s.index[0], ic.past_year(s, day)
        old = first <= base[12]
        each = s.reindex(s.index.union(days)).ffill(limit=LATE)[days]          # a day without a close, the first one too, keeps the last before it
        since = (each / (s[:base[12]].iloc[-1] if old else s.iloc[0]) - 1) * 100
        out[k] = [ic.plain_name(ix.names.get(k, k)), iso(first), *(to_show(ic.change(s, d, day), 3) if d >= first else None for d in base.values()), to_show((s[day] / year.max() - 1) * 100, 3) if old else None,
                  to_show((s[day] / s.iloc[0] - 1) * 100, 3), role == "headline", plain(sector), plain(industry.get(k)), ic.line(since.to_numpy())]
    return out


def earned_since(core4: profits.Counted, who, now: pd.Timestamp, then: pd.Timestamp) -> pd.DataFrame:
    """Four quarters to `now` beside four to `then`, for each company with both: growth in percent (none without a profit then), more or not."""
    cols = [s for s in who if s in core4.ours.columns]
    if now not in core4.index or then not in core4.index:
        return pd.DataFrame(columns=["a", "b", "g", "more"])
    a, b = core4.alike(now, then)
    t = pd.DataFrame({"a": a[cols], "b": b[cols]}).dropna()
    t["g"] = ((t["a"] / t["b"] - 1) * 100).where(t["b"] > 0)
    t["more"] = t["a"] > t["b"]
    return t


def with_losses(t: pd.DataFrame) -> float:
    """The middle growth when a company with a loss then counts too, as far above or below as can be."""
    g = np.where(t["b"] > 0, (t["a"] / t["b"].where(t["b"] > 0) - 1) * 100, np.where(t["a"] > t["b"], 1e9, -1e9))
    return float(np.median(g))


def cost(tm: Any, day: pd.Timestamp, who: list[str], sectors: dict[str, str]) -> dict[str, list]:
    """What the middle company of each ranked sector costs in times of a year's profit, by the site's one recipe, and between which figures nine in
    ten of its values lie when the companies are drawn anew: [middle, low, high or None, companies, losses]."""
    x = price_to_profit.site_inputs(day, last_close(tm.deep, day), tm.deep)
    times = price_to_profit.first_count(price_to_profit.table([s for s in tm.deep.columns if s in set(who)], x)).dropna()
    out = {}
    for g, v in times.groupby(times.index.map(sectors)):
        z = np.sort(v.to_numpy(float))
        if len(z) < sc.RANKED:
            continue
        drawn = np.percentile(np.median(z[np.random.default_rng(2).integers(0, len(z), (10_000, len(z)))], axis=1), [5, 95], method="nearest")
        out[g] = [to_show(np.median(z)), to_show(drawn[0]), None if np.isinf(drawn[1]) else to_show(drawn[1]), len(z), int(np.isinf(z).sum())]
    return out


def _past(px: pd.DataFrame, ix: Any, histories: dict, groups: dict, wanted: dict[str, list[str]], day: pd.Timestamp, reach: pd.Timestamp | None) -> dict:
    """What is slow and needs many days: each week's lead of three years, each month's of the last twelve, whether a lead lasted since 2010, and what the sector explained in each year since 2011."""
    from src.engine.membership import members_on
    tm = lambda d: members_on(histories[MARKET], d, canonical=True)  # noqa: E731
    recent = px[day - pd.DateOffset(years=3, months=7):]
    moves, days = sc.Moves(recent), recent.index
    weeks = [d for d in pd.Series(days, days).resample("W-FRI").last().dropna() if d >= day - pd.DateOffset(years=3)]
    ends = list(pd.Series(days, days).resample("ME").last().dropna())
    ends = [*ends[:-1], day][-14:] if ends[-1] != day else ends[-14:]
    out: dict[str, Any] = {"wk": [iso(d) for d in weeks], "months": [iso(d) for d in ends[1:]]}
    out["ln"] = {lv: {g: v.tolist() for g, v in sc.week_by_week(moves, tm, weeks, groups[lv], wanted[lv]).items()} for lv in groups}
    out["mm"] = {lv: sc.month_by_month(moves, tm, ends, groups[lv]) for lv in groups}
    if reach is not None and histories[BROAD]:
        since = px["2009-06-01":]
        since = since[[c for c in since.columns if since[c].notna().any()]]
        then, moved = lambda d: members_on(histories[BROAD], max(d, pd.Timestamp(histories[BROAD]["baseline"]["date"])), canonical=True), sc.Moves(since)  # noqa: E731
        out["lasts"], out["years"] = sc.lead_lasts(moved, then, groups["sector"]), sc.explained_by_year(moved, then, groups["sector"])
    return out


# ── everything ────────────────────────────────────────────────────────────────

def also_known(company: dict[str, str], day: pd.Timestamp) -> dict[str, list]:
    """The other names and codes of these companies, from the one table of names (lib/listed.py), for the search: as on Screener, Watchlist, Data and Guide."""
    from src.newlook.lib import listed
    t = listed.Listed(pd.Series(company, dtype=object), day).table([])
    on = [*t["on"], *([w["name"], s] for w in t["two"] for s in w["into"])]
    oc = [*t["oc"].items(), *([w["typed"], s] for w in t["two"] for s in w["into"]), *([new, old] for old, new in t["nc"].items())]
    return {k: [[n, s] for n, s in v if s in company] for k, v in {"nick": t["nick"], "full": t["full"], "on": on, "oc": oc}.items()}


def make(site: Any) -> dict:        # noqa: PLR0915 - the page from top to bottom
    from src.engine.index_universe import ever_members, index_history
    from src.engine.membership import members_on
    from src.loaders import benchmark_store, former_members, founders
    from src.newlook.figures.market import shut
    from src.ui.indices_data import frames

    tm, held = systems.all_of(site, "total_market")["total_market"], frames()
    if tm is None:
        raise ValueError("the prices of the Nifty Total Market's shares could not be read")
    day = tm.as_of
    ix = mf.index_file(held, day)
    close, ixday = ix.close, mf.last_day(ix.close[MARKET].dropna()) if MARKET in ix.close else mf.last_day(ix.close)
    none = pd.Series(dtype=float, index=pd.DatetimeIndex([]))
    histories = {k: index_history(k) or {} for k in (MARKET, BROAD)}
    if not histories[MARKET]:
        logger.warning("New look, Sectors: who was in the market on earlier days is not known (membership_history.json): only today's companies are told.")
    own = former_members.with_former_members(tm.deep, histories[MARKET])
    px, reach = past_prices.daily(own, set().union(*(ever_members(h) for h in histories.values())), "2008-01-01")
    sessions, groups = px.index, groups_of()
    ago = {m: mf.on_or_before(sessions, day - pd.DateOffset(months=m)) for m in (1, 3, 6, 12)}
    r = tm.ranking.drop_duplicates("Symbol")
    rank = r.set_index("Symbol")
    if histories[MARKET] and not nearly_all(members_on(histories[MARKET], ago[12], canonical=True), groups["sector"], "the sector"):
        histories = dict.fromkeys(histories, {})         # the sectors of today's companies alone are told
    tm_on = lambda d: members_on(histories[MARKET], d, canonical=True) or (set(rank.index) if d == day and not histories[MARKET] else set())  # noqa: E731
    today = sorted(tm_on(day) & set(px.columns))

    # how far each group's middle company is ahead, over four spans, and a month ago
    moved = {m: sp.moved(px, tm_on(d), d, day) for m, d in ago.items()}
    before = mf.on_or_before(sessions, ago[1] - pd.DateOffset(months=6))
    was6 = sp.moved(px, tm_on(before), before, ago[1])
    above, can = sp.above_average(px)
    stand = {}
    for d in (day, ago[1], ago[3]):
        who = [s for s in tm_on(d) if s in px.columns]
        stand[d] = above.loc[d, who][can.loc[d, who]]
    out: dict[str, Any] = {"as_of": iso(day), "now": iso(day), "ago": {str(m): iso(d) for m, d in ago.items()}, "to": iso(ixday), "shut": shut(day), "missing": int(px[today].iloc[-1].isna().sum())}
    out["all"] = {"n": len(tm_on(day)), "above": [[int(v.sum()), len(v)] for v in stand.values()], "mid": {**{str(m): number(v.median(), 4) for m, v in moved.items()}, "p": number(was6.median(), 4)}}
    g: dict[str, dict] = {lv: {} for lv in groups}
    for lv, of in groups.items():
        spans, then = {str(m): sc.lead(v, of) for m, v in moved.items()}, sc.lead(was6, of)
        size = pd.Series(today).map(of).value_counts()
        for name, n in size.items():
            g[lv][name] = {"n": int(n), "sp": {m: v.get(name) for m, v in spans.items()}, "p6": (then.get(name) or [None])[0],
                           "yr": [[number(v, 4), s] for s, v in moved[12][[of.get(s) == name for s in moved[12].index]].sort_values().items()],
                           "up": [[int(q.sum()), len(q)] for v in stand.values() for q in [v[[of.get(s) == name for s in v.index]]]]}
    named = {s for lv in g for o in g[lv].values() for _, s in o["yr"]} | set(today)

    # by value: the whole group, the same without its largest company; the last month and who moved it
    told = story_year(day)
    y0, y1 = mf.on_or_before(sessions, pd.Timestamp(told - 1, 12, 31)), mf.on_or_before(sessions, pd.Timestamp(told, 12, 31))
    out["y26"], out["yto"], out["told"] = iso(y0), iso(y1), told
    caps = _held("nse_market_caps.csv", ["Symbol", "MarketCap"]).drop_duplicates("Symbol").set_index("Symbol")["MarketCap"].astype(float) / CRORE
    value = rank["Market Cap (Cr)"].reindex(caps.index.union(rank.index)).fillna(caps)
    filled = px.ffill()
    last = filled.loc[day]

    def worth(d: pd.Timestamp, change: pd.Series) -> pd.Series:
        """What each company was worth on `d`: its value now, moved back by its price."""
        return value.reindex(change.index) * filled.loc[d].reindex(change.index) / last.reindex(change.index)
    in_year = sp.moved(px, tm_on(y0), y0, y1)
    then_worth, month_worth = worth(y0, in_year), worth(ago[1], moved[1])
    if not nearly_all(in_year.index, then_worth.dropna().index, "the value"):
        then_worth = then_worth[:0].reindex(in_year.index)
    for lv, of in groups.items():
        for name, o in g[lv].items():
            here = value.reindex([s for s in today if of.get(s) == name]).dropna().sort_values(ascending=False)
            mine = [of.get(s) == name for s in in_year.index]
            o["big"] = [here.index[0], number(here.iloc[0] / here.sum() * 100, 0), *sc.with_and_without(then_worth[mine], in_year[mine], here.index[0]), part_of(then_worth[mine], here.index[0])] if len(here) else [o["yr"][0][1] if o["yr"] else "", None, None, None, None, 0, None]
            now = [of.get(s) == name for s in moved[1].index]
            o["mo"] = sc.lifted(month_worth[now], moved[1][now])
            q = rank.loc[[s for s in today if of.get(s) == name and s in rank.index]].sort_values("Rank")
            o["b50"], o["mp"], o["sy"] = [int((q["Rank"] <= 50).sum()), int((q["Rank (-1M)"] <= 50).sum())], [number(q["Rank"].median(), 0), number(q["Rank (-1M)"].median(), 0)], list(q.index)
    # who moved the market since the quarter's end, by our own weights
    first = lifting.start(sessions, day) if histories[MARKET] and MARKET in close else None
    moved_it = None if first is None else lifting.parts(tm_on(first) & set(px.columns), groups["sector"], filled.loc[first], last, value, founders.on(first))
    out["lift"] = None if first is None else lifting.figures(moved_it, close[MARKET], first, day)
    named |= {s for v in ((out["lift"] or {}).get("sectors") or {}).values() for s, _ in v[3]}
    out["sh"] = share_rows(r)
    listed = _held("reference/nse/equity_l.csv", ["SYMBOL", "NAME OF COMPANY"], dtype=str, skipinitialspace=True)      # a company that left the list keeps its name
    company = dict(zip(listed["SYMBOL"], listed["NAME OF COMPANY"])) | dict(zip(r["Symbol"], r["Company Name"]))
    out["names"] = {s: names.full(s, company.get(s)) for s in sorted(named, key=lambda s: (-value.get(s, 0) if value.get(s, 0) == value.get(s, 0) else 0, s))}         # the larger first: so the search offers them
    out["find"] = also_known({s: company.get(s) for s in out["names"]}, day)
    out["short"] = {s: v for s, v in names.shorts(out["names"]).items() if s in {o["big"][0] for lv in groups for o in g[lv].values()}}
    out["sec"] = {k: names.sector(k) for k in g["sector"]}
    out["twenty"] = on_the_list(tm)
    buys = Rules()      # what a share must pass to be bought: its average in days, and how far under its one-year high, in percent
    out["filters"] = [buys.exit_ema, round((1 - buys.high_pct) * 100)]
    out["deal"] = {}
    for lv in groups:
        big = [o["sp"]["6"] for o in g[lv].values() if o["n"] >= sc.RANKED and o["sp"]["6"]]
        out["deal"][lv] = sc.dealt_blind(moved[6], [v[2] for v in big], [v[0] for v in big]) if big else None
    out["tells"] = sc.explained(moved[12], groups["sector"]) if len(moved[12]) else None

    # a year day by day: each group's middle company, all of them, and the market
    year = sessions[sessions >= ago[12]]
    who = [s for s in moved[12].index]
    path = (filled.loc[year, who] / px[:ago[12]].tail(sp.TEN).ffill().iloc[-1][who] - 1) * 100
    out["days"] = [iso(d) for d in year]
    level = close.get(MARKET, none).reindex(year).ffill(limit=LATE)
    out["mkt"] = ic.line(((level / level.iloc[0] - 1) * 100).to_numpy())
    for lv, of in groups.items() if who else ():
        for name, line in path.T.groupby([of.get(s, "") for s in who]).median().iterrows():
            if name in g[lv] and len(g[lv][name]["yr"]) >= 5:
                g[lv][name]["yl"] = ic.line(line.to_numpy())
    known = _held("reference/nse_sector_index_map.csv", ["sector", "index_key", "role"])
    out["ix_known"] = [plain(s) for s in known.loc[known["role"] == "headline", "sector"].unique()]         # so an index whose close is late is not called missing
    out["ix"] = sector_indices(ix, year, {m: mf.on_or_before(close.index, d) for m, d in ago.items()}, ixday)
    alike = 1 + filled.loc[year, who].pct_change(fill_method=None).iloc[1:].mean(axis=1)
    shut = min(day, ixday or day)          # both to the same day, when the index's own close has not come
    out["equal"] = [number((alike[:shut].prod() - 1) * 100, 4), number((level[:shut].iloc[-1] / level.iloc[0] - 1) * 100, 4)] if who and pd.notna(level.iloc[-1]) else None

    # what the companies earned: since the record of the market, and over a year
    q = profits.read()
    quarter = profits.quarter_of(q, day)
    core4 = profits.wide(q).four()
    broad = mf.the_500(benchmark_store.read()["nifty500"].dropna().sort_index()[:day], close.get(BROAD, none).dropna())
    record = max((pd.Timestamp(w["from"]) for w in ip.waits(broad)), default=None) if len(broad) else None
    out["record"], out["pf"], out["back"] = iso(record), {}, {}
    ends = [d for d in core4.index if record is not None and d <= record and core4.ours.loc[d].notna().sum() > 100]
    if quarter is not None and ends and record >= mf.SINCE and reach is not None:        # without NSE's long file a former member has no price of that day
        base = max(ends)
        out["quarters"] = [iso(quarter), iso(base)]
        start = mf.on_or_before(sessions, record)
        price, t = sp.moved(px, tm_on(start), start, day), earned_since(core4, tm_on(start), quarter, base)
        for name, o in g["sector"].items() if len(price) else ():
            p, e = (f[[groups["sector"].get(s) == name for s in f.index]] for f in (price, t))
            if o["n"] < sc.RANKED or e["g"].notna().sum() < 8 or not len(p):
                continue
            out["pf"][name] = [to_show(e["g"].median(), 3), to_show(p.median(), 3), int(e["g"].notna().sum()), len(p), int(e["more"].sum()), len(e), to_show(max(-999, min(999, with_losses(e))), 1)]
            out["back"][name] = number((p >= 0).mean() * 100, 0)
        times = ix.pe[MARKET].dropna() if MARKET in ix.pe else none
        times = times[ic.GROUPS_WHOLE:]
        if len(times[:record]) and len(times) > 250:
            out["dear"] = [number(times[:record].iloc[-1]), number(times.median()), number((times > times[:record].iloc[-1]).mean() * 100)]
    if quarter is not None:
        t = earned_since(core4, tm_on(ago[12]), quarter, profits.year_before(quarter))
        for lv, of in groups.items():
            for name, o in g[lv].items():
                e = t[[of.get(s) == name for s in t.index]]
                o["py"] = [number(e["g"].median(), 0), int(e["g"].notna().sum()), int(e["more"].sum()), len(e), to_show(e["g"].median(), 1)] if len(e) >= 8 else None
    for name, v in cost(tm, day, today, groups["sector"]).items():
        if name in g["sector"] and g["sector"][name]["n"] >= sc.RANKED:
            g["sector"][name]["pe"] = v

    # years
    wanted = {lv: [k for k, o in g[lv].items()] for lv in g}
    key = disk_memo.digest("newlook_sectors_past", str(px.shape), iso(day), number(last.sum(), 2), version.stamp(version.held("membership_history.json")), *(sorted(of.items()) for of in groups.values()), disk_memo.code_fingerprint())
    slow = disk_memo.get("newlook_sectors_past", key, lambda: _past(px, ix, histories, groups, wanted, day, reach))
    out["wk"], out["months"], out["lasts"], out["years"] = slow["wk"], slow["months"], slow.get("lasts"), slow.get("years")
    for lv in g:
        for name, o in g[lv].items():
            v = np.array(slow["ln"][lv].get(name, []), dtype=float)
            w = v[np.isfinite(v)]
            if len(w) > 30:
                o["ln"], o["use"] = ic.line(v), [number(np.quantile(w, .1), 4), number(np.quantile(w, .9), 4)] if len(w) >= 100 else None
            o["mm"] = slow["mm"][lv].get(name) or [None] * len(slow["months"])
    whole = day.year - 1 if (day + pd.offsets.BDay(1)).year == day.year else day.year        # whole years only: half a year does not say how the year ended
    if BROAD not in close:
        return {"as_of": out["as_of"], "due": dashboard.calendar(day), "data": out | {"again": None, "falls": {}, "held": None, "forty": None, "spells": None, "alone": {}, "g": g}}
    broad_ix = close[BROAD].dropna()
    out["again"] = sc.ahead_again(close, [k for k in TEN_INDICES if k in close], BROAD, whole)
    out["falls"] = {n: sc.deepest(close[k]) for n, k in sc.INDICES.items() if k in close and close[k].notna().sum() > 250}
    out["held"] = sc.held_up(close, BROAD)
    out["forty"], out["spells"] = sc.forty_down(close, BROAD)
    out["alone"] = {n: [v["worst_fall"], v["high"], v["low"], to_show(ic.change(broad_ix, pd.Timestamp(v["high"]), pd.Timestamp(v["low"])), 1)] for n in sc.HELD_UP if (v := out["falls"].get(n))}
    out["g"] = g
    return {"as_of": out["as_of"], "due": dashboard.calendar(day), "data": out}
