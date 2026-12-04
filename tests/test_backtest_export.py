"""The backtest download: the rules a run followed and every trade it made.

The two files must describe the SAME run, so the trades are checked against the
engine's independent records (the tradebook, the price frame) and the rules
against the settings the run was given. The trades file is the page's own trade
table (portfolio_report.trades_table) under its names (S264 C04-020).
"""

import io
import re
import zipfile

import pandas as pd
import pytest

from src.engine import portfolio_report as pr
from src.engine.backtest_export import (
    COLUMN_NOTES,
    TRADE_COLUMNS,
    RunSpec,
    export_zip,
    rules_table,
    trades_file,
)
from src.engine.backtester import run_backtest
from tests._synthetic import walk

SECTORS = {f"S{i}": ("Banks" if i < 4 else "IT" if i < 8 else "Auto") for i in range(12)}


def _run(tag="exp", **kw):
    px = walk(900, 12, 11, end="2026-08-18")
    args = dict(top_n=4, rebal_freq=21, ema_period=20, high_pct=0.0, stock_cap=0.4,
                sector_cap=0.6, cost_bps=30.0, buffer_n=6, sector_map=SECTORS)
    args.update(kw)
    return px, run_backtest(tag, px, **args)


def _trades(px, res, sectors=SECTORS):
    """The trades file as the page writes it: from the page's trade table (src/ui/views/backtest_view._trades)."""
    return trades_file(pr.trades_table(res["closed_trades"], res["tradebook"], px.index, sectors))


def _spec(res, **kw):
    eq = res["equity_curve"]
    args = dict(mode="Live system", universe="Test index", benchmark="Nifty 500",
                first_fill=eq.index[0], last_session=eq.index[-1], top_n=4, rebal_freq=21,
                buffer_n=6, weight_method="Equal Weight", cost_bps=30.0, stock_cap=0.4,
                sector_cap=0.6, weights=(0.1, 0.3, 0.3, 0.2, 0.1), liquidity_floor_cr=0.0,
                price_basis="synthetic closes", has_industry_map=True, stats=res["stats"],
                ema_period=20, high_pct=0.0, generated="2026-10-08 12:00")
    args.update(kw)
    return RunSpec(**args)


def test_one_row_per_position_in_entry_order_with_the_agreed_columns():
    px, res = _run()
    t = _trades(px, res)
    assert list(t.columns) == TRADE_COLUMNS == ["Trade #", *pr.TRADE_FIELDS, "Mark date"]
    assert len(t) == len(res["closed_trades"])
    assert t["Trade #"].tolist() == list(range(1, len(t) + 1))
    assert t["Entry date"].is_monotonic_increasing
    assert set(t["Status"]) <= {"Closed", "Open"}


def test_prices_dates_and_returns_agree_with_the_price_frame():
    px, res = _run()
    t = _trades(px, res)
    for _, r in t.iterrows():
        entry = px.loc[r["Entry date"], r["Symbol"]]
        assert r["Entry price"] == pytest.approx(entry, abs=1e-3)
        # An open trade's exit price is its mark, as on the page (S264 C04-020; it had a Mark price column).
        end_date = r["Mark date"] if r["Status"] == "Open" else r["Exit date"]
        end_price = r["Exit price"]
        assert end_price == pytest.approx(px.loc[end_date, r["Symbol"]], abs=1e-3)
        assert r["Return %"] == pytest.approx((end_price / entry - 1) * 100, abs=0.011)
        assert r["Days held"] == (pd.Timestamp(end_date) - pd.Timestamp(r["Entry date"])).days


