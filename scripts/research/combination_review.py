"""Which rule combinations beat the record in both halves, and did momentum change in 2020? (S317; user, 24 Dec 2026:
"which was that combinations?", "We already have Backtest data so we can test and finalise the parameters required",
"Momentum before 2020 was having different behaviour and post 2020 is different"; read-only research).

Every book runs on the Backtest page's own settings (scripts/build_backtest_reference._run): each stock scored against
that date's index members only (S309 D1), the rolling 365-day high, the last-session fill, 30 bps a round trip, to the
last completed month, and is replayed after tax (src/engine/after_tax.py). The books are the shadow books' own configs
(src/engine/track_record.SHADOWS), so what is tested here is what is recorded forward.

THE PASS RULE, fixed before any run (24 Dec 2026). Against the record's rules on the same universe and dates, a book:
  1  is ahead by at least 1 point a year on the Nifty 500 over the whole run, and ahead in 2010-17 and in 2018-26
  2  is ahead in 2010-19 and in 2020-26 (the user's split)
  3  has a higher Sharpe, and a deepest fall no more than 3 points deeper
  4  is ahead after tax
  5  is ahead in at least 60% of all rolling 12-month windows
  6  is ahead on at least 3 of the 4 other universes (Nifty 100, Midcap 150, Smallcap 250, Total Market)
  7  keeps its lead at 60 bps, and with one period's score limited to 8 (S318)
The number of rule sets looked at (402 in S292, the grids of S243, and these) is stated beside any result: a pass is
a reason to record the book forward, never proof.

    python scripts/research/combination_review.py <nse_long_close.parquet> --out DIR [--books a,b] [--workers 4]
"""
from __future__ import annotations

import argparse
import json
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts"), str(Path(__file__).resolve().parent)]

UNIVERSES = {"nifty_500": "2010-01", "nifty_100": "2010-01", "nifty_midcap_150": "2016-04",
             "nifty_smallcap_250": "2016-04", "nifty_total_market": "2021-11"}
RF = 0.065
KEYS = ("top_n", "ema_period", "high_pct", "config_weights", "buffer_n", "stock_cap", "sector_cap", "hold_cap",
        "hold_cap_from", "buy_size", "weight_reset_months", "score_skip", "exit_ema_period",
        "max_traded_pct")


def idea_books(bases, blend, names=None) -> dict[str, dict]:
    """Each paper idea on each base book: "loose_exit+frog"."""
    import paper_ideas
    known = books()
    return {f"{b}+{i}" + ("" if blend == paper_ideas.BLEND else f"@{blend:g}"): {**known[b], "ideas": {i: blend}}
            for b in bases for i in (names or paper_ideas.IDEAS)}


GRID = {"holdings": (20, 25, 30), "keep": (60, 90, 120), "trend": ("50/200", "200/200"),
        "weights": {"live": (0.10, 0.30, 0.30, 0.20, 0.10), "mid": (0.0, 0.25, 0.50, 0.25, 0.0),
                    "long": (0.0, 0.0, 0.30, 0.30, 0.40)}, "skip": (0, 5)}


def grid_books() -> dict[str, dict]:
    """The settings around the books that passed (108): buy above / keep above EMA, keep rank, holdings, weights, skip.
    All with the record's drift rule, each buy 1/holdings."""
    from itertools import product

    from src.engine import after_tax
    out = {}
    for n, k, tr, w, s in product(*GRID.values()):
        buy, keep = (int(x) for x in tr.split("/"))
        out[f"{n}|{k}|{tr}|{w}|{s}".replace("|", "_").replace("/", "-")] = {
            **after_tax.LIVE_RULE, "buy_size": 1 / n, "top_n": n, "buffer_n": k, "ema_period": buy,
            "exit_ema_period": keep, "config_weights": GRID["weights"][w], "score_skip": s}
    return out


EXIT_EMA, KEEP = (50, 100, 150, 200, 250), (40, 60, 90, 120, 160)


def exit_books() -> dict[str, dict]:
    """The record with only its selling rule changed: sell below which average, and past which rank (25)."""
    rec = books()["record"]
    return {f"exit{e}_keep{k}": {**rec, "exit_ema_period": e, "buffer_n": k} for e in EXIT_EMA for k in KEEP}


DAYS = (0, 4, 8, 12, 16)        # the review day, in sessions before the site's own (the month's second-last close)


