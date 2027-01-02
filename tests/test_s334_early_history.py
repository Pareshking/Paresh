"""S334: the Backtest page reads prices from 1999. The join to the 2010 file, the rules used only before 2010, and that a run
from 2010 is what it was."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from src.engine import backtest_rules as br
from src.engine import early_history as eh
from src.engine.backtester import run_backtest

ROOT = Path(__file__).resolve().parents[1]
DAYS = pd.bdate_range("2007-01-01", "2011-06-30")


def _closes(**cols) -> pd.DataFrame:
    return pd.DataFrame(cols, index=DAYS, dtype="float64")


def _flat(n=100.0) -> np.ndarray:
    return np.full(len(DAYS), n)


# ── The lists ─────────────────────────────────────────────────────────────────

def test_the_committed_lists_are_what_the_folder_writes():
    path = ROOT / "nse_index_rebuild" / "pre2010" / "publish_files.py"
    spec = importlib.util.spec_from_file_location("s334_publish", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["s334_publish"] = mod
    spec.loader.exec_module(mod)
    assert json.loads(json.dumps(mod.lists())) == json.loads((ROOT / eh.LISTS_FILE).read_text(encoding="utf-8"))


@pytest.mark.parametrize("key", ["nifty_500", "nifty_50", "nifty_next_50"])
def test_the_early_list_ends_where_the_live_one_begins(key):
    """Replayed to the end of 2009, the early list is the live history's own list of 1 January 2010."""
    from src.engine import index_universe as iu
    live = iu.index_history(key)
    joined = eh.join_membership(key, live, eh.lists())
    now = set(joined["baseline"]["symbols"])
    for c in joined["changes"]:
        if c["date"] > "2010-01-01":
            break
        now = now - set(c["removed"]) | set(c["added"])
    want = set(live["baseline"]["symbols"])
    for c in live["changes"]:
        if c["date"] > "2010-01-01":
            break
        want = want - set(c["removed"]) | set(c["added"])
    assert now == want
    dates = [c["date"] for c in joined["changes"]]
    assert dates == sorted(dates)


def test_no_run_starts_before_the_benchmark():
    from src.engine import index_universe as iu
    first = pd.read_csv(ROOT / "data" / "benchmarks.csv", usecols=["date", "nifty500"]).dropna()["date"].iloc[0]
    joined = eh.join_membership("nifty_500", iu.index_history("nifty_500"), eh.lists())
    assert eh.first_month(joined) == eh.FIRST_MONTH == pd.Period(first, "M") + 1


# ── The join ──────────────────────────────────────────────────────────────────

def test_the_join_moves_no_return_and_leaves_2010_alone():
    old = _closes(A=np.linspace(50, 80, len(DAYS)))
    new = _closes(A=np.linspace(50, 80, len(DAYS)) * 0.5)      # a later 1:1 bonus is in the live file only
    got, unscaled = eh.join_close(old.loc[:"2009-12-31"], new.loc["2008-01-01":])
    assert not len(unscaled)
    pd.testing.assert_series_equal(got["A"].loc["2010":], new["A"].loc["2010":], check_freq=False, check_dtype=False)
    np.testing.assert_allclose(got["A"].pct_change().dropna(), old["A"].pct_change().dropna(), rtol=1e-6)


# ── A share that stops trading ────────────────────────────────────────────────

def test_a_stopped_share_is_worth_the_set_part_and_a_short_silence_is_not_a_stop():
    a, b = _flat(), _flat()
    a[300:] = np.nan                    # gone in 2008
    b[300:310] = np.nan                 # ten sessions without a trade
    px, ok, stopped = eh.period_rules(_closes(A=a, B=b), stop_value=0.4)
    assert px["A"].iloc[300] == pytest.approx(40) and np.isnan(px["A"].iloc[300 + eh.STOP_SHOWN])
    assert (px["B"] == 100).all()
    assert stopped == {"A": [(DAYS[300], None)]}
    assert not ok["A"].iloc[310] and not ok["B"].iloc[309]


def test_from_2010_nothing_is_changed_or_barred():
    a = _flat()
    at = int(DAYS.searchsorted(eh.JOIN))
    a[at + 5:at + 60] = np.nan
    px, ok, stopped = eh.period_rules(_closes(A=a), stop_value=0.5)
    assert px["A"].iloc[at + 5:at + 60].isna().all() and ok["A"].iloc[at:].all() and not stopped


def test_after_a_long_gap_a_share_is_not_bought_for_a_year():
    a = _flat()
    a[100:150] = np.nan
    _px, ok, stopped = eh.period_rules(_closes(A=a))
    back = DAYS[150]
    assert stopped == {"A": [(DAYS[100], back)]}
    assert not ok["A"].loc[back:back + pd.Timedelta(days=eh.GAP_BARS_FOR)].any()
    assert ok["A"].loc[back + pd.Timedelta(days=eh.GAP_BARS_FOR + 5):].all()


