"""Portfolio's figures: the whole record of the Total Market list, its live part and the part worked out afterwards never joined but in the
total of 2026, which says so (`years`), and the three other lists since their first purchase.

figures(site) reads what app.py loaded, the site's own ledgers, series, trades and exposures (src/newlook/lib/record.py, book_figures.py). A
recorded month is printed as the ledger holds it. Kept as the Dashboard's figures are (lib/kept.py).

Not here yet, and why: NOT_HELD. The page says so in the place of each.
"""
from __future__ import annotations

import functools
import re
from typing import Any

import numpy as np
import pandas as pd

from src.core import once
from src.core.config import CRORE, DAYS_PER_YEAR, DEFAULT_SECTOR_CAP
from src.core.logger import logger
from src.engine.track_record import SHADOWS
from src.newlook.figures import dashboard
from src.newlook.lib import book_figures as bf
from src.newlook.lib import limit_trades, listed, names, past_prices, record, version, yardstick
from src.newlook.lib.kept import Kept
from src.newlook.lib.book_figures import to_show
from src.newlook.lib.record import grown, iso, number
from src.newlook.lib.stock_words import SIZE
from src.newlook.lib.systems import System

MARKET, MARKET_NAME = yardstick.MARKET, yardstick.MARKET_NAME
OLD_RULES_LAST = pd.Timestamp("2026-12-30")     # lists bought before the close after this check were made by the rules until December 2026
LEFT_OUT = {"smaller_companies": {"month": "2026-10", "share": "STL Networks", "fell": -21.1, "with_it": -6.6, "recorded": -5.7, "found": "2027-01-02"}}     # a dated finding: no prices of it were held when the month was recorded; the record is not changed
# The rules from January 2027 over the years the page sets beside the older ones: the Sunday job counts them from its next run on ("same_years" in scripts/build_rule_past.py).
# Until the file holds them, and for 60 days at most, these of years that are over: counted `on` that day by the job's own run, which gave the held 23.8% a year and the fall of 36.83% again;
# once more by hand from its lists of shares and the exchange's closes (75.08 and 196.21); the first also from the held weeks under its high and months behind the Nifty 500.
SAME_YEARS = {"on": "2027-01-02", "rows": [["2021-12-31", "2025-12-31", 75.1103, 60.5823], ["2021-10-29", "2026-11-30", 196.2706, 63.8079]]}
NOT_HELD = ()              # S389: the years before are counted by the Sunday job (scripts/build_rule_past.py, "record_rule")
FILES = tuple(f for f in dashboard.FILES if f not in ("nsdl_fpi_daily.csv", "momentum_health.csv", "breadth_history.csv", "results_day_study.json", "results_calendar.csv",
                                                      "results_calendar_meta.json", "reference/screener_quarters.csv", "reference/nse_result_parts.csv")) + (
    "book_exposure.csv", "reference/nse/symbolchange.csv", "price_limits.json", "at_limit.csv", "reference/nse/founders.csv",
    *(s.ledger_path.name for s in SHADOWS.values()))       # the practice portfolios: a file each, written when its first month is recorded
OTHERS = (("Nifty 50", "nifty_50"), ("Nifty 100", "nifty_100"), (MARKET_NAME, MARKET), ("Nifty 500", "nifty_500"), ("Momentum 50", "nifty500_momentum_50"),
          ("Nifty Midcap 150", "nifty_midcap_150"), ("Nifty Smallcap 250", "nifty_smallcap_250"),
          ("The 500, each counted the same", "nifty500_equal_weight"), ("Nifty Microcap 250", yardstick.MICRO))
SIZE_INDEX = {"Large": "nifty_100", "Mid": "nifty_midcap_150", "Small": "nifty_smallcap_250", "Micro": "nifty_microcap_250"}
GROUPS = (("Nifty 50", "nifty_50"), ("Nifty Next 50", "nifty_next_50"), *((SIZE[n], "nifty_" + n.lower().replace(" ", "_")) for n in SIZE))     # one share's size, as its own page calls it
YOUNG = ("smaller_companies", "nifty_1000", "nifty_500")
KEPT = Kept("portfolio", lambda: version.of("portfolio", FILES))
kept = KEPT.ready


def figures(site: Any) -> dict:
    return KEPT.figures(lambda: make(site))


# ── what is read from a file ──────────────────────────────────────────────────

def before(day: pd.Timestamp | None = None) -> dict | None:
    """The record's rule on the years before it: its months and years, its deepest fall, January's lists left alone, lists drawn by chance beside
    it. None while the Sunday job's file is missing or old."""
    return past_prices.counted("record_rule", day)


def rule_figures(check) -> dict:
    """What the page says of the rules in figures, from the settings the record runs on: {n: shares, part: % a share is bought with, top: % it may grow to,
    back: the months whose check sets every share back to `part`, old: the selling rules until December 2026, since: what began with the ranking of a day
    before that ({reset: no more back to `part` every month, closes: from how many closes an average counts, high: days of the one-year high, members: only
    the index's own companies are scored}), floor: [₹ crore a smaller company had to be worth, and has to be now], thin: ₹ crore a day under which a share
    is hardly traded, link: trading days over which shares are held against one another, n1000: [NSE's notice of its Nifty 1000, its first day in the daily file]}."""
    from src.engine import extra_universe, nifty1000_backfill, ultra_nano
    from src.engine.backtester import EMA_MIN_PRINTS
    from src.engine.track_record import LATER_SIGNAL, RECORD_CONFIG, live_config_at
    now, old = live_config_at(check), live_config_at(pd.Timestamp(LATER_SIGNAL) - pd.Timedelta(days=1))
    return {"n": int(now["top_n"]), "part": round(now["buy_size"] * 100), "top": round(now["hold_cap"] * 100), "back": [int(m) for m in now["weight_reset_months"]],
            "old": {"place": int(old["buffer_n"]), "price": round((1 - old["high_pct"]) * 100), "average": int(old["ema_period"])},
            "since": {"reset": RECORD_CONFIG["hold_cap_from"], "members": RECORD_CONFIG["members_only_scoring_from"], "average": RECORD_CONFIG["ema_warmup_from"],
                      "high": RECORD_CONFIG["high_rule_from"], "closes": int(EMA_MIN_PRINTS), "days": 365},
            "floor": [round(extra_universe.FLOOR_RUPEES / CRORE), round(ultra_nano.BUY_FLOOR_CR)], "thin": bf.THIN, "link": 90,
            "n1000": ["2026-11-12", nifty1000_backfill.FIRST_PUBLISHED]}