def round_two() -> dict[str, dict]:
    """The rules the paper survey named that S317's first round had not run, one change at a time on the record, and
    the two about volatility and the 12-month return on the Recommendation as well."""
    k = books()
    rec, best = k["record"], k["recommendation"]
    size = lambda n, keep: {**rec, "top_n": n, "buffer_n": keep, "buy_size": 1 / n, "stock_cap": max(0.05, 1 / n)}  # noqa: E731
    reset = {**rec, "hold_cap": None, "buy_size": None, "weight_reset_months": None}
    return {"record": rec, "recommendation": best, "loose_exit": k["loose_exit"],
            "record+volpower0": {**rec, "vol_power": 0.0}, "record+volpower0.5": {**rec, "vol_power": 0.5},
            "record+year50": {**rec, "ideas": {"year_return": 1.0}}, "record+year30": {**rec, "ideas": {"year_return": 3 / 7}},
            "record+year70": {**rec, "ideas": {"year_return": 7 / 3}},
            "record+tohigh9_12": {**rec, "to_high": (9, 12)}, "record+tohigh12": {**rec, "to_high": (12,)},
            "record+15names": size(15, 30), "record+12names": size(12, 24), "record+18names": size(18, 36),
            "reset": reset, "reset+tilt50": {**reset, "tilt": 0.5, "stock_cap": 0.10}, "reset+tilt25": {**reset, "tilt": 0.25, "stock_cap": 0.10},
            "record+agree10": {**rec, "vetoes": {"agree": 0.10}}, "record+agree15": {**rec, "vetoes": {"agree": 0.15}},
            "record+agree20": {**rec, "vetoes": {"agree": 0.20}},
            "record+stale20": {**rec, "vetoes": {"stale_winner": 0.20}}, "record+stale10": {**rec, "vetoes": {"stale_winner": 0.10}},
            "record+stale30": {**rec, "vetoes": {"stale_winner": 0.30}},
            "record+jumpiest20": {**rec, "vetoes": {"jumpiest": 0.20}}, "record+oldhigh30": {**rec, "vetoes": {"old_high": 0.30}},
            "recommendation+volpower0": {**best, "vol_power": 0.0}, "recommendation+volpower0.5": {**best, "vol_power": 0.5},
            "recommendation+year50": {**best, "ideas": {"year_return": 1.0}},
            "recommendation+year30": {**best, "ideas": {"year_return": 3 / 7}}}


def round_three() -> dict[str, dict]:
    """The rules of the seven SSRN papers the user attached that no earlier round had run (S320), each on the record and
    on Loose exits: a score alone in place of ours, the same at half its weight beside ours, an entry gate, and
    weights by one over volatility (read against the same book reset to equal weights every month)."""
    k = books()
    out = {}
    for b in ("record", "loose_exit"):
        rule = k[b]
        out[b] = rule
        for i in ("fading_weights", "three_year_vol", "year_over_vol", "even_months", "window_average", "year_return"):
            out[f"{b}+only_{i}"] = {**rule, "instead": i}
            if i != "year_return":                     # its blends are in round_two
                out[f"{b}+{i}"] = {**rule, "ideas": {i: 0.5}}
        for n in (2, 4, 8):
            out[f"{b}+persist{n}"] = {**rule, "vetoes": {"persist": n}}
        reset = {**rule, "hold_cap": None, "buy_size": None, "weight_reset_months": None}
        out[f"{b}+reset"] = reset
        out[f"{b}+reset_inv12m"] = {**reset, "inv_months": 12, "stock_cap": 0.10}
        out[f"{b}+reset_inv63d"] = {**reset, "weight_method": "Inverse Volatility", "stock_cap": 0.10}
    return out


def on_days(bk: dict[str, dict], days=DAYS) -> dict[str, dict]:
    return {n + (f"@day{d}" if d else ""): ({**b, "early": d} if d else b) for n, b in bk.items() for d in days}


def books() -> dict[str, dict]:
    """Each book's engine settings, the record first. A shadow's own config with its rule in force throughout."""
    from src.engine import after_tax
    from src.engine.track_record import SHADOWS, TRACK_RECORD_CONFIG as cfg
    out = {"record": {}}
    for k in ("recommendation", "high90", "skip5", "loose_exit", "loose_exit_skip5", "mid25", "long20", "best_mix"):
        c = next(s for key, s in SHADOWS.items() if key == k).config
        out[k] = {x: (tuple(c[x]) if isinstance(c[x], list) else c[x]) for x in KEYS if x in c and c[x] != cfg.get(x)}
    for b in out.values():
        if not {"hold_cap", "weight_reset_months"} & set(b):
            b.update(after_tax.LIVE_RULE)
        b.pop("hold_cap_from", None)
    return out