def test_the_floor_reads_the_share_of_all_trading():
    share = pd.DataFrame({"A": 20.0, "B": 5.0}, index=DAYS)
    _px, ok, _ = eh.period_rules(_closes(A=_flat(), B=_flat()), share, floor=10)
    assert ok["A"].iloc[200] and not ok["B"].iloc[200]
    assert ok["B"].loc["2010":].all()


# ── Was each sale right ───────────────────────────────────────────────────────

def test_a_markdown_is_not_read_as_a_fall_after_the_sale():
    """Atlas Copco left NSE on 31 Mar 2003 at 272.15; section 7 showed the sale as right by 50 points, for a price nobody saw."""
    a = _flat()
    a[301:] = np.nan
    px, _ok, stopped = eh.period_rules(_closes(A=a, B=_flat()), stop_value=0.5)
    d = f"{DAYS[300]:%d %b %Y}"
    trades = pd.DataFrame([{"Symbol": "A", "Entry Date": f"{DAYS[250]:%d %b %Y}", "Exit Date": d, "Entry Price": 100.0, "Exit Price": 100.0,
                            "Return %": 0.0, "Status": "Closed"},
                           {"Symbol": "B", "Entry Date": d, "Exit Date": "", "Entry Price": 100.0, "Exit Price": 100.0, "Return %": 0.0,
                            "Status": "Open"}])
    bench = pd.Series(100.0, index=DAYS)
    rules = {("A", d): ("rank",)}
    assert br.sales(trades, rules, px, bench)["sold_1M"].iloc[0] == pytest.approx(-0.5)
    assert br.sales(trades, rules, px, bench, stopped)["sold_1M"].iloc[0] == pytest.approx(0.0)


# ── The engine's two arguments ────────────────────────────────────────────────

def _run(**extra):
    rng = np.random.default_rng(3)
    px = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0.0006, 0.015, (len(DAYS), 12)), axis=0)), index=DAYS, columns=[f"S{i}" for i in range(12)])
    return run_backtest(f"s334{sorted(extra)}{extra.get('cost_from')}", px, _benchmark_close=px.mean(axis=1), stock_cap=0.5, sector_cap=1.0,
                        sector_map={}, backtest_months=24, stateful_history=True, _actions=[], top_n=4, cost_bps=30.0, **extra)


def test_the_new_arguments_change_nothing_unless_given():
    base = pd.Series(_run()["equity_curve"])
    all_ok = pd.DataFrame(True, index=DAYS, columns=[f"S{i}" for i in range(12)])
    same = pd.Series(_run(cost_from=(("1998-01-01", 30.0),), _buy_gate=all_ok)["equity_curve"])
    np.testing.assert_allclose(same.to_numpy(), base.to_numpy(), rtol=1e-12)
    dear = pd.Series(_run(cost_from=(("1998-01-01", 300.0),))["equity_curve"])
    assert dear.iloc[-1] < base.iloc[-1]


def test_a_barred_share_is_never_bought():
    gate = pd.DataFrame(True, index=DAYS, columns=[f"S{i}" for i in range(12)])
    names = set(_run()["closed_trades"]["Symbol"])
    out = sorted(names)[0]
    gate[out] = False
    assert out not in set(_run(_buy_gate=gate)["closed_trades"]["Symbol"])


def test_the_costs_of_the_time_then_the_runs_own():
    assert eh.cost_schedule(30) == (("1998-01-01", 300), ("2001-01-01", 120), ("2004-10-01", 100), ("2010-01-01", 30.0))


# ── The published files ───────────────────────────────────────────────────────

def test_the_job_publishes_what_the_loader_reads_and_no_clean_up_takes_it():
    from scripts import r2_retention
    from src.loaders import nse_early
    text = (ROOT / ".github" / "workflows" / "nse_early_prices.yml").read_text(encoding="utf-8")
    on = yaml.safe_load(text)[True]
    assert on["push"]["branches"] == ["main"] and "nse_index_rebuild/pre2010/**" in on["push"]["paths"] and "schedule" not in on
    for name, dataset in nse_early.R2_DATASETS.items():
        assert dataset == f"prices/{name.removesuffix('.parquet')}" and r2_retention._protected(dataset)
    assert r2_retention._protected("prices/nse_early_raw") and not r2_retention._protected("prices/nse_long_close")


def test_the_counts_on_the_page_are_the_tables_own():
    from src.ui.views import backtest_view as bv
    now = len(pd.read_csv(ROOT / "nse_index_rebuild" / "pre2010" / "actions.csv"))
    assert now == 862 and f"with {now if bv.config.ONE_PRICE_FILE else 848} splits" in bv.EARLY_PRICES        # 848: the two old files'


# ── Memory: one early run at a time ───────────────────────────────────────────