def todays_rule(day: pd.Timestamp) -> dict:
    """The rule from January 2027 on the same 750 and their past prices (past_prices.rule_on_past_prices), with the days between which it fell deepest."""
    tried = past_prices.rule_on_past_prices(day=day, way=True)
    fell = (tried.pop("way", None) or {}).get("fall") or {}
    return {k: v for k, v in tried.items() if k != "since_1999"} | ({"fell_from": fell["from"], "fell_low": fell["low"]} if fell else {})


def same_years(rows: list[dict], before: dict | None, day: pd.Timestamp | None = None) -> list[dict]:
    """Both rules and the market over the same years: [{from, to, whole: calendar years only, old, new, index: [% a year, % in all]}]. The older rules' from the months
    this page prints, the worked-out years before the record and the record's own; the newer ones' from the Sunday job. A span the older rules do not fill is left out."""
    held = (past_prices.counted("on_past_prices", day) or {}).get("same_years")
    if not held:
        held = SAME_YEARS["rows"] if day is None or (day - pd.Timestamp(SAME_YEARS["on"])).days <= 60 else []
    made = {**{r[0]: r[1] for r in (before or {}).get("months") or []}, **{r["m"]: r["a"] for r in rows if r["k"] != record.RUNNING}}
    out = []
    for a, b, new, index in held:
        a, b = pd.Timestamp(a), pd.Timestamp(b)
        months = [made.get(str(m)) for m in pd.period_range(a + pd.Timedelta(days=5), b, freq="M")]      # from the close of a month's last days: the next month is the first
        if b >= OLD_RULES_LAST + pd.Timedelta(days=5) or any(m is None or pd.isna(m) for m in months):
            continue
        old = (float(np.prod([1 + m / 100 for m in months])) - 1) * 100
        rate = lambda v, n=(b - a).days / DAYS_PER_YEAR: [number(((1 + v / 100) ** (1 / n) - 1) * 100), number(v)]  # noqa: E731
        out.append({"from": iso(a), "to": iso(b), "whole": a.month == b.month == 12, "old": rate(old), "new": rate(new), "index": rate(index)})
    return out


def on_backtest() -> dict | None:
    """What the Backtest page prints where a reader takes it for the same as a figure of this page: {fall: its last deep fall in %, low: the week it ended, deep: its deepest
    since its first purchase, {pct, from, low, since} by days,
    years: {year: [its result in %, by the rules until December 2026]}}. There the rule from January 2027 chooses from the Nifty 500, and a fall is counted by week ends; here it is the rule
    until December 2026 on the 750, by days. None without its file."""
    try:
        whole = past_prices._held(past_prices.TESTED)
        last = whole["R"]["jan"]["lastfall"]
        deep = past_prices.tested_since_1999(past_prices.TESTED)
        return {"fall": number(last["pct"]), "low": last["low"], "deep": deep and {**{k: deep[k] for k in ("from", "low", "since")}, "pct": number(deep["pct"])}, "years": {str(r[0]): [number(r[2]), number(r[3])] for r in whole["years"] if r[1] == 12}}
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        logger.warning("Portfolio: the figures of Backtest could not be read (%s); the page does not name them.", type(exc).__name__)
        return None


def practice(equity: pd.Series | None = None) -> dict:
    """The practice books, as today's Portfolio has them (S243): those with a finished month beside this list over the same days, and
    the ones that wait for their first. `equity`: this list's own value day by day. A practice book begins with its first purchase, until December
    2026 at the close of a month's first session, while this list's months run from the close before: "Near its high" stood half a point behind
    over two different spans and level over one (S415)."""
    from src.ui.views.portfolio_page import shadows
    try:
        rows, waiting = shadows()
    except Exception:  # noqa: BLE001 - the practice books cost their own table, not the page
        logger.exception("Portfolio: the practice books could not be read.")
        once.amiss()
        return {"rows": None, "waiting": []}
    out = []
    for name, note, months, since, mine, theirs, lead in rows:
        if mine is not None and equity is not None and len(equity):
            theirs = beside_practice(equity, pd.Period(since, "M"), months)
            lead = None if theirs is None else mine - theirs
        days = practice_days(equity, pd.Period(since, "M"), months) if equity is not None and len(equity) else None
        out.append([name, note, months, since, number(mine), number(theirs), number(lead), *(map(iso, days) if days else (None, None))])
    return {"rows": out, "waiting": waiting}


def practice_days(equity: pd.Series, first: pd.Period, months: int) -> tuple[pd.Timestamp, pd.Timestamp] | None:
    """The close at which a practice book that began in `first` was first bought, and the last close of its last finished month."""
    from src.engine.rebalance_calendar import last_session_fill
    days = equity.index
    bought = days[days.to_period("M") < first][-1:] if last_session_fill(first) else days[days.to_period("M") >= first][:1]
    end = days[days.to_period("M") <= first + months - 1][-1:]
    return None if not len(bought) or not len(end) or end[0] <= bought[0] else (bought[0], end[0])


def beside_practice(equity: pd.Series, first: pd.Period, months: int) -> float | None:
    """What this list made, in per cent, over the same days as that practice book."""
    days = practice_days(equity, first, months)
    return None if days is None else float(equity[days[1]] / equity[days[0]] - 1) * 100


