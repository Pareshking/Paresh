"""Actions' figures: for each of the three lists what the rules would change at the next check, what was decided on the evening of a check,
or what was traded on the evening after; the room the shares that stay have; who waits; what the last change did.

The plan, the orders and the file for the broker are today's page's own (src/ui/views/actions_page.gather, sell_rows, buy_rows), called with
the same prices: the two pages cannot disagree. A past evening's plan is the same function on that evening's closes (evenings).

Not here yet, and why: NOT_HELD. The page says so in one place.
"""
from __future__ import annotations

from typing import Any

import pandas as pd

from src.core.logger import logger
from src.newlook.figures import dashboard
from src.newlook.lib import book_figures as bf
from src.newlook.lib import limit_trades, listed, names, past_prices, record, version
from src.newlook.lib.book_figures import iso, number
from src.newlook.lib.kept import Kept
from src.newlook.lib.systems import System

MARKET = "nifty_total_market"
NOT_HELD = ()              # S389: past checks are counted by the Sunday job (scripts/build_rule_past.py, "checks")
FILES = tuple(f for f in dashboard.FILES if f not in ("nsdl_fpi_daily.csv", "momentum_health.csv", "breadth_history.csv",
                                                      "reference/screener_quarters.csv")) + (
    "membership_history.json", "reference/nse/corporate_actions_recent.json", "reference/nse/symbolchange.csv",
    "price_limits.json", "at_limit.csv")
EVENINGS = 3            # past evenings of the calendar
QUALIFIED = 10          # rows of the list of shares that pass both filters
LEFT_LIST = "left the companies it chooses from"
KEPT = Kept("actions", lambda: version.of("actions", FILES))
kept = KEPT.ready


def figures(site: Any) -> dict:
    return KEPT.figures(lambda: make(site))


def _percent(v) -> float | None:
    return None if v is None or pd.isna(v) else number(float(v) * 100)


def past_checks(day: pd.Timestamp) -> dict | None:
    """How early plans held at past checks, what little room meant, a missed check, a late one: the Total Market list's rule on past prices."""
    held, way = past_prices.counted("checks", day), past_prices.counted("on_past_prices", day) or {}
    return held and {**{k: v for k, v in held.items() if k != "change"}, "usual": held["change"]["usual"], "usual_old": way.get("change_old")}


# ── a past evening ────────────────────────────────────────────────────────────

def ranked_on(px: pd.DataFrame, snap: pd.DataFrame, industry: pd.Series, day: pd.Timestamp, high_pct: float) -> pd.DataFrame:
    """The ranking of a past close, with the columns the plan reads."""
    from src.engine.exit_watch import with_exit_average
    at = snap[snap["date"] == day].dropna(subset=["score"])
    close = px.loc[:day]
    out = pd.DataFrame({"Symbol": at["symbol"].astype(str), "Rank": at["score"].rank(ascending=False, method="first").astype(int)})
    out["CMP"] = close.ffill(limit=5).iloc[-1].reindex(out["Symbol"]).to_numpy()
    out["Above 50 EMA"], out["Near 52W High"] = at["above_ema"].to_numpy(), (at["pct_of_high"] >= high_pct).to_numpy()
    out["Industry"] = industry.reindex(out["Symbol"]).to_numpy()
    out["TV_Sector"] = out["Industry"]
    return with_exit_average(out.reset_index(drop=True), close)


def evenings(y: System, px: pd.DataFrame, snap: pd.DataFrame, days: list[pd.Timestamp], check: pd.Timestamp) -> list[dict]:
    """What the plan showed at each of these closes, by the rules of the coming check: worked out afterwards, no evening's plan is kept."""
    from src.engine.actions import plan_rebalance
    from src.engine.track_record import live_config_at
    cfg, r = live_config_at(check), y.rules
    industry = y.ranking.drop_duplicates("Symbol").set_index("Symbol")["Industry"]
    out = []
    for d in days:
        try:
            plan = plan_rebalance(ranked_on(px, snap, industry, d, r.high_pct), y.book["Symbol"].tolist(), top_n=int(cfg["top_n"]), buffer_n=r.buffer_n,
                                  exit_ema=r.exit_ema, stock_cap=float(cfg["stock_cap"]), sector_cap=float(cfg["sector_cap"]))
            out.append({"d": iso(d), "out": list(plan.sells), "in": list(plan.buys)})
        except Exception:  # noqa: BLE001 - an evening that cannot be worked out says so in the calendar
            logger.exception("Actions: the evening of %s could not be worked out.", d.date())
            out.append({"d": iso(d), "out": None, "in": None})
    return out


# ── the last change ───────────────────────────────────────────────────────────