def test_a_run_from_before_2010_takes_its_turn_before_it_reads_prices(monkeypatch):
    """Four readers with four early runs held four frames of 27 years: 2,662 MB of the server's 2,700 (26 Dec 2026)."""
    import inspect

    from src.engine import compute_gate
    from src.ui.views import backtest_rules_view as rv
    from src.ui.views import backtest_view as bv
    with bv.early_turn({"start": pd.Period("1999-07", "M")}):
        assert compute_gate.busy() and compute_gate.mine()
    with bv.early_turn({"start": pd.Period("2010-01", "M")}):
        assert not compute_gate.busy()
    with pytest.raises(RuntimeError), bv.early_turn({"start": pd.Period("1999-07", "M")}):
        raise RuntimeError("a stopped page")
    assert not compute_gate.busy() and not compute_gate.mine()
    for fn in (bv.render_backtest_view, rv.compare):
        text = inspect.getsource(fn)
        assert text.index("early_turn(") < text.index("_history_inputs(")


def test_the_switch_takes_the_early_years_off_the_page(monkeypatch):
    from src.ui.views import backtest_view as bv
    days = pd.bdate_range("2008-01-01", "2026-11-30")
    monkeypatch.setattr(bv, "_long_file", lambda: (pd.DataFrame({"A": 1.0}, index=days), None, {}))
    on = bv._history_bounds()
    monkeypatch.setenv("UMIYA_EARLY_BACKTEST", "0")
    off = bv._history_bounds()
    assert on["months"][0] == eh.FIRST_MONTH and off["early"] is None and off["months"][0] == off["long_first"]
    assert on["opens"] == off["opens"] == bv.bp.DEFAULT_START


def test_the_job_keeps_out_of_the_nightly_hours_and_writes_only_its_own_files():
    text = (ROOT / ".github" / "workflows" / "nse_early_prices.yml").read_text(encoding="utf-8")
    job = yaml.safe_load(text)
    steps = job["jobs"]["build"]["steps"]
    assert "Asia/Kolkata" in steps[0]["run"] and "exit 1" in steps[0]["run"]
    assert job["concurrency"]["group"] == "nse-early-prices"
    upload = next(s["run"] for s in steps if "gh release upload" in s.get("run", ""))
    assert "cmp -s" in upload and "out/nse_early_*.parquet out/nse_before_2010_*.parquet" in upload


def test_the_job_writes_the_one_files_input_and_leaves_the_old_early_files_alone():
    """S402: with the setting off the Backtest reads nse_early_close and _value as they were on 2 January 2027, so nothing may write them."""
    from src.loaders import nse_early, price_history
    source = (ROOT / "nse_index_rebuild" / "pre2010" / "publish_files.py").read_text(encoding="utf-8")
    code = source[source.index("from __future__"):]
    assert 'MADE = "nse_before_2010"' in code
    assert [f"nse_before_2010_{k}.parquet" for k in ("close", "value", "full")] == [price_history.EARLY_CLOSE, price_history.EARLY_VALUE, price_history.EARLY_FULL]
    assert not any(n in code for n in (*nse_early.R2_DATASETS, "nse_early_full"))


def test_the_kept_figures_hold_no_price_frame():
    from src.ui.views import backtest_view as bv
    frame = pd.DataFrame({"A": [1.0]})
    h = {"key": "nifty_500", "close": frame, "traded_value": frame, "early": {"stop": 50.0, "gate": frame, "stopped": {}}}
    kept = bv.light(h)
    assert kept == {"key": "nifty_500", "early": {"stop": 50.0}} and h["close"] is frame
    assert bv.light({"key": "x", "close": frame, "early": None}) == {"key": "x", "early": None}


def test_the_turn_is_not_held_while_the_files_are_read(monkeypatch):
    """Portfolio and Actions wait for the same turn on a record that is not cached: a slow download must not hold it."""
    from src.engine import compute_gate
    from src.ui.views import backtest_view as bv
    read = []
    for name in ("_early_close", "_early_value", "_long_value"):
        monkeypatch.setattr(bv, name, lambda name=name: read.append((name, compute_gate.busy())))
    with bv.early_turn({"start": pd.Period("1999-07", "M"), "floor": 1.0, "early_floor": 10.0}):
        assert read == [("_early_close", False), ("_early_value", False), ("_long_value", False)]
    read.clear()
    with bv.early_turn({"start": pd.Period("1999-07", "M"), "floor": 0.0, "early_floor": 0.0}):
        assert read == [("_early_close", False)]


def test_the_turn_ends_before_the_page_and_the_download_are_built():
    import ast
    import inspect

    from src.ui.views import backtest_view as bv
    tree = ast.parse(inspect.getsource(bv.render_backtest_view))
    turn = next(n for n in ast.walk(tree) if isinstance(n, ast.With) and "early_turn" in ast.unparse(n.items[0]))
    after = [n for n in tree.body[0].body if n.lineno > turn.end_lineno]
    inside, outside = ast.unparse(turn), "\n".join(ast.unparse(n) for n in after)
    assert "res = _run(" in inside and "_derived(" not in inside
    assert "_derived(" in outside and "_sections(f, spec)" in outside and "data = _export(" in outside
