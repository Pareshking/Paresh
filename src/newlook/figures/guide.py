"""The Guide's figures: every example with the day's own numbers, every number of a rule from the rule.

The order, the filters and the list are the site's (src/engine, lib/systems.py); what past prices say is counted in lib/guide_counts.py
from NSE's long file and kept with it. Kept under the version of everything read (lib/version.py), so only a night's new prices, a file or
a pull makes it anew. What the site's server does not hold is None and stands in NOT_HELD; the page says "not here yet" in its place."""
from __future__ import annotations

import json
from typing import Any

import pandas as pd

from src.core.logger import logger
from src.newlook.figures import dashboard, portfolio
from src.newlook.lib import book_figures as bf
from src.newlook.lib import everybody, guide_counts, past_prices, pieces, price_to_profit, profits, rule_numbers, systems, version
from src.newlook.lib import market_figures as mf
from src.newlook.lib.book_figures import iso, number, to_show
from src.newlook.lib.kept import Kept

# What the page needs and the site's server does not hold: the file, its size, who would write it.
NOT_HELD = ()              # S389: what the rule did on past prices is counted by the Sunday job (scripts/build_rule_past.py)
FILES = (*everybody.FILES, "track_record.json", "track_record_1000.json", "track_record_500.json", "track_record_nano.json", "record_books.json", "backtest_reference.json", "rule_on_past_prices.json", "backtest_page.json",
         "membership_history.json", "former_member_prices.parquet", "nse_market_caps.csv", "benchmark_indices.csv", "reference/screener_quarters.csv", "reference/nse_result_parts.csv",
         "reference/nse_classification.csv", "reference/nse/holidays.csv", "at_limit_study.json", "share_changes.csv")
WINDOWS = ("1M", "3M", "6M", "9M", "12M")
AVERAGES = "ITC"                            # the share the two averages are drawn of, as long as it is ranked
PAIR = ("QPOWER", "AUROPHARMA")             # one that rose more and stands lower, as long as that is so
LOW = "IDEA"
# Vodafone Idea in December 2018: its price as printed that day and the number of its shares (its own shareholding pattern for that
# quarter, filed with the exchanges). What was then does not change; what it is now is the day's.
LOW_THEN = {"p0": 37.75, "s0": 874}
GROUPS = (("Nifty 50", "N50"), ("Next 50", "NN50"), ("Midcap 150", "MID150"), ("Smallcap 250", "SMALL250"), ("Microcap 250", "MICRO250"))


def _version() -> str:
    return version.of("guide", FILES)


KEPT = Kept("guide", _version)


def kept() -> tuple[dict, bool] | None:
    return pieces.ready(KEPT)


def figures(site: Any) -> dict:
    """`site.show`, when there is one, puts the page before a reader who has no figures yet, while the other lists are read and the past
    is counted."""
    return pieces.figures(KEPT, lambda: make(site), lambda: make(site, first=True), getattr(site, "show", None))


# ── the order and the list ────────────────────────────────────────────────────

def parts_of(ranking: pd.DataFrame, weights) -> tuple[pd.DataFrame, float]:
    """(each look back against the others, as the engine puts it: a z-score with extremes pulled in, one column each; the largest
    difference between their weighted sum and the published score)."""
    from src.engine.calendar_momentum import winsorised_z
    z = pd.DataFrame({w: winsorised_z(pd.to_numeric(ranking[f"{w} Sharpe"], errors="coerce")) for w in WINDOWS})
    q = pd.Series(list(weights), index=list(WINDOWS), dtype=float)
    score = (z * q).sum(axis=1) / (z.notna() * q).sum(axis=1)
    return z, float((score - pd.to_numeric(ranking["Score"], errors="coerce")).abs().max())


def companies(y: systems.System, weights) -> tuple[list[list], float]:
    """([code, % below the one-year high, % from the 50-day average, 1 above it + 2 near the high + 4 on the list, five rises in %, five
    rises over their swings, five against the others, score] in the order of the places, the largest difference to the published score)."""
    from src.engine.exit_watch import _flag, no_close
    r = y.ranking.sort_values("Rank", kind="stable").reset_index(drop=True)
    z, off = parts_of(r, weights)
    held, closed = set(y.book["Symbol"]), no_close(r)
    above, near = _flag(r["Above 50 EMA"], r.index) & ~closed, _flag(r["Near 52W High"], r.index) & ~closed
    out = []
    for i, t in enumerate(r.to_dict("records")):
        rise = [t[f"{w} Return"] for w in WINDOWS]
        out.append([t["Symbol"], to_show(t["% High"]), to_show(t["% 50 EMA"]), int(above[i]) | int(near[i]) << 1 | int(t["Symbol"] in held) << 2,
                    [None if v is None or v != v else round(v * 100) for v in rise], [to_show(t[f"{w} Sharpe"]) for w in WINDOWS],
                    [to_show(z.at[i, w]) for w in WINDOWS], to_show(t["Score"], 3)])
    return out, off


