""""Sell later" as the live rule from the January 2027 book (S329; owner, 25 Dec 2026): a holding is kept above its 200-day
average and to place 90, where it was the 50-day and 40. Dated: the 30 Dec 2026 signal is the first under it, and every
month and every shadow record before or beside it stays as it was."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.engine import exit_watch as xw
from src.engine import track_record as tr
from src.engine.actions import plan_rebalance
from src.engine.backtester import run_backtest

NOV, DEC = pd.Timestamp("2026-11-30"), pd.Timestamp("2026-12-30")


# ── The months and the books it does not touch ────────────────────────────────

def test_the_months_before_keep_their_fingerprint_and_january_gets_its_own():
    got = {m: tr.config_fingerprint_for_month(tr.RECORD_CONFIG, m) for m in ("2026-11", "2026-12", "2027-01", "2027-02")}
    assert got == {"2026-11": "4cc739e503d7", "2026-12": "5970eb248f0e", "2027-01": "1ba3e2db54bd", "2027-02": "8da6b23b8dbe"}       # February's with S390 (buy_after_sale)
    for m in pd.period_range("2026-01", "2026-12", freq="M"):
        assert tr.config_fingerprint_for_month(tr.RECORD_CONFIG, m) == tr.config_fingerprint_for_month(tr.TRACK_RECORD_CONFIG, m)


def test_no_shadow_record_carries_the_dated_rule():
    for key, book in tr.SHADOWS.items():
        assert not {"exit_rule_from", "exit_buffer_n"} & set(book.config), key
    assert "exit_ema_period" not in tr.TRACK_RECORD_CONFIG and tr.TRACK_RECORD_CONFIG["buffer_n"] == 40


def test_live_config_is_the_old_rule_to_december_and_the_new_one_from_january():
    assert tr.live_config("2026-12") == tr.TRACK_RECORD_CONFIG
    jan = tr.live_config(tr.LATER_FROM)
    assert jan == {**tr.TRACK_RECORD_CONFIG, "exit_ema_period": 200, "buffer_n": 90}
    assert jan["ema_period"] == 50 and jan["high_pct"] == 0.80                     # buying is unchanged
    assert tr.live_config_at("2026-12-29") == tr.TRACK_RECORD_CONFIG and tr.live_config_at("2026-12-30 15:30") == jan
    assert (xw.rules_at(NOV), xw.rules_at(DEC)) == (xw.Rules(40, 0.80, 50), xw.Rules(90, 0.80, 200))
    from src.engine import rebalance_calendar as rc
    assert rc.book_month(tr.LATER_SIGNAL) == tr.LATER_FROM                          # the two dates name one book


def test_the_backtest_page_names_the_live_rule_and_the_one_before_it():
    """The names no longer turn on the day: the page itself opens on the live rule since 25 Dec 2026, before its first check."""
    from src.engine import backtest_rules as br
    assert [b.name for b in br.books()][:2] == ["The live rule", "The rule to December 2026"]


def test_the_backtest_says_when_its_run_sells_by_the_old_rule():
    """On every day: the page opens on the live rule, so a run on the old one is always the reader's choice."""
    from src.ui.views import backtest_view as bv
    old = {"exit_ema_period": None, "ema_period": 50, "buffer_n": 40, "high_pct": 0.8, "exit_high_pct": None}
    assert bv.live_rule_note(old) == (                                    # S351 row 21: all three ways
        "This run sells by the rule to December 2026: below the 50D EMA, past rank 40 or more than 20% below its 52-week "
        "high. The live rule, from the January 2027 book, sells below the 200D EMA, past rank 90 or more than 20% below "
        "its 52-week high; “The live rule” in section 10 sets it beside this run.")
    assert bv.live_rule_note({**old, "exit_ema_period": 200, "buffer_n": 90}) == ""   # the live rule itself
    assert bv.live_rule_note({**old, "buffer_n": 60}) == ""                           # the reader's own


def test_the_parity_gates_research_run_sells_as_the_record_does():
    """Check 6 of canonical_parity_check compares it with the ledger, month by month: without the dated rule it failed from
    January's freeze on (rehearsal of 1 Feb 2027, 25 Dec 2026)."""
    from src.engine.backtest_export import research_kwargs
    kw = research_kwargs()
    assert {k: kw[k] for k in ("buffer_n", "exit_buffer_n", "exit_ema_period", "exit_rule_from")} == {
        "buffer_n": 40, "exit_buffer_n": 90, "exit_ema_period": 200, "exit_rule_from": tr.LATER_SIGNAL}