def versions(ledger: dict) -> dict | None:
    """What the first months made each time they were worked out: {to: the last of these months, all: [%, ..., now]}."""
    plain = lambda v: v.get("strategy") if isinstance(v, dict) else v  # noqa: E731
    back = [{k: plain(v) for k, v in r["previous_values"].items()} for r in ledger.get("rebuilds") or [] if r.get("previous_values")]
    shared = sorted(k for k in back[0] if k in ledger["months"]) if back else []     # what the first count held; later counts of all of it
    back = [p for p in back if set(shared) <= set(p)]
    if not shared:
        return None
    chain = lambda m: number((float(pd.Series([m[k] for k in shared], dtype=float).add(1).prod()) - 1) * 100)  # noqa: E731
    return {"from": shared[0], "to": shared[-1], "all": [*(chain(p) for p in back), chain({k: ledger["months"][k]["strategy"] for k in shared})]}


def restated(y: System) -> dict:
    """How many of the prices in its lists, bought, sold or kept, are printed otherwise today, because the company has since split, joined or
    given shares, or parted with a business."""
    from src.newlook.lib import changes
    t = y.record["tradebook"]
    try:
        done = changes.table(y.as_of)[0]
    except Exception:  # noqa: BLE001 - this one count is not worth the page
        logger.exception("Portfolio: the changes of shares could not be read.")
        once.amiss()
        return {"prices": len(t), "restated": None}
    done = done[(done["status"] == "ok") & (done["date"] <= y.as_of) & done["factor"].notna() & ((done["factor"] - 1).abs() > 1e-6)]
    last = done.groupby("code")["date"].max()
    return {"prices": len(t), "restated": int(sum(s in last.index and last[s] > pd.Timestamp(d) for s, d in zip(t["Symbol"], t["Period Start"])))}


def made(y: System, rows: list[dict]) -> list[list]:
    """[month, kind, ranked at the close of, recorded on, the list in two decimals, bought at the close of] of every month."""
    from src.engine.rebalance_calendar import fill_book
    fills = {str(pd.Period(fill_book(d), "M")): pd.Timestamp(d) for d, _ in bf.reviews(y)}
    days = y.deep.index
    out = []
    for r in rows:
        d = fills.get(r["m"])
        ranked = days[days < d][-1] if d is not None and (days < d).any() else None
        out.append([r["m"], r["k"], iso(ranked), iso(r["on"]), number(r["a"], 4), iso(d)])
    return out


def rebuilt(y: System, rows: list[dict]) -> list[list]:
    """[month, how far today's own count of it lies from what the record holds, in points] of every recorded or worked-out month."""
    curve = y.record["equity_curve"]
    out = []
    for r in rows:
        if r["k"] in (record.OUT, record.LIVE) and r["from"] in curve.index and r["to"] in curve.index:
            out.append([r["m"], number((float(curve[r["to"]]) / float(curve[r["from"]]) - 1) * 100 - r["a"], 4)])
    return out


def years(rows: list[dict], before: dict | None) -> list[dict]:
    """Every calendar year, oldest first, the worked-out years before the record with it: {y, a the list, b its index, x points, n months, worked:
    how many of them were worked out afterwards, live: how many are not, far: still running, parts: the same two figures over each kind of a year that
    holds both}. A year's figure is its months multiplied, never added, from the figures before they are rounded; None where a month of it has none.
    2026 is nine months worked out and three live (S441): the same portfolio, costs and rules for selling on both sides (what the ranking of 30 November changed:
    `rule_figures`), and its January begins with the first purchase, at the close of the 1st."""
    def chain(v: list) -> float | None:
        return None if not v or any(x is None or pd.isna(x) for x in v) else (float(np.prod([1 + x / 100 for x in v])) - 1) * 100
    whole = {r[0]: r for r in (before or {}).get("years") or []}
    all_ = [{"m": r[0], "k": record.OUT, "a": r[1], "b": r[2]} for r in (before or {}).get("months") or []]
    all_ = [r for r in all_ if not rows or r["m"] < rows[0]["m"]] + list(rows)
    out = []
    for y in sorted({r["m"][:4] for r in all_}):
        part = [r for r in all_ if r["m"][:4] == y]
        two = [[r for r in part if (r["k"] == record.OUT) == old] for old in (True, False)]
        a, b = (chain([r[k] for r in part]) for k in "ab") if y not in whole or len(part) < 12 else whole[y][1:3]
        out.append({"y": y, "a": number(a), "b": number(b), "x": None if a is None or b is None else number(a - b), "n": len(part), "worked": len(two[0]), "live": len(two[1]),
                    "far": part[-1] is all_[-1] and (part[-1]["m"][5:] != "12" or part[-1]["k"] == record.RUNNING),
                    "parts": [[number(chain([r[k] for r in p])) for k in "ab"] for p in two] if all(two) else None})
    return out


def in_short(why: str) -> str:
    """The reason for a sale below the averages by the one that decides (the owner, 2 January 2027): the other one only keeps a share, so it is told beside
    the share that it keeps (`kept` of holdings)."""
    return re.sub(r"both its averages, of (\d+) and \d+ days|its (\d+)-day average and not above its \d+-day one", lambda m: f"its {m[1] or m[2]}-day average", why)


def kept_by(row, rules) -> int | None:
    """The shorter average, where it is what keeps a share that stands below the rule's own one (exit_watch.assess); the room and the distance are then to it."""
    line = re.match(r"\d+", str(row.get("EMA line") or ""))
    return int(line[0]) if line and int(line[0]) != rules.exit_ema and row.get("status") != "sell" else None


# ── what it holds ─────────────────────────────────────────────────────────────

def size_groups(symbols, day, history: dict) -> dict[str, str]:
    from src.engine.membership import members_on
    have = history.get("indices") or {}
    inside = [(n, members_on(have[k], day, canonical=True) or set()) for n, k in GROUPS if k in have]
    return {s: next((n for n, m in inside if s in m), bf.SMALLER) for s in symbols}


