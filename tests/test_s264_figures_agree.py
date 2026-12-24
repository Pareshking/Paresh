"""S264 package 4b (code audit of 2 Dec 2026): figures that disagreed on screen.

Each test names its finding in docs/archive/S264/ALL_FINDINGS.tsv. One source per figure: a page calls the
engine function that already exists instead of keeping a second copy.
"""
from __future__ import annotations

import ast
import dataclasses
import json
import re
import shutil
import subprocess
import uuid
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "static" / "dash_charts.js"


# ── C07-018: "Is the rally shared?" with no earlier share ──────────────────

@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_rally_shared_readout_reads_a_dash_where_the_row_does():
    """A size list without a share a month or 3 months ago reads '–' in its row; the readout read '+55 pts'
    (55 - null is 55 in JavaScript)."""
    s = KIT.read_text(encoding="utf-8")
    fmt = s[s.index("const rnd = "):s.index("\n", s.index("const sg = "))]
    tone = s[s.index("const tone = "):s.index("\n", s.index("const tone = "))]
    shared = s[s.index("R.shared = "):s.index("\n};", s.index("R.shared = ")) + 3]
    stubs = ("const R = {}, out = [];\nconst $ = () => ({}), esc = String, track = () => '';\n"
             "const rowsInteract = (card, sel, read) => { read(null); read(1); };\n"
             "const ro = (card, date, items) => out.push(items.map(x => x.v));\n")
    run = ("R.shared({}, {rows: [['Nifty 100', 57, 27, 65], ['Nano Cap', null, null, 55]], step: 2});\n"
           "console.log(JSON.stringify(out));")
    got = json.loads(subprocess.run([shutil.which("node"), "-e", "\n".join([fmt, tone, stubs, shared, run])],
                                    capture_output=True, text=True, check=True).stdout)
    assert got[0] == ["65%", "+38 pts", "+8 pts"]
    assert got[1] == ["55%", "–", "–"]


# ── C04-025: book volatility and beta across a session a holding did not trade ──

def _prices(n=200, seed=3):
    rng = np.random.default_rng(seed)
    days = pd.bdate_range("2026-01-01", periods=n)
    m = rng.normal(0.0005, 0.01, n)
    a = 100 * np.cumprod(1 + 1.5 * m + rng.normal(0, 0.002, n))
    b = 100 * np.cumprod(1 + 0.5 * m + rng.normal(0, 0.002, n))
    return pd.DataFrame({"AAA": a, "BBB": b}, index=days), pd.Series(100 * np.cumprod(1 + m), index=days)


def test_a_session_a_holding_did_not_trade_keeps_the_move_across_it():
    """A no-trade day made that day's AND the next day's return NaN, both read 0, and the move across the hole
    was never counted. It is booked on the next print, as the backtester does (prices.ffill())."""
    from src.engine import book_risk as br

    px, bench = _prices()
    k = len(px) - 30
    holed = px.copy()
    holed.iloc[k + 1:, 0] *= 1.08              # AAA gains 8% across the day it did not trade
    holed.iloc[k, 0] = np.nan
    w = pd.Series({"AAA": 50, "BBB": 50})
    hole, filled = br.book_risk(w, holed, bench), br.book_risk(w, holed.ffill(), bench)
    assert hole.vol == pytest.approx(filled.vol, rel=1e-12)
    assert hole.beta == pytest.approx(filled.beta, rel=1e-12)
    assert not hole.gaps


def test_the_history_check_still_counts_real_prints_only():
    """A holding that stopped printing is not given a history by the fill."""
    from src.engine import book_risk as br

    px, bench = _prices()
    px["OLDCO"] = 50.0
    px.iloc[-100:, px.columns.get_loc("OLDCO")] = np.nan     # 25 real returns in the 126-session window
    res = br.book_risk(pd.Series({"AAA": 40, "BBB": 40, "OLDCO": 20}), px, bench)
    assert any("OLDCO" in g and "price history" in g for g in res.gaps)


# ── C09-007: Portfolio's calendar year starts at the previous year-end, whatever its stamp ──