# ── The engine: one run across the date ───────────────────────────────────────

def _market(n: int = 100):
    """`n` stocks that climb at slightly different rates, on weekdays to 26 Feb 2027."""
    days = pd.bdate_range("2025-06-02", "2027-02-26")
    rng = np.random.default_rng(3)
    close = {f"S{i:03d}": 100 * np.exp(np.cumsum(0.0035 - 0.00003 * i + rng.normal(0, 0.006, len(days)))) for i in range(n)}
    return pd.DataFrame(close, index=days)


def _bench(close):
    return pd.Series(1000 * np.exp(0.0002 * np.arange(len(close))), index=close.index)


def _run(close, cfg, key, **kw):
    return run_backtest(key, close, **tr.run_backtest_kwargs(cfg), sector_map={}, _benchmark_close=_bench(close),
                        backtest_months=(pd.Period(close.index[-1], "M") - pd.Period("2026-10", "M")).n, _actions=[], stateful_history=True, history_start=pd.Timestamp("2026-10-01"), **kw)


def _book(res, month):
    """The stocks bought or kept at the fill of `month`'s book."""
    from src.engine.rebalance_calendar import fill_book
    t = res["tradebook"]
    of = pd.to_datetime(t["Period Start"]).map(lambda d: f"{fill_book(d):%Y-%m}")
    return set(t.loc[(of == month) & t["Action"].str.contains("BUY|HOLD"), "Symbol"])


def _dip(close, stock, signal, to_share):
    """`stock` drifts down over the 15 sessions to `signal` to `to_share` of where it was, and stays."""
    out = close.copy()
    i = out.index.get_loc(signal)
    base = out[stock].iloc[i - 15]
    out.iloc[i - 14:i + 1, out.columns.get_loc(stock)] = base * np.linspace(1, to_share, 15)
    out.iloc[i + 1:, out.columns.get_loc(stock)] = base * to_share
    return out


@pytest.mark.parametrize("signal, before, after, kept", [(NOV, "2026-11", "2026-12", False), (DEC, "2026-12", "2027-01", True)])
def test_a_holding_between_the_two_averages_is_sold_on_30_nov_and_kept_on_30_dec(signal, before, after, kept):
    close = _market()
    held = sorted(_book(_run(close, tr.RECORD_CONFIG, "later_plain"), before))
    name = held[0]
    dipped = _dip(close, name, signal, 0.86)
    at = dipped.loc[:signal, name]
    assert at.ewm(span=200).mean().iloc[-1] < at.iloc[-1] < at.ewm(span=50).mean().iloc[-1]   # between the averages
    assert at.iloc[-1] > 0.80 * at.iloc[-250:].max()                                         # and not sold for its high
    res = _run(dipped, tr.RECORD_CONFIG, f"later_dip_{after}")
    assert name in _book(res, before)
    assert (name in _book(res, after)) is kept
    assert (name in _book(_run(dipped, tr.TRACK_RECORD_CONFIG, f"old_dip_{after}"), after)) is False   # the old rule sells both


@pytest.mark.parametrize("signal, before, after, kept", [(NOV, "2026-11", "2026-12", False), (DEC, "2026-12", "2027-01", True)])
def test_a_holding_at_place_41_to_90_is_sold_on_30_nov_and_kept_on_30_dec(signal, before, after, kept):
    """Sixty stocks outside the book jump by half in the three weeks before the signal: holdings that pass every filter are
    pushed past place 40, and none past 90."""
    close = _market()
    held = _book(_run(close, tr.RECORD_CONFIG, "later_plain"), before)
    i = close.index.get_loc(signal)
    rise = pd.Series(1.0, index=close.index)
    rise.iloc[i - 14:i + 1], rise.iloc[i + 1:] = np.linspace(1, 1.5, 15), 1.5
    pushed = close.copy()
    others = [s for s in close.columns if s not in held][:60]
    pushed[others] = close[others].mul(rise, axis=0)
    res, old = _run(pushed, tr.RECORD_CONFIG, f"later_push_{after}"), _run(pushed, tr.TRACK_RECORD_CONFIG, f"old_push_{after}")
    assert _book(res, before) == held
    dropped = held - _book(old, after)
    closed = old["closed_trades"]
    why = closed[pd.to_datetime(closed["Exit Signal Date"], errors="coerce") == signal].set_index("Symbol")["Reason for Exit"]
    assert len(dropped) >= 4 and set(why.index) == dropped and why.str.contains("Buffer 40").all()
    assert dropped & _book(res, after) == (dropped if kept else set())