def test_the_fill_is_the_session_after_the_signal_and_open_trades_have_no_exit():
    px, res = _run()
    t = _trades(px, res)
    sessions = list(px.index.strftime("%Y-%m-%d"))
    for _, r in t.iterrows():
        assert sessions.index(r["Entry date"]) == sessions.index(r["Entry signal date"]) + 1
        if r["Status"] == "Closed":
            assert sessions.index(r["Exit date"]) == sessions.index(r["Exit signal date"]) + 1
            assert r["Mark date"] == ""
        else:
            # The exit price holds the mark, as on the page (S264 C04-020); no exit date or exit signal.
            assert r["Exit date"] == "" and r["Exit signal date"] == "" and r["Mark date"] != ""
            assert pd.notna(r["Exit price"])
    assert (t["Status"] == "Open").any() and (t["Status"] == "Closed").any()


def test_entry_rank_and_weight_match_the_tradebook_the_engine_kept_separately():
    px, res = _run()
    t = _trades(px, res)
    buys = res["tradebook"][res["tradebook"]["Action"].str.contains("BUY")]
    assert len(buys) == len(t)
    for _, r in t.iterrows():
        b = buys[(buys["Symbol"] == r["Symbol"])
                 & (buys["Period Start"].dt.strftime("%Y-%m-%d") == r["Entry date"])]
        assert len(b) == 1
        rank = int(re.search(r"Rank #(\d+)", b.iloc[0]["Reason / Signal"]).group(1))
        assert int(r["Entry rank"]) == rank
        assert r["Entry weight %"] == pytest.approx(b.iloc[0]["Weight %"], abs=1e-3)
    assert set(t["Industry"]) <= set(SECTORS.values())


def test_every_exit_reason_is_one_the_rules_file_explains():
    px, res = _run(high_pct=0.8, ema_period=20)
    t = _trades(px, res)
    rules = rules_table(_spec(res, high_pct=0.8), t)
    explained = [r.split(": ", 1)[1] for r in rules.loc[rules.Section == "Exit rules", "Item"]
                 if r.startswith("Reason: ")]
    reasons = t.loc[t.Status == "Closed", "Exit rule"]
    assert len(reasons)
    for text in reasons:
        assert any(text.startswith(k) for k in explained), (text, explained)
    # an exit reason the engine gains tomorrow must be added to the rules file
    open_reason = t.loc[t.Status == "Open", "Exit rule"].iloc[0]
    assert open_reason == "Still held"        # the page's words (S264 C04-020); it read "Still held at window close"


def test_rules_state_the_settings_the_run_was_given_not_defaults():
    px, res = _run()
    t = _trades(px, res)
    r = rules_table(_spec(res, top_n=4, buffer_n=6, cost_bps=30.0, ema_period=20, high_pct=0.0), t)
    flat = {(a, b): c for a, b, c, _ in r.itertuples(index=False)}
    assert flat[("Entry rules", "2. Trend filter")] == "Close above its 20-session EMA"
    assert "0%" in flat[("Entry rules", "3. 52-week-high filter")]
    assert flat[("Entry rules", "6. Select")] == "Top 4 by rank"
    assert flat[("Entry rules", "Buffer zone")].startswith("Top 6")
    assert flat[("Costs", "Trading cost")] == "30 bps a round trip, on one-way turnover"
    assert flat[("Run", "Trades in trades file")] == str(len(t))
    assert flat[("Run", "First fill date")] == t["Entry date"].min()
    assert "1M 10%" in r.loc[r.Item == "5. Rank", "Note"].iloc[0]


def test_membership_is_described_as_the_run_actually_used_it():
    px, res = _run()
    t = _trades(px, res)
    for pit, cur, expect in ((12, 0, "point in time"), (5, 7, "where on record"), (0, 12, "today's list")):
        spec = _spec(res, stats={**res["stats"], "pit_periods": pit, "current_universe_periods": cur})
        rule = rules_table(spec, t)
        value = rule.loc[rule.Item == "1. In the index on T", "Value"].iloc[0]
        assert expect in value, (pit, cur, value)


