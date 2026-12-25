"""S264 round 22: duplicates in the modules the monthly track-record freeze imports, made one.

C01-010, C01-021, C02-017, C02-023, C04-026, C04-030, C05-004, C05-014, C05-023, C05-032, C05-042,
C08-050, C10-042, C11-023 and C12-016. Each test fails on the code before the round
(292d8cb) and passes after it. None of these changes moves a published figure: the old and new trees
were run on the committed data and compared exactly (the commit message has the counts)."""
from __future__ import annotations

import inspect

import numpy as np
import pandas as pd
import pytest


def _defaults(fn) -> dict:
    return {k: p.default for k, p in inspect.signature(inspect.unwrap(fn)).parameters.items()
            if p.default is not inspect.Parameter.empty}


# ---- C01-010: config's defaults are imported, not retyped -------------------------------------------------------
def test_signature_defaults_are_configs_own():
    from src.core.config import (DEFAULT_LOOKBACK_WEIGHTS, DEFAULT_SECTOR_CAP, DEFAULT_STOCK_CAP,
                                 DEFAULT_TRANSACTION_COST_BPS, MOMENTUM_MONTHS)
    from src.engine.actions import plan_rebalance
    from src.engine.backtester import run_backtest
    from src.engine.portfolio import apply_caps
    from src.ui.screener_table import PERIOD_WINDOWS

    run = _defaults(run_backtest)
    assert tuple(run["config_weights"]) == tuple(DEFAULT_LOOKBACK_WEIGHTS)
    assert (run["stock_cap"], run["sector_cap"], run["cost_bps"]) == (
        DEFAULT_STOCK_CAP, DEFAULT_SECTOR_CAP, DEFAULT_TRANSACTION_COST_BPS)
    plan = _defaults(plan_rebalance)
    assert (plan["stock_cap"], plan["sector_cap"]) == (DEFAULT_STOCK_CAP, DEFAULT_SECTOR_CAP)
    # apply_caps' stock cap read 0.10 against config's 0.05; every caller passes both caps by keyword.
    caps = _defaults(apply_caps)
    assert (caps["stock_cap"], caps["sector_cap"]) == (DEFAULT_STOCK_CAP, DEFAULT_SECTOR_CAP)
    assert tuple(MOMENTUM_MONTHS) == PERIOD_WINDOWS
    from src.engine import actions, backtester, portfolio
    from src.ui import screener_table
    for mod, typed in ((backtester, "(0.10, 0.30, 0.30, 0.20, 0.10)"), (actions, "stock_cap: float = 0.05"),
                       (portfolio, "stock_cap: float = 0.10"), (screener_table, "(1, 3, 6, 9, 12)")):
        assert typed not in inspect.getsource(mod), mod.__name__


# ---- C05-023: the momentum-health check reads the live weights from config --------------------------------------
def test_momentum_health_weights_are_configs():
    from src.core.config import DEFAULT_LOOKBACK_WEIGHTS
    from src.engine import momentum_health as mh

    for fn in (mh.monthly_spreads, mh.latest_qualified):
        assert tuple(_defaults(fn)["config_weights"]) == tuple(DEFAULT_LOOKBACK_WEIGHTS)
    assert "(0.10, 0.30, 0.30, 0.20, 0.10)" not in inspect.getsource(mh)


# ---- C05-014: the rank history's defaults are the record's -------------------------------------------------------
def test_rank_history_defaults_follow_the_record():
    from src.engine import rank_history
    from src.engine.track_record import TRACK_RECORD_CONFIG as cfg

    d = _defaults(rank_history.snapshots)
    assert (d["ema_period"], d["high_pct"]) == (cfg["ema_period"], cfg["high_pct"])
    assert tuple(d["config_weights"]) == tuple(cfg["config_weights"])
    head = inspect.getsource(rank_history.snapshots).split('"""')[0]
    assert 'TRACK_RECORD_CONFIG["ema_period"]' in head and "0.80" not in head


# ---- C05-004: one CAGR, volatility, Sharpe and Sortino for the backtest's book and its index --------------------
def test_backtest_annual_figures_live_in_metrics():
    from src.engine import backtester, metrics

    rng = np.random.default_rng(7)
    level = pd.Series(100 * np.cumprod(1 + rng.normal(0.0004, 0.011, 400)),
                      index=pd.bdate_range("2024-01-01", periods=400))
    daily = level.pct_change().dropna()
    vol, shp, sor = backtester.index_risk(level)
    assert (vol, shp, sor) == (metrics.annual_volatility(daily), metrics.sharpe(daily), metrics.sortino(daily))
    # 731 calendar days are 731 / 365.25 years (owner, 21 Nov 2026: calendar time, not sessions / 252).
    assert metrics.cagr(0.21, metrics.calendar_years("2024-01-01", "2026-01-01")) == 1.21 ** (365.25 / 731) - 1
    assert metrics.cagr(-1.0, 1.0) == -1.0
    # Five sessions under the risk-free rate are too few for a semideviation.
    assert np.isnan(metrics.sortino(pd.Series([0.01] * 30 + [-0.01] * (metrics.MIN_DOWNSIDE_OBS - 1))))
    src = inspect.getsource(backtester)
    assert "_MIN_DOWNSIDE_OBS" not in src and "ann_factor" not in src