def test_above_the_buying_average_the_reason_for_a_sale_is_the_high_not_the_200_day_average():
    """Near its high this stock would be kept, whatever its 200-day average, so that average did not sell it: Actions said
    "more than 20% below its 52-week high" and the trade record "Trend Breakdown (< 200 EMA)" (review of 25 Dec 2026)."""
    close = _market()
    name = sorted(_book(_run(close, tr.RECORD_CONFIG, "later_plain"), "2026-12"))[0]
    i = close.index.get_loc(DEC)
    base, col = close[name].iloc[i - 18], close.columns.get_loc(name)
    close.iloc[i - 17:i - 2, col], close.iloc[i - 2:, col] = base * 0.25, base * 0.63
    at = close.loc[:DEC, name]
    assert at.ewm(span=50).mean().iloc[-1] < at.iloc[-1] < at.ewm(span=200).mean().iloc[-1]
    res = _run(close, tr.RECORD_CONFIG, "later_reason")
    sale = res["closed_trades"].set_index("Symbol").loc[[name]]
    sale = sale[pd.to_datetime(sale["Exit Signal Date"], errors="coerce") == DEC].iloc[0]
    assert sale["Reason for Exit"] == "Failed 52W High Filter (< 80%)"
    assert res["sale_rules"][name, sale["Exit Date"]] == ("high",)
    # The same sale while its fill is still to come: the pending fill's own list says the same.
    ahead = _run(close.loc[:"2026-12-31"], tr.RECORD_CONFIG, "later_reason_pending")["month_changes"]
    assert ahead.set_index("Symbol").loc[name, "Reason"] == "Failed 52W High Filter (< 80%)"


def test_a_run_that_ends_before_the_date_is_the_old_rules_run_to_the_paisa():
    close = _market().loc[:"2026-12-24"]
    a, b = _run(close, tr.RECORD_CONFIG, "later_short"), _run(close, tr.TRACK_RECORD_CONFIG, "old_short")
    pd.testing.assert_series_equal(pd.Series(a["equity_curve"]), pd.Series(b["equity_curve"]))
    pd.testing.assert_frame_equal(a["closed_trades"], b["closed_trades"])


def test_from_the_date_on_the_record_trades_as_the_sell_later_shadow_does():
    """Started at the change, the dated rule and the shadow that had it from the first day are one book."""
    dated = {**tr.RECORD_CONFIG, "exit_rule_from": "2025-01-01"}
    a = _run(_market(), dated, "later_all")
    b = _run(_market(), tr.SHADOWS["loose_exit"].config, "shadow_all")
    pd.testing.assert_series_equal(pd.Series(a["equity_curve"]), pd.Series(b["equity_curve"]))


# ── What the pages plan and watch with ────────────────────────────────────────

def _ranking(n=100):
    """Best first. S005 is below its 50-day and above its 200-day average; S006 below both."""
    df = pd.DataFrame({"Symbol": [f"S{i:03d}" for i in range(n)], "Rank": range(1, n + 1), "CMP": 100.0, "Industry": [f"I{i}" for i in range(n)],
                       "Above 50 EMA": True, "% 50 EMA": 10.0, "Above 200 EMA": True, "% 200 EMA": 20.0, "Near 52W High": True, "% High": -2.0})
    df.loc[5, ["Above 50 EMA", "% 50 EMA", "% 200 EMA"]] = [False, -4.0, 2.0]
    df.loc[6, ["Above 50 EMA", "% 50 EMA", "Above 200 EMA", "% 200 EMA"]] = [False, -9.0, False, -3.0]
    return df