def holdings(y: systems.System) -> tuple[list[list], list[str]]:
    """([code, its place as the rule counts, % below the high, % over the average it is kept on, 1 when it stays] in the order of the
    places, the held ones that are no longer in the index)."""
    if y.emptied or y.book.empty:       # sold all, or not begun yet
        return [], []
    r = y.assessed.set_index("Symbol")
    have = y.ranking.set_index("Symbol")
    rows, off = [], []
    for s in y.book["Symbol"]:
        if s not in have.index:
            off.append(s)
            continue
        over = [number(have.at[s, f"% {n} EMA"]) for n in sorted({50, y.rules.exit_ema})]
        q = r.at[s, "Qualified rank"]
        stays = pd.notna(q) and q <= y.rules.buffer_n
        rows.append([s, int(q) if pd.notna(q) else 0, number(have.at[s, "% High"]), max((v for v in over if v is not None), default=None), int(stays)])
    return sorted(rows, key=lambda h: have.at[h[0], "Rank"]), off


def two_places(y: systems.System, co: list[list]) -> dict | None:
    """A large company whose place among all is not its place as the rule counts, both places, and up to which place the two agree."""
    from src.engine.exit_watch import qualified_ranks
    rule = qualified_ranks(y.ranking, y.book["Symbol"], y.rules)
    all_ = {c[0]: i + 1 for i, c in enumerate(co)}
    upto = next((i for s, i in all_.items() if rule.get(s) != i), len(co) + 1) - 1
    apart = [s for s in y.ranking.sort_values("Market Cap (Cr)", ascending=False)["Symbol"] if s in rule.index and rule[s] != all_[s]]
    if not apart:
        return None
    s = "HDFCBANK" if "HDFCBANK" in apart else apart[0]
    return {"s": s, "a": all_[s], "b": int(rule[s]), "upto": upto}


def checks(day: pd.Timestamp, n: int = 3) -> list[list[str]]:
    from src.engine.rebalance_calendar import next_rebalance
    out, d = [], day
    for _ in range(n):
        check, fill = next_rebalance(d)
        out.append([iso(check), iso(fill)])
        d = pd.Timestamp(fill) + pd.Timedelta(days=1)
    return out


# ── the examples ──────────────────────────────────────────────────────────────

def averages(y: systems.System, wanted: str = AVERAGES) -> dict | None:
    """A year of closes with the 50- and the 200-day average, every third day, of the wanted share or, when it is not ranked, of the
    largest one with a year of prices. The close and the 50 days from NSE's long file, which has every trading day; the 200 days are the
    record's, so that the line ends where the sentence under it says (S373)."""
    from src.engine.calendar_momentum import year_window_start
    from src.engine.model_record import average_closes
    from src.ui.formats import to_session

    r = y.ranking.sort_values("Market Cap (Cr)", ascending=False)
    whole = r[pd.to_numeric(r["Horizons Scored"], errors="coerce") == 5]["Symbol"].tolist()
    s = wanted if wanted in whole else next(iter(whole), None)
    if s is None:
        return None
    t, p = r.set_index("Symbol").loc[s], past_prices.daily(y.deep[[s]], [], "2008-01-01")[0][s]
    record = to_session(average_closes(y.deep, y.system), y.as_of)
    own = past_prices.average_200(p, record[s].dropna() if s in record.columns else None)
    e = {50: p.ewm(span=50).mean(), 200: own.reindex(p.index).fillna(p.ewm(span=200).mean())}
    days = p.dropna().index
    # the days the high is counted over, every third, and the day of the high itself: the close began far above the line named "one-year high" and never met it
    year = days[max(0, year_window_start(days, len(days) - 1)):]
    days = year[::-1][::3][::-1].union([p[year].idxmax()])
    at = lambda v: [number(v[d], 2) for d in days]  # noqa: E731
    return {"s": s, "d": [iso(d) for d in days], "p": at(p), "a50": at(e[50]), "a200": at(e[200]), "close": number(t["CMP"], 2),
            "high": number(t["52W High"], 2), "gap50": number(t["% 50 EMA"]), "gap200": number(t["% 200 EMA"]), "gaph": number(t["% High"])}


