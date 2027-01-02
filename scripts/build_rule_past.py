"""What the rule did on past prices, for the new pages: data/rule_on_past_prices.json (S389, rows 10 to 13). Weekly, in "Backtest reference",
after that job's own file. A test on past prices, worked out afterwards, never the record.

Every list, part and close comes from the site's engine (src/engine/backtester.run_backtest), run here as build_backtest_reference.py runs it;
the counts are src/engine/rule_past.py's. The evening plans are the Actions page's own (ranked_on, plan_rebalance).

  on_past_prices  the rule from January 2027 on the Nifty Total Market since November 2021: its way down and back by week, what it made over the years of the older rules, its waits behind the
                  Nifty 500, how many shares a check changes, how many months tell skill from luck; and what the best three shares made of a month,
                  on the Nifty 500 since 2010. Read by the Dashboard, the Guide and the Portfolio.
  record_rule     the rule until December 2026, the record's own, on the years before the record: months, years, deepest fall, January's lists
                  left alone, 2,000 lists drawn by chance beside it. Read by the Portfolio and the Guide.
  checks          how an early plan held, what little room meant, a missed check, a late one. Read by Actions.
  since_1999      the rule on the Nifty 500 since July 1999, by the period's costs: its deepest fall. Read by the Guide and the Dashboard. `again`:
                  how many shares were back at an old high when the Nifty 500 was, each time since 1999. Read by the Dashboard.

Each part may fail alone: the file then carries the part of the week before, and the run says so. A part older than OLD days is dropped.

    PYTHONPATH=. python scripts/build_rule_past.py [--long nse_long_close.parquet] [--out data/rule_on_past_prices.json] [--only checks]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import traceback
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

import build_backtest_reference as weekly  # noqa: E402
from src.core.config import BENCHMARK_SYMBOL  # noqa: E402
from src.engine import backtest_page as bp  # noqa: E402
from src.engine import backtest_rules as br  # noqa: E402
from src.engine import early_history as eh  # noqa: E402
from src.engine import index_universe as iu  # noqa: E402
from src.engine import rebalance_calendar  # noqa: E402
from src.engine import rule_past as rp  # noqa: E402
from src.engine.backtester import run_backtest  # noqa: E402
from src.engine.track_record import LATER_FROM, LATER_SIGNAL, TRACK_RECORD_CONFIG, live_config, run_backtest_kwargs  # noqa: E402

OUT = ROOT / "data" / "rule_on_past_prices.json"
FIRST = pd.Period("2021-11", "M")       # the first month of the Nifty Total Market's lists
RECORD = 2026                           # the year the record's months begin; the years before it do not change
WORKED = ("2025-12-31", "2026-09-30")   # the months of 2026 worked out afterwards; the live ones follow
EARLY_STOP = .5                         # a share that fails before 2010 is sold at half its last price, as on the Backtest page
OLD = 40                                # days a part of an earlier week may be carried
PARTS = ("on_past_prices", "record_rule", "checks", "since_1999")


def _ledger() -> dict:
    return json.loads((ROOT / "data" / "track_record.json").read_text(encoding="utf-8"))["months"]


def grounds(close: pd.DataFrame) -> SimpleNamespace:
    """The prices, the two indices and the runs that more than one part reads."""
    from src.loaders import benchmark_store
    from src.loaders import nse_indices as ni
    close.index = pd.DatetimeIndex(close.index)
    store = ni.read_compact()
    market = store[store["key"] == bp.TOTAL_MARKET].set_index("date")["close"].sort_index()
    broad = benchmark_store.history(period="max", symbol=BENCHMARK_SYMBOL)
    for s in (market, broad):
        s.index = pd.DatetimeIndex(s.index)
    g = SimpleNamespace(close=close, market=market, broad=broad, history=iu.index_history(bp.TOTAL_MARKET), cost=float(weekly.CFG["cost_bps"]))
    g.rule = weekly._run(close, bp.TOTAL_MARKET, market, FIRST, weekly.LIVE_RULE, g.cost)
    g.eq = weekly._curve(g.rule)
    g.held = rp.books(g.rule)
    g.px = bp.frame_for(close, iu.ever_members(g.history), pd.Period(close.index[-1], "M") - 1, to_latest=True)
    return g


def by_the_records_rule(g: SimpleNamespace) -> dict:
    """The record's own run (engine/model_record's arguments) from November 2021: every share back to 5% each month until November 2026."""
    end = pd.Period(g.close.index[-1], "M") - 1
    return run_backtest("rule_past_record", g.px, **run_backtest_kwargs(TRACK_RECORD_CONFIG), sector_map=weekly._industries(g.px.columns),
                        sector_before=bp.industry_history(g.px.columns, bp.index_file_industries()), _benchmark_close=g.market,
                        backtest_months=(end - FIRST).n + 1, _membership=g.history, stateful_history=True, history_start=FIRST.start_time, _actions=[])


# ── the four parts ────────────────────────────────────────────────────────────

def on_past_prices(g: SimpleNamespace) -> dict:
    fall = rp.deepest(g.eq, g.market)
    spans = [(f"{FIRST.year}-12-31", f"{RECORD - 1}-12-31"), (g.eq.index[0], min(g.eq.index[-1], pd.Timestamp(f"{RECORD}-12-31")))]      # the years of the older rules, to the last month made by them
    wide = weekly._run(g.close, bp.DEFAULT_INDEX, g.broad, bp.DEFAULT_START, weekly.LIVE_RULE, g.cost)
    lead, gap = rp.monthly_lead(g.eq, g.broad), rp.monthly_lead(g.eq, g.market)
    old = weekly._run(g.close, bp.TOTAL_MARKET, g.market, FIRST, {}, g.cost, **br.TO_DECEMBER_EXIT)
    days = []
    for early in br.REVIEW_DAYS[1:]:
        eq = weekly._curve(weekly._run(g.close, bp.TOTAL_MARKET, g.market, FIRST, weekly.LIVE_RULE, g.cost, early))
        days.append([early, rp.r1(rp.drawdown(eq).min() * 100)])
    return {"fall": fall, "deep": rp.by_weeks(g.eq, "2021-12-01"), "back_on": fall["back"], "same_years": rp.over(g.eq, g.market, spans), "other_days": days, "waits": rp.waits(g.eq, g.broad)["rows"],
            "longest": rp.longest_by_weeks(g.eq, g.market), "longest_500": rp.longest_by_weeks(weekly._curve(wide), g.broad), "change": rp.changes(g.held),
            "change_old": rp.changes(rp.books(old))["usual"], "needed": rp.months_to_tell(lead),
            "gaps": [int((gap.abs() >= rp.WIDE).sum()), len(gap)],
            "step_usual": rp.best_three(rp.books(wide), g.close), "since": rp.day(g.eq.index[0]), "to": rp.day(g.eq.index[-1])}


def record_rule(g: SimpleNamespace) -> dict:
    from src.engine.rank_history import snapshots
    run = by_the_records_rule(g)
    eq, held = weekly._curve(run), rp.books(run)
    last, months = str(RECORD - 1), _ledger()
    out = rp.years_before(eq, g.market, g.broad, last) | rp.left_alone(held, eq, g.close, last)

    # lists drawn by chance: from each purchase to the next, and split where the live record begins
    later = {d: b for d, b in g.held.items() if d > pd.Timestamp(LATER_SIGNAL)}      # from here the record follows the rule from January 2027
    books = {**{d: b for d, b in held.items() if d <= pd.Timestamp(LATER_SIGNAL)}, **later}
    fills, stop, live0 = sorted(books), eq.index[-1], pd.Timestamp(WORKED[1])
    fills = [d for d in fills if d < stop]
    signals = [g.px.index[g.px.index.get_loc(d) - 1] for d in fills]
    seen = snapshots(g.px, signals, membership=g.history)
    seen = seen[seen["in_index"] & seen["rank"].notna()]
    pool = {d: x["symbol"].astype(str).tolist() for d, x in seen.groupby("date")}
    new = [int(books[d]["new"].sum()) for d in fills]
    pools = [pool.get(s, []) for s in signals]
    made = rp.random_lists(fills, [*fills[1:], stop], new, pools, g.close, g.cost)
    year = pd.Index([d.year for d in fills])
    strips, shape = [], []

    def add(name: str, kind: str, cols, rule_pct: float) -> None:
        row, line = rp.strip(name, kind, made[:, cols], rule_pct)
        strips.append(row)
        shape.append(line)
    of = lambda a, b: (float(rp.on_days(eq, pd.DatetimeIndex([b])).iloc[0] / rp.on_days(eq, pd.DatetimeIndex([a])).iloc[0]) - 1) * 100   # noqa: E731
    for t in range(FIRST.year + 1, RECORD):
        cols = [k for k in range(len(fills)) if year[k] == t]
        after = fills[cols[-1] + 1] if cols[-1] + 1 < len(fills) else stop
        add(str(t), "worked out before 2026", cols, of(fills[cols[0]], after))
    told = lambda ms: (float(pd.Series([months[m]["strategy"] for m in ms]).add(1).prod()) - 1) * 100       # noqa: E731
    split = [k for k, d in enumerate(fills) if d.year == RECORD and d <= live0 + pd.Timedelta(days=5)]
    add("January to September 2026", "worked out", [k for k in split if fills[k] < live0], told([m for m in months if WORKED[0][:7] < m <= WORKED[1][:7]]))
    recorded = [m for m in months if WORKED[1][:7] < m <= str(pd.Period(stop, "M")) and months[m]["origin"] == "recorded"]
    till = pd.Period(recorded[-1], "M").end_time            # a month is recorded some days after its end; the lists stop where the record does
    ends = [*fills[1:], stop]
    add("Since 30 September 2026", "live", [k for k, d in enumerate(fills) if d >= live0 and ends[k] <= till + pd.Timedelta(days=5)], told(recorded))
    before = [k for k, d in enumerate(fills) if d < live0]
    total = (pd.DataFrame(made[:, before]).add(1).prod(axis=1) - 1) * 100
    rule_all = ((1 + of(fills[0], pd.Timestamp(WORKED[0])) / 100) * (1 + strips[len(range(FIRST.year + 1, RECORD))][2] / 100) - 1) * 100
    return {**out, "strips": strips, "shape": [[p + 1, *(line[p] for line in shape)] for p in range(99)], "all_months": rp.r1((total < rule_all).mean() * 100, 1),
            "all_to": WORKED[1], "live_to": rp.day(min(till, stop)), "lists": rp.LISTS, "to": rp.day(stop)}


def of_the_check(history: dict, fills: list[pd.Timestamp]) -> dict:
    """The lists of members with every change moved to the day after the purchase before it: a check ranks the members of the day it buys, and
    who they will be is announced weeks before, so an earlier evening's plan reads them too."""
    moved = []
    for c in history["changes"]:
        before = [d for d in fills if d < pd.Timestamp(c["date"])]
        moved.append({**c, "date": f"{before[-1] + pd.Timedelta(days=1):%Y-%m-%d}" if before else c["date"]})
    return {**history, "changes": moved}