def holdings(y: System, px: pd.DataFrame, start: pd.Timestamp, sessions: pd.DatetimeIndex, history: dict) -> tuple[list[dict], list]:
    """The shares held, the one held longest first."""
    t, seen = y.series.table, y.assessed.set_index("Symbol")
    days, trail = dashboard.places(y)
    group = size_groups(t["Symbol"], y.as_of, history)
    off = dict(y.plan.off_list or {})
    out = []
    for r in t.to_dict("records"):
        s = r["Symbol"]
        own, a = px[s], seen.loc[s] if s in seen.index else pd.Series(dtype=float)
        raw = (y.series.marks if y.series.marks is not None and s in y.series.marks else y.deep)
        last = raw[s].last_valid_index() if s in raw else None
        bought, fresh = pd.Timestamp(r["Entry Date"]), last is not None and last == y.as_of
        rule, room = bf.nearest(a, y.rules) if len(a) else (None, None)
        high, avg = a.get("vs 52W high %"), a.get("EMA %")
        early = bought <= start < y.as_of and start > record.begun(y)
        out.append({
            "s": s, "i": names.sector(a.get("Industry") if isinstance(a.get("Industry"), str) else r.get("Sector / Industry")), "d": iso(bought),
            "p": number(r["Entry Price"], 2), "c": number(r["Current Price"], 2), "g": number(r["Return since Entry %"]), "w": number(r["Weight %"], 4),
            "a": number((own[:start].iloc[-1] / r["Entry Price"] - 1) * 100) if early else None,
            "b": number((r["Current Price"] / own[:start].iloc[-1] - 1) * 100) if early else None,
            "t": number(r.get("Day P&L %")) if fresh else None, "q": int(r["Shares"]), "v": number(r["Current Value (\u20b9)"], 0),
            "k": 0 if pd.Timestamp(y.record["live_meta"]["fill_date"]) == y.as_of else number(r["P&L since Rebalance (\u20b9)"], 0), "x": group[s], "h": int(((sessions > bought) & (sessions <= y.as_of)).sum()),
            "hi": number(high, 4) if high is not None and pd.notna(high) else high_of(px, s, y.as_of), "e": number(avg) if avg is not None and pd.notna(avg) else None,
            "o": trail.get(s) or [None] * 3, "rule": rule, "room": room, "kept": kept_by(a, y.rules), "st": "off" if s in off and a.get("status") != "sell" else a.get("status"),
            "off": off.get(s), "last": None if fresh or last is None else iso(last), "none": last is None})
    return sorted(out, key=lambda h: (h["d"], -(h["g"] or 0))), days


def high_of(px: pd.DataFrame, s: str, day) -> float | None:
    """How far a share stands below its highest close of the year to its last one; for a share no list of this site ranks any more. With four
    decimals, as the ranking's own: the page sets it beside the line a share is sold at."""
    from src.engine.calendar_momentum import year_window_start
    v = px.loc[:day, s].dropna()
    return number((v.iloc[-1] / v.iloc[year_window_start(v.index, len(v) - 1):].max() - 1) * 100, 4) if len(v) else None


def counted_from(prices: pd.DataFrame, day: pd.Timestamp, months: int) -> pd.Timestamp:
    """The close from which a span of so many months to `day` is counted."""
    return prices.index[prices.index <= day - pd.DateOffset(months=months)][-1]


def strength(label: pd.Series, prices: pd.DataFrame, pool, day: pd.Timestamp) -> list[list]:
    """[NSE's sector, points over six months, points over the last month, companies]: its middle company less the middle one of all, among
    the members of the day the count begins."""
    out: dict[str, list] = {}
    for months in (6, 1):
        a = counted_from(prices, day, months)
        moved = bf.average_share(prices, pool(a), a, day)
        by = moved.groupby(label.reindex(moved.index))
        for k, v in (by.median() - moved.median()).items():
            if by.size()[k] >= 8:
                out.setdefault(k, [None, None, int(by.size()[k])])[0 if months == 6 else 1] = to_show(v, 1)
    return sorted(([k, *v] for k, v in out.items() if v[0] is not None and v[1] is not None), key=lambda r: -r[1])


def with_ended(prices: pd.DataFrame, members: set[str]) -> pd.DataFrame:
    """`prices` with the exchange's own closes of the members they lack: a company that left the exchange counts to its last price, as on Market and
    Sectors. Without JB Chemicals the middle healthcare company stood 19.9 points ahead here, 19.3 there (S415)."""
    from src.loaders import nse_long
    lack = sorted(members - set(prices.columns))
    more = nse_long.load_columns(lack, start=prices.index[0]) if lack and len(prices) else None
    return prices if more is None or more.empty else past_prices.one_block(pd.concat([prices, more.reindex(prices.index).dropna(axis=1, how="all")], axis=1))


def exposures(y: System, history: dict) -> pd.DataFrame:
    """What each list was made of, by sector and size: counted from its own trades, and the kept file only for a date they do not reach. The
    file was first: its row for January 2026 is of a list with one other name, so the page said 35% in small and micro companies for 40%."""
    from src.engine import book_exposure as bx
    from src.engine.model_record import record_cap
    tb = y.record["tradebook"]
    labels, earlier = record_cap(sorted(set(tb["Symbol"].astype(str))), y.system)
    ex = bx.merge(bx.exposure(tb, labels, history, before=earlier, sessions=y.series.prices.index), bx.load())
    return ex if not (later := bf.later_evenings(y)) else ex[~pd.to_datetime(ex["date"]).isin(later)]         # one list a check: a sale that waited (S390) is no list of its own