def pair(y: systems.System, co: list[list], wanted: tuple[str, str] = PAIR) -> dict | None:
    """Two shares over a year, both from 100: the first rose more and stands lower. The two of the drawing while that holds; else the
    two among the 300 best with a year of prices of which the first swings nearest to twice as much, the larger companies first."""
    year = {c[0]: c[4][4] for c in co if c[4][4] is not None}
    place = {c[0]: i + 1 for i, c in enumerate(co)}
    p = y.deep[y.as_of - pd.DateOffset(years=1, days=10):]
    start = p.index[p.index <= y.as_of - pd.DateOffset(years=1)]
    if not len(start):
        return None
    p = p[start[-1]:]
    swing = lambda s: float(p[s].pct_change(fill_method=None).std(ddof=0) * 100)  # noqa: E731
    fits = lambda a, b: a in year and b in year and year[a] >= year[b] + 25 and year[b] >= 20 and place[a] >= place[b] + 25  # noqa: E731
    two = wanted if fits(*wanted) else None
    if two is None:
        large = y.ranking.sort_values("Market Cap (Cr)", ascending=False)["Symbol"].tolist()
        pool = [s for s in large if s in year and place[s] <= 300 and p[s].notna().all()][:120]
        wild = {s: swing(s) for s in pool}
        two = min(((a, b) for a in pool for b in pool if fits(a, b)), key=lambda t: abs(wild[t[0]] / wild[t[1]] - 2), default=None)
    if two is None:
        return None
    last = pd.Series(p.index, index=p.index).groupby(p.index.to_period("W-FRI")).last()
    days = sorted({p.index[0], *last})
    part = lambda s: [to_show(v, 1) for v in (p[s].ffill().reindex(days) / p[s].iloc[0] * 100)]  # noqa: E731
    return {"d": [iso(d) for d in days], "a": part(two[0]), "b": part(two[1]), "info": [[s, year[s], place[s], number(swing(s), 2)] for s in two]}


def young(prices: pd.DataFrame, day: pd.Timestamp) -> int | None:
    """How many shares have less than a year of prices on the NSE. None without its long file: our own may begin with the other exchange's."""
    closes, reach = past_prices.daily(prices, [], "2019-01-01")
    return None if reach is None else past_prices.under_a_year(closes, day)


def low_price(ranking: pd.DataFrame) -> dict:
    t = ranking.set_index("Symbol")
    if LOW not in t.index or not t.at[LOW, "Market Cap (Cr)"] > 0:
        return {**LOW_THEN, "p1": None, "s1": None}
    return {**LOW_THEN, "p1": number(t.at[LOW, "CMP"], 2), "s1": round(float(t.at[LOW, "Market Cap (Cr)"] / t.at[LOW, "CMP"]))}


def group_of(ranking: pd.DataFrame) -> pd.Series:
    """Each share's size of company: the first of NSE's five groups it stands in, by the ranking's own column of indices."""
    lists = ranking.set_index("Symbol")["Indices"].astype(str).str.split(r"[^A-Z0-9]+", regex=True)
    return lists.map(lambda have: next((k for _, k in GROUPS if k in have), None))


def weights(y: systems.System) -> pd.Series:
    """What each share held is of the list's money, in %; none for a list that has not begun."""
    return y.series.table.set_index("Symbol")["Weight %"].astype(float) if y.series is not None else pd.Series(dtype=float)


def sizes(tm: systems.System, small: systems.System | None) -> dict:
    """What the middle company of each group is worth in \u20b9 crore, of the smaller companies too, and the part of the list's money in small and
    micro companies and smaller ones."""
    group, worth = group_of(tm.ranking), pd.to_numeric(tm.ranking.set_index("Symbol")["Market Cap (Cr)"], errors="coerce")
    rows = [[n, number(worth[group == k].median(), 4)] for n, k in GROUPS if (group == k).any()]
    if small is not None:
        rows.append(["our smaller list", number(pd.to_numeric(small.ranking["Market Cap (Cr)"], errors="coerce").median(), 4)])
    w = weights(tm)
    return {"rows": rows, "small_money": round(float(w[group.reindex(w.index).isin(["SMALL250", "MICRO250"])].sum())) if len(w) else None}      # of all its money, the cash with it