def checks(g: SimpleNamespace) -> dict:
    from src.engine.actions import plan_rebalance
    from src.engine.rank_history import snapshots
    cfg = live_config(LATER_FROM)
    px, days = g.px, g.px.index
    fills = sorted(g.held)
    signal = {d: days[days.get_loc(d) - 1] for d in fills}
    look = {}
    for prev, d in zip(fills, fills[1:]):
        at = days.get_loc(signal[d])
        look[d] = {n: days[at - n] for n in (0, *rp.BEFORE) if at - n >= days.get_loc(prev)}
    snap = snapshots(px, sorted({e for v in look.values() for e in v.values()}), membership=of_the_check(g.history, fills))
    snap = snap[snap["in_index"]]
    industry = pd.Series(weekly._industries(px.columns))
    lower = px.ewm(span=int(cfg["ema_period"])).mean().clip(upper=px.ewm(span=int(cfg["exit_ema_period"])).mean())
    filled = px.ffill(limit=5)
    high = snap.set_index(["date", "symbol"])["pct_of_high"]
    plans, seen, same = [], [], 0
    final = {d: (g.held[d].attrs["sold"], g.held[d].index[g.held[d]["new"]].tolist()) for d in fills}
    for prev, d in zip(fills, fills[1:]):
        have = g.held[prev].index.tolist()
        for n, e in look[d].items():
            plan = plan_rebalance(rp.ranked_on(px, snap, industry, e, float(cfg["high_pct"])), have, top_n=int(cfg["top_n"]), buffer_n=int(cfg["buffer_n"]),
                                  exit_ema=int(cfg["exit_ema_period"]), stock_cap=float(cfg["stock_cap"]), sector_cap=float(cfg["sector_cap"]), spare=rp.LINE)
            stay = set(plan.holds)
            out = [s for s in have if s not in stay]            # a share that left the list goes too; the plan names only ranked ones
            if n == 0:
                same += set(out) == set(final[d][0]) and set(plan.buys) == set(final[d][1])
                continue
            plans.append({"check": d, "before": n, "out": out, "come": list(plan.buys), "line": [*plan.buys, *plan.next_in_line][:rp.LINE]})
            for s in have:
                of_high, now = high.get((e, s)), filled.at[e, s]
                room = None if of_high is None or not now > 0 else min(1 - float(cfg["high_pct"]) / of_high, 1 - lower.at[e, s] / now) * 100
                seen.append({"before": n, "room": room, "past": s not in stay, "left": s in final[d][0]})
    room = pd.DataFrame(seen)
    room["past"] |= room["room"].isna() | (room["room"] < 0)
    last = g.eq.index[-1]
    return {"checks": len(fills) - 1, "from": rp.day(signal[fills[1]]), "to": rp.day(signal[fills[-1]]), "same_as_engine": same,
            "early": rp.how_plans_held(plans, final), "room": rp.what_room_meant(room), "missed": rp.one_missed(g.held, g.close, last, g.cost),
            "late": rp.always_late(g.held, g.close, last, g.cost), "change": rp.changes(g.held)}


