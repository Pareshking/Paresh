"""S264 r10, group 7 (2 Dec 2026 code audit): silent failures in modules off the freeze path.

Each test fails on the code before this change (main at 070fdf6).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.core import logger as log_mod


def _capture(monkeypatch, level: str) -> list[str]:
    said: list[str] = []
    monkeypatch.setattr(log_mod.logger, level, lambda msg, *a, **k: said.append(msg % a if a else msg))
    return said


# ── C01-026: a dispatch that did not start gives the press back ─────────────


class _Reply:
    def __init__(self, status: int):
        self.status_code = status

    def json(self):
        return {"message": "Bad credentials"}


@pytest.mark.parametrize("token, post", [
    ("", None),                                                     # no token
    ("t", lambda *a, **k: (_ for _ in ()).throw(OSError("down"))),  # GitHub unreachable
    ("t", lambda *a, **k: _Reply(401)),                             # GitHub refused
])
def test_failed_sync_start_releases_the_cooldown(monkeypatch, token, post):
    from src.core import sync_all
    monkeypatch.setattr(sync_all, "_last", [float("-inf")])
    assert sync_all.claim(now=1000.0) == 0.0
    started, _ = sync_all.start(token, "owner/repo", post=post)
    assert not started
    assert sync_all.claim(now=1001.0) == 0.0


def test_started_sync_keeps_the_cooldown(monkeypatch):
    from src.core import sync_all
    monkeypatch.setattr(sync_all, "_last", [float("-inf")])
    assert sync_all.claim(now=1000.0) == 0.0
    started, _ = sync_all.start("t", "owner/repo", post=lambda *a, **k: _Reply(204))
    assert started
    assert sync_all.claim(now=1001.0) == pytest.approx(sync_all.COOLDOWN_S - 1)


# ── C04-015 / C04-018: the Actions page's plan ──────────────────────────────


def test_standing_weights_without_a_book_is_none():
    from src.engine.actions import standing_weights
    prices = pd.DataFrame({"A": [1.0, 2.0]}, index=pd.date_range("2026-11-02", periods=2))
    assert standing_weights(None, prices) is None
    assert standing_weights(pd.DataFrame(), prices) is None


def test_a_stock_without_an_industry_is_a_group_of_its_own_as_in_the_record():
    """Blank, NaN or "Other" is the stock's own group, as `backtest_page.industry_map` places it for the
    record (S263 C-F3/F4; S264 C04-002): the cap does not bind on unlabelled names jointly, so the four
    best are bought. Before, the plan pooled them in one "Other" (S0, S1, S5, S6) while the record did not."""
    from src.engine.actions import plan_rebalance
    from src.engine.backtest_page import industry_map
    rk = pd.DataFrame({"Symbol": [f"S{i}" for i in range(10)], "Rank": range(1, 11),
                       "Above 50 EMA": [True] * 10, "Near 52W High": [True] * 10,
                       "Industry": [np.nan, "Other", np.nan, "Other", np.nan] + ["A"] * 5})
    plan = plan_rebalance(rk, [], top_n=4, buffer_n=8, stock_cap=0.25, sector_cap=0.5)
    assert sorted(plan.buys) == ["S0", "S1", "S2", "S3"]
    # A labelled industry still binds: with four "A" names at the top, only two are bought.
    rk2 = rk.assign(Industry=["A"] * 4 + [np.nan] * 6)
    assert sorted(plan_rebalance(rk2, [], top_n=4, buffer_n=8, stock_cap=0.25, sector_cap=0.5).buys) == [
        "S0", "S1", "S4", "S5"]
    # The record's map gives the same groups for the names no list places.
    groups, unplaced = industry_map(["S0", "S1"], {"S0": "Other"})
    assert groups["S0"] == "Unlabelled · S0" and groups["S1"] == "Unlabelled · S1" and unplaced == 2


# ── C04-027: the book's unit is said, not guessed ───────────────────────────


def test_book_risk_reads_a_nearly_all_cash_percent_book(tmp_path):
    from src.engine.book_risk import book_risk
    days = pd.bdate_range("2026-06-01", periods=80)
    prices = pd.DataFrame({"A": np.linspace(100, 120, 80)}, index=days)
    r = book_risk(pd.Series({"A": 1.0}), prices, None, index_dir=tmp_path, percent=True)
    assert r.cash == pytest.approx(0.99)
    guessed = book_risk(pd.Series({"A": 40.0, "B": 60.0}), prices.assign(B=prices["A"]), None, index_dir=tmp_path)
    assert guessed.cash == pytest.approx(0.0)


def test_the_dashboard_says_its_weights_are_percent():
    # Its weights are Portfolio's Weight % column; left to the guess, a book nearly all in cash
    # would read as fully invested on the Dashboard while Portfolio read it right.
    import ast
    from pathlib import Path
    tree = ast.parse(Path("src/ui/views/dashboard_home_view.py").read_text(encoding="utf-8"))
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call)
             and isinstance(n.func, ast.Attribute) and n.func.attr == "book_risk"]
    assert calls
    for call in calls:
        said = {k.arg: k.value for k in call.keywords}
        assert isinstance(said.get("percent"), ast.Constant) and said["percent"].value is True


# ── C04-040: the earnings tables ────────────────────────────────────────────


def test_earnings_load_returns_a_copy(tmp_path):
    from src.engine import earnings_review as er
    path = tmp_path / "review.csv"
    pd.DataFrame({"quarter": ["Q1FY27"], "index": ["Nifty 50"], "measure": ["pat_agg_yoy"],
                  "value_pct": [10.0]}).to_csv(path, index=False)
    first = er.load(path)
    first.loc[0, "value_pct"] = 99.0
    assert er.load(path).loc[0, "value_pct"] == 10.0


def test_earnings_history_leaves_out_a_quarter_with_two_figures(monkeypatch):
    from src.engine import earnings_review as er
    said = _capture(monkeypatch, "warning")
    df = pd.DataFrame({"quarter": ["Q1FY27", "Q1FY27", "Q2FY27"], "index": ["Nifty 50"] * 3,
                       "measure": ["pat_agg_yoy"] * 3, "value_pct": [10.0, 12.0, 8.0]})
    h = er.history("Nifty 50", "pat_agg_yoy", df)
    assert list(h.index) == [pd.Timestamp("2026-09-30")]
    assert any("Q1FY27" in s for s in said)


# ── C05-034 / C05-036: the Portfolio report ─────────────────────────────────


def test_risk_leaves_out_a_session_the_market_has_not_published():
    from src.engine.portfolio_report import risk
    rng = np.random.default_rng(7)
    days = pd.bdate_range("2026-01-01", periods=60)
    m = pd.Series(100 * np.cumprod(1 + rng.normal(0, 0.01, 60)), index=days)
    b = pd.Series(100 * np.cumprod(1 + 1.2 * m.pct_change().fillna(0).to_numpy() + rng.normal(0, 0.005, 60)), index=days)
    behind = risk(b, m.iloc[:-1])[0]          # the index one session behind the book
    cut = risk(b.iloc[:-1], m.iloc[:-1])[0]   # both stopped at the market's last close
    assert behind.sessions == cut.sessions
    assert behind.beta == pytest.approx(cut.beta)
    assert behind.market_vol == pytest.approx(cut.market_vol)


def test_trades_table_takes_an_open_trade_without_holding_days():
    from src.engine.portfolio_report import trades_table
    trades = pd.DataFrame([{"Symbol": "A", "Entry Date": "2026-11-02", "Entry Price": 100.0, "Return %": 0.05,
                            "Holding (Days)": None, "Status": "Open", "Entry Rank": 3, "Entry Weight %": 4.0}])
    out = trades_table(trades, pd.DataFrame(), pd.bdate_range("2026-10-01", "2026-11-30"))
    assert len(out) == 1
    assert pd.isna(out.iloc[0]["Days held"])


# ── C05-045: the swap evidence ──────────────────────────────────────────────


def test_swap_evidence_joins_a_name_s_later_closes_from_the_fallback():
    from src.engine.swap_evidence import MONTH, evidence
    days = pd.bdate_range("2026-01-01", periods=40)
    market = pd.Series(np.linspace(100, 110, 40), index=days)
    rising = np.linspace(100, 130, 40)
    prices = pd.DataFrame({"A": rising, "B": rising, "S": rising}, index=days)
    prices.loc[days[5]:, "B"] = np.nan        # B left the list after five sessions
    fallback = pd.DataFrame({"B": rising}, index=days)
    ev = evidence([("A", days[0]), ("B", days[0])], [("S", days[0])], prices, market, fallback)
    assert ev is not None and ev.buys == 2
    assert ev.unmeasured == ()
    # Without the later closes the trade is named, not dropped unnamed.
    gone = evidence([("A", days[0]), ("B", days[0])], [("S", days[0])], prices, market)
    assert gone.buys == 1 and gone.unmeasured == ("B",)
    # A trade still inside its window is waiting, not unmeasured.
    late = evidence([("A", days[0]), ("B", days[-MONTH])], [("S", days[0])], prices, market, fallback)
    assert late.unmeasured == ()


# ── C04-038: the Dashboard's figures ────────────────────────────────────────


def test_book_ytd_keeps_a_month_the_market_file_lacks():
    from src.engine.dashboard_insights import book_month
    days = pd.DatetimeIndex(["2025-12-31", "2026-02-27"])   # the market has no January close
    market = pd.Series([100.0, 105.0], index=days)
    ledger = {"2026-01": {"strategy": 0.10}, "2026-02": {"strategy": 0.10}}
    bm = book_month(ledger, None, market, {}, pd.Timestamp("2026-02-27"), year=2026)
    assert bm.book_ytd == pytest.approx(21.0)


def test_momentum_lag_counts_a_fall_in_the_first_month():
    from src.engine.dashboard_insights import momentum_lag
    months = pd.period_range("2025-01", periods=14, freq="M").astype(str)
    spreads = pd.DataFrame({"month": months, "top": [-20.0] + [0.0] * 13, "nifty500": [0.0] * 14})
    lag = momentum_lag(spreads)
    assert lag.now == pytest.approx(-20.0)
    assert [round(e.depth, 6) for e in lag.episodes] == [-20.0]


# ── C05-025: a month counts once its last session has traded ────────────────


def test_month_is_not_complete_before_its_last_session():
    from src.engine.momentum_health import _complete
    assert not _complete(pd.Timestamp("2026-11-27"))     # Friday; Monday 30 Nov still to trade
    assert _complete(pd.Timestamp("2026-11-30"))
    assert _complete(pd.Timestamp("2026-10-30"))          # Friday; 31 Oct is a Saturday


# ── C02-035: an unreadable classification file is said ──────────────────────


def test_unreadable_classification_file_is_logged(monkeypatch, tmp_path):
    from src.loaders import nse_classification as nc
    said = _capture(monkeypatch, "warning")
    broken = tmp_path / "classification.csv"
    broken.mkdir()                                       # a directory: read_csv raises IsADirectoryError
    assert nc.levels_map(str(broken)) == {}
    assert any("could not be read" in s for s in said)


def test_absent_classification_file_is_not_a_warning(monkeypatch, tmp_path):
    from src.loaders import nse_classification as nc
    warned, noted = _capture(monkeypatch, "warning"), _capture(monkeypatch, "info")
    assert nc.levels_map(str(tmp_path / "none.csv")) == {}
    assert not warned and any("absent" in s for s in noted)