def traded(y: System, px: pd.DataFrame, day: pd.Timestamp) -> dict:
    """The change of shares at a close, from the record's own trades: {day, left: [symbol, close, its part of the money before, because],
    came: [symbol, close, its part of the money]}."""
    t = y.record["tradebook"]
    g = t[pd.to_datetime(t["Period Start"]) == day]
    said = g["Action"].astype(str)
    before = [(d, w) for d, w in bf.periods(y) if d < day]
    part = pd.Series(dtype=float)
    if before:
        d, w = before[-1]
        grown = w * (1 + bf._moves(px, w.index, d, day))
        part = grown / (grown.sum() + max(0.0, 1 - w.sum())) * 100
    return {"day": iso(day), "left": [[s, number(p, 2), number(part.get(s), 3), record.because(str(why))] for s, p, why in
                                      g.loc[said.str.contains("SELL"), ["Symbol", "Price", "Reason / Signal"]].itertuples(index=False)],
            "came": [[s, number(p, 2), number(w, 3)] for s, p, w in g.loc[said.str.contains("BUY"), ["Symbol", "Price", "Weight %"]].itertuples(index=False)]}


def since(change: dict, px: pd.DataFrame, market: pd.Series, day: pd.Timestamp) -> dict | None:
    """How the shares that left and the ones that came in have moved since, on average, day by day beside the market; None before the first day."""
    a = pd.Timestamp(change["day"])
    left, came = ([r[0] for r in change[k] if r[0] in px.columns] for k in ("left", "came"))
    days = px.index[(px.index >= a) & (px.index <= day)]
    if len(days) < 3 or not left or not came or market.index[-1] < day:
        return None
    moved = px.loc[days].div(px.loc[a]) - 1
    ix = market.reindex(days).ffill() / market[:a].iloc[-1] - 1
    return {"days": [[iso(d), number(moved.loc[d, left].mean() * 100, 2), number(moved.loc[d, came].mean() * 100, 2), number(ix[d] * 100, 2)] for d in days],
            "left": [[s, number(moved[s].iloc[-1] * 100)] for s in left], "came": [[s, number(moved[s].iloc[-1] * 100)] for s in came]}


# ── one list ──────────────────────────────────────────────────────────────────

def why_leaves(row: pd.Series, off: str | None, rules) -> str:
    """Why a share leaves, in the page's words, from the plan's own assessment."""
    if off:
        return LEFT_LIST
    if "close" in str(row.get("why")):
        return "no close on the day of the check"
    if not bool(row.get("EMA ok", True)):
        return f"below both its averages, of {rules.exit_ema} and 50 days"
    line, high = round((1 - rules.high_pct) * 100), row.get("vs 52W high %")
    if not bool(row.get("High ok", True)) and pd.notna(high):
        return f"{abs(number(high, 1 if abs(high) >= line + .05 else 2))}% below its one-year high"
    place = row.get("Qualified rank")
    return f"place {int(place)}, past the {rules.buffer_n}th" if pd.notna(place) and int(place) > rules.buffer_n else str(row.get("why") or "past a line")


def changed(now: pd.Series, after: pd.Series) -> list[list]:
    """[group, now, after] of the groups the trades move by a tenth of a point or more, the largest move first."""
    both = pd.concat([now, after], axis=1, keys=["a", "b"]).fillna(0.0)
    both = both[(both["b"].round(1) - both["a"].round(1)).abs() >= .1]
    return [[k, number(r["a"]), number(r["b"])] for k, r in both.assign(m=(both["b"] - both["a"]).abs()).sort_values("m", ascending=False).iterrows()]