def made_of(y: System, ex: pd.DataFrame, held: list[dict], history: dict) -> dict:
    """{lists: their days, size: [Nifty 100, Midcap 150, Smallcap 250, Microcap 250] of each and of today, sectors: [sector, part in each, today]}."""
    by = lambda kind: ex[ex["kind"] == kind].pivot_table(index="date", columns="name", values="weight").sort_index().fillna(0.0)  # noqa: E731
    size, sector = by("size"), by("industry")
    kind = {"nifty_50": "Large", "nifty_next_50": "Large", **{index: k for k, index in SIZE_INDEX.items()}}
    group = {name: kind[index] for name, index in GROUPS}       # from the one list of names: written out here, a new name made "0% in small and micro companies"
    total = sum(h["w"] for h in held)
    today = {k: sum(h["w"] for h in held if group.get(h["x"]) == k) / total * 100 for k in SIZE_INDEX}
    now: dict[str, float] = {}
    for h in held:
        now[h["i"]] = now.get(h["i"], 0.0) + h["w"]
    short = sector.T.groupby(names.sector).sum().T
    return {"lists": [iso(d) for d in size.index], "size": [[number(r.get(k, 0.0), 4) for k in SIZE_INDEX] for _, r in size.iterrows()] + [[number(today[k], 4) for k in SIZE_INDEX]],
            "sectors": sorted(([k, *(to_show(v, 1) for v in short[k])] + [to_show(now.get(k, 0.0), 1)] for k in short), key=lambda r: -max(r[1:]))}


def together(px: pd.DataFrame, prices: pd.DataFrame, members: set, syms: list[str], fell: dict | None, then: pd.Series | None) -> dict:
    """How closely its shares move together over 90 trading days, beside all the shares it chooses from, and in its deepest live fall."""
    from src.ui.views.qualified_view import correlation
    m, mean = correlation(px, syms)
    pairs = [] if m is None else sorted(([a, b, number(m.loc[a, b], 2)] for i, a in enumerate(m) for b in list(m)[i + 1:] if pd.notna(m.loc[a, b])), key=lambda r: -r[2])
    out = {"mean": number(mean, 2), "all": number(correlation(prices, [s for s in members if s in prices])[1], 2), "pairs": pairs[:3], "fall": None}
    if fell and then is not None and fell["low"]:
        part = px[fell["from"]:fell["low"]][list(then.index)]
        c = part.pct_change(fill_method=None).iloc[1:].corr().to_numpy() if len(part) > 5 else None
        moved = part.iloc[-1] / part.iloc[0] - 1
        up = None if c is None else c[pd.DataFrame(c).index.values[:, None] < pd.DataFrame(c).index.values]
        out["fall"] = {"fell": int((moved < 0).sum()), "of": len(moved), "link": None if up is None else number(pd.Series(up).mean(), 2)}
    return out


# ── the three other lists ───────────────────────────────────────────────────────

def standing(y: System, index: pd.Series, start: pd.Timestamp) -> dict:
    """Where a list stands at the last close, beside its result since the start: {last: [the day, the list, its index] or None when no day has gone by yet,
    high: [the day of its highest close, how far below it]}."""
    day, worth = record.last_days(y, index, start, 1)["rows"], y.series.equity[start:]
    return {"last": day[-1][:3] if day else None, "high": [iso(worth.idxmax()), number(float(worth.iloc[-1] / worth.max() - 1) * 100, 4)] if len(worth) else None}


def first_month(y: System) -> str:
    """The first month of the span a list's first figure covers, as "2026-10"."""
    return str(bf.months(y)[-1]["month"])


def before_it(y: System, index: pd.Series, mom: pd.Series) -> dict:
    """What a list and its index made from its first purchase to the start of its first figure, calculated from past prices (the Nifty 500, S446)."""
    eq, start, first = y.series.equity, bf.live_start(y)[0], record.begun(y)
    return {"old": {"from": iso(first), "a": number((float(eq[start]) / float(eq.iloc[0]) - 1) * 100), "b": number(grown(index, first, start)),
                    "fall": record.fall(record.days(y, index, mom, first, start), index)}} if first < start else {}


def young(y: System, beside: yardstick.Yardstick, market: pd.Series, mom: pd.Series, n500: pd.Series, tm: System, volume) -> dict:
    start, index = bf.live_start(y)[0], beside.levels
    rows = record.months(y, index, mom, n500)
    px = record.frame(y)
    fill, later = bf.last_review(y), {}
    w = pd.Series(dtype=float) if y.emptied else bf.periods(y)[-1][1]
    if not y.emptied and bf.periods(y)[-1][0] > fill:          # a sale of the last check waited (S390): what was held from it on counts from it, a share bought later from its own day
        first = bf.reviews(y)[-1][1]
        later = {s: d for d, x in reversed(bf.periods(y)) if d > fill for s in w.index if s in x.index and s not in first.index}
        w = pd.Series({s: dict(bf.periods(y))[later[s]][s] if s in later else first[s] for s in w.index}, dtype=float)
    seen = y.assessed.set_index("Symbol") if len(w) else pd.DataFrame()
    held, off = [], dict(y.plan.off_list or {}) if y.plan is not None else {}
    for s in w.index:
        a, b = float(px[:later.get(s, fill)][s].iloc[-1]), float(px[s].iloc[-1])
        raw = y.series.marks if y.series.marks is not None and s in y.series.marks else y.deep
        last = raw[s].last_valid_index() if s in raw else None
        high = seen["vs 52W high %"].get(s) if s in seen.index else None
        held.append({"s": s, "w": number(w[s] * 100), "a": number(a, 2), "b": number(b, 2) if last is not None else None, "g": number((b / a - 1) * 100) if last is not None else None,
                     "hi": number(high, 4) if high is not None and pd.notna(high) else high_of(px, s, y.as_of), "last": None if last is None or last == y.as_of else iso(last),
                     **({"st": seen["status"].get(s), "rule": bf.nearest(seen.loc[s], y.rules)[0], "pl": number(seen["Qualified rank"].get(s), 0)} if s in seen.index else {}), "off": off.get(s), **({"from": iso(later[s])} if s in later else {})})
    now = y.series.table.set_index("Symbol")["Weight %"]
    carry = [record.one_day(now, px, volume, y.as_of, k) for k in (20, 60)]
    could = [min(c.values()) for c in carry if c and len(c) == len(now)]
    earlier = any(r["k"] == record.OUT for r in rows)
    return {**beside.words(start), "start": iso(start), "a": number((y.series.equity.iloc[-1] / bf.live_start(y)[1] - 1) * 100), "b": number(grown(index, start, y.as_of)),
            **standing(y, index, start), "fall": record.fall(record.days(y, index, mom, start, y.as_of), index), "market": number(grown(market, start, y.as_of)), "months": record.shown(rows), "firsts": iso(rows[0]["from"]) if rows else None,
            "fill": iso(fill), "empty": y.emptied, "shares": sorted(held, key=lambda h: -(h["g"] if h["g"] is not None else -999)), "same": None if tm.unread or not len(tm.book) else len(set(now.index) & set(tm.book["Symbol"])),
            "sell": number(min(could), 6) if could else None, "recorded": [[r["m"], iso(r["on"])] for r in rows if r["k"] == record.LIVE],
            "line": round((1 - y.rules.high_pct) * 100), "buffer": y.rules.buffer_n, "whole": bf.whole_shares(pd.Series({h["s"]: h["b"] for h in held}, dtype=float)),
            "thin": bf.hardly_traded(bf.traded_a_day(list(w.index), px, volume)),
            "first": first_month(y), **({"waits": waits} if (waits := bf.waiting(y)) else {}),
            **({"record_from": bf.record_from(y), "years": years(rows, None), **before_it(y, index, mom)} if earlier else {})}       # a list with months before this site's record of it: the Nifty 500 (S446)