def since_1999(g: SimpleNamespace) -> dict:
    """The rule on the Nifty 500 since July 1999, as the Backtest page runs it before 2010: the period's costs, a failed share sold at half."""
    from src.engine.membership import members_on
    from src.loaders import nse_early
    old, told = nse_early.close(), eh.lists()
    if old is None or not told:
        raise RuntimeError("the closes before 2010 could not be read")
    key = bp.DEFAULT_INDEX
    history = eh.join_membership(key, iu.index_history(key), told)
    ever = iu.ever_members(history)
    cols = sorted(set(ever) & (set(old.columns) | set(g.close.columns)))
    joined, _ = eh.join_close(old[[c for c in cols if c in old.columns]], g.close[[c for c in cols if c in g.close.columns]])
    again = rp.recovered(g.broad, joined, lambda d: members_on(history, d))
    joined, gate, _ = eh.period_rules(joined, None, stop_value=EARLY_STOP, floor=0.0, paid=told.get("paid", ()), nothing=told.get("nothing", ()))
    end, start = pd.Period(g.close.index[-1], "M") - 1, eh.first_month(history)
    frame = bp.frame_for(joined, ever, end, to_latest=True)
    labels = bp.index_file_industries()
    sector, before = bp.industry_map(frame.columns, labels)[0], bp.industry_history(frame.columns, labels)
    c = weekly.CFG
    run = run_backtest("rule_past_1999", frame, top_n=c["top_n"], rebal_freq=c["rebal_freq"], ema_period=c["ema_period"], high_pct=c["high_pct"],
                       weight_method=c["weight_method"], config_weights=tuple(c["config_weights"]), stock_cap=c["stock_cap"], sector_cap=c["sector_cap"],
                       sector_map=eh.sectors(told, frame.columns, sector), sector_before=before, cost_bps=g.cost, cost_from=eh.cost_schedule(g.cost),
                       _benchmark_close=g.broad, backtest_months=(end - start).n + 1, _membership=history, stateful_history=True,
                       history_start=start.start_time, _actions=[], fill_rule_from=rebalance_calendar.THROUGHOUT,
                       members_only_scoring_from=rebalance_calendar.THROUGHOUT, _buy_gate=gate.reindex(index=frame.index, columns=frame.columns),
                       buffer_n=c["buffer_n"], exit_ema_period=c.get("exit_ema_period"), **weekly.LIVE_RULE)
    eq = weekly._curve(run)
    return {**rp.deepest(eq, g.broad), "a_year_pct": rp.r1(bp.a_year(eq) * 100), "index_a_year_pct": rp.r1(bp.a_year(bp.on_calendar(g.broad, eq.index)) * 100),
            "since": rp.day(eq.index[0]), "to": rp.day(eq.index[-1]), "again": again}