def one_list(y: System, market: pd.Series) -> dict:
    from src.engine.dashboard_insights import on_or_before, trail_dates
    from src.engine.exit_watch import qualified_ranks
    from src.engine.rank_history import snapshots
    from src.loaders.nse_classification import fetch_sector_map
    from src.ui.views import actions_page as today

    p = today.gather("Model book", y.ranking, y.deep, y._bench, y.system)
    if p is None:
        return {"none": True}
    if p.ended:
        return {"ended": p.ended}
    a = p.assess.set_index("Symbol")
    held = [*p.sells, *p.holds]
    fill = pd.Timestamp(y.record["live_meta"]["fill_date"])
    state = "check" if today.checked(p) else "after" if fill == y.as_of else "early"

    # places before today: a month and three months ago, and the last evenings since the list was bought
    px = past_prices.one_block(y.deep[y.as_of - pd.DateOffset(months=30):].dropna(axis=1, how="all"))
    back = {k: on_or_before(px.index, d) for k, d in trail_dates(px.index[-1]).items()}
    ago = [d for d in list(back.values())[:-1] if d is not None]
    past = [d for d in px.index[-EVENINGS - 1:-1] if d >= fill] if state == "early" else []
    snap = snapshots(px, [*ago, *past])
    was = {d: snap[snap["date"] == d].dropna(subset=["rank"]).set_index("symbol")["rank"].astype(int) for d in ago}
    three, month = (was.get(d, pd.Series(dtype=int)) for d in (ago[0], ago[-1])) if ago else (pd.Series(dtype=int),) * 2
    place = lambda s: None if pd.isna(p.qrank.get(s)) else int(p.qrank[s])  # noqa: E731
    then = lambda of, s: None if s not in of.index else int(of[s])  # noqa: E731
    r = y.ranking.drop_duplicates("Symbol").set_index("Symbol")
    pct = lambda s, c, k=1.0: number(pd.to_numeric(r[c].get(s), errors="coerce") * k) if c in r and s in r.index else None  # noqa: E731
    kinds = fetch_sector_map()
    sector = lambda s: names.sector(r["Industry"].get(s) if s in r.index else kinds.get(s.upper()))  # noqa: E731

    size = lambda s: today._fmt.size(p.sizes[s]) if p.sizes.get(s) else None  # noqa: E731
    on = dict(zip(y.book["Symbol"], pd.to_datetime(y.book["Entry Date"], errors="coerce")))
    stay = [{"s": s, "p": place(s), "h": _percent(a.loc[s, "High cushion"]), "a": _percent(a.loc[s, "EMA cushion"]), "m": then(month, s), "q": then(three, s),
             "i": sector(s), "z": size(s), "n": bf.nearest(a.loc[s], p.rules)[0]} for s in p.holds if s in a.index]
    gone = [{"s": s, "p": place(s), "why": why_leaves(a.loc[s] if s in a.index else pd.Series(dtype=object), p.off_list.get(s), p.rules), "i": sector(s), "d": iso(on.get(s))} for s in p.sells]
    come = [{"s": s, "p": place(s), "m": then(month, s), "b": pct(s, "% High"), "m3": pct(s, "3M Return", 100), "m6": pct(s, "6M Return", 100), "i": sector(s)} for s in p.buys]
    wait = [{"s": s, "p": place(s), "m": then(month, s), "b": pct(s, "% High")} for s in p.next_in_line[:5]]

    # the orders, as today's page has them: at today's closes, in whole shares, for the list's own size
    price = today._price(y.ranking)
    close = lambda x: number(price.get(x["s"]) if pd.notna(price.get(x["s"])) else x["amount"] / x["qty"] if x["amount"] and x["qty"] else None, 2)  # noqa: E731
    sells = [[x["s"], x["qty"], close(x), number(float(p.now_weights.get(x["s"], 0)) * 100, 4), number(x["amount"], 0)] for x in today.sell_rows(p)]
    buys = [[x["s"], x["qty"], number(x["price"], 2), number(x["w"] * 100, 4), number(x["amount"], 0)] for x in today.buy_rows(p)]
    group = lambda w, f: w.groupby(w.index.map(lambda s: f(s) or "Other")).sum() * 100  # noqa: E731
    book = {"sectors": [], "sizes": []} if not (p.sells or p.buys) else {"sectors": changed(group(p.now_weights, sector), group(p.weights, sector)), "sizes": changed(group(p.now_weights, size), group(p.weights, size))}

    # the shares that pass both filters, and who climbed into the best 20 places or fell out of them within a month
    able = qualified_ranks(y.ranking)
    best, before = [s for s, k in p.qrank.items() if k <= 20], [s for s, k in month.items() if k <= 20]
    climbed = [[s, then(month, s), place(s), int(s in held)] for s in best if s not in before]
    fell = sorted(([s, then(month, s), place(s), int(s in held)] for s in before if s not in best), key=lambda x: (x[2] is None, x[2]))

    frame = record.frame(y)
    days = sorted(pd.to_datetime(y.record["tradebook"]["Period Start"]).unique())
    last = traded(y, frame, pd.Timestamp(days[-1])) if days else None
    moved = next((s for s in (since(traded(y, frame, pd.Timestamp(d)), frame, market, y.as_of) for d in reversed(days[-2:])) if s), None)
    marked = lambda c: int(y.ranking[c].fillna("").astype(str).str.strip().isin(["", "No", "0", "nan", "False"]).eq(False).sum()) if c in y.ranking else 0  # noqa: E731
    return {"state": state, "check": iso(p.check), "fill": iso(p.fill), "sessions": int(p.sessions), "off": len(p.off_list), "unsure": bool(p.holiday_note), "bought": iso(fill),
            "stay": stay, "out": gone, "come": come, "wait": wait, "days": [iso(d) for d in ago], "evenings": evenings(y, px, snap, past, p.check),
            "value": number(p.value, 0), "cash": number(p.uninvested, 0), "sells": sells, "buys": buys, "part": number(float(p.weights.get(p.buys[0], 0)) * 100, 2) if p.buys else None,
            "book": book, "events": [[iso(d), s, "leaves" if s in p.sells else "comes in" if s in p.buys else "stays", str(what)] for d, s, _, what in p.events],
            "reach": p.events_note, "old": {s: iso(d) for s, d in p.old.items()}, "climbed": climbed, "fell": fell,
            "able": [[s, int(k), int(s in held)] for s, k in able.items() if k <= QUALIFIED], "ables": len(able), "last": last, "since": moved,
            "ranked": len(y.ranking), "gaps": marked("Data Gap"), "young": marked("Short History")}