# ── the record ────────────────────────────────────────────────────────────────

def sold(y: systems.System, sure: bool = True) -> dict:
    """Of the shares the list sold, how many had risen: bought and sold in the months before its record begins, bought and sold since, bought
    before and sold since; how many a check changed; whether each was sold within a year; how many it holds are up. Not `sure` (without the
    kept months, the lists of members or NSE's own closes other trades are worked out): the first four are None."""
    from src.engine.track_record import LATER_SIGNAL
    if y.series is None:       # not begun yet: nothing was ever sold
        return {**dict.fromkeys(("w", "live", "mixed", "from", "to", "check")), "within_a_year": False, "up": 0}
    kept_months = y.ledger.get("months") or {}
    after = [m for m in sorted(kept_months) if kept_months[m].get("origin") != "recorded"]
    live = pd.Period(after[-1], "M").end_time if after else pd.Timestamp.min
    t = y.record["closed_trades"]
    t = t[t["Status"] == "Closed"]
    date = lambda c: pd.to_datetime(t[c], format="%d %b %Y", errors="coerce")  # noqa: E731
    a, b, up = date("Entry Date"), date("Exit Date"), pd.to_numeric(t["Return %"], errors="coerce") > 0
    of = lambda ok: [int((ok & up).sum()), int(ok.sum())]  # noqa: E731
    now = y.series.table["Return since Entry %"].astype(float)
    trades = y.record["tradebook"]
    if bf.later_evenings(y):                  # a share bought on a later evening, once a sale that waited was done (S390), counts with its check
        trades = trades.assign(**{"Period Start": trades["Review"].fillna(trades["Period Start"])})
    bought = trades[trades["Action"].astype(str).str.contains("BUY")].groupby("Period Start").size().sort_index().iloc[1:]     # the first list is all new
    late = pd.to_datetime(bought.index) > pd.Timestamp(LATER_SIGNAL)       # by the rules from January 2027, once there are six of them
    new = int(late.sum()) >= 6
    bought = bought[late if new else ~late]
    rose = {"w": of(b <= live), "live": of(a > live), "mixed": of((a <= live) & (b > live))}
    if not sure:
        rose = dict.fromkeys(rose)
    return {**rose, "from": after[0] if after else None, "to": after[-1] if after else None,
            "within_a_year": bool(((b - a).dt.days <= 365).all()), "up": int((now > 0).sum()), "check": {"usual": number(bought.median(), 0), "of": len(bought), "from": iso(bought.index[0]), "to": iso(bought.index[-1]), "new": int(new)} if sure and len(bought) > 2 else None}


def live_line(y: systems.System, market: pd.Series) -> list[list]:
    """The list and the market day by day since it is live; [] without the kept months: this month would be taken for the first live one."""
    if getattr(y, "unread", None) or not any(m.get("origin") == "recorded" for m in (y.ledger.get("months") or {}).values()):
        logger.warning("New look: the record or its kept months are not here; the Guide does not say how the list did since October 2026.")
        return []
    return bf.line(y, market, market)


def every_listed(others: list, ranked: dict[str, set]) -> int | None:
    """How many shares are listed: those of the rankings and the others. None without one of these, or without the exchange's list."""
    return len(others) + len(set.union(*ranked.values())) if ranked.keys() >= set(everybody.OWN_SHARES) and others else None


def fell_together(y: systems.System, line: list[list], index: pd.Series) -> dict | None:
    """The list's worst fall since it is live, and how many of the shares it held at its start had fallen by its end."""
    if len(line) < 10:
        return None
    s = bf.standing(line, index)
    a, b = pd.Timestamp(s["fell_from"]), pd.Timestamp(s["worst_on"])
    had = [w for d, w in bf.periods(y) if d <= a]
    if not had or a >= b:
        return None
    p = y.series.marks if y.series.marks is not None else y.deep
    p = p.reindex(columns=[c for c in had[-1].index if c in p.columns]).ffill()
    down = p[:b].iloc[-1] < p[:a].iloc[-1]
    return {"a": iso(a), "b": iso(b), "n": int(down.sum()), "of": len(had[-1])}


def after_tax_percent() -> float:
    from src.engine.after_tax import ST_RATE
    return number(ST_RATE * 100)