def build(close: pd.DataFrame, held: dict, only: str | None = None) -> tuple[dict, list[str]]:
    """(the file, the parts that failed). A part that fails keeps last week's, until it is OLD days old."""
    today, g, failed = datetime.now(UTC).date(), grounds(close), []
    out = {"built": f"{today}", "prices_to": rp.day(close.index[-1])}
    for name in PARTS:
        t = time.time()
        try:
            if only and name != only:
                raise LookupError("not asked")
            out[name] = {**globals()[name](g), "built": f"{today}"}
            print(f"{name}: {time.time() - t:.0f} s", flush=True)
        except Exception as exc:  # noqa: BLE001 - each part stands alone
            if not isinstance(exc, LookupError) or not only:
                failed.append(name)
                traceback.print_exc()
            was = held.get(name)
            if was and (pd.Timestamp(today) - pd.Timestamp(was.get("built", "2000-01-01"))).days <= OLD:
                out[name] = was
    return out, failed


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--long", help="nse_long_close.parquet (default: the app's loader, R2 then the release)")
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--only", choices=PARTS)
    a = ap.parse_args()
    if a.long:
        close = pd.read_parquet(a.long)
        close = close.set_index("date") if "date" in close.columns else close
    else:
        from src.loaders import nse_long
        loaded = nse_long.load(with_value=False)
        if loaded is None:
            raise SystemExit("The long NSE file could not be read; the stored counts are kept.")
        close = loaded[0]
    path = Path(a.out)
    try:
        held = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        held = {}
    out, failed = build(close, held, a.only)
    stored = json.loads((ROOT / "data" / "backtest_reference.json").read_text(encoding="utf-8")).get("total_market_universe") or {}
    fall = (out.get("on_past_prices") or {}).get("fall")
    if fall and stored.get("to") == out["on_past_prices"]["to"] and abs(fall["pct"] - stored["rule"][1] * 100) > .1:
        raise SystemExit(f"The rule fell {fall['pct']}% here and {stored['rule'][1] * 100:.2f}% in the weekly reference over the same days: not written.")
    path.write_text(json.dumps(out, separators=(",", ":")) + "\n", encoding="utf-8")
    print("wrote", path, path.stat().st_size, "bytes")
    if failed:
        print(f"::warning::Not counted this week, last week's kept: {', '.join(failed)}")


if __name__ == "__main__":
    main()