def left_out(k: str, months: list[list]) -> dict | None:
    """The share a month was recorded without, while the record still has that month with that figure."""
    f = LEFT_OUT.get(k)
    return f if f and any(m[0] == f["month"] and m[1] == record.LIVE and m[2] is not None and abs(m[2] - f["recorded"]) < .051 for m in months) else None


def young_lists(read: dict, day: pd.Timestamp, index: Any, volume: Any) -> dict:
    """Each of them by name; None for one that could not be read or stops before the page's day."""
    tm, out = read["total_market"], {}
    market = index.close[MARKET].dropna()
    mom, n500 = beside_all(index)
    for k in YOUNG:
        y = read[k]
        fits = y is not None and y.as_of == day and not y.unread and (len(y.book) or y.emptied) and y.record.get("live_meta")
        if y is not None and not fits:
            logger.warning("Portfolio: the list %s is left out (prices to %s, the page to %s).", k, iso(y.as_of), iso(day))
        try:
            out[k] = young(y, yardstick.of(k, index.close, day), market, mom, n500, tm, volume(k)) if fits else None
        except (KeyError, IndexError, ValueError):          # a share it holds without a price in any file, its index not here: this list's fault, not the page's (S446)
            logger.exception("Portfolio: the list %s is left out, its figures could not be made.", k)
            once.amiss()
            out[k] = None
        if out[k] and (f := left_out(k, out[k].get("months") or [])):
            out[k]["left_out"] = f
    return out


def beside_all(index: Any) -> tuple[pd.Series, pd.Series]:
    """The Momentum 50 and the Nifty 500, empty where the index file lacks them."""
    mom, n500 = (index.close[k].dropna() if k in index.close else pd.Series(dtype=float) for k in ("nifty500_momentum_50", "nifty_500"))
    return mom, n500


# ── everything ────────────────────────────────────────────────────────────────