def backtest_costs() -> dict | None:
    """How much less a year the rule made in the site's own run when a purchase and its sale cost 1% (data/backtest_reference.json)."""
    try:
        held = json.loads(version.held("backtest_reference.json").read_text(encoding="utf-8"))
        rows = held["rows"]
        return {"less": number((rows["as_tested"] - rows["cost_100"]) * 100), "since": held["settings"]["from"][:4]}
    except (OSError, ValueError, KeyError, TypeError) as exc:
        logger.warning("New look: the backtest's cost rows not read (%s); the Guide leaves the sentence out.", type(exc).__name__)
        return None


def older_rules() -> dict | None:
    """What the rules from January 2027 and those before them made a year on the same prices and days, of the Nifty 500 (data/backtest_page.json, the two
    ready sets of the Backtest page): the one comparison this page tells (S448; it said "neither was clearly better" beside that page's "clearly behind")."""
    try:
        held = json.loads(version.held("backtest_page.json").read_text(encoding="utf-8"))
        now, old = (next(s for s in held["sets"] if s["name"] == n)["y"] for n in ("Live rules", "Until December 2026"))
        return {"now": number(now), "old": number(old), "from": held["w"][0], "to": held["about"]["prices_to"]}
    except (OSError, ValueError, KeyError, TypeError, IndexError, StopIteration) as exc:
        logger.warning("New look: the two rules side by side not read (%s); the Guide leaves the sentence out.", type(exc).__name__)
        return None


def kept_months(day: pd.Timestamp) -> dict | None:
    """What the months of the record by the rules until December 2026 made a year, as Portfolio shows them: those counted afterwards (scripts/build_rule_past.py,
    `record_rule`: every share back to its first part each month) and those of the ledger, to the last one that did so."""
    from src.engine.track_record import RECORD_CONFIG
    try:
        before = (past_prices.counted("record_rule", day) or {})["months"]
        ledger = json.loads(version.held("track_record.json").read_text(encoding="utf-8"))["months"]
        since = {m: v["strategy"] * 100 for m, v in ledger.items() if before[-1][0] < m <= str(RECORD_CONFIG["hold_cap_from"])[:7]}
        made = [m[1] for m in before] + list(since.values())
        whole = pd.Series(made).div(100).add(1).prod()
        return {"from": before[0][0], "to": max(since), "a_year": number((whole ** (12 / len(made)) - 1) * 100)}
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        logger.warning("New look: the record's own months by the older rules not read (%s); the Guide leaves the sentence out.", type(exc).__name__)
        return None


def same_years(day: pd.Timestamp) -> list[dict]:
    """The portfolio's own months, today's rule on past prices and the market over the same years (portfolio.same_years; the table left that page in S453).
    [] without the months: the Guide leaves the table out."""
    try:
        months = json.loads(version.held("track_record.json").read_text(encoding="utf-8"))["months"]
        return portfolio.same_years([{"m": m, "k": "", "a": v["strategy"] * 100} for m, v in months.items()], past_prices.counted("record_rule", day), day)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        logger.warning("New look: the record's months not read (%s); the Guide leaves the table of the same years out.", type(exc).__name__)
        return []


def rule_changes(day: pd.Timestamp) -> dict:
    """The changes of the rules before those for selling, by the day each began with (S453: "Have the rules changed?"): {reset: no share is set back to its
    first part every month any more, members: only the index's own companies are scored, days: of the one-year high since}, and the first month whose
    shares were ranked on its last close but one (`fill`). From the evening of the first check under it on, `waits`: the day of the first trades at which a sale can wait
    (S390). The numbers of the rules themselves are in `rule`."""
    from src.engine.buy_after_sale import KEY, began
    from src.engine.rebalance_calendar import LAST_SESSION_FILL_FROM
    from src.engine.track_record import RECORD_CONFIG
    return {"reset": RECORD_CONFIG["hold_cap_from"], "members": RECORD_CONFIG["members_only_scoring_from"], "days": 365, "fill": str(LAST_SESSION_FILL_FROM)[:7],
            **({"waits": iso(since)} if (since := began(day, RECORD_CONFIG.get(KEY))) else {})}


