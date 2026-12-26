"""The live rule under stress: shuffled histories, missed purchases, dearer trading, the best winners taken away (S336).

    python scripts/research/stress_test.py runs EARLY_CLOSE LONG_CLOSE OUT [OPEN.json]   # the engine's runs, about ten minutes on four cores
    python scripts/research/stress_test.py paths OUT                                     # the shuffled histories, from those runs
    python scripts/research/stress_test.py score PRICES OUT                              # another share's score (the independent account)

The plan, written before any run: docs/archive/S336_STRESS_PLAN_2026-12-26.md. It chooses nothing. EARLY_CLOSE and LONG_CLOSE are the
release's nse_early_close.parquet and nse_long_close.parquet; PRICES is build_prices.py's file; OPEN lists company -> open years.
"""
from __future__ import annotations

import json
import logging
import pickle
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(Path(__file__).resolve().parent)]
from src.engine.metrics import max_drawdown  # noqa: E402

W: dict = {}


def a_year(q: pd.Series) -> float:
    return float((q.iloc[-1] / q.iloc[0]) ** (365.25 / (q.index[-1] - q.index[0]).days) - 1)


def _open(early: str, long: str) -> None:
    logging.disable(logging.WARNING)
    warnings.filterwarnings("ignore")
    from src.engine import backtest_page as bp
    from src.engine import early_history as eh
    from src.engine import index_universe as iu
    e, lng = pd.read_parquet(early), pd.read_parquet(long)
    e.index, lng.index = pd.DatetimeIndex(e.index), pd.DatetimeIndex(lng.index)
    lists, live = eh.lists(), iu.index_history("nifty_500")
    joined = eh.join_membership("nifty_500", live, lists)
    ever = set(iu.ever_members(joined))
    px, _ = eh.join_close(e[[c for c in e if c in ever]].astype("float32"), lng[[c for c in lng if c in ever]].astype("float32"))
    px, gate, _ = eh.period_rules(px[sorted(px)], stop_value=0.5)
    sec, _ = bp.industry_map(sorted(px), bp.index_file_industries())
    old = lng[[c for c in sorted(lng) if c in set(iu.ever_members(live))]].astype("float64")
    bench = pd.read_csv(ROOT / "data" / "benchmarks.csv", parse_dates=["date"]).set_index("date")["nifty500"].dropna()
    W.update(cfg=bp.DEFAULT_CONFIG, bench=bench, long=(px, gate, joined, eh.sectors(lists, px.columns, sec), eh.cost_schedule),
             short=(old, None, live, bp.industry_map(sorted(old), bp.index_file_industries())[0], None))


def one(job: tuple) -> tuple:
    """(name, the curve, the trades) of one run: (name, period, seed, chance a share cannot be bought, cost times, barred, barred to)."""
    from src.engine import rebalance_calendar as rc
    from src.engine.backtester import run_backtest
    name, period, seed, miss, times, barred, until = job
    px, gate, members, sec, schedule = W[period]
    first, end = pd.Period("1999-07" if period == "long" else "2010-01", "M"), pd.Period("2026-11", "M")
    px = px.loc[: px.index[px.index >= (end + 1).start_time][0]] if px.index[-1] >= (end + 1).start_time else px
    ok = (gate.reindex(px.index) if gate is not None else pd.DataFrame(True, index=px.index, columns=px.columns)).copy()
    if miss:
        rng = np.random.default_rng(seed)
        months = px.index.to_period("M")
        draw = rng.random((months.nunique(), px.shape[1])) >= miss
        ok &= draw[pd.factorize(months)[0]]
    if barred:
        ok.loc[: until or px.index[-1], [c for c in barred if c in ok]] = False
    c = W["cfg"]
    cost = c["cost_bps"] * times
    r = run_backtest(f"stress {name} {seed}", px, _benchmark_close=W["bench"], stock_cap=c["stock_cap"], sector_cap=c["sector_cap"],
                     sector_map=sec, _membership=members, backtest_months=(end - first).n + 1, stateful_history=True,
                     history_start=first.start_time, _actions=[], top_n=c["top_n"], rebal_freq=c["rebal_freq"], config_weights=c["config_weights"],
                     cost_bps=cost, buffer_n=c["buffer_n"], ema_period=c["ema_period"], exit_ema_period=c["exit_ema_period"], high_pct=c["high_pct"],
                     fill_rule_from=rc.THROUGHOUT, members_only_scoring_from=rc.THROUGHOUT, hold_cap=c["hold_cap"], buy_size=c["buy_size"],
                     weight_reset_months=tuple(c["weight_reset_months"]), _buy_gate=ok,
                     cost_from=tuple((d, x * times) for d, x in schedule(c["cost_bps"])) if schedule else None)
    q = pd.Series(r["equity_curve"]).dropna()
    print(f"{name} {seed}: {100 * a_year(q):.1f}% a year, deepest fall {100 * max_drawdown(q):.1f}%", flush=True)
    return name, q, r["closed_trades"]


def runs(early: str, long: str, out: Path, open_file: str | None) -> None:
    out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4, initializer=_open, initargs=(early, long)) as ex:
        got = {n: (q, t) for n, q, t in ex.map(one, [("base long", "long", 0, 0, 1, (), None), ("base short", "short", 0, 0, 1, (), None)])}
        best = {}
        for p in ("long", "short"):
            q, t = got[f"base {p}"]
            best[p] = t.groupby("Symbol")["Return %"].sum().sort_values(ascending=False)     # each place is about the same part of the book
        jobs = [(f"{p} cost x{k}", p, 0, 0, k, (), None) for p in ("long", "short") for k in (2, 3)] + [("short cost 1%", "short", 0, 0, 100 / 30, (), None)]
        jobs += [(f"{p} without the best {k}", p, 0, 0, 1, tuple(best[p].index[:k]), None) for p in ("long", "short") for k in (5, 10, 20)]
        if open_file:
            jobs.append(("long without open payouts", "long", 0, 0, 1, tuple(json.loads(Path(open_file).read_text())), "2001-12-31"))
        jobs += [(f"long missed {m:.0%}|{s}", "long", s, m, 1, (), None) for m in (0.10, 0.25) for s in range(1, 41)]
        got |= {n: (q, t) for n, q, t in ex.map(one, jobs)}
    got["best"] = best
    (out / "runs.pkl").write_bytes(pickle.dumps(got))