def make(site: Any) -> dict:
    from src.engine import after_tax
    from src.engine import portfolio_report as pr
    from src.engine.membership import members_on
    from src.engine.model_record import record_sector_map
    from src.engine.rank_history import snapshots
    from src.engine.rebalance_calendar import next_rebalance
    from src.engine.systems import membership_for
    from src.engine.track_record import RECORD_CONFIG
    from src.loaders import former_members, founders, price_limits
    from src.loaders.nse_classification import fetch_sector_map
    from src.newlook.lib import everybody, systems

    read = systems.all_of(site)
    tm = read["total_market"]
    day = tm.as_of
    index = everybody.indices(day)
    market = index.close[MARKET].dropna()
    mom, n500 = beside_all(index)
    volume = functools.cache(lambda k: dashboard._volume(read[k], {n: z for n, z in read.items() if z is not None}))
    history = membership_for(tm.system)
    ranked = pd.concat([y.ranking for y in read.values() if y is not None]).drop_duplicates("Symbol")
    book = listed.Listed(ranked.set_index("Symbol")["Company Name"], day)
    known: dict[str, str] = {}

    def full(s: str) -> str:
        if s not in known:
            known[s] = book.name(s)
        return known[s]
    check, fill = next_rebalance(day)
    out: dict[str, Any] = {"as_of": iso(day), "check": [iso(check), iso(fill)], "days": {**dashboard.calendar(day), "new_rules": None}, "next": iso(next_rebalance(pd.Timestamp(fill) + pd.Timedelta(days=1))[0]), "rules": {
        "place": tm.rules.buffer_n, "price": round((1 - tm.rules.high_pct) * 100), "average": tm.rules.exit_ema, "sector": round(DEFAULT_SECTOR_CAP * 100), **rule_figures(check)},
        "elsewhere": on_backtest(),
        "cost": number(float(RECORD_CONFIG["cost_bps"]) / 100, 2), "tax": number(after_tax.ST_RATE * 100), "before": before(day), "practice": practice(None if tm.unread or not len(tm.book) else tm.series.equity)}
    if tm.unread or not len(tm.book) or not tm.record.get("live_meta"):
        # the page says so, and keeps the way to the other lists (S411)
        others = young_lists(read, day, index, volume)
        every_name = {h["s"]: full(h["s"]) for y in others.values() if y for h in y["shares"]}
        short = names.shorts(every_name)
        return {"as_of": iso(day), "F": {**out, "rule": {}, "young": others, "names": {s: [n, short[s]] for s, n in sorted(every_name.items())}, "none": True,
                                         **bf.emptied(tm, yardstick.of("total_market", index.close, day))}}

    # the record: worked out, then live
    start, first = bf.live_start(tm)[0], record.begun(tm)
    rows = record.months(tm, market, mom, n500)
    live = record.days(tm, market, mom, start, day)
    old = record.days(tm, market, mom, first, start) if first < start else []
    px = record.frame(tm)
    sessions = tm.series.equity.index
    fell, fell_old = record.fall(live, market), record.fall(old, market) if old else None
    gap = max(((r[2] or r[1]) - r[1], r[0]) for r in live)[1]
    out.update(start=iso(start), first=iso(first), record_from=bf.record_from(tm), live=live, old=old, below={"live": record.below(live), "old": record.below(old) if old else []},
               months=record.shown(rows), quarters=record.quarters(rows), years=years(rows, out["before"]), same=same_years(rows, out["before"], day), starts=record.starts(tm, market, start),
               made=made(tm, rows),
               falls={"live": fell, "old": fell_old}, worst={"live": record.worst(tm, market, start, day), "old": record.worst(tm, market, first, start) if old else None},
               last=record.last_days(tm, market, start), rebuilt=rebuilt(tm, rows), versions=versions(tm.ledger), restated=restated(tm))

    # its shares: what each brought, what it holds
    new, before_ = record.brought(tm, px, start, day), record.brought(tm, px, first, start) if old else None
    (points, fee), (points_old, fee_old) = new or (pd.DataFrame(), 0.0), before_ or (pd.DataFrame(), 0.0)
    industry = {**{s: names.sector(i) for s, i in zip(ranked["Symbol"], ranked["Industry"])}}
    more = record_sector_map(list(points.columns.union(points_old.columns)), tm.system)
    sector = lambda s: industry.get(s) or names.sector(more.get(s))  # noqa: E731
    on = set(tm.book["Symbol"])
    each = lambda p: [[s, sector(s), number(v, 6), int(s in on)] for s, v in p.iloc[-1].sort_values(ascending=False).items()]  # noqa: E731
    own = float(live[-1][1]) - 100
    out["who"] = {"shares": each(points), "costs": number(-fee, 4), "own": number(own, 4), "rest": number(own - float(points.iloc[-1].sum()) + fee, 4),
                  "to": gap, "part": {s: number(v, 6) for s, v in points[:gap].iloc[-1].items()}, "gap": [number(next(r[k] for r in live if r[0] == gap) - 100) for k in (1, 2)]} if new else None
    out["who_old"] = {"shares": each(points_old), "costs": number(-fee_old, 4)} if before_ else None
    held, out["placedays"] = holdings(tm, px, start, sessions, history)
    meta = tm.record["live_meta"]
    if waits := bf.waiting(tm):
        out["waits"] = waits
    if (since := pd.Timestamp(meta["fill_date"])) != bf.last_review(tm):         # the gain in rupees counts from the last trade, a later evening's too (S390)
        out["gain_from"] = iso(since)
    out.update(held=held, fill=iso(bf.last_review(tm)), rebalanced=bool(meta.get("rebalanced", True)), money={"shares": number(tm.series.holdings, 0), "cash": number(tm.series.value - tm.series.holdings, 0),
               "gain": number(sum(h["k"] or 0 for h in held), 0)},
               plan={"out": list(tm.plan.sells), "in": list(tm.plan.buys)})
    pool = lambda d: members_on(history, d, canonical=True) or set()  # noqa: E731
    lists = {k: y for k, y in read.items() if y is not None and y.as_of == day}
    prices = former_members.with_former_members(dashboard._wide(lists), history)      # those that left the 750 since the day a count begins are in it
    prices = with_ended(prices, {s for d in pd.date_range(day - pd.DateOffset(years=1), day, freq="MS") for s in pool(d)} | pool(start))
    if gone := len(pool(start) - set(prices.columns)):
        logger.warning("Portfolio: no price of %d members of %s that have left since (former_member_prices.parquet); the average share is without them.", gone, iso(start))
        out["gone_out"] = gone
    ex = exposures(tm, history)
    out["made_of"] = made_of(tm, ex, held, history)
    money = bf.market_money(index.close)
    out["small_market"] = None if money is None else number(sum(money[n] for n, k in bf.SIZES if k in (SIZE_INDEX["Small"], SIZE_INDEX["Micro"])), 4)       # by the index, not by a name that may change
    cap = pd.to_numeric(tm.ranking["Market Cap (Cr)"], errors="coerce")
    held_by = founders.on(day)                  # an index counts only what the founders do not hold; without that list the whole value of each company
    if len(held_by):
        cap *= 1 - tm.ranking["Symbol"].map(held_by).fillna(0).to_numpy() / 100
    whole = cap.groupby(tm.ranking["Industry"]).sum() / cap.sum() * 100
    out["sectors"] = {"weight": {names.sector(k): number(v) for k, v in whole.items()}, "outside": int(len(held_by) > 0), "strength": [[names.sector(r[0]), *r[1:]] for r in strength(pd.Series(fetch_sector_map()), prices, pool, day)],
                      "since": [iso(counted_from(prices, day, m)) for m in (6, 1)]}

    # beside others
    ends = {k: index.close[k].dropna() for _, k in OTHERS if k in index.close}
    mix = pr.size_mix(pr.books_since(ex, start), {k: index.close[v].dropna() for k, v in SIZE_INDEX.items() if v in index.close}, day, start=start) if market.index[-1] == day and \
        all(v in index.close and grown(index.close[v].dropna(), start, day) is not None for v in SIZE_INDEX.values()) else None          # a part without its index would be left out of it
    moved = bf.average_share(prices, pool(start), start, day)
    out["others"] = sorted((r for r in ([n, number(grown(ends[k], start, day)), "m" if k == MARKET else "i"] for n, k in OTHERS if k in ends) if r[1] is not None), key=lambda r: -r[1]) + [
        ["A mix of indices in its own sizes", number(mix), "i"], ["The average share of the 750", number(moved.mean()), "i"], ["The portfolio", number(own), "y"]]
    out["others"] = sorted((r for r in out["others"] if r[1] is not None), key=lambda r: -r[1])
    if fell:
        a, b = pd.Timestamp(fell["from"]), pd.Timestamp(fell["low"])
        everyone = bf.average_share(prices, pool(a), a, b)
        try:
            snap = snapshots(past_prices.one_block(prices[a - pd.DateOffset(months=30):a].dropna(axis=1, how="all")), [prices.index[prices.index <= a][-1]], membership=history)
            best = snap.loc[snap["rank"] <= 50, "symbol"]
            strong = number(everyone.reindex(best).mean())
        except Exception:  # noqa: BLE001
            logger.exception("Portfolio: the strongest shares of %s could not be ranked.", fell["from"])
            once.amiss()
            strong = None
        then = [w for d, w in bf.periods(tm) if d <= a][-1]
        out["fall"] = {"all": number(everyone.mean()), "fell_pct": number((everyone < 0).mean() * 100, 0), "strong": strong}
        out["together"] = together(px, prices, pool(day), [h["s"] for h in held], fell, then)
    else:
        out["fall"], out["together"] = None, together(px, prices, pool(day), [h["s"] for h in held], None, None)

    # its trades, and how much money it could carry
    out["trades"] = [[*r[:7], in_short(r[7]), r[8]] for r in record.trades(tm, start, sessions)]
    limits = price_limits.AtLimit(day, sessions)
    out["at_limit"] = limit_trades.count(tm, out["trades"], start, limits, tm.deep)
    out["limited"] = limit_trades.limited(limits, [h["s"] for h in held])
    out["stuck"] = [h["s"] for h in held if limits.run(h["s"], "L", True)]
    out["lists"] = record.lists(tm, start)
    # a share kept in the last list stands in the record with today's close; the file gives the close of the day in its row, as in every older list (S415)
    last = tm.record["tradebook"]["Period Start"].max()
    then = lambda r: float(px[:pd.Timestamp(last)][r["Symbol"]].iloc[-1]) if r["Period Start"] == last and "HOLD" in str(r["Action"]) and r["Symbol"] in px else r["Price"]  # noqa: E731
    out["lines"] = [[iso(r["Period Start"]), r["Symbol"], re.sub(r"[^A-Za-z]*\(.*|[^A-Za-z]", "", str(r["Action"])).capitalize(), number(then(r), 2),
                     number(r["Weight %"], 2), str(r["Reason / Signal"])] for r in tm.record["tradebook"].to_dict("records")]
    now = tm.series.table.set_index("Symbol")["Weight %"]
    traded = {k: bf.traded_a_day(list(now.index), px, volume("total_market"), k) for k in (20, 60)}
    carry = {k: record.one_day(now, px, volume("total_market"), day, k) for k in (20, 60)}
    out["whole"] = bf.whole_shares(pd.Series({h["s"]: h["c"] for h in held}, dtype=float))
    every = []
    for d, w in bf.reviews(tm):
        c = record.one_day(w, px, volume("total_market"), d, 20)
        every.append([iso(d), number(min(c.values()), 0) if len(c) >= len(w) - 1 and c else None])
    out["carry"] = {"now": [to_show(min(carry[k].values()), 1) if carry[k] else None for k in (20, 60)], "lists": every,
                    "thin": min(([s, traded[20][s], traded[60].get(s)] for s in now.index if traded[20].get(s) is not None), key=lambda r: r[1] / now[r[0]], default=None)}
    a, b = (record.left_alone(tm, px, *span) for span in ((first, start), (start, day))) if old else (None, None)
    out["alone"] = None if a is None else [["old", number(a), number(old[-1][1] - 100)], ["live", number(b), number(own)]]

    # the young lists, and the lists side by side since all of them are live
    out["young"] = young_lists(read, day, index, volume)
    out["side"] = beside_index(read, day, market, out)
    every_name = {s: full(s) for s in {*(r[0] for r in out["trades"]), *tm.plan.buys, *(h["s"] for y in out["young"].values() if y for h in y["shares"]),
                                          *(s for y in (out, *out["young"].values()) if y and "waits" in y for s in [*y["waits"]["locked"], *(r[0] for r in y["waits"]["for"])])}}
    short = names.shorts(every_name)
    out["names"] = {s: [n, short[s]] for s, n in sorted(every_name.items())}
    out["rule"] = todays_rule(day)
    return {"as_of": iso(day), "F": out}


def beside_index(read: dict, day: pd.Timestamp, market: pd.Series, out: dict) -> dict:
    """The lists over the same days, from the close by which all of them held shares: [list, since then, the month so far, finished
    months since the day its own result is counted from]; the market last."""
    here = {"total_market": read["total_market"], **{k: read[k] for k, v in out["young"].items() if v}}
    start = max(record.begun(y) if k in YOUNG else bf.live_start(y)[0] for k, y in here.items())
    rows = []
    for k, y in here.items():
        eq, months = y.series.equity, out["months"] if k == "total_market" else out["young"][k]["months"]
        done = [m for m in months if m[1] != record.RUNNING and m[0] >= first_month(y)]
        rows.append([k, number((eq.iloc[-1] / eq[:start].iloc[-1] - 1) * 100), months[-1][2], len(done)])
    last = out["months"][-1]
    return {"from": iso(start), "rows": rows, "market": [number(grown(market, start, day)), last[3]], "same": out["young"]["nifty_1000"]["same"] if out["young"].get("nifty_1000") else None}