_C = {}


def _init(path):
    import logging
    logging.disable(logging.WARNING)
    c = pd.read_parquet(path)
    c = c.set_index("date") if "date" in c.columns else c
    c.index = pd.DatetimeIndex(c.index)
    month = pd.Period(c.index[-1], "M")
    _C["value_path"] = Path(path).with_name("nse_long_value.parquet")   # beside the closes, as the release keeps them
    _C["close"] = c.loc[:c.index[c.index >= month.start_time][0]]


def run_one(name, book, key, cost, cap, out):
    f = Path(out) / f"{name}__{key}__{cost:g}__{'cap%g' % cap if cap else 'asis'}.pkl"
    if f.exists():
        return pickle.loads(f.read_bytes())
    import build_backtest_reference as ref
    import src.engine.backtester as bt
    from src.engine import after_tax, metrics, rebalance_calendar
    from src.engine import backtest_page as bp
    from src.engine.track_record import TRACK_RECORD_CONFIG as cfg
    from src.loaders import benchmark_store
    n500 = benchmark_store.history(period="max", symbol=ref.BENCHMARK_SYMBOL)
    n500.index = pd.DatetimeIndex(n500.index)
    book = dict(book)
    # scripts/research/paper_ideas.py: {idea: blend}, {veto: share}, the tilt by rank, the volatility's power, the
    # windows measured to their high; and the review day, in sessions before the site's own signal.
    ideas, instead, vetoes, tilt, inv_months, power, to_high, early = (book.pop(k, d) for k, d in (
        ("ideas", None), ("instead", None), ("vetoes", None), ("tilt", 0.0), ("inv_months", None), ("vol_power", None), ("to_high", ()), ("early", 0)))
    settings = {k: cfg[k] for k in ("top_n", "rebal_freq", "ema_period", "high_pct", "weight_method", "config_weights",
                                    "buffer_n", "stock_cap", "sector_cap")}
    settings |= {"cost_bps": cost, **book}
    if book.get("max_traded_pct") is not None:       # S329: read once a worker, only for the book whose rules need it
        if "value" not in _C:
            _C["value"] = pd.read_parquet(_C["value_path"])
        settings["_daily_value"] = _C["value"]
    orig = bt.period_sharpe_at
    if cap:
        def capped(*a, **k):
            raw, s = orig(*a, **k)
            return raw.clip(-cap, cap), s
        bt.period_sharpe_at = capped
    import paper_ideas
    was = {(bt, n): getattr(bt, n) for n in ("_signal_scores", "_select_holdings", "_compute_weights")}
    was[(bt.rebalance_calendar, "signal_of")] = bt.rebalance_calendar.signal_of
    ctx = {"industry": bp.industry_map(_C["close"].columns, bp.index_file_industries())[0]}
    if ideas or instead:
        bt._signal_scores = paper_ideas.wrap(bt._signal_scores, ideas or {}, ctx, instead)
    if vetoes or tilt:
        def frame():
            f = sys._getframe(2).f_locals          # the engine's loop, not its preview of the next book
            if "start_idx" not in f or "idx_mask" not in f or "composite_score" not in f:
                return None
            m = f["idx_mask"]
            return f["prices"], f["log_ret"], f["start_idx"], m.index[m.astype(bool)].intersection(f["prices"].columns)
        bt._select_holdings = paper_ideas.wrap_select(bt._select_holdings, vetoes or {}, ctx, frame)
    if tilt:
        bt._compute_weights = paper_ideas.wrap_weights(bt._compute_weights, tilt, ctx)
    if inv_months:
        bt._compute_weights = paper_ideas.wrap_inverse_vol(bt._compute_weights, inv_months, bt.apply_caps)
    if power is not None or to_high:
        bt.period_sharpe_at = paper_ideas.wrap_period(bt.period_sharpe_at, power, tuple(to_high))
    if early:
        site = bt.rebalance_calendar.signal_of

        def earlier(month, sessions, rule_from=None):
            at = sessions.index(site(month, sessions, rule_from))
            return sessions[max(at - early, 0)]
        bt.rebalance_calendar.signal_of = earlier
    try:
        start = pd.Period(UNIVERSES[key], "M").start_time
        res, (pre, post) = after_tax.run(_C["close"], n500, key, start, {}, settings=settings,
                                         fill_rule_from=rebalance_calendar.THROUGHOUT,
                                         members_only_scoring_from=rebalance_calendar.THROUGHOUT,
                                         sector_map=lambda cols: bp.industry_map(cols, bp.index_file_industries())[0])
    finally:
        bt.period_sharpe_at = orig
        for (mod, attr), fn in was.items():
            setattr(mod, attr, fn)
    eq = pd.Series(res["equity_curve"]).dropna()
    eq.index = pd.DatetimeIndex(eq.index)
    yrs = metrics.calendar_years(eq.index[0], eq.index[-1])
    tb = res["tradebook"]
    tb = tb[tb["Weight %"].astype(float) > 0]
    d = {"name": name, "universe": key, "cost": cost, "cap": cap, "eq": eq,
         "after_tax": metrics.cagr(post["after_liquidation"] / after_tax.CAPITAL - 1, yrs),
         "before_tax_replay": metrics.cagr(pre["value"] / after_tax.CAPITAL - 1, yrs),
         "turnover": res["stats"].get("avg_turnover"), "holdings": tb.groupby("Period Start").size().mean()}
    f.write_bytes(pickle.dumps(d))
    return d