# ── Shuffled histories ────────────────────────────────────────────────────────

def _blocks(rng, n: int, months: int, block: int, paths: int) -> np.ndarray:
    """Rows of month numbers: `block` months in a row from a random start, the end joined to the beginning."""
    starts = rng.integers(0, n, (paths, -(-months // block)))
    return ((starts[:, :, None] + np.arange(block)) % n).reshape(paths, -1)[:, :months]


def paths(out: Path, count: int = 10_000) -> pd.DataFrame:
    got = pickle.loads((out / "runs.pkl").read_bytes())
    bench = pd.read_csv(ROOT / "data" / "benchmarks.csv", parse_dates=["date"]).set_index("date")["nifty500"].dropna()
    rows = []
    for p in ("long", "short"):
        q = got[f"base {p}"][0]
        m = pd.DataFrame({"r": q, "i": bench.reindex(q.index).ffill()}).resample("ME").last()
        m = pd.concat([pd.DataFrame({"r": [q.iloc[0]], "i": [bench.asof(q.index[0])]}, index=[q.index[0] - pd.offsets.MonthEnd(0) if q.index[0].is_month_end else q.index[0]]), m])
        lr = np.log(m[~m.index.duplicated(keep="last")]).diff().dropna()
        r, i = lr["r"].to_numpy(), lr["i"].to_numpy()
        lead = float((r - i).mean())
        for edge, cut in (("all of the lead", 0.0), ("half of the lead", 0.5), ("none of the lead", 1.0)):
            for block in ((12, 3, 24) if edge == "all of the lead" else (12,)):
                rng = np.random.default_rng(20261226)
                x = _blocks(rng, len(r), 240, block, count)
                a, b = np.cumsum(r[x] - cut * lead, axis=1), np.cumsum(i[x], axis=1)
                for years in (1, 3, 5, 10, 20):
                    n = 12 * years
                    path = np.c_[np.zeros(count), a[:, :n]]
                    fall = np.exp((path - np.maximum.accumulate(path, axis=1)).min(axis=1)) - 1
                    y = np.exp(a[:, n - 1] / years) - 1
                    rows.append({"history": p, "edge": edge, "block": block, "years": years, "p5": np.quantile(y, .05), "p50": np.median(y), "p95": np.quantile(y, .95),
                                 "loss": (y < 0).mean(), "behind": (a[:, n - 1] < b[:, n - 1]).mean(), "fall_mid": np.median(fall), "fall_bad": np.quantile(fall, .05),
                                 "fall30": (fall <= -.3).mean(), "fall50": (fall <= -.5).mean(), "fall65": (fall <= -.65).mean()})
        if p == "long":
            s = np.exp(lr["r"])
            for name, parts in {"2000-2001 then 2008": ("2000-03:2001-09", "2008-01:2009-02"), "2008 first": ("2008-01:2009-02",)}.items():
                v = np.prod([s[x.split(":")[0]:x.split(":")[1]].prod() for x in parts])
                print(f"{name}: ₹100 becomes ₹{100 * v:.0f}; to get back at the rule's own rate {np.log(1 / v) / (12 * r.mean()):.1f} years, with half the lead {np.log(1 / v) / (12 * (r.mean() - lead / 2)):.1f}")
    t = pd.DataFrame(rows)
    t.to_csv(out / "paths.csv", index=False)
    return t


# ── Another share's score ─────────────────────────────────────────────────────

def score(prices: str, out: Path, draws: int = 100) -> None:
    import backtest_1998_2009 as acc
    acc.E = acc.Early(prices, "1999-06-30")
    run = acc.Run("Sell later", floor=0.0, money=None, tax=False, idle=0.0, start="1999-06-30")
    real, mine = acc.E.score[0], []
    base = a_year(acc.simulate(run).loc["1999-06-30":])
    member = acc.E.lab.member
    rng = np.random.default_rng(20261226)
    for _ in range(draws):
        s = real[:, rng.permutation(real.shape[1])]
        # A share keeps a score of its own on every day: where the other has none, the day's middle one, with a grain to break ties.
        mid = np.nanmedian(np.where(member, real, np.nan), axis=1)[:, None]
        s = np.where(np.isfinite(s), s, mid + rng.normal(0, 1e-6, s.shape[1]))
        acc.E.score[0] = np.where(np.isfinite(real), s, np.nan)
        mine.append(a_year(acc.simulate(run).loc["1999-06-30":]))
    acc.E.score[0] = real
    pd.Series(mine).to_csv(out / "score.csv", index=False)
    print(f"live score {100 * base:.1f}% a year; another share's score: middle {100 * np.median(mine):.1f}, best {100 * max(mine):.1f}, beaten in {sum(base > x for x in mine)} of {draws}")


if __name__ == "__main__":
    if sys.argv[1] == "runs":
        runs(sys.argv[2], sys.argv[3], Path(sys.argv[4]), (sys.argv[5:] or [None])[0])
    elif sys.argv[1] == "paths":
        print(paths(Path(sys.argv[2])).round(3).to_string())
    elif sys.argv[1] == "score":
        warnings.filterwarnings("ignore")
        score(sys.argv[2], Path(sys.argv[3]))