def test_the_plan_keeps_what_the_record_keeps_under_each_rule():
    df, held = _ranking(), ["S005", "S006", "S060", "S095", "S001"]
    old = plan_rebalance(df, held, top_n=20, buffer_n=40)
    assert set(old.sells) == {"S005", "S006", "S060", "S095"} and old.holds == ["S001"]
    new = plan_rebalance(df, held, top_n=20, buffer_n=90, exit_ema=200)
    assert set(new.sells) == {"S006", "S095"} and set(new.holds) == {"S005", "S060", "S001"}
    assert "S005" not in new.buys and len(new.holds + new.buys) == 20


def test_a_stock_that_can_only_be_kept_is_never_bought_or_next_in_line():
    plan = plan_rebalance(_ranking(12), [], top_n=5, buffer_n=9, exit_ema=200, stock_cap=1, sector_cap=1)
    assert not {"S005", "S006"} & {*plan.buys, *plan.next_in_line}


def test_the_watch_reads_the_rule_of_its_check():
    df = _ranking()
    old = xw.assess(df, ["S005", "S060"], xw.rules_at(NOV)).set_index("Symbol")
    assert old.loc["S005", "status"] == xw.SELL and "4.0% below its 50D EMA" in old.loc["S005", "why"]
    assert old.loc["S060", "status"] == xw.SELL and "past the top 40" in old.loc["S060", "why"]
    new = xw.assess(df, ["S005", "S060"], xw.rules_at(DEC)).set_index("Symbol")
    assert new.loc["S005", "status"] == xw.WATCH and "before it reaches its 200D EMA" in new.loc["S005", "why"]
    assert new.loc["S060", "status"] == xw.CLEAR and new.loc["S060", "Rank room"] == 30      # 60th: S005 counts, S006 does not
    assert new.loc["S005", "EMA %"] == 2.0 and new.loc["S005", "vs 50 EMA %"] == -4.0
    assert xw.nearest_rule(new.loc["S005"], xw.rules_at(DEC)).startswith("200D EMA")


def test_a_holding_above_its_50_day_and_below_its_200_day_average_is_kept_by_the_plan_and_the_watch():
    """It still passes the buying rule, so the record keeps it; the page said "sell" beside a plan that held it (rehearsal, 25 Dec 2026)."""
    df = _ranking()
    df.loc[7, ["Above 200 EMA", "% 200 EMA"]] = [False, -13.7]
    plan = plan_rebalance(df, ["S007"], top_n=20, buffer_n=90, exit_ema=200)
    row = xw.assess(df, ["S007"], xw.rules_at(DEC)).set_index("Symbol").loc["S007"]
    assert plan.holds == ["S007"] and not plan.sells and row["status"] == xw.CLEAR and row["EMA %"] == 10.0
    assert row["EMA line"] == "50D EMA" and "200D" not in xw.nearest_rule(row, xw.rules_at(DEC))
    df.loc[7, ["Above 50 EMA", "% 50 EMA"]] = [False, -1.0]          # below both: sold by both
    assert plan_rebalance(df, ["S007"], top_n=20, buffer_n=90, exit_ema=200).sells == ["S007"]
    assert "13.7% below its 200D EMA" in xw.assess(df, ["S007"], xw.rules_at(DEC)).set_index("Symbol").loc["S007", "why"]


def test_a_holding_takes_its_place_in_the_count_only_where_it_is_held():
    df, rules = _ranking(), xw.rules_at(DEC)
    assert "S005" not in xw.qualified_ranks(df).index
    q = xw.qualified_ranks(df, held=["S005", "S006"], rules=rules)
    assert q["S005"] == 6 and "S006" not in q.index and q["S007"] == 7
    pd.testing.assert_series_equal(xw.qualified_ranks(df, held=["S005"], rules=xw.rules_at(NOV)), xw.qualified_ranks(df))


def test_the_200_day_columns_are_the_records_average():
    close = _market(8)
    close.iloc[-1, 0] = np.nan                                   # no close on the last session: the average carries on
    close.iloc[:-20, 1] = np.nan                                 # 20 closes: too few for an average
    rank = pd.DataFrame({"Symbol": list(close.columns), "CMP": close.ffill().iloc[-1].to_numpy()})
    got = xw.with_exit_average(rank, close)
    want = close.ewm(span=200, min_periods=30).mean().iloc[-1]
    assert np.allclose(got["% 200 EMA"], (rank["CMP"].to_numpy() / want.to_numpy() - 1) * 100, equal_nan=True)
    assert list(got["Above 200 EMA"]) == list(rank["CMP"].to_numpy() > want.to_numpy())
    assert xw.with_exit_average(got, close) is got
    assert list(rank.columns) == ["Symbol", "CMP"]