# ---- C05-032: the portfolio history takes the record's arguments from run_backtest_kwargs -----------------------
def test_portfolio_history_uses_the_records_kwargs():
    from src.engine import portfolio_history

    src = inspect.getsource(portfolio_history.portfolio_months)
    assert "**run_backtest_kwargs(cfg)" in src
    for typed in ("rebal_freq=21", 'top_n=cfg["top_n"]', "weight_reset_months="):
        assert typed not in src


# ---- C04-030: the row path drops a non-finite log return, as the matrix path does --------------------------------
def test_a_zero_close_scores_the_same_in_the_backtest_and_the_screener():
    from src.engine.calendar_momentum import _calendar_period_metrics, period_sharpe_at

    idx = pd.bdate_range("2025-01-01", periods=140)
    rng = np.random.default_rng(3)
    prices = pd.DataFrame({s: 100 * np.cumprod(1 + rng.normal(0.001, 0.01, len(idx))) for s in "AB"}, index=idx)
    prices.iloc[120, 1] = 0.0          # one zero close inside B's 3-month window: log(0) = -inf
    with np.errstate(divide="ignore", invalid="ignore"):
        log_ret = np.log(prices / prices.shift(1).replace(0, np.nan))
    assert np.isneginf(log_ret.iloc[120, 1])
    row, _ = period_sharpe_at(prices, log_ret, len(idx) - 1, 3, latest_as_of=idx[-1])
    matrix = _calendar_period_metrics(prices, log_ret, 3, latest_as_of=idx[-1])[0].iloc[-1]
    assert np.isfinite(row["B"])
    assert row.to_numpy() == pytest.approx(matrix.to_numpy(), rel=1e-9)


# ---- C02-017: one weekday list -------------------------------------------------------------------------------------
def test_one_weekday_list():
    from scripts import build_benchmarks, nse_collect, nse_history_audit
    from src.loaders import nse_history

    assert nse_collect.weekdays is nse_history.weekdays
    assert nse_history_audit.weekdays is nse_history.weekdays
    assert build_benchmarks.weekdays_between is nse_history.weekdays
    for mod, name in ((build_benchmarks, "weekdays_between"), (nse_collect, "weekdays"),
                      (nse_history_audit, "weekdays")):
        assert f"def {name}(" not in inspect.getsource(mod), mod.__name__


# ---- C02-023: the long file finds its R2 keys where every loader does -------------------------------------------
def test_long_file_reads_r2_keys_through_app_source(monkeypatch, tmp_path):
    from r2.consumers import r2_streamlit
    from src.loaders import app_source, nse_long
    from src.storage import r2 as r2mod
    from src.storage import reader as readmod

    seen = []
    sentinel = object()

    class Reader:
        def __init__(self, archive):
            seen.append(archive)

        def resolve_current(self, dataset, as_of=None):
            raise FileNotFoundError(dataset)

    monkeypatch.setattr(r2_streamlit, "enabled", lambda: True)
    monkeypatch.setattr(app_source, "r2_config", lambda: sentinel)      # keys from Streamlit's [r2] secrets
    monkeypatch.setattr(r2mod.R2Config, "from_env",
                        classmethod(lambda cls: (_ for _ in ()).throw(r2mod.R2ConfigurationError("no env"))))
    monkeypatch.setattr(r2mod, "R2Archive", lambda cfg: ("archive", cfg))
    monkeypatch.setattr(readmod, "R2DatasetReader", Reader)
    assert nse_long._from_r2("nse_long_close.parquet", tmp_path) == (None, None)
    assert seen == [("archive", sentinel)]
    # No keys anywhere: R2 is off and nothing is built.
    seen.clear()
    monkeypatch.setattr(app_source, "r2_config", lambda: None)
    assert nse_long._from_r2("nse_long_close.parquet", tmp_path) == (None, None) and seen == []
    assert "no dividends, no rights issues" not in nse_long.__doc__


# ---- C08-050: the Guide's sector limit is the one the engine enforces ---------------------------------------------
def test_guide_states_the_engines_sector_slots(monkeypatch):
    from src.engine.backtester import sector_slots
    from src.engine.track_record import TRACK_RECORD_CONFIG
    from src.ui.views import guide_view

    # 20 names at a 4% stock cap: each targets 4%, so 40% holds 10 of one sector, not int(0.40 * 20) = 8.
    cfg = dict(TRACK_RECORD_CONFIG, stock_cap=0.04)
    monkeypatch.setattr(guide_view, "config_at_next_check", lambda: cfg)
    assert sector_slots(cfg["top_n"], cfg["stock_cap"], cfg["sector_cap"]) == 10
    assert "at most 10 from one sector" in guide_view._body()