@pytest.mark.parametrize("year_end", ["2028-12-29", "2028-12-31 23:59:59.999999"])
def test_calendar_year_max_drawdown_starts_at_the_last_point_of_the_year_before(monkeypatch, year_end):
    """31 Dec 2028 is a Sunday, and a month without replay days is dated at its period end (23:59:59.999999):
    the book's slice kept the year-end point only at 31 Dec 00:00, the market's took the last on or before."""
    import src.engine.systems as systems
    from src.ui.views import portfolio_page as pp

    monkeypatch.setattr(systems, "inception", lambda system: pd.Period("2028-11", "M"))
    mk_idx = pd.to_datetime(["2028-10-31", "2028-11-01", "2028-11-30", "2028-12-29", "2029-01-15", "2029-01-31"])
    market = pd.Series([100.0, 100.0, 105.0, 110.0, 104.5, 108.0], index=mk_idx)
    eq_idx = pd.DatetimeIndex([pd.Timestamp(d) for d in ("2028-11-01", "2028-11-30", year_end, "2029-01-15", "2029-01-31")])
    equity = pd.Series([1.0e7, 1.05e7, 1.2e7, 1.08e7, 1.1e7], index=eq_idx)
    grid = pd.DataFrame({"Period": ["2028-11", "2028-12", "2029-01"], "Strategy Net": [0.05, 0.142857, -0.083333],
                         "Benchmark": [0.05, 0.047619, -0.018182]})
    blank = {f.name: None for f in dataclasses.fields(pp.Page)}
    blank.update(as_of=pd.Timestamp("2029-01-31"), market=market, mom=market, equity=equity, system="750",
                 history={"monthly_grid": grid})
    _, years, _ = pp.calendar_html(pp.Page(**blank))
    row = next(r for r in re.findall(r"<tr>.*?</tr>", years) if '<th scope="row">2029' in r)
    book_dd, market_dd = re.search(r'dh-down">([^<]+)<span class="dh-sub">Nifty Total Market ([^<]+)</span>', row).groups()
    assert (book_dd, market_dd) == ("−10.0%", "−5.0%")


def test_the_year_slice_is_one_engine_rule():
    from src.engine import portfolio_report as pr

    s = pd.Series([1.0, 2.0, 3.0, 4.0], index=pd.DatetimeIndex([pd.Timestamp(d) for d in (
        "2027-12-30", "2028-12-29 23:59:59.999999", "2029-01-02", "2030-01-01")]))
    got = pr.year_slice(s, 2029)
    assert list(got.index) == list(pd.to_datetime(["2028-12-29", "2029-01-02"])) and list(got) == [2.0, 3.0]
    assert list(pr.year_slice(s, 2028)) == [1.0, 2.0]
    assert pr.year_slice(pd.Series(dtype=float), 2029).empty


# ── C08-006: Actions dates its plan with the ranking's session ──────────────

def test_actions_takes_the_session_the_header_shows(monkeypatch):
    """A frame whose last row is still being published (3 of 9 prices): every page dates its figures with the
    ranking's session (formats.session_of); Actions took the frame's last row."""
    import src.engine.track_record as tr
    import src.ui.book_series as bs
    import src.ui.canonical_book as cb
    import src.ui.model_plan as mp
    import src.ui.views.portfolio_view as pv
    from src.engine import dashboard_insights as di
    from src.engine.actions import plan_rebalance
    from src.ui import formats
    from src.ui.views import actions_page
    from src.ui.views.actions_view import next_rebalance

    syms = [f"S{i}" for i in range(1, 10)]
    rank_df = pd.DataFrame({"Rank": range(1, 10), "Symbol": syms, "Above 50 EMA": True, "Near 52W High": True,
                            "Industry": "I"})
    prices = pd.DataFrame({s: [100.0, 101.0, 102.0] for s in syms},
                          index=pd.to_datetime(["2026-11-18", "2026-11-19", "2026-11-20"]))
    prices.iloc[-1, 3:] = np.nan
    book = pd.DataFrame({"Symbol": ["S2", "S5"], "Return %": 0.0, "Entry Date": "2026-11-02", "Weight %": 50.0})
    monkeypatch.setattr(cb, "current_book", lambda *a, **k: (book, {}))
    monkeypatch.setattr(mp, "model_plan", lambda book, record, rank_df, *a: plan_rebalance(rank_df, book["Symbol"].tolist(),
                                                                                          top_n=2, buffer_n=4))
    monkeypatch.setattr(tr, "load_ledger", lambda *a, **k: {})
    monkeypatch.setattr(bs, "book_series", lambda *a, **k: None)
    monkeypatch.setattr(pv, "build_portfolio_history", lambda *a, **k: (_ for _ in ()).throw(ValueError()))
    monkeypatch.setattr(actions_page, "_sizes", lambda *a: {})
    monkeypatch.setattr(actions_page, "events_before_fill", lambda *a: ([], ""))
    monkeypatch.setattr(di, "rank_trails", lambda *a, **k: ({}, {}))

    plan = actions_page.gather("Model book", rank_df, prices, None, "750")
    assert formats.session_of(prices) == pd.Timestamp("2026-11-19")
    assert plan.as_of == pd.Timestamp("2026-11-19")
    assert (plan.check, plan.fill) == next_rebalance(pd.Timestamp("2026-11-19"))