def test_a_session_none_of_the_ranked_stocks_has_a_close_on_ages_the_average_as_in_the_record():
    """The record's frame keeps such sessions (Screener's older closes are weekly, each stock on its own days), so the page's
    average must too: left out, the 1000's differed by up to 1.35 points from its record's (rehearsal, 25 Dec 2026)."""
    close = _market(4)
    close.iloc[-120:-60:2] = np.nan
    rank = pd.DataFrame({"Symbol": list(close.columns), "CMP": close.iloc[-1].to_numpy()})
    want = close.ewm(span=200, min_periods=30).mean().iloc[-1]
    assert np.allclose(xw.with_exit_average(rank, close)["% 200 EMA"], (rank["CMP"].to_numpy() / want.to_numpy() - 1) * 100)


def test_the_pages_average_is_read_on_the_closes_the_live_record_is_struck_on(monkeypatch):
    from src.engine import model_record as mr
    app_frame = _market(3).loc[:"2026-12-30"]
    record = pd.concat([app_frame * 1.01, app_frame.iloc[[-1]].set_axis([pd.Timestamp("2026-12-31")])])   # NSE's file a session ahead
    monkeypatch.setattr(mr, "membership_for", lambda system: None)
    monkeypatch.setattr(mr.nse_prices, "basis_frame", lambda other, history, months: (record, {}))
    for system in ("750", mr.SYSTEM_1000, mr.SYSTEM_NANO):
        assert mr.average_closes(app_frame, system).equals(app_frame * 1.01), system          # to the ranking's own session

    def broken(*a, **k):
        raise OSError("no file")
    monkeypatch.setattr(mr.nse_prices, "basis_frame", broken)
    assert mr.average_closes(app_frame, "750") is app_frame                      # every page passes here: it never stops one


def test_the_average_stops_at_the_rankings_session_when_the_closes_run_ahead():
    """The newest day is held back while it is being published: a close the ranking does not have must not move the average
    its price is set against (app.py)."""
    from pathlib import Path
    days = pd.bdate_range("2025-10-01", periods=260)
    px = pd.DataFrame({"A": np.r_[np.full(258, 100.0), 100.05, 130.0]}, index=days)
    ranked = pd.DataFrame({"Symbol": ["A"], "CMP": [100.05]})
    assert bool(xw.with_exit_average(ranked, px.iloc[:-1])["Above 200 EMA"].iloc[0])
    assert not bool(xw.with_exit_average(ranked, px)["Above 200 EMA"].iloc[0])          # a session too far reads the other way
    app = (Path(__file__).resolve().parents[1] / "app.py").read_text(encoding="utf-8")
    assert "to_session(average_closes(deep_adj_close, system), session_of(adj_close))" in app


def test_a_ranking_without_the_column_stops_rather_than_selling_the_book():
    with pytest.raises(KeyError, match="with_exit_average"):
        xw.assess(_ranking().drop(columns=["Above 200 EMA"]), ["S001"], xw.rules_at(DEC))


def test_the_backtests_what_was_tested_names_all_three_ways_of_selling():
    """S351 row 21: the sale at more than 20% below the one-year high was named only when set apart."""
    from src.ui.views import backtest_view as bv
    s = {**bv.bp.DEFAULT_CONFIG, "ath_pct": None, "exit_ath_pct": None, "exit_high_pct": None, "rule": "live",
         "ath_min_years": 0.0, "score_skip": 0, "score_method": "sharpe", "no_buy_index": None, "cost_bps": 30.0, "stock_cap": None,
         "sector_cap": None, "weights": [0.2] * 5}
    h = {"name": "Nifty 500", "start": pd.Timestamp("2010-02-01"), "end": pd.Timestamp("2026-10-30"), "floor": 0,
         "close": pd.DataFrame(index=pd.DatetimeIndex(["2008-01-01"]))}
    items = bv.tested_items(s, h)
    assert {"keep to rank 90", "sell below its 200D EMA", "sell beyond 20% below its 52-week high"} <= set(items)
    assert "sell beyond 10% below its 52-week high" in bv.tested_items({**s, "exit_high_pct": 0.9}, h)
