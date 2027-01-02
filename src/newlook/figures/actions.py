"""Actions' figures: for each list what the rules would change at the next check, what was decided on the evening of a check,
or what was traded on the evening after; the room the shares that stay have; who waits; what the last change did.

The plan, the orders and the file for the broker are today's page's own (src/ui/views/actions_page.gather, sell_rows, buy_rows), called with
the same prices: the two pages cannot disagree. A past evening's plan is the same function on that evening's closes (evenings).

Not here yet, and why: NOT_HELD. The page says so in one place.
"""
from __future__ import annotations

from typing import Any

import pandas as pd

from src.core import once
from src.core.logger import logger
from src.engine import buy_after_sale, track_record
from src.engine.rule_past import ranked_on
from src.newlook.figures import dashboard
from src.newlook.lib import book_figures as bf
from src.newlook.lib import changes, limit_trades, listed, names, past_prices, record, version, yardstick
from src.newlook.lib.book_figures import iso, number
from src.newlook.lib.kept import Kept
from src.newlook.lib.systems import System

NOT_HELD = ()              # S389: past checks are counted by the Sunday job (scripts/build_rule_past.py, "checks")
FILES = tuple(f for f in dashboard.FILES if f not in ("nsdl_fpi_daily.csv", "momentum_health.csv", "breadth_history.csv", "results_day_study.json",
                                                      "reference/screener_quarters.csv", "reference/nse_result_parts.csv")) + (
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
    held = past_prices.counted("checks", day)
    return held and {**{k: v for k, v in held.items() if k != "change"}, "usual": held["change"]["usual"]}


def passed_over(p: Any, sector: Any, cfg: dict) -> dict | None:
    """The places before the last of the five that wait whose shares pass both filters and still do not wait, because their sector is full:
    {"p": places, "i": that sector, "n": its shares in the list after the trades, "of", "cap": % of the money}. None where no such place is, or more
    than one sector is meant."""
    from src.engine.backtester import sector_slots
    wait, book = p.next_in_line[:5], [*p.holds, *p.buys]
    last = max((int(p.qrank[s]) for s in wait if pd.notna(p.qrank.get(s))), default=0)
    left = [(int(k), s) for s, k in p.qrank.items() if pd.notna(k) and k < last and s not in {*wait, *book, *p.sells}]
    full = {sector(s) for _, s in left}
    n = sum(sector(s) in full for s in book)
    if len(full) != 1 or n < sector_slots(int(cfg["top_n"]), float(cfg["stock_cap"]), float(cfg["sector_cap"])):
        return None
    return {"p": sorted(k for k, _ in left), "i": full.pop(), "n": n, "of": len(book), "cap": round(float(cfg["sector_cap"]) * 100)}


# ── a past evening ────────────────────────────────────────────────────────────

def evenings(y: System, px: pd.DataFrame, snap: pd.DataFrame, days: list[pd.Timestamp], check: pd.Timestamp) -> list[dict]:
    """What the plan showed at each of these closes, by the rules of the coming check: counted from its closes, no evening's plan is kept. Who waits is of the
    last check, not of the coming one (S390, src/ui/model_plan.py)."""
    from src.engine.actions import plan_rebalance
    from src.engine.track_record import live_config_at
    cfg, r = live_config_at(check), y.rules
    industry = y.ranking.drop_duplicates("Symbol").set_index("Symbol")["Industry"]
    now = (buy_after_sale.still(y.record) or {"still": {"locked": [], "waiting": []}})["still"]
    coming = [b["share"] for b in now["waiting"] if b["share"] not in set(y.book["Symbol"])]
    held = [s for s in y.book["Symbol"] if s not in now["locked"]] + coming
    out = []
    for d in days:
        try:
            plan = plan_rebalance(ranked_on(px, snap, industry, d, r.high_pct), held, top_n=int(cfg["top_n"]), buffer_n=r.buffer_n,
                                  exit_ema=r.exit_ema, stock_cap=float(cfg["stock_cap"]), sector_cap=float(cfg["sector_cap"]))
            out.append({"d": iso(d), "out": [s for s in plan.sells if s not in coming], "in": plan.buys[sum(s in plan.sells for s in coming):]})
        except Exception:  # noqa: BLE001 - an evening that cannot be worked out says so in the calendar
            logger.exception("Actions: the evening of %s could not be worked out.", d.date())
            once.amiss()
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
    return {"day": iso(day), "left": [[s, number(p, 2), number(part.get(s), 6), record.because(str(why))] for s, p, why in
                                      g.loc[said.str.contains("SELL"), ["Symbol", "Price", "Reason / Signal"]].itertuples(index=False)],
            "came": [[s, number(p, 2), number(w, 6)] for s, p, w in g.loc[said.str.contains("BUY"), ["Symbol", "Price", "Weight %"]].itertuples(index=False)]}


def since(change: dict, px: pd.DataFrame, index: pd.Series, day: pd.Timestamp) -> dict | None:
    """How the shares that left and the ones that came in have moved since, on average, day by day beside the list's index; None before the first day."""
    a = pd.Timestamp(change["day"])
    left, came = ([r[0] for r in change[k] if r[0] in px.columns] for k in ("left", "came"))
    days = px.index[(px.index >= a) & (px.index <= day)]
    if len(days) < 3 or not left or not came or index.index[-1] < day:
        return None
    moved = px.loc[days].div(px.loc[a]) - 1
    ix = index.reindex(days).ffill() / index[:a].iloc[-1] - 1
    return {"days": [[iso(d), number(moved.loc[d, left].mean() * 100, 4), number(moved.loc[d, came].mean() * 100, 4), number(ix[d] * 100, 4)] for d in days],
            "left": [[s, number(moved[s].iloc[-1] * 100)] for s in left], "came": [[s, number(moved[s].iloc[-1] * 100)] for s in came]}


def waiting(y: System, px: pd.DataFrame) -> dict:
    """{"waits": who waits (book_figures.waiting), with "deals": [[day, sold, [[bought, planned, why another one]]]] of the evenings the page shows on which a wait
    ended}} (S390). {} when nobody waits and no such evening is among them: then the page says nothing of it."""
    last, now = (y.record.get("waits") or [None])[-1], bf.waiting(y)
    deals = [[iso(d["day"]), list(d["sold"]), [[b["share"], b["planned"], b["why"]] for b in d["bought"]]] for d in last["deals"] if d["day"] >= px.index[-EVENINGS - 1]] if last else []
    return {"waits": {"d": iso(last["fill"]), "locked": [], "for": [], **now, "deals": deals}} if now or deals else {}


# ── one list ──────────────────────────────────────────────────────────────────

def why_leaves(row: pd.Series, off: str | None, rules) -> str:
    """Why a share leaves, in the page's words, from the plan's own assessment."""
    if off:
        return LEFT_LIST
    if "close" in str(row.get("why")):
        return "no close on the day of the check"
    if not bool(row.get("EMA ok", True)):
        return f"below its {rules.exit_ema}-day average"
    line, high = round((1 - rules.high_pct) * 100), row.get("vs 52W high %")
    if not bool(row.get("High ok", True)) and pd.notna(high):
        return f"{abs(number(high, 1 if abs(high) >= line + .05 else 2))}% below its one-year high"
    place = row.get("Qualified rank")
    return f"place {int(place)}, past the {rules.buffer_n}th" if pd.notna(place) and int(place) > rules.buffer_n else str(row.get("why") or "past a selling limit")


def changed(now: pd.Series, after: pd.Series) -> list[list]:
    """[group, now, after] of the groups the trades move by a tenth of a point or more, the largest move first."""
    both = pd.concat([now, after], axis=1, keys=["a", "b"]).fillna(0.0)
    both = both[(both["b"].round(1) - both["a"].round(1)).abs() >= .1]
    return [[k, number(r["a"]), number(r["b"])] for k, r in both.assign(m=(both["b"] - both["a"]).abs()).sort_values("m", ascending=False).iterrows()]


def one_list(y: System, index: pd.Series, read: dict[str, System | None]) -> dict:
    from src.engine.dashboard_insights import on_or_before, trail_dates
    from src.engine.exit_watch import qualified_ranks
    from src.engine.rank_history import snapshots
    from src.loaders.nse_classification import fetch_sector_map
    from src.ui.views import actions_page as today

    p = today.gather("Model book", y.ranking, y.deep, y._bench, y.system, ledger=y.ledger)
    if p is None:
        return {"none": True}
    if p.ended:
        return {"ended": p.ended}
    a = p.assess.set_index("Symbol")
    held = list(y.book["Symbol"])
    fill = bf.last_review(y)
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
    over = passed_over(p, sector, track_record.live_config_at(p.check))

    # the orders, as today's page has them: at today's closes, in whole shares, for the list's own size
    price = today._price(y.ranking)
    close = lambda x: number(price.get(x["s"]) if pd.notna(price.get(x["s"])) else x["amount"] / x["qty"] if x["amount"] and x["qty"] else None, 2)  # noqa: E731
    sells = [[x["s"], x["qty"], close(x), number(float(p.now_weights.get(x["s"], 0)) * 100, 6), number(x["amount"], 0)] for x in today.sell_rows(p)]
    buys = [[x["s"], x["qty"], number(x["price"], 2), number(x["w"] * 100, 6), number(x["amount"], 0)] for x in today.buy_rows(p)]
    group = lambda w, f: w.groupby(w.index.map(lambda s: f(s) or "Other")).sum() * 100  # noqa: E731
    waits = waiting(y, px)
    now = p.now_weights
    if waits:           # the trades of the next check alone: who waits is counted on both sides
        now = pd.concat([now.drop(waits["waits"]["locked"], errors="ignore"), p.weights[[s for s, _ in waits["waits"]["for"] if s in p.weights and s not in now.index]]])
    book = {"sectors": [], "sizes": []} if not (p.sells or p.buys) else {"sectors": changed(group(now, sector), group(p.weights, sector)), "sizes": changed(group(now, size), group(p.weights, size))}

    # the shares that pass both filters, and who climbed into the best 20 places or fell out of them within a month
    able = qualified_ranks(y.ranking)
    best, before = [s for s, k in p.qrank.items() if k <= 20], [s for s, k in month.items() if k <= 20]
    climbed = [[s, then(month, s), place(s), int(s in held)] for s in best if s not in before]
    fell = sorted(([s, then(month, s), place(s), int(s in held)] for s in before if s not in best), key=lambda x: (x[2] is None, x[2]))

    frame = record.frame(y)
    later = bf.later_evenings(y)
    days = [d for d in sorted(pd.to_datetime(y.record["tradebook"]["Period Start"]).unique()) if d not in later]       # the checks' own trades
    last = traded(y, frame, pd.Timestamp(days[-1])) if days else None
    moved = next((s for s in (since(traded(y, frame, pd.Timestamp(d)), frame, index, y.as_of) for d in reversed(days[-2:])) if s), None)
    marked = lambda c: int(y.ranking[c].fillna("").astype(str).str.strip().isin(["", "No", "0", "nan", "False"]).eq(False).sum()) if c in y.ranking else 0  # noqa: E731
    # the list as it stands, on a check evening as it will: from which sum it can be held in whole shares, and whether its shares trade at all
    own = [*p.holds, *p.buys] if state == "check" else list(y.book["Symbol"])
    return {"whole": bf.whole_shares(price.reindex(own)), "thin": bf.hardly_traded(bf.traded_a_day(own, y.deep, dashboard._volume(y, {k: z for k, z in read.items() if z is not None}))),
            "state": state, "check": iso(p.check), "fill": iso(p.fill), "sessions": int(p.sessions), "off": len(p.off_list), "unsure": bool(p.holiday_note), "bought": iso(fill),
            "stay": stay, "out": gone, "come": come, "wait": wait, "over": over, "days": [iso(d) for d in ago], "evenings": evenings(y, px, snap, past, p.check),
            "value": number(p.value, 0), "cash": number(p.uninvested, 0), "sells": sells, "buys": buys, "part": number(float(p.weights.get(p.buys[0], 0)) * 100, 2) if p.buys else None,
            "book": book, "events": [[iso(d), s, "leaves" if s in p.sells else "comes in" if s in p.buys else "stays", str(what)] for d, s, _, what in p.events],
            "reach": p.events_note, **({"asked": old} if (old := changes.old_calendar(y.as_of)) else {}), "old": {s: iso(d) for s, d in p.old.items()}, "climbed": climbed, "fell": fell,
            "able": [[s, int(k), int(s in held)] for s, k in able.items() if k <= QUALIFIED], "ables": len(able), "counted": len(qualified_ranks(y.ranking, y.book["Symbol"], y.rules)), "last": last, "since": moved,
            "ranked": len(y.ranking), "gaps": marked("Data Gap"), "young": marked("Short History"), **waits}


def everyone(y: System, full) -> list[list]:
    """What the page needs to put a reader's own shares under the same lines, as exit_watch.assess does: [symbol, name, rank, passes (1 above
    its 50-day average, 2 above its 200-day average, 4 within 20% of its one-year high, 8 no close of today), % below its high]."""
    from src.engine.exit_watch import _exit_flag, _flag, no_close
    r = y.ranking.drop_duplicates("Symbol").reset_index(drop=True)
    bits = (_flag(r.get("Above 50 EMA"), r.index).astype(int) + 2 * _exit_flag(r, y.rules).astype(int) + 4 * _flag(r.get("Near 52W High"), r.index).astype(int)
            + 8 * no_close(r).astype(int))
    rank, high = pd.to_numeric(r["Rank"], errors="coerce"), pd.to_numeric(r["% High"], errors="coerce")
    return [[s, full(s), None if pd.isna(k) else int(k), int(b), number(h)] for s, k, b, h in zip(r["Symbol"].astype(str), rank, bits, high)]


def other_lists(read: dict[str, System | None], full) -> dict[str, list]:
    """{symbol: [name, list, its place there, of how many]} of the shares the other lists rank and the 750 do not hold, as the Watchlist
    says their place: a reader's own share of theirs has a name here too."""
    from src.newlook.lib import everybody
    tm = read.get("total_market")
    mine, out = set(tm.ranking["Symbol"]) if tm is not None else set(), {}
    for k in everybody.ORDER[1:]:
        y = read.get(k)
        r = y.ranking.drop_duplicates("Symbol") if y is not None else pd.DataFrame(columns=["Symbol", "Rank"])
        for s, rank in zip(r["Symbol"].astype(str), pd.to_numeric(r["Rank"], errors="coerce")):
            if s not in mine and s not in out and pd.notna(rank):
                out[s] = [full(s), k, int(rank), len(r)]
    return out


def make(site: Any) -> dict:
    from src.engine.track_record import live_config_at
    from src.loaders import price_limits
    from src.engine.exit_watch import BUY_EMA, HIGH_SESSIONS
    from src.newlook.lib import everybody, systems

    read = systems.all_of(site)
    tm = read["total_market"]
    there = [y for y in read.values() if y is not None]
    if not there:
        raise ValueError("no list could be read")
    lead = tm or there[0]
    day = lead.as_of
    closes = everybody.indices(day).close
    lists: dict[str, dict | None] = {}
    limits = price_limits.AtLimit(day)
    for k, y in read.items():
        if y is None or y.as_of != day:
            logger.warning("Actions: the list %s is left out (%s).", k, "not read" if y is None else f"prices to {iso(y.as_of)}")
            lists[k] = None
            continue
        if getattr(y, "unread", None):
            lists[k] = None
            continue
        try:
            index = yardstick.of(k, closes, day)          # each list beside its own index (S372)
            lists[k] = one_list(y, index.levels, read)
            lists[k].update(index.words(pd.Timestamp(lists[k]["since"]["days"][0][0] if lists[k].get("since") else day), "ix"))      # of the picture since a change
            if index.levels.index[-1] < day:
                lists[k]["ixlate"] = True
            if not len(y.book):
                lists[k].update(bf.emptied(y, index))
                continue
            begun = bf.live_start(y)[0]
            lists[k]["at_limit"] = limit_trades.count(y, record.trades(y, begun, y.series.equity.index), begun, limits, y.deep)
        except Exception:  # noqa: BLE001 - one list that cannot be planned costs that list, not the page
            logger.exception("Actions: the list %s could not be planned.", k)
            once.amiss()
            lists[k] = None
    if all(v is None for v in lists.values()) and not any(getattr(y, "unread", None) for y in there):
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
        seen |= {x[0] for g in ("left", "came") for x in (v["since"] or {}).get(g, [])} | {x[0] for x in (v.get("at_limit") or {}).get("at", [])}
        if w := v.get("waits"):
            seen |= {*w["locked"], *(x[0] for x in w["for"])} | {s for _, sold, got in w["deals"] for s in [*sold, *(x for b in got for x in b[:2] if x)]}
    named = {s: full(s) for s in seen}
    ours = {r[0] for r in every}
    was = {old: now for old, now in [*book.old_codes.items(), *book.old_names] if now in ours}      # what one of the 750 was called before
    short = names.shorts(named)
    cfg = live_config_at(day)      # the numbers of the rule in the page's sentences (S447)
    told = {"buy": BUY_EMA, "part": round(float(cfg.get("buy_size") or cfg["stock_cap"]) * 100), "cap": round(float(cfg["sector_cap"]) * 100), "cost": float(cfg["cost_bps"]) / 200, "thin": bf.THIN}
    if since_ := buy_after_sale.began(day, track_record.RECORD_CONFIG.get(buy_after_sale.KEY)):        # from the evening of the first check under it on
        told["waits"] = iso(since_)
    return {"as_of": iso(day), "F": {"as_of": iso(day), "rules": {"place": lead.rules.buffer_n, "price": round((1 - lead.rules.high_pct) * 100), "average": lead.rules.exit_ema, "need": HIGH_SESSIONS, **told},
                                     "reset": [int(m) for m in live_config_at(day).get("weight_reset_months") or ()], "calendar": dashboard.calendar(day), "lists": lists, "limited": limit_trades.limited(limits, sorted(named)), "all": every, "was": was, "nick": {n: c for n, c in listed.NICK if c in ours}, "beside": other_lists(read, full) if every else {}, "past": past_checks(day), "names": {s: [n, short[s]] for s, n in sorted(named.items())}}}