# ── C01-002: the other systems' rankings, on this system's ranked session ──

def _other_rankings(adj_close, deep_adj_close, published_as_of, version=None):
    tree = ast.parse((ROOT / "app.py").read_text(encoding="utf-8"))
    fn = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "_other_rankings")
    from src.engine import pipeline
    frame = pd.DataFrame({"Symbol": ["X"]})
    ns = {"pd": pd, "pipeline": pipeline, "adj_close": adj_close, "deep_adj_close": deep_adj_close, "system": "750",
          "SYSTEM_750": "750", "SYSTEM_NANO": "nano", "SYSTEM_1000": "1000", "SYSTEM_COMBINED": "combined",
          "SYSTEM_NAMES": {"750": "Nifty 750", "nano": "Nano", "1000": "Nifty 1000", "combined": "Combined"},
          "_fetch_ranking_snapshot": lambda other: (frame, {"price_as_of": published_as_of,
                                                             "pipeline_version": version or pipeline.PIPELINE_VERSION})}
    exec(compile(ast.Module([fn], []), "app.py", "exec"), ns)
    return ns["_other_rankings"]()


def test_other_rankings_are_matched_on_the_ranked_session(monkeypatch):
    """The other systems publish `ranking_as_of` of their NSE-filled frame; this system's was compared with the
    last row of Screener's unfilled store. Read on 1 Dec 2026, while Combined still ran: `others_running` reads the IST
    clock, and from 1 Jan 2027 it leaves Combined out, which turned this test red that night (S309, U15-02)."""
    from datetime import date

    from src.engine import systems
    running = systems.others_running
    monkeypatch.setattr(systems, "others_running",
                        lambda system, order, today=None: running(system, order, today or date(2026, 12, 1)))
    days = pd.to_datetime(["2026-11-27", "2026-11-30", "2026-12-01"])
    ranked = pd.DataFrame({c: [1.0, 2.0, 3.0] for c in "ABCDEFGH"}, index=days)   # NSE-filled: 1 Dec is in
    store = ranked.iloc[:2]                                                     # Screener: not yet
    assert sorted(_other_rankings(ranked, store, "2026-12-01")) == ["Combined", "Nano", "Nifty 1000"]
    assert _other_rankings(ranked, store, "2026-11-30") == {}
    # A table ranked by an older version of the rules is not set beside this one (S311).
    assert _other_rankings(ranked, store, "2026-12-01", version="v3") == {}
    held = ranked.copy()
    held.iloc[-1, 2:] = np.nan                                                  # 1 Dec still being published
    assert sorted(_other_rankings(held, held, "2026-11-30")) == ["Combined", "Nano", "Nifty 1000"]
    # From 1 Jan 2027 Combined has ended (S198 (e) D4): its ranking is not offered.
    monkeypatch.setattr(systems, "others_running",
                        lambda system, order, today=None: running(system, order, date(2027, 1, 4)))
    assert sorted(_other_rankings(ranked, store, "2026-12-01")) == ["Nano", "Nifty 1000"]


# ── C09-022: Market's participation by index is the engine's reading ────────

@pytest.mark.parametrize("ma_type", ["EMA", "SMA"])
def test_participation_by_index_is_the_engines_reading(ma_type):
    from src.core.config import SHORT_FORMS
    from src.engine.breadth import OBSERVED_SUFFIX, compute_ma_breadth
    from src.ui.views import market_view as mv

    idx = pd.bdate_range(end="2026-11-20", periods=120)
    rng = np.random.default_rng(5)
    px = pd.DataFrame(100 * np.cumprod(1 + rng.normal(0, 0.02, (120, 6)), axis=0), index=idx, columns=list("ABCDEF"))
    px.iloc[:100, 5] = np.nan                    # F has 20 prints: inside the 50D warm-up (40), not counted
    tags = [SHORT_FORMS["NIFTY 50"]] * 3 + [SHORT_FORMS["NIFTY NEXT 50"]] * 3
    rank_df = pd.DataFrame({"Symbol": list("ABCDEF"), "Indices": tags})
    rows = {r[0]: r for r in mv._by_index_rows(f"t-{uuid.uuid4()}", px, rank_df, ma_type)}
    for name, cols in (("Nifty 50", list("ABC")), ("Nifty Next 50", list("DEF"))):
        e = compute_ma_breadth(f"e-{uuid.uuid4()}", px[cols], ("50D",), lookback=1, ma_type=ma_type).iloc[-1]
        pct, n = float(e["50D"]), int(e[f"50D{OBSERVED_SUFFIX}"])
        assert rows[name][1] == pct and rows[name][2] == f"{pct:.0f}% · {n}" and rows[name][3] == (pct <= 40)
    assert rows["Nifty Next 50"][2].endswith("· 2")
    src = (ROOT / "src" / "ui" / "views" / "market_view.py").read_text(encoding="utf-8")
    assert ".ewm(" not in src and ".rolling(" not in src        # no average of its own beside the engine's