def two_indices(market: pd.Series, broad: pd.Series) -> dict | None:
    """The Nifty Total Market and the Nifty 500 over the whole years since the first began, and that first day."""
    if not len(market) or not len(broad):
        return None
    first = market.index[0].year + 1
    last = market.index[-1].year if (market.index[-1].month, market.index[-1].day) == (12, 31) else market.index[-1].year - 1
    if last < first or broad.index[0] > pd.Timestamp(first - 1, 12, 31):
        return None
    a, b = pd.Timestamp(first - 1, 12, 31), pd.Timestamp(last, 12, 31)
    of = lambda s: number(bf.window_return(s, a, b, as_percent=True), 0)  # noqa: E731
    return {"ntm": of(market), "n500": of(broad), "from": first, "to": last, "first": iso(market.index[0])}


def in_both(tm: systems.System, other: systems.System | None) -> int | None:
    """How many shares two portfolios have in common; None while the shares of one are not known: "no share in common" was said of a list whose record could not be read (S446)."""
    return None if other is None or tm.unread or other.unread else len(set(tm.book["Symbol"]) & set(other.book["Symbol"]))


def make(site: Any, first: bool = False) -> dict:
    """`first`: without the other lists, and without what of the past takes long to count."""
    from src.engine.index_universe import index_history
    from src.engine.systems import membership_for
    from src.loaders import benchmark_store, former_members
    from src.ui.lw_chart import LW_VERSION

    lists, day, _, market = everybody.of_the_day(site, "the Guide", first)
    tm, n1000, small = (lists[k] for k in everybody.OWN_SHARES)
    n500 = lists["nifty_500"]
    rule = rule_numbers.rule_figures(day)
    co, off = companies(tm, rule["parts"])
    if off > 1e-6:
        logger.warning("New look: the Guide's sum of a share's place differs from the published score by up to %.6f.", off)
    hold, left = holdings(tm)
    line = live_line(tm, market)
    broad = benchmark_store.read()["nifty500"].dropna()[:day]
    history = membership_for(tm.system)
    past = {} if first else guide_counts.asked(former_members.with_former_members(tm.deep, history), history, index_history("nifty_500"))
    tried = past_prices.rule_on_past_prices(day=day, way=True)
    way, older = tried.get("way") or {}, past_prices.counted("record_rule", day) or {}
    year = older["years"][-1] if older.get("years") else None
    closes = bf.last_close(tm.deep, day)
    held = [s for s in tm.book["Symbol"] if s in tm.ranking["Symbol"].values]

    q = profits.read()
    growth = profits.growth(q, profits.quarter_of(q, day))["about"]
    inputs = price_to_profit.site_inputs(day, closes, tm.deep)
    times = price_to_profit.table(held, inputs)
    growth = growth.reindex(held).to_dict() | price_to_profit.growth_a_share(held, inputs)
    filed = pd.to_numeric(times["filed"], errors="coerce").where(~times["why_filed"].astype(str).str.startswith("loss"), float("inf")).dropna()
    split = [s for s in held if any(d > price_to_profit.BASE for d, _ in inputs.steps.get(s, ()))]

    ranked = {k: set(y.ranking["Symbol"]) for k, y in lists.items() if y is not None}
    traded = {k: bf.traded_a_day(y.book["Symbol"].tolist(), y.deep, y.volume) for k, y in lists.items() if y is not None}
    middle = lambda v: number(pd.Series(v, dtype=float).median(), 0) if v else None  # noqa: E731
    dots = past.get("next_month")
    moves = past.get("moves")
    d = {
        "to": iso(day), "co": co, "off": round(off, 6), "hold": hold, "left": left, "next": checks(day), "bought": iso(bf.last_review(tm)) if (tm.record.get("live_meta") or {}).get("fill_date") else None, "emptied": tm.emptied, "unread": int(bool(tm.unread)), "begun": int(bool(tm.ledger.get("months"))),
        "joins": list(tm.plan.buys), "itc": averages(tm), "pair": pair(tm, co),
        "young": young(tm.prices[tm.prices.columns.intersection(tm.ranking["Symbol"])], day),
        "low": low_price(tm.ranking), "rule": rule, "lw": LW_VERSION, "sizes": sizes(tm, small), "twice": two_places(tm, co),
        "two": in_both(tm, n1000), "smaller": len(small.ranking) if small is not None else None,
        "of1000": len(n1000.ranking) if n1000 is not None else None,
        "of500": len(n500.ranking) if n500 is not None else None, "two500": in_both(tm, n500),
        "three": {"ranked": len(set.union(*ranked.values())), "only": len(ranked["nifty_1000"] - ranked["total_market"] - ranked["smaller_companies"]),
                  "both": len(ranked["total_market"] & ranked["smaller_companies"])} if ranked.keys() >= set(everybody.OWN_SHARES) else None,
        "usual3": [middle(traded.get(k)) for k in everybody.LISTS],
        "dots": None if not dots else {"filled": round(dots[0]["of_100"]), "under": [m["under"] for m in dots], "months": dots[0]["months"],
                                       **by_year(dots), "since": guide_counts.SINCE,
                                       "fell": round(dots[0]["fell"]), "fell_all": round(dots[0]["fell_all"])},
        "usual": None if not moves else {"week": round(moves["others"]), "top": round(moves["top"]), "mid": round(moves["mid"], -1), "this": None},
        "empty": past.get("hard") or None, "idle": past_prices.in_cash() or None, "record": {"live": [line[-1][1] - 100, None if line[-1][2] is None else line[-1][2] - 100] if line else None, "since": line[0][0] if line else None,
                                                      "year": year[1:] if year else None, "y": year[0] if year else None, "before": dashboard.rebuilt(tm, market)},
        "sold": sold(tm, bool(line) and past_prices.trades_as_recorded(history)), "fell": fell_together(tm, line, market), "cash": number(max(0.0, 100 - float(weights(tm).sum()))),
        "falls": {"pct": tried.get("fell_pct"), "since": tried.get("since"), "index_pct": tried.get("index_fell_pct"),
                  "longer": tried.get("since_1999"), "from": (way.get("fall") or {}).get("from"), "low": (way.get("fall") or {}).get("low"),
                  "old": older.get("fall"), "change": way.get("change", {}).get("usual"), "change_old": way.get("change_old")},
        "profit": {"growth": number(pd.Series(growth, dtype=float).median(), 0), "without": number(price_to_profit.middle(times), 0), "filed": number(filed.median(), 0)}, "split": {"since": iso(price_to_profit.BASE), "s": split},
        "before": two_indices(market, broad), "tax": after_tax_percent(), "costs": backtest_costs(), "older": older_rules(), "kept": kept_months(day), "same": same_years(day), "changed": rule_changes(day), "stuck": stuck_before(day), "part": int(first),
    }
    table = everybody.read(site, "the Guide", True).names if first else everybody.names(site, "the Guide")
    if moves:
        d["usual"]["this"] = this_week(tm, co, rule["n"])
    d["listed"] = every_listed(table["l"], ranked)
    return {"as_of": iso(day), "due": dashboard.calendar(day), "D": d, "_with": {"NAMES": pieces.table("names", table)}}