def test_a_run_with_no_industry_map_and_a_liquidity_floor_says_so():
    px, res = _run(sector_map=None)
    t = _trades(px, res, None)
    r = rules_table(_spec(res, has_industry_map=False, liquidity_floor_cr=5.0), t)
    items = r["Item"].tolist()
    assert "Industry cap on names" not in items
    assert r.loc[r.Item == "Industry cap", "Value"].iloc[0] == "Not applied"
    assert "Rs 5 Cr" in r.loc[r.Item == "4. Liquidity floor", "Value"].iloc[0]


def test_the_zip_holds_two_csv_files_that_read_back_in_excel_encoding():
    px, res = _run()
    t = _trades(px, res)
    r = rules_table(_spec(res), t)
    z = zipfile.ZipFile(io.BytesIO(export_zip(r, t)))
    assert sorted(z.namelist()) == ["backtest_rules.csv", "backtest_trades.csv"]
    raw = z.read("backtest_trades.csv")
    assert raw.startswith(b"\xef\xbb\xbf")
    back = pd.read_csv(io.BytesIO(raw), encoding="utf-8-sig")
    assert list(back.columns) == TRADE_COLUMNS and len(back) == len(t)
    rules_back = pd.read_csv(io.BytesIO(z.read("backtest_rules.csv")), encoding="utf-8-sig")
    assert list(rules_back.columns) == ["Section", "Item", "Value", "Note"]
    documented = rules_back.loc[rules_back.Section == "Columns in the trades file", "Item"].tolist()
    assert documented == TRADE_COLUMNS == list(COLUMN_NOTES)


def test_no_trades_still_gives_the_rules_and_an_empty_trades_file():
    _px, res = _run()
    empty = trades_file(pr.trades_table(pd.DataFrame(), None, pd.DatetimeIndex([])))
    assert list(empty.columns) == TRADE_COLUMNS and empty.empty
    assert list(trades_file(None).columns) == TRADE_COLUMNS
    r = rules_table(_spec(res), empty)
    assert r.loc[r.Item == "Trades in trades file", "Value"].iloc[0] == "0"
    z = zipfile.ZipFile(io.BytesIO(export_zip(r, empty)))
    assert len(pd.read_csv(io.BytesIO(z.read("backtest_trades.csv")), encoding="utf-8-sig")) == 0


def test_rules_follow_the_keep_rules_ath_rule_and_score_the_run_was_given():
    # The settings form takes keep rules, an ATH rule and the score since this
    # export was written; the rules file must describe those, not the defaults.
    px, res = _run()
    spec = _spec(res, ema_period=50, high_pct=0.8, ath_pct=0.9, ath_min_years=5.0,
                 exit_ema_period=100, exit_high_pct=0.7, score_method="return")
    r = rules_table(spec, _trades(px, res))
    text = {(a, b): c + " " + d for a, b, c, d in r[["Section", "Item", "Value", "Note"]].itertuples(index=False)}
    assert "50-session EMA" in text[("Entry rules", "2. Trend filter")]
    assert "100-session EMA" in text[("Exit rules", "Reason: Trend Breakdown")]
    assert "70%" in text[("Exit rules", "Reason: Failed 52W High Filter")]
    assert "90%" in text[("Entry rules", "All-time-high filter")] and "5 years" in text[("Entry rules", "All-time-high filter")]
    assert "90%" in text[("Exit rules", "Reason: Failed ATH Filter")]
    assert "plain returns" in text[("Entry rules", "5. Rank")]


def test_without_keep_rules_the_exit_rules_repeat_the_buy_rules():
    px, res = _run()
    r = rules_table(_spec(res, ema_period=50, high_pct=0.8), _trades(px, res))
    items = dict(zip(r["Item"], r["Value"]))
    assert "50-session EMA" in items["Reason: Trend Breakdown"]
    assert "80%" in items["Reason: Failed 52W High Filter"]
    assert "All-time-high filter" not in items and "Reason: Failed ATH Filter" not in items
    assert "Sharpe" in r.set_index("Item").loc["5. Rank", "Note"]