def everyone(y: System, full) -> list[list]:
    """What the page needs to put a reader's own shares under the same lines, as exit_watch.assess does: [symbol, name, rank, passes (1 above
    its 50-day average, 2 above its 200-day average, 4 within 20% of its one-year high, 8 no close of today), % below its high]."""
    from src.engine.exit_watch import _exit_flag, _flag, no_close
    r = y.ranking.drop_duplicates("Symbol").reset_index(drop=True)
    bits = (_flag(r.get("Above 50 EMA"), r.index).astype(int) + 2 * _exit_flag(r, y.rules).astype(int) + 4 * _flag(r.get("Near 52W High"), r.index).astype(int)
            + 8 * no_close(r).astype(int))
    rank, high = pd.to_numeric(r["Rank"], errors="coerce"), pd.to_numeric(r["% High"], errors="coerce")
    return [[s, full(s), None if pd.isna(k) else int(k), int(b), number(h)] for s, k, b, h in zip(r["Symbol"].astype(str), rank, bits, high)]


def make(site: Any) -> dict:
    from src.engine.track_record import live_config_at
    from src.loaders import price_limits
    from src.newlook.lib import systems
    from src.ui.indices_data import frames

    read = systems.all_of(site)
    tm = read["total_market"]
    there = [y for y in read.values() if y is not None]
    if not there:
        raise ValueError("no list could be read")
    lead = tm or there[0]
    day = lead.as_of
    held = frames()
    if held is None:
        raise ValueError("the index closes could not be read")
    market = held.until(day).close[MARKET].dropna()
    lists: dict[str, dict | None] = {}
    limits = price_limits.AtLimit(day)
    for k, y in read.items():
        if y is None or y.as_of != day:
            logger.warning("Actions: the list %s is left out (%s).", k, "not read" if y is None else f"prices to {iso(y.as_of)}")
            lists[k] = None
            continue
        try:
            lists[k] = one_list(y, market)
            begun = bf.live_start(y)[0]
            lists[k]["at_limit"] = limit_trades.count(y, record.trades(y, begun, y.series.equity.index), begun, limits, y.deep) if len(y.book) else None
        except Exception:  # noqa: BLE001 - one list that cannot be planned costs that list, not the page
            logger.exception("Actions: the list %s could not be planned.", k)
            lists[k] = None
    if all(v is None for v in lists.values()):
        raise ValueError("no list could be planned")
    ranked = pd.concat([y.ranking for y in there]).drop_duplicates("Symbol")
    book, known = listed.Listed(ranked.set_index("Symbol")["Company Name"], day), {}

    def full(s: str) -> str:
        if s not in known:
            known[s] = book.name(s)
        return known[s]
    every = everyone(tm, full) if tm is not None else []
    seen: set[str] = set()
    for v in (v for v in lists.values() if v and "state" in v):
        seen |= {x["s"] for g in ("stay", "out", "come", "wait") for x in v[g]} | {x[0] for g in ("climbed", "fell", "able") for x in v[g]}
        seen |= {x[0] for g in ("left", "came") for x in (v["last"] or {}).get(g, [])} | {s for e in v["evenings"] for g in ("out", "in") for s in e[g] or []}
        seen |= {x[0] for g in ("left", "came") for x in (v["since"] or {}).get(g, [])}
    named = {s: full(s) for s in seen}
    short = names.shorts(named)
    return {"as_of": iso(day), "F": {"as_of": iso(day), "rules": {"place": lead.rules.buffer_n, "price": round((1 - lead.rules.high_pct) * 100), "average": lead.rules.exit_ema},
                                     "reset": [int(m) for m in live_config_at(day).get("weight_reset_months") or ()], "calendar": dashboard.calendar(day), "lists": lists, "limited": limit_trades.limited(limits, sorted(named)), "all": every, "past": past_checks(day), "names": {s: [n, short[s]] for s, n in sorted(named.items())}}}