# ── C09-009: one definition of a loss (a 0.0% trade is neither won nor lost) ──

def _trade_page():
    from src.ui.views import portfolio_page as pp

    t = pd.DataFrame({"Symbol": ["W1", "W2", "L1", "F1", "O1"], "Status": ["Closed"] * 4 + ["Open"],
                      "Return %": [0.20, 0.10, -0.10, 0.0, 0.05], "Holding (Days)": [90, 70, 30, 10, 5],
                      "Reason for Exit": ["Rank Dropped", "Rank Dropped", "Trend Breakdown", "Rank Dropped", ""],
                      "Entry Weight %": [5.0] * 5, "Entry Date": "2026-01-01", "Exit Date": "2026-03-01"})
    blank = {f.name: None for f in dataclasses.fields(pp.Page)}
    blank.update(history={"trades": t}, cfg={})
    return pp, pp.Page(**blank), t


def test_a_flat_trade_is_not_a_loss_on_portfolio_as_on_backtest():
    from src.engine import backtest_page as bp

    pp, page, t = _trade_page()
    s, k = pp.trade_stats(page), bp.trade_stats(t)
    assert (s["closed"], s["open"], s["wins"]) == (4, 1, 2) == (k["closed"], k["open"], round(k["won"] * k["closed"]))
    assert s["avg_loss"] == pytest.approx(-10.0) and s["med_loss"] == pytest.approx(-10.0)   # was -5.0: the flat counted
    assert s["hold_loss"] == 30.0                                                           # was 20
    assert s["avg_loss"] == pytest.approx(k["avg_loss"] * 100)
    for a, b in (("avg_win", "avg_win"), ("med_win", "med_win"), ("med_loss", "med_loss")):
        assert s[a] == pytest.approx(k[b] * 100)
    assert (s["hold"], s["hold_win"], s["hold_loss"]) == (k["median_days"], k["hold_win"], k["hold_loss"])


# ── C08-036: the Dashboard's "now" ranks are cached on the ranking too ───────

def test_dashboard_now_ranks_follow_the_readers_ranking(monkeypatch):
    """`_history_inputs` was cached for every session on the prices and the book only, while its "now" ranks
    come from the ranking, which follows the reader's lookback weights."""
    from src.engine import market_questions as mq
    from src.engine import rank_history
    from src.ui import daily_history
    from src.ui.views import dashboard_home_view as dh

    syms = ("AAA", "BBB", "CCC")
    px = pd.DataFrame({s: np.linspace(100, 120, 300) for s in syms}, index=pd.bdate_range(end="2026-11-20", periods=300))
    monkeypatch.setattr(daily_history, "frame", lambda p: p)
    monkeypatch.setattr(mq, "_share_above_ema", lambda p, span: pd.Series(dtype=float))
    monkeypatch.setattr(rank_history, "snapshots", lambda p, dates: pd.DataFrame(
        {"date": [d for d in dates for _ in syms], "symbol": list(syms) * len(dates), "rank": [1, 2, 3] * len(dates)}))

    def ranking(order):
        return pd.DataFrame({"Symbol": order, "Rank": [1, 2, 3], "Above 50 EMA": True, "Near 52W High": True})
    key = f"s264-{uuid.uuid4()}"
    first = dh._history_inputs(key, px, ranking(["AAA", "BBB", "CCC"]), syms, False)
    other = dh._history_inputs(key, px, ranking(["CCC", "BBB", "AAA"]), syms, False)
    assert first["ranks"]["AAA"][-1] == 1 and first["rank_table"].loc["AAA", "now"] == 1
    assert other["ranks"]["AAA"][-1] == 3 and other["rank_table"].loc["AAA", "now"] == 3
    again = dh._history_inputs(key, px, ranking(["AAA", "BBB", "CCC"]), syms, False)
    assert again["ranks"] == first["ranks"]