# ---- C04-026: one size-tier table for the two size views of the book ---------------------------------------------
def test_one_size_tier_table():
    from src.engine import book_exposure, book_risk, liquidity

    tiers = book_exposure.SIZE_TIERS
    assert tuple((size, key) for size, _l, _f, key in tiers) == book_exposure.SIZE_INDICES
    assert tuple((label, tuple(f for _s, lab, f, _k in tiers if lab == label))
                                    for label in dict.fromkeys(lab for _s, lab, _f, _k in tiers)) == book_risk.TIERS
    assert book_risk.NIFTY_1000_FILE == "ind_nifty1000_list.csv"
    assert book_risk.VALUE_WINDOW == liquidity.WINDOW
    src = inspect.getsource(book_risk)
    assert "VALUE_WINDOW = 20" not in src and '("ind_niftymidcap150list.csv",)' not in src


# ---- C05-042: one calendar-month return and one rights factor ------------------------------------------------------
def test_one_calendar_month_return_and_one_rights_factor():
    from src.engine import dashboard_insights as di
    from src.engine import reconcile
    from src.engine.track_record import calendar_month_returns
    from src.loaders.nse_adjusted import rights_factor

    assert "def calendar_month_returns" not in inspect.getsource(di)
    assert not hasattr(di, "calendar_month_returns")     # not re-exported under the old name and basis
    idx = pd.bdate_range("2025-11-03", "2026-03-31")
    market = pd.Series(np.linspace(100.0, 130.0, len(idx)), index=idx).iloc[::-1]     # unsorted on purpose
    months = calendar_month_returns(market.sort_index()) * 100
    assert 2 < months[pd.Period("2026-01", "M")] < 10 and 2 < months[pd.Period("2026-02", "M")] < 10
    bm = di.book_month({"2026-01": {"strategy": 0.10}, "2026-02": {"strategy": 0.01}}, None, market, {},
                       pd.Timestamp("2026-03-31"))
    assert (bm.months, bm.months_ahead, bm.behind_months) == (2, 1, ["Feb"])
    # The series' first month has no month-end before it, so it is not compared (Nov 2025 here).
    bm = di.book_month({"2025-11": {"strategy": 0.5}, "2025-12": {"strategy": 0.5}}, None, market, {},
                       pd.Timestamp("2025-12-31"))
    assert (bm.months, bm.months_ahead) == (1, 1)
    # reconcile's factor is the long file's: 1 for 4 at 120 on a 165 close.
    assert reconcile.rights_factor(1, 4, 120.0, 165.0) == rights_factor(165.0, 120.0, 1, 4)
    assert reconcile.rights_factor(1, 4, 170.0, 165.0) == 1.0
    assert "(held * cum_close + new * issue_price)" not in inspect.getsource(reconcile)


# ---- C10-042 / C11-023: the scripts replay the ledger with membership.members_on ----------------------------------
_LEDGER = {"baseline": {"date": "2026-01-01", "symbols": ["AAA", "BBB", "DUMMY1"]},
           # A change that both adds and removes CCC: the two old replays read CCC in, members_on reads it out.
           "changes": [{"date": "2026-02-02", "added": ["CCC"], "removed": ["AAA", "CCC"]}]}


def test_anchor_check_replays_the_ledger_as_the_backtest_does():
    from scripts import check_index_anchor
    from src.engine.membership import members_on

    history = {"indices": {"x": _LEDGER}}
    assert check_index_anchor.current_members(history, "x") == {"BBB"}
    assert check_index_anchor.current_members(history, "x") == members_on(_LEDGER, "2026-02-02") - {"DUMMY1"}


def test_symbol_map_replays_the_ledger_as_the_backtest_does():
    from scripts import index_symbol_map
    from src.engine.membership import members_on

    history = {"indices": {"x": _LEDGER}, "aliases": {}}
    for on in ("2025-12-31", "2026-01-01", "2026-02-01", "2026-02-02", "2027-01-01"):
        assert index_symbol_map.members(history, "x", on) == members_on(_LEDGER, on), on
    assert index_symbol_map.members(history, "x", "2026-02-02") == {"BBB", "DUMMY1"}


# ---- C12-016: freeze_bundle publishes through a library, not a script ---------------------------------------------
def test_publish_lives_in_the_library():
    from scripts import r2_publish
    from src.engine import freeze_bundle
    from src.storage import publish

    assert r2_publish.publish is publish.publish
    assert r2_publish.describe_parquet is publish.describe_parquet
    assert "def publish(" not in inspect.getsource(r2_publish)
    assert "from src.storage.publish import publish" in inspect.getsource(freeze_bundle)
    assert "scripts.r2_publish" not in inspect.getsource(freeze_bundle)


# ---- C01-021: the membership script uses the history module's cleaning and date -----------------------------------
def test_membership_script_uses_the_history_modules_helpers():
    from scripts import update_membership_history as umh
    from src.core import membership_history as mh

    assert umh.clean is mh._clean
    assert umh.india_today is mh.india_today
    src = inspect.getsource(umh)
    assert "ZoneInfo" not in src and "def clean" not in src
    assert umh.clean([" abc ", "ABC", "DUMMY1", "x", "M&M"]) == ["ABC", "M&M"]