def a_year(eq):
    from src.engine import metrics
    return metrics.cagr(eq.iloc[-1] / eq.iloc[0] - 1, metrics.calendar_years(eq.index[0], eq.index[-1]))


def part(eq, a, b):
    """The curve from the last close before `a` to the last close of `b`, so parts chain to the whole."""
    before = eq.loc[:pd.Timestamp(a) - pd.Timedelta(days=1)]
    s = eq.loc[pd.Timestamp(a):pd.Timestamp(b)]
    return pd.concat([before.iloc[-1:], s]) if len(before) else s


PARTS = {"2010-17": ("2010-01-01", "2017-12-31"), "2018-26": ("2018-01-01", "2026-12-31"),
         "2010-19": ("2010-01-01", "2019-12-31"), "2020-26": ("2020-01-01", "2026-12-31")}


def stats(eq):
    from src.engine.metrics import drawdown
    r = eq.pct_change().dropna()
    vol = float(r.std(ddof=0) * np.sqrt(252))
    out = {"a year": a_year(eq), "vol": vol, "Sharpe": (a_year(eq) - RF) / vol, "max DD": float(drawdown(eq).min())}
    for k, (a, b) in PARTS.items():
        p = part(eq, a, b)
        if len(p) > 400:
            pr = p.pct_change().dropna()
            out[k] = a_year(p)
            out[f"Sharpe {k}"] = (a_year(p) - RF) / float(pr.std(ddof=0) * np.sqrt(252))
            out[f"DD {k}"] = float(drawdown(p).min())
    return out