def stuck_before(day: pd.Timestamp) -> list[int] | None:
    """Of 100 shares that closed at their lowest price allowed, how many were free the next day: after one price all day, and where it had still moved."""
    from src.loaders import price_limits
    from src.newlook.figures.market import STUDY_OLD
    s = price_limits.study()
    return [s["one_price"], s["moved"]] if s and pd.Timestamp(s["to"]) >= day - pd.Timedelta(days=STUDY_OLD) else None


def by_year(dots: list[dict]) -> dict:
    """Of 100 of the best how many did better in the worst and in the best year, and from which to which year. The first year begins in November, and the
    running one counts from its eleventh month on, as on Market: neither is a year yet."""
    last = pd.Period(guide_counts.SINCE, "M") + dots[0]["months"] - 1           # the last month counted
    years = range(int(guide_counts.FIRST[:4]) + 1, last.year + (last.month >= mf.YEAR_COUNTS))
    return {"years": [round(v) for v in _ends([m["years"][y] for m in dots for y in years])], "from": years[0], "to": years[-1]}


def _ends(v: list[float]) -> list[float]:
    return [min(v), max(v)]


def this_week(y: systems.System, co: list[list], n: int) -> int:
    """How many of the `n` best by place are others than on the last trading day of the week before."""
    from src.engine.rank_history import snapshots
    days = y.prices.index[y.prices.index <= y.as_of]
    before = days[days.to_period("W-FRI") < y.as_of.to_period("W-FRI")][-1]
    own = [c[0] for c in co if c[0] in y.prices.columns]
    then = snapshots(past_prices.one_block(y.prices[own]), [before]).dropna(subset=["score"]).nlargest(n, "score")["symbol"]
    return len({c[0] for c in co[:n]} - set(then))
