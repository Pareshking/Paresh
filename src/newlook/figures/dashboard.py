"""The Dashboard's figures: the three lists, the market beside them, the past behind them.

figures(site) reads what app.py loaded and the site's own functions (src/engine, src/ui/book_series.py, src/ui/model_plan.py); the counts
that no page of today had are in src/newlook/lib. What it made is kept under the version of everything it read: the prices' own version
(the store's revision and the files shared_prices watches), each file's date and size, and the code. So a night's new prices, a file or a pull makes it anew, and nothing
else does. The five questions of past prices move with NSE's long file, once a week, and are kept apart.

Not here yet, and why (each is None; the page says so in its place): NOT_HELD.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from src.core import disk_memo, once
from src.core.logger import logger
from src.newlook.lib import book_figures as bf
from src.newlook.lib import market_figures as mf
from src.newlook.lib import share_past as sp
from src.newlook.lib import changes, fear, limit_trades, names, past_prices, price_to_profit, profits, record, shares, slices, studies, systems, version, yardstick
from src.newlook.lib.kept import Kept

ROOT = Path(__file__).resolve().parents[3]
MARKET = yardstick.MARKET
# What a page needs and the site's server does not hold: the file, its size, who would write it.
NOT_HELD = ()              # S389: the fear index, days at a price limit and numbers of shares are written at night
FILES = ("nse_indices_history.parquet", "nse_indices_recent.csv", "benchmark_indices.csv", "breadth_history.csv",
         "momentum_health.csv", "nsdl_fpi_daily.csv", "results_calendar.csv", "results_calendar_meta.json", "backtest_reference.json", "rule_on_past_prices.json", "backtest_page.json",
         "membership_history.json", "nanocap_membership.json", "track_record.json", "track_record_1000.json", "track_record_500.json", "track_record_nano.json",
         "record_books.json", "former_member_prices.parquet", "corporate_actions_log.json", "nse_market_caps.csv",
         "reference/screener_quarters.csv", "reference/nse_result_parts.csv", "reference/results_restated.csv", "reference/nse_classification.csv", "reference/nse/equity_l.csv", "reference/nse/holidays.csv",
         "results_day_study.json", "fear_bonds_cash.csv", "price_limits.json", "at_limit.csv", "share_changes.csv", "reference/nse/index_weights.csv")


def _version() -> str:
    return version.of("dashboard", FILES)


KEPT = Kept("dashboard", _version)
kept = KEPT.ready           # what stands ready before app.py has read its prices (frame.py)


def figures(site: Any) -> dict:
    """`site.show`, when there is one, puts figures before a reader who has none yet: the first list and the market, while the other
    two lists are read and the past is counted (on a new machine, or after a change of this page's code)."""
    return KEPT.figures(lambda: make(site), lambda: make(site, first=True), getattr(site, "show", None))


# ── the calendar ──────────────────────────────────────────────────────────────

def calendar(day: pd.Timestamp) -> dict:
    """The next check and the close the list is bought at, the ones after, and the days the exchange is shut, from the first of `day`'s month on:
    the page counts the month's trading days with them."""
    from src.engine.rebalance_calendar import next_rebalance
    from src.loaders.nse_calendar import not_a_session
    dates, d = [], day
    for _ in range(4):
        check, fill = next_rebalance(d)
        dates.append([bf.iso(check), bf.iso(fill)])
        d = pd.Timestamp(fill) + pd.Timedelta(days=1)
    shut = [d for d in pd.date_range(day.replace(day=1), day + pd.Timedelta(days=130)) if d.weekday() < 5 and not_a_session(d.date())]
    held = price_to_profit._held(lambda: pd.read_csv(ROOT / "data" / "reference" / "nse" / "holidays.csv", parse_dates=["date"]).set_index("date")["description"],
                                 "holidays.csv", "only the holidays of a fixed date are known", {})
    return {"dates": dates, "shut": [[bf.iso(d), str(held.get(d) or not_a_session(d.date()) or "Market closed")] for d in shut]}


def results_ahead(day: pd.Timestamp, symbols: list[str]) -> list[list] | None:
    """[date, symbol] of the results meetings the holdings have announced, from `day` on; None without the calendar: not known is not "none"."""
    from src.engine import results_calendar as rc
    held = rc.for_book(rc.load(), symbols, [], day, ahead_days=60)
    if held is None:
        return None
    met = held.upcoming[held.upcoming["results"] == 1].drop_duplicates("symbol")
    return [[bf.iso(d), s] for d, s in zip(met["date"], met["symbol"])]


# ── one list ──────────────────────────────────────────────────────────────────

WHY_ON_LIST = {"the Ultra Nano Cap list": "this list", "the Nano Cap list": "this list"}


def _moved(table: pd.DataFrame, symbols: list) -> pd.Series:
    return pd.to_numeric(table.set_index("Symbol")["MTD %"].reindex(symbols), errors="coerce").round(8)


def up_and_down(table: pd.DataFrame, symbols: list) -> dict:
    """How many of the shares stand higher this month, and how many lower, by the prices, as Portfolio counts them: a rise of 0.04% is a rise, though it is printed 0.0%."""
    moved = _moved(table, symbols)
    return {"up": int((moved > 0).sum()), "down": int((moved < 0).sum())}


def hardly_moved(table: pd.DataFrame, held: list[dict]) -> dict[str, int]:
    """{share: 1 or -1} of those whose change of the month is printed 0.0%: which way they went, so that the dots and the table say what the count says."""
    moved = _moved(table, [h["s"] for h in held])
    return {h["s"]: 1 if moved[h["s"]] > 0 else -1 for h in held if h["c"] == 0 and moved[h["s"]] != 0}


def together(y: systems.System) -> dict | None:
    """What all its shares added since the live start, in points, what the trades cost, and what neither explains: prices corrected after they were recorded.
    The same count as Portfolio's "who" (lib/record.py); None where a share that left has no price here."""
    start = bf.live_start(y)[0]
    made = record.brought(y, record.frame(y), start, y.as_of)
    if made is None:
        return None
    worth = y.series.equity
    points, fee, own = float(made[0].iloc[-1].sum()), made[1], (float(worth.iloc[-1]) / float(worth[start]) - 1) * 100
    return {"shares": bf.number(points, 4), "costs": bf.number(-fee, 4), "rest": bf.number(own - points + fee, 4)}


def early_plan(day: pd.Timestamp, before: int = 3) -> dict | None:
    """What a plan seen `before` evenings ahead of a check was worth, at the past checks Actions counts: {"days", "checks", "left": of 100 shown leaving, how
    many left, "unseen": of 100 that left, how many had not been shown}."""
    row = next((r for r in (past_prices.counted("checks", day) or {}).get("early") or () if r["before"] == before), None)
    return row and {"days": before, "checks": row["checks"], "left": row["out"][2], "unseen": row["unseen"]}


def leaving(y: systems.System, held: list[dict], full: dict[str, str], short: dict[str, str]) -> tuple[list[dict], list[dict]]:
    """(who would leave at today's prices, who would come in), as the plan on Actions has them. A share can leave because it breaks a
    selling rule, or because it is no longer on the list the shares are picked from."""
    from src.engine.exit_watch import qualified_ranks
    row, off = {h["s"]: h for h in held}, dict(y.plan.off_list or {})
    place = qualified_ranks(y.ranking, rules=y.rules)

    def why(s: str) -> str:
        text = off[s]
        for theirs, ours in WHY_ON_LIST.items():
            text = text.replace(theirs, ours)
        return text[0].upper() + text[1:]
    gone = [{"s": s, "n": full.get(s, s), "z": short.get(s, s), "off": why(s) if s in off and row.get(s, {}).get("st") != "sell" else None}
            for s in y.plan.sells]
    come = [{"s": s, "n": full.get(s, s), "z": short.get(s, s), "p": None if pd.isna(place.get(s)) else int(place[s])} for s in y.plan.buys]
    return gone, come


def places(y: systems.System) -> tuple[list[str | None], dict[str, list]]:
    """Each holding's place three months ago, a month ago and now, and those days."""
    from src.engine.dashboard_insights import rank_trails
    now = y.assessed.set_index("Symbol")["Qualified rank"]
    recent = y.deep[y.as_of - pd.DateOffset(months=30):]
    days, trail = rank_trails(past_prices.one_block(recent.dropna(axis=1, how="all")), y.book["Symbol"].tolist(), now=now)
    return [bf.iso(d) for d in days.values()], trail


# What is known of a month whose recorded figure is not what its shares give (`restated`): {(system, month): the share left out and its fall in that month}.
# F110 (docs/DATA_FINDINGS.md, counted on 2 January 2027): on 3 November STL Networks had no prices in our files. The recorded figure stays.
WHY_RESTATED = {("nano", "2026-10"): {"share": "STL Networks", "fell_pct": 21}}


def restated(y: systems.System) -> dict | None:
    """The first live month whose frozen result and today's own count of the same shares lie half a point or more apart."""
    kept, curve = y.ledger.get("months") or {}, y.record["equity_gross"]
    start, _ = bf.live_start(y)
    for m in bf.months(y):
        row = kept.get(str(m["month"])) or {}
        if not m["finished"] or row.get("strategy") is None or row.get("origin") == "backfill" or m["from"] not in curve.index or m["to"] not in curve.index:
            continue
        own = (float(curve[m["to"]]) / float(curve[m["from"]]) - 1) * 100
        if m["from"] >= start and abs(own - m["list"]) >= .5:
            why = WHY_RESTATED.get((y.system, str(m["month"])))
            return {"month": f"{m['month']:%B}", "at": str(m["month"]), "printed_pct": bf.number(m["list"]), "own_shares_pct": bf.number(own), **({"why": why} if why else {})}
    return None


# ── everything ────────────────────────────────────────────────────────────────

def _read(path: str) -> pd.DataFrame | None:
    """One nightly file; None when it is not here or holds its heading and no row."""
    from src.loaders import app_pack
    try:
        held = pd.read_csv(app_pack.resolve(ROOT / "data" / path))
    except (OSError, ValueError) as exc:
        logger.warning("New look: %s not read (%s).", path, type(exc).__name__)
        return None
    if held.empty:
        logger.warning("New look: %s holds no row.", path)
        return None
    return held


def _wide(lists: dict[str, systems.System]) -> pd.DataFrame:
    """The closes of the companies of all the lists side by side."""
    out = None
    for y in lists.values():
        more = y.deep if out is None else y.deep[[c for c in y.deep.columns if c not in out.columns]].reindex(out.index)
        out = more if out is None else pd.concat([out, more], axis=1)
    return out


def _volume(y: systems.System, lists: dict[str, systems.System]) -> pd.DataFrame | None:
    """The shares traded of this list's companies, and of what it still holds that has left the list: from the list it is on now."""
    out, gone = y.volume, [s for s in y.book["Symbol"] if y.volume is not None and s not in y.volume.columns]
    for other in lists.values():
        more = [s for s in gone if other.volume is not None and s in other.volume.columns]
        if more:
            out = pd.concat([out, other.volume[more].reindex(out.index)], axis=1)
            gone = [s for s in gone if s not in more]
    return out


def make(site: Any, first: bool = False) -> dict:        # noqa: PLR0915 - the page from top to bottom
    """`first`: only the first list, and nothing of the past that takes long to count."""
    from src.engine.track_record import TRACK_RECORD_CONFIG
    from src.engine.exit_watch import BUY_EMA, qualified_ranks
    from src.engine.index_universe import ever_members, index_history
    from src.engine.membership import members_on
    from src.engine.pit_breadth import load as breadth
    from src.engine.pit_breadth import member_mask
    from src.engine.systems import membership_for
    from src.loaders import benchmark_indices, benchmark_store, former_members, other_prices, price_limits
    from src.loaders.nse_classification import fetch_sector_map
    from src.newlook.lib import everybody

    read = systems.all_of(site, *(systems.FIRST if first else ()))
    lists = {k: y for k, y in read.items() if y is not None}
    tm = lists["total_market"]          # without the market's own companies there is no page
    day = tm.as_of
    for k in [k for k, y in lists.items() if y.as_of != day]:       # not compared across days: the page says the list is not here
        logger.warning("New look: the %s list has prices to %s, the page to %s; it is left out.", k, bf.iso(lists.pop(k).as_of), bf.iso(day))
    index = everybody.indices(day)
    market = index.close[MARKET].dropna()
    broad = mf.the_500(benchmark_store.read()["nifty500"].dropna()[:day], index.close["nifty_500"].dropna() if "nifty_500" in index.close else market[:0])      # empty without the file
    history, h500 = membership_for(tm.system) or {}, index_history("nifty_500") or {}
    if not (history and h500):          # of no day is it known who was in the index: nothing is counted over its companies, and the page says so
        logger.warning("New look, Dashboard: who was in the indices is not known (membership_history.json).")
    full: dict[str, str] = {}
    for y in lists.values():
        full.update({s: names.full(s, n) for s, n in zip(y.ranking["Symbol"], y.ranking["Company Name"])})
    short = names.shorts(full)

    # prices that reach back: NSE's long file, then the site's own closes
    wide = _wide(lists)
    own = former_members.with_former_members(tm.deep, history)
    long, reach = past_prices.daily(own, ever_members(history) | ever_members(h500), "2008-01-01", filed=True)
    m_mask = member_mask(history, long.index[long.index >= mf.SINCE], [c for c in long.columns if c in ever_members(history)])
    if not history:                     # today's companies are those of the list; who was in on another day is not known
        m_mask = pd.DataFrame(True, index=long.index[-1:], columns=[s for s in tm.ranking["Symbol"] if s in long.columns])
    b_tm = breadth("total_market")
    b_tm = b_tm[:day] if b_tm is not None else pd.DataFrame()
    b_tm = sp.to_day(sp.unrounded(b_tm, long, m_mask), long, m_mask, day) if len(b_tm) else b_tm      # as Market reads it: the file's two decimals are not rounded again
    long = past_prices.on_ours(long, own)       # the shares' changes, lists and highs: by the closes of every page

    # profits: the last quarter beside the same one a year before, and what a share costs for a year's profit
    q = profits.read()
    quarter = profits.quarter_of(q, day)
    growth = profits.growth(q, quarter)
    inputs = price_to_profit.site_inputs(day, bf.last_close(wide, day), wide)
    times = price_to_profit.table([s for s in wide.columns if s in full], inputs)
    by_share = price_to_profit.growth_a_share(list(full), inputs)
    for s, v in by_share.items():
        if s in growth.index:
            growth.loc[s, ["growth", "about"]] = v
    growth["odd"] = growth.index.isin(profits.odd_tax(q, quarter)["symbol"])        # S415, A056: no per cent of one company, as on Stock and Screener

    store = benchmark_indices.read()
    momentum = {k: benchmark_indices.series(k, frame=store)[:day] for k in bf.MOMENTUM}
    money = bf.market_money(index.close)
    swing = studies.swings(wide.tail(studies.YEAR + 1)).iloc[-1]
    m500 = member_mask(h500, long.index[long.index >= pd.Timestamp(studies.FIRST)], [c for c in long.columns if c in ever_members(h500)]) if reach and h500 else None

    limits = price_limits.AtLimit(day)
    lists = with_index(lists, index.close)
    out: dict[str, dict | None] = {k: {"none": True, **bf.emptied(lists[k], yardstick.of(k, index.close, day))} if k in lists and not lists[k].unread else None if k in read else {"reading": True} for k in systems.LISTS}
    lists = {k: y for k, y in lists.items() if not y.unread and len(y.book) and y.record.get("live_meta")}      # a list without a book yet: the page says so
    held_any = {s for y in lists.values() for s in y.book["Symbol"]}
    ordinary = shares.ordinary_day(wide[[c for c in wide.columns if c in held_any]])
    for k, y in lists.items():
        mine = membership_for(y.system) or history
        days, trail = places(y)
        made = bf.list_figures(
            y, beside=yardstick.of(k, index.close, day), market=market, momentum=momentum, closes=index.close, history=history,
            pool=lambda d, h=mine: members_on(h, d, canonical=True) or set(), prices=wide, places=trail, growth=growth, times=times,
            middle=price_to_profit.middle, money=money, full=full, short=short, volume=_volume(y, lists))
        made["bead"]["how_did_they_do"].update(up_and_down(y.series.table, [h["s"] for h in made["h"]]))
        made["sizes"]["all"] = together(y) if any(r.get("pts") is not None for r in made["sizes"]["rows"]) else None
        faint = hardly_moved(y.series.table, made["h"])
        since = pd.Timestamp(made["month"]["bought"])
        for h in made["h"] if limits.known and set(index.close.index[index.close.index > since]) <= limits.held else ():      # this month's days at the lowest price allowed; nothing is said while a day of them is not here
            h.update(k=sum(d > since for d in limits.days(h["s"], "L", True)), kc=sum(d > since for d in limits.days(h["s"], "L", False)))
        gone, come = leaving(y, made["h"], full, short)
        off = {g["s"]: g["off"] for g in gone if g["off"]}
        for h in made["h"]:
            if h["s"] in off:
                h.update(st="off", off=off[h["s"]])
        made["h"].sort(key=lambda h: {"sell": 0, "off": 1}.get(h["st"], 2))
        for h in made["h"]:
            s = h["s"]
            h["ps"], h["od"] = s in by_share, bf.number(ordinary.get(s))
            if s in faint:
                h["cw"] = faint[s]
            why = str(times.at[s, "why_without"]) if s in times.index else ""
            h["why"] = next((v for w, v in WHY_NOT_CLEAR.items() if w in why), None) if h["pe"] is None else None
            h["loss"] = h["pe"] is None and why.startswith("loss")
        symbols = [h["s"] for h in made["h"]]
        wild = swing.reindex(symbols).dropna()
        range_ = y.ranking["Symbol"].tolist()
        made["rules"]["buy"] = BUY_EMA
        made.update(
            of=len(range_), able=len(qualified_ranks(y.ranking)), counted=len(qualified_ranks(y.ranking, y.book["Symbol"], y.rules)), no_results=int((~pd.Index(range_).isin(growth.index)).sum()), place_days=days, leaving=gone, joining=come,
            results=results_ahead(day, symbols), measured=len(wild), swings=[bf.number(v * 100) for v in wild], odd_month=restated(y),
            changed={"on": bf.iso(y.record["live_meta"]["fill_date"]), "sold": int(y.record["live_meta"].get("n_sold") or 0)},
            ways=three_ways(long, members_on(history, bf.live_start(y)[0], canonical=True) or set(), market, bf.live_start(y)[0], day))
        out[k] = made

    # the market
    depth = mf.below_highs(long, m_mask, market) if reach and history else mf.below_highs(long, m_mask.tail(1), market)
    if not (reach and history):       # without the long file or the lists of members today is known, a usual day is not
        depth["values"].update(usual_middle=None, lo=None, hi=None, usual_down_20_pct=None, as_far_on_pct_of_days=None, gap_one_day_in=None)
    gap500 = mf.below_highs(long, m500, broad)["values"]["gap_one_day_in"] if m500 is not None and len(broad) else None
    pe = index.pe[MARKET].dropna()
    priced = len(pe) > 0 and pe.index[-1] == day
    year_ago = market.index[market.index <= day - pd.DateOffset(years=1)][-1]
    lead_days, best = mf.strongest(past_prices.one_block(long[day - pd.DateOffset(months=32):][list(m_mask.columns)].dropna(axis=1, how="all")), history) if history else ([], None)
    health, nsdl = mf.with_the_index(_read("momentum_health.csv"), broad), _read("nsdl_fpi_daily.csv")      # as Market reads it
    rule = past_prices.rule_on_past_prices(day=day, way=True)
    if rule.get("way"):         # the lowest day is not a week's end: where the market stood that day
        rule["way"] = {**rule["way"], "low_index_pct": bf.number(_below(market, rule["way"]["fall"]["low"]))}
    asked = _asked_of_the_past(long[:reach], m500, m_mask, broad, history, h500, tm.rules) if reach and history and h500 and len(broad) and not first else {}
    growers = _growers(times, growth, tm.ranking["Symbol"].tolist())
    calendar_ = calendar(day)
    return {"as_of": bf.iso(day), "data": {
        "as_of": bf.iso(day), "calendar": calendar_, "limit": round(TRACK_RECORD_CONFIG["sector_cap"] * 100), "lists": out,
        "limited": limit_trades.limited(limits, held_in(out)),
        "index": mf.index_today(market, day), "bad": how_bad(market, broad), "index_500_to": bf.iso(broad.index[-1]) if len(broad) else None,
        "twins": twins(lists), "growers": growers,
        "depth": depth["each"], "dots": {"v": depth["values"], "rows": depth["rows"]}, "gap500": gap500,
        "above200": mf.usual(b_tm.get("above_200", pd.Series(dtype=float))), "lows": mf.usual(b_tm.get("hl252_lows", pd.Series(dtype=float)), 0),
        "breadth_to": bf.iso(b_tm.index[-1]) if len(b_tm) else None,
        "pe": mf.by_weeks(pe), "pev": {**mf.usual(pe, 1), "to": bf.iso(pe.index[-1]), "known": bool(priced)} if len(pe) else None,
        "fear": fear.figures(other_prices.series("vix", day), benchmark_store.read()["nifty50"], day), "slice": slices.figures(bf.last_close(wide, day).get(slices.COMPANY), day),
        "ways12": three_ways(long, members_on(history, year_ago, canonical=True) or set(), market, year_ago, day),
        "size_year": {n: bf.number(mf.window_return(index.close[k].dropna(), year_ago, day, as_percent=True)) for n, k in bf.SIZES if k in index.close and index.close[k].last_valid_index() == day},
        "lead": lead(lead_days, mf.by_sector(lead_days, best, fetch_sector_map()), *mf.by_index(lead_days, best, {n: index_history(k) for n, k in INDICES})) if lead_days else None, "led_again": studies.led_again(index.close), "foreign": mf.foreign_money(nsdl, long.index) if nsdl is not None else None,
        "strong": mf.strong_lately(health) if health is not None else None, "weather": mf.strong_by_weather(health, broad) if health is not None and len(broad) else None,
        "weather_rule": past_prices.rule_by_weather(broad, "2021-12") if len(broad) else None, "tell": past_prices.years_to_tell(),
        "noguide": no_guide(nsdl, health) if len(broad) else None, "invest": mf.day_you_invest(broad) if len(broad) else None, "after": {str(p): mf.after_a_fall(broad, p) if len(broad) else None for p in (3, 5, 7)},
        "early": early_plan(day), "rule": rule, "asked": asked,
        "jolt": past_prices.results_day(),
        "deep": since_2021(tm, market, "total_market" in lists),
        "ages": {"quarter": bf.iso(quarter), "results_known": _announced_by(), **({"results_old": old} if (old := changes.old_calendar(day)) else {}), "strong_to": None if health is None else str(health["month"].iloc[-1])}}}


WHY_NOT_CLEAR = {"hardly": "hardly any profit is left without other income", "outside": "whose the other income is, the results do not say",
                 "odd": "an odd tax or a one-off", "many": "many new shares within the year", "split off": "a part of the company was split off within the year",
                 "newest splits": "the newest splits are not here yet", "its trade": "whether other income is its trade is not known just now"}


def with_index(lists: dict[str, Any], closes: pd.DataFrame) -> dict[str, Any]:
    """The lists whose own index has a column of closes. One without is told as not read, as on Portfolio and Actions: it took the page down for every list (S446)."""
    lack = [k for k in lists if not yardstick.there(k, closes)]
    if lack:
        logger.warning("Dashboard: no closes of the index beside %s; told as not read.", ", ".join(lack))
        once.amiss()
    return {k: y for k, y in lists.items() if k not in lack}


def held_in(out: dict[str, dict | None]) -> list[str]:
    """Every share the portfolios of the page hold. One that could not be read is None, one still being read has no shares yet: the others stand (S446)."""
    return sorted({h["s"] for one in out.values() if one for h in one.get("h", ())})


def _announced_by() -> str | None:
    from src.engine.results_calendar import fetched_on
    return bf.iso(fetched_on())


def how_bad(market: pd.Series, broad: pd.Series) -> dict:
    """What a fall of each size is called (lib/market_figures.py). Without the closes of the Nifty 500 since 1999 it is not said how often the rare ones came."""
    if len(broad):
        return mf.how_bad(market, broad)
    said = mf.how_bad(market, market)
    for of_ in said.values():
        for one in of_[2:]:
            one["sentence"] = f"{one['sentence'].split('. ')[0]}. Not here yet: how often the Nifty 500 has fallen as far."
    return said


def three_ways(px: pd.DataFrame, members: set[str], index: pd.Series, a: pd.Timestamp, b: pd.Timestamp) -> dict:
    """The index, its average share and its middle share from `a` to `b` (lib/market_figures.py). Where the companies of that day are not known, the
    index alone."""
    return mf.three_ways(px, members, index, a, b) or {
        "since": bf.iso(a), "index_pct": bf.number(mf.window_return(index, a, b, as_percent=True)) if index.index[-1] == b else None,
        "average_share_pct": None, "middle_share_pct": None, "beat_the_index": None, "of": 0, "beat_the_index_pct": None}


def twins(lists: dict[str, systems.System]) -> dict | None:
    """How many shares the two larger lists have in common, and how closely their days went together since both are live."""
    if not {"total_market", "nifty_1000"} <= set(lists):
        return None
    a, b = lists["total_market"], lists["nifty_1000"]
    start = max(bf.live_start(a)[0], bf.live_start(b)[0])
    x, z = (y.series.equity[start:].pct_change().dropna() for y in (a, b))
    made = [bf.number((y.series.equity.iloc[-1] / y.series.equity[:start].iloc[-1] - 1) * 100) for y in (a, b)]
    return {"shared": len(set(a.book["Symbol"]) & set(b.book["Symbol"])), "link": bf.number(x.corr(z), 2), "since": bf.iso(start), "made": made}


def _growers(times: pd.DataFrame, growth: pd.DataFrame, range_: list[str]) -> dict | None:
    """What the fastest-growing fifth of the range costs for a year's profit, and the others: companies with a profit a year ago."""
    cost = price_to_profit.first_count(times).reindex(range_).dropna()
    g = growth["about"].reindex(cost.index).dropna()
    if len(g) < 50:
        return None
    fifth = -(-g.rank(method="first", pct=True) * 5 // 1)
    return {"fastest_fifth": bf.number(cost[g.index][fifth == 5].median(), 0), "rest": bf.number(cost[g.index][fifth < 5].median(), 0), "companies": len(g)}


# The five indices the Nifty Total Market is made of, largest companies first, by the names a reader knows them under.
INDICES = (("Nifty 50", "nifty_50"), ("Next 50", "nifty_next_50"), ("Midcap 150", "nifty_midcap_150"), ("Smallcap 250", "nifty_smallcap_250"), ("Microcap 250", "nifty_microcap_250"))


def lead(days: list[pd.Timestamp], count: pd.DataFrame, sizes: pd.DataFrame | None = None, even: dict[str, float] | None = None) -> dict | None:
    """Three sectors of the 50 strongest shares, month by month: the first a year ago, the one with the highest month since, and the
    first now; when two of them are one and the same, the next largest now. `all`: where every one of the 50 was (S445), by sector, the largest now first,
    and by index (`sizes`, and how an even spread would be: lib/market_figures.py, by_index)."""
    if count.empty:
        return None
    first, now = count[days[0]].idxmax(), count[days[-1]].sort_values(ascending=False)
    peak = count.drop(index=[first]).max(axis=1).idxmax()
    last = next(s for s in now.index if s not in (first, peak)) if now.index[0] in (first, peak) else now.index[0]
    rows = [{"name": names.sector(s), "n": [int(v) for v in count.loc[s]]} for s in (first, peak, last)]
    top = [int(count[d].sum()) for d in days]
    every = count[count.sum(axis=1) > 0].groupby(names.sector).sum()
    every = every.assign(most=every.max(axis=1), name=every.index).sort_values([days[-1], "most", "name"], ascending=[False, False, True])[days]
    return {"days": [bf.iso(d) for d in days], "sectors": rows, "of": top[-1], "leads_now": names.sector(now.index[0]),
            "all": {"n": top, "sectors": [[s, v] for s, v in zip(every.index, every.to_numpy().tolist())],
                    "sizes": [[s, v, bf.number((even or {}).get(s), 4)] for s, v in zip(sizes.index, sizes.to_numpy().tolist())] if sizes is not None and even else None}}


def rebuilt(y: systems.System, market: pd.Series) -> dict | None:
    """The months before the record of this site begins, calculated from past prices: what the list and the two indices made in them, and what the first
    count of those months said before they were counted again. The Guide tells them (S453)."""
    kept = y.ledger.get("months") or {}
    old = [m for m in sorted(kept) if kept[m].get("origin") != "recorded"]
    if not old:
        return None
    grow = lambda v: (float(pd.Series(v).add(1).prod()) - 1) * 100  # noqa: E731
    first = (y.ledger.get("rebuilds") or [{}])[0].get("previous_values") or {}
    a, b = pd.Period(old[0], "M"), pd.Period(old[-1], "M")
    days = y.series.equity.index
    return {"from": old[0], "to": old[-1], "list_pct": bf.number(grow([kept[m]["strategy"] for m in old])),
            "index_pct": bf.number(mf.window_return(market, days[days >= a.start_time][0], b.end_time, as_percent=True)),
            "nifty_500_pct": bf.number(grow([kept[m]["benchmark"] for m in old])),
            "first_said": None if not first else {"to": max(first), "pct": bf.number(grow(list(first.values())), 0),
                                                  "now": bf.number(grow([kept[m]["strategy"] for m in first if m in kept]), 0)}}


def since_2021(y: systems.System, market: pd.Series, live: bool) -> dict:
    """How far below its record the index stood at each week's end since the rule on past prices begins, and how far the live list below
    its own high since it is live."""
    from src.engine.metrics import drawdown
    deep = lambda s: drawdown(s) * 100  # noqa: E731
    worst = lambda s: {"pct": bf.number(s.min()), "date": bf.iso(s.idxmin())}  # noqa: E731
    idx = deep(market)["2021-12-01":]
    own = deep(y.series.equity[bf.live_start(y)[0]:]) if live else pd.Series(dtype=float)
    return {"index": mf.by_weeks(idx)[1:] if len(idx) else [], "index_worst": worst(idx) if len(idx) else None,
            "live": mf.by_weeks(own) if live else [], "live_worst": worst(own) if live else None, "from": bf.iso(own.index[0]) if live else None}


def _below(market: pd.Series, day: str) -> float | None:
    from src.engine.metrics import drawdown
    at = (drawdown(market) * 100)[:day]
    return float(at.iloc[-1]) if len(at) else None


def no_guide(nsdl: pd.DataFrame | None, health: pd.DataFrame | None) -> bool | None:
    """Whether heavy foreign buying has told nothing about strong shares in the month after: the link between the two is within chance."""
    from src.engine.dashboard_insights import flow_evidence
    from src.loaders import benchmark_store
    seen = flow_evidence(nsdl, health, benchmark_store.read())
    return None if seen is None else bool(abs(seen.corr_next) < 1.96 / seen.tested ** .5)


DAYS_EARLY = 3      # sessions before a check, for what an early look is worth


def _asked_of_the_past(long: pd.DataFrame, m500: pd.DataFrame, m750: pd.DataFrame, index: pd.Series, history: dict, h500: dict, rules: Any) -> dict:
    """The questions of past prices (lib/studies.py), kept until NSE's long file, the member lists or the code change. `long` ends with
    that file, so that the answers are the same whichever day of the week they are counted."""
    from src.engine.rank_history import snapshots

    def count() -> dict:
        px = long[list(m500.columns)]
        members = m500.reindex(px.index, fill_value=False)
        out = {}
        for name, ask in (("halved", lambda: studies.halved(px, members)), ("beaten_down", lambda: studies.beaten_down(px, members)),
                          ("jumpy", lambda: studies.jumpy(px, members)), ("how_many", lambda: studies.how_many(px, members, index))):
            out[name] = ask()
        ends = studies.month_ends(px.index)["2009-12":]
        ends = ends[(ends.index.month == 12) | (studies.on_days(index, px.index).reindex(ends).pct_change().shift(-1).to_numpy() <= -.05)]
        best = studies._best(snapshots(px, list(ends), membership=h500))
        out.update(bad_months=studies.bad_months(px, members, index, best), best_two=studies.best_two(px, index, best))
        x = past_prices.one_block(long.loc["2020-09-01":, list(m750.columns)])
        ends = pd.Series(x.index, index=x.index).groupby(x.index.to_period("M")).last()
        months = [d for d in ends if d >= pd.Timestamp("2021-12-01")]
        early = [x.index[x.index.get_loc(d) - DAYS_EARLY] for d in months[1:]]
        ranked = snapshots(x, [*months, *early], membership=history)
        at = lambda days: ranked[ranked["in_index"] & ranked["date"].isin(days)]  # noqa: E731
        return {**out, "top_places": studies.top_places(at(months)),
                "early_look": {"days": DAYS_EARLY, **(studies.early_look(x, at(months), at(early), rules) or {})}}
    members = version.stamp(version.held("membership_history.json"))
    return disk_memo.get("newlook_studies", disk_memo.digest("studies", version.long_file(), members, disk_memo.code_fingerprint()), count, slot="studies")