def against(eq, base):
    """Rolling and monthly comparison with the record on the same dates."""
    x = pd.concat([eq, base], axis=1, keys=["b", "r"]).dropna()
    m = x.resample("ME").last().pct_change().dropna()
    roll = {}
    for mon in (12, 36):
        c = x.resample("ME").last()
        g = c / c.shift(mon) - 1
        g = g.dropna()
        roll[f"{mon}M windows ahead"] = float((g.b > g.r).mean()) if len(g) else None
        roll[f"{mon}M median lead"] = float((g.b - g.r).median()) if len(g) else None
        roll[f"{mon}M worst"] = [float(g.b.min()), float(g.r.min())] if len(g) else None
    y = x.groupby(x.index.year).last()       # the run starts at a year's last close, so its first year is the base
    y = y.pct_change().dropna()
    lead = np.log1p(m.b) - np.log1p(m.r)
    sd = lead.std(ddof=0)                    # the population SD; over sqrt(n - 1) it is the usual standard error
    return {"t of the monthly lead": float(lead.mean() / (sd / np.sqrt(len(lead) - 1))) if sd else None,
            "months ahead": float((m.b > m.r).mean()), **roll, "years ahead": f"{int((y.b > y.r).sum())} of {len(y)}",
            "years": {int(k): [round(float(v.b), 4), round(float(v.r), 4)] for k, v in y.iterrows()}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--out", required=True)
    ap.add_argument("--books")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--quick", action="store_true", help="Nifty 500 at 30 bps only")
    ap.add_argument("--ideas", help="base books for scripts/research/paper_ideas.py, such as record,loose_exit")
    ap.add_argument("--grid", action="store_true", help="the 108 settings of grid_books, Nifty 500 and Total Market")
    ap.add_argument("--exits", action="store_true", help="the selling rule alone (exit_books), Nifty 500 and Total Market")
    ap.add_argument("--round2", action="store_true", help="the survey's further rules (round_two), Nifty 500")
    ap.add_argument("--round3", action="store_true", help="the attached SSRN papers' scores (round_three), Nifty 500, five review days")
    ap.add_argument("--days", help="these books on five review days (DAYS), Nifty 500")
    ap.add_argument("--lists", action="store_true", help="with --days: the other four stock lists as well")
    ap.add_argument("--only", help="ideas to run, all by default")
    ap.add_argument("--blend", type=float, default=0.5)
    a = ap.parse_args()
    Path(a.out).mkdir(parents=True, exist_ok=True)
    bk = books()
    if a.books:
        bk = {k: v for k, v in bk.items() if k in {"record", *a.books.split(",")}}
    if a.ideas:
        bases = a.ideas.split(",")
        bk = {k: v for k, v in books().items() if k in {"record", *bases}}
        bk |= idea_books(bases, a.blend, a.only.split(",") if a.only else None)
    if a.grid:
        bk = {"record": books()["record"], **grid_books()}
    if a.exits:
        bk = {"record": books()["record"], **exit_books()}
    if a.round2:
        bk = round_two()
    if a.round3:
        bk = on_days(round_three())
    if a.days:
        known = {**books(), **round_two(), **exit_books()}
        bk = on_days({n: known[n] for n in dict.fromkeys(["record", *a.days.split(",")])})
    jobs = []
    for n, b in bk.items():
        jobs.append((n, b, "nifty_500", 30.0, None))
        if a.days and a.lists:
            jobs += [(n, b, u, 30.0, None) for u in list(UNIVERSES)[1:]]
        if a.grid or a.exits:
            jobs.append((n, b, "nifty_total_market", 30.0, None))
        elif not (a.quick or a.round2 or a.round3 or a.days):
            jobs += [(n, b, "nifty_500", 60.0, None), (n, b, "nifty_500", 30.0, 8.0)]
            jobs += [(n, b, u, 30.0, None) for u in list(UNIVERSES)[1:]]
    done = {}
    with ProcessPoolExecutor(a.workers, initializer=_init, initargs=(a.path,)) as ex:
        futs = {ex.submit(run_one, *j, a.out): j for j in jobs}
        for f in as_completed(futs):
            d = f.result()
            done[(d["name"], d["universe"], d["cost"], d["cap"])] = d
            print(d["name"], d["universe"], d["cost"], d["cap"], f"{a_year(d['eq']):.2%}", flush=True)
    rep = {}
    for (n, u, c, cap), d in done.items():
        day = n.split("@")[1] if "@day" in n else None      # a book is read against the record on the same review day
        base = done[("record" + (f"@{day}" if day else ""), u, c, cap)]
        # An earlier review day fills before the window opens: every book is read from the same first close.
        d["eq"] = part(d["eq"], pd.Period(UNIVERSES[u], "M").start_time, "2100-01-01")
        rep["|".join(map(str, (n, u, c, cap)))] = {**stats(d["eq"]), "after tax": d["after_tax"], "turnover": d["turnover"],
                                                  "holdings": d["holdings"], **({} if n == "record" else against(d["eq"], base["eq"]))}
        own = n.split("@")[0].split("+")[0] + (f"@{day}" if day else "")   # an idea is also read against its own base
        if own != n and not own.startswith("record"):
            rep["|".join(map(str, (n, u, c, cap)))]["against its base"] = against(d["eq"], done[(own, u, c, cap)]["eq"])
    tag = "round3.json" if a.round3 else "round2.json" if a.round2 else ("days_lists.json" if a.lists else "days.json") if a.days else "exits.json" if a.exits else None
    name = tag or ("grid.json" if a.grid else f"ideas_{a.blend:g}.json" if a.ideas else "report.json")
    (Path(a.out) / name).write_text(json.dumps(rep, indent=1, default=str))


if __name__ == "__main__":
    main()
