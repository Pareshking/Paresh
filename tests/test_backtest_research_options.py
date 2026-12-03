"""Backtest-page research options (owner, 9 Oct 2026).

Score each window by Sharpe (the live system) or by its plain return; an
optional all-time-high gate beside the 52-week-high one; EMA period and
52-week distance from the page. The defaults must remain the live system to
the last trade (checked on the real 2010 history before merge: equity curve
and all 5,800 trades identical).
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.engine.backtester import _exit_reason, run_backtest
from src.engine.calendar_momentum import anchor_frame, period_sharpe_at

_RUN = run_backtest
while hasattr(_RUN, "__wrapped__"):
    _RUN = _RUN.__wrapped__


def _prices(n_days=700, n=40, seed=5):
    idx = pd.bdate_range("2022-01-03", periods=n_days)
    rng = np.random.default_rng(seed)
    drift = rng.normal(0.0004, 0.0006, n)
    vol = rng.uniform(0.008, 0.03, n)
    lr = rng.normal(drift, vol, (n_days, n))
    return pd.DataFrame(100 * np.exp(np.cumsum(lr, axis=0)), index=idx,
                        columns=[f"S{i:02d}" for i in range(n)])


def test_plain_return_is_the_same_window_without_the_volatility_division():
    prices = _prices()
    lr = np.log(prices / prices.shift(1))
    end = len(prices) - 30
    sharpe, s0 = period_sharpe_at(prices, lr, end, 6, prices_anchor=anchor_frame(prices))
    plain, s1 = period_sharpe_at(prices, lr, end, 6, prices_anchor=anchor_frame(prices), metric="return")
    assert s0 == s1
    expected = np.log(prices.iloc[end] / prices.iloc[s0])
    pd.testing.assert_series_equal(plain, expected, check_names=False)
    window = lr.iloc[s0 + 1 : end + 1]
    vol = window.std(ddof=0) * np.sqrt(window.notna().sum())
    pd.testing.assert_series_equal(sharpe, plain / vol, check_names=False)


def test_an_unknown_metric_is_refused():
    prices = _prices()
    with pytest.raises(ValueError):
        period_sharpe_at(prices, np.log(prices / prices.shift(1)), 400, 3, metric="sortino")


def _bt(**kw):
    return _RUN("t", _prices(), backtest_months=12, stateful_history=True, **kw)


def test_the_defaults_are_the_live_system():
    base = _bt()
    explicit = _bt(score_method="sharpe", ath_pct=None, ema_period=50, high_pct=0.80)
    pd.testing.assert_series_equal(base["equity_curve"], explicit["equity_curve"])
    pd.testing.assert_frame_equal(base["tradebook"], explicit["tradebook"])


def test_each_option_reaches_the_simulation():
    base = _bt()["equity_curve"]
    for kw in ({"score_method": "return"}, {"ath_pct": 0.97, "ath_min_years": 0},
               {"ema_period": 10}, {"high_pct": 0.97}):
        assert not _bt(**kw)["equity_curve"].equals(base), kw


@pytest.mark.parametrize("kw", [{"score_method": "momentum"}, {"ath_pct": 0.0}, {"ath_pct": 1.5}])
def test_invalid_options_are_refused(kw):
    with pytest.raises(ValueError):
        _bt(**kw)


def test_a_sale_on_the_ath_gate_says_so():
    s = pd.Series({"AAA": True})
    reason = _exit_reason("AAA", pd.Series(dtype=float), s, s, 50, 0.8, 30,
                          near_ath=pd.Series({"AAA": False}), ath_pct=0.8)
    assert reason == "Failed ATH Filter (< 80% of all-time high)"


# ── The page ─────────────────────────────────────────────────────────────────

VIEW = Path(__file__).resolve().parents[1] / "src" / "ui" / "views" / "backtest_view.py"
FORM_PROBE = Path(__file__).with_name("_backtest_form_probe_app.py")

SETTING_KEYS = ("bt_top_n", "bt_keep_rank", "bt_rebal_days", "bt_weight_scheme", "bt_cost", "bt_ema_period",
                "bt_exit_ema", "bt_52w_off", "bt_exit_52w", "bt_ath_off", "bt_exit_ath", "bt_score",
                "btw_1", "btw_2", "btw_3", "btw_4", "btw_5", "bt_hist_index", "bt_hist_months", "bt_hist_floor",
                "bt_rebalance_rule", "bt_hold_cap", "bt_ath_years", "bt_score_skip")


def _view():
    return VIEW.read_text(encoding="utf-8")


def _form(session: dict | None = None):
    """The settings form rendered alone in AppTest (S264 T01-014: the checks read the widgets, not the source)."""
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(FORM_PROBE), default_timeout=60)
    for k, v in (session or {}).items():
        at.session_state[k] = v
    at.run()
    assert not at.exception, at.exception
    return at


def _form_ids(at) -> dict:
    """Each input widget's key and the form it sits in ("" = outside every form)."""
    return {w.key: w.proto.form_id for kind in ("number_input", "selectbox", "select_slider", "slider", "radio")
            for w in getattr(at, kind)}


def test_every_setting_sits_inside_the_apply_form():
    ids = _form_ids(_form())
    for key in SETTING_KEYS:
        assert ids.get(key) == "bt_settings", key
    assert set(ids.values()) == {"bt_settings"}, "a setting outside the form reruns on every change"
    src = _view()
    page = src[src.index("def render_backtest_view("):]
    assert "st.popover(" not in page, "a setting outside the form reruns on every change"



def test_no_in_sample_recommendation_and_the_defaults_stay():
    """Owner, 12 Oct 2026: the defaults stay the record's. Owner, 21 Nov 2026 (Backtest
    decision F): the sweep's "Recommendation" caption is gone; the shadow book is named."""
    src = _view()
    form = src[src.index('with st.form("bt_settings"'):src.index("st.form_submit_button(")]
    assert "Recommendation: 30 holdings" not in src
    assert "shadow book" in form and "flatters the result" in form
    flat = " ".join(form.split())
    # The form opens on Configuration's Buy and sell rules (owner, 29 Nov 2026), whose defaults are the live rules.
    for default in ('value=r["cfg_r_top_n"], step=1, key="bt_top_n"', 'value=r["cfg_r_keep"], step=1, key="bt_keep_rank"',
                    'value=r["cfg_r_ema"], step=1, key="bt_ema_period"',
                    'value=float(r["cfg_r_52w"]), step=0.5, key="bt_52w_off"', 'value=r["cfg_r_skip"], step=1'):
        assert default in flat, default
    assert "r = rule_settings.rules()" in form or "r = rule_settings.rules()" in _view()


# Settings with a distinct value each, so a keyword wired to the wrong setting shows.
_SETTINGS = dict(top_n=23, rebal_freq=17, weight_method="Inverse Volatility", weights=(0.1, 0.2, 0.3, 0.25, 0.15),
                 cost_bps=12.0, buffer_n=77, ema_period=33, high_pct=0.71, score_method="return", ath_pct=0.66,
                 ath_min_years=2.5, exit_ema_period=44, exit_high_pct=0.61, exit_ath_pct=0.55, score_skip=5,
                 rule="live", hold_cap=0.20)
_TO_ENGINE = dict(top_n="top_n", rebal_freq="rebal_freq", weight_method="weight_method", config_weights="weights",
                  cost_bps="cost_bps", buffer_n="buffer_n", ema_period="ema_period", high_pct="high_pct",
                  score_method="score_method", ath_pct="ath_pct", ath_min_years="ath_min_years",
                  exit_ema_period="exit_ema_period", exit_high_pct="exit_high_pct", exit_ath_pct="exit_ath_pct",
                  score_skip="score_skip", hold_cap="hold_cap")


def _page_run_keywords(monkeypatch, settings: dict) -> dict:
    """The keywords the page's own run (backtest_view._run) hands run_backtest, captured."""
    from src.ui.views import backtest_view as bv

    seen: dict = {}
    monkeypatch.setattr(bv, "run_backtest", lambda *a, **k: seen.update(k) or {})
    monkeypatch.setattr(bv.compute_gate, "busy", lambda: False)
    h = {"close": _prices(30, 3), "close_fingerprint": "probe", "traded_value": None, "membership": {},
         "sector_map": {}, "months": None, "start": pd.Period("2022-01", "M"), "floor": 0.0}
    bv._run(settings, h, pd.Series(dtype=float), 0.10, 0.30)
    return seen


def test_the_options_reach_the_backtest(monkeypatch):
    """S264 T01-014: the page's run is called and what reaches run_backtest is read, not the source text."""
    seen = _page_run_keywords(monkeypatch, _SETTINGS)
    for engine_kw, setting in _TO_ENGINE.items():
        assert seen.get(engine_kw) == _SETTINGS[setting], engine_kw


# ── S219-6: the new settings, and the default run unchanged ─────────────────

# The run the page opened on before S219-6: every keyword its run_backtest call passed from the form.
_BEFORE = dict(top_n=20, rebal_freq=21, weight_method="Equal Weight", buffer_n=40, cost_bps=30.0, ema_period=50,
               high_pct=0.8, score_method="sharpe", ath_pct=None, ath_min_years=3.0, exit_ema_period=None,
               exit_high_pct=None, exit_ath_pct=None)


def _form_defaults():
    from src.engine.track_record import TRACK_RECORD_CONFIG as cfg
    return {**_BEFORE, "weights": tuple(cfg["config_weights"]), "rule": "live", "score_skip": 0,
            "hold_cap": cfg["hold_cap"]}


def test_the_new_settings_default_to_the_run_before_them():
    """Skip 0 days and a 15% holding cap are what the page ran before they existed: the keywords are the
    old call's plus score_skip=0, and the result (CAGR, final value, trades) is the same."""
    from src.engine.track_record import TRACK_RECORD_CONFIG as cfg
    from src.ui.views import backtest_view as bv

    s = _form_defaults()
    kw = bv.engine_kwargs(s)
    before = {**_BEFORE, "config_weights": tuple(cfg["config_weights"]), **bv.rebalance_rule_kwargs("live")}
    # S245 (owner, 1 Dec 2026): the page runs the record's fill day throughout.
    assert {k: v for k, v in kw.items() if k not in ("score_skip", "fill_rule_from")} == before
    assert kw["score_skip"] == 0 and kw["fill_rule_from"] == "1990-01"
    old, new = _bt(**before, fill_rule_from="1990-01"), _bt(**kw)
    assert new["stats"]["ann_return"] == old["stats"]["ann_return"]
    assert new["stats"]["total_return"] == old["stats"]["total_return"]
    pd.testing.assert_series_equal(old["equity_curve"], new["equity_curve"])
    pd.testing.assert_frame_equal(old["tradebook"], new["tradebook"])


def test_a_new_setting_changes_the_run_and_the_settings_line():
    from src.ui.views import backtest_view as bv

    s = _form_defaults()
    assert bv.engine_kwargs({**s, "hold_cap": 0.10})["hold_cap"] == 0.10
    assert bv.engine_kwargs({**s, "rule": "monthly", "hold_cap": 0.10}).get("hold_cap") is None
    assert not _bt(**bv.engine_kwargs({**s, "score_skip": 5}))["equity_curve"].equals(_bt(**bv.engine_kwargs(s))["equity_curve"])
    h = {"name": "Nifty 500", "start": pd.Period("2010-01", "M"), "end": pd.Period("2026-10", "M"), "floor": 0.0,
         "close": pd.DataFrame(index=pd.to_datetime(["2008-01-01"]))}
    items = bv.tested_items(s, h)
    assert items[:6] == ["Nifty 500", "Jan 2010 to Oct 2026", "20 holdings", "keep to rank 40",
                         "rebalanced monthly, ranked on the month’s second-last close, bought at its last close",
                         "skip 0 days"]
    assert "six-monthly reset, winners run to 15%" in items
    assert "skip 5 days" in bv.tested_items({**s, "score_skip": 5}, h)


def test_change_the_test_remembers_whether_it_is_open():
    from src.ui.views.backtest_view import OPEN_MIRROR

    src = _view()
    assert 'key="bt_change_open"' in src and "on_change=_remember_open" in src
    # The expander opens as the session left it (rendered, S264 T01-014).
    assert _form().expander[0].proto.expanded is False
    reopened = _form({OPEN_MIRROR: True})
    assert reopened.expander[0].proto.expanded is True
    ids = _form_ids(reopened)
    assert ids["bt_score_skip"] == ids["bt_hold_cap"] == "bt_settings"


# ── Separate rules for keeping a holding ─────────────────────────────────────

def test_keep_rules_equal_to_the_buy_rules_change_nothing():
    base = _bt()
    same = _bt(exit_ema_period=50, exit_high_pct=0.80)
    pd.testing.assert_series_equal(base["equity_curve"], same["equity_curve"])
    pd.testing.assert_frame_equal(base["tradebook"], same["tradebook"])


def test_looser_keep_rules_hold_names_longer():
    base = _bt(high_pct=0.95)
    loose = _bt(high_pct=0.95, exit_high_pct=0.70)
    assert not loose["equity_curve"].equals(base["equity_curve"])

    def count(res, word):
        return int(res["tradebook"]["Action"].str.contains(word).sum())

    # Fewer buys and sells, more holds: names are kept through dips the buy rule rejects.
    assert count(loose, "BUY") < count(base, "BUY")
    assert count(loose, "SELL") < count(base, "SELL")
    assert count(loose, "HOLD") > count(base, "HOLD")


@pytest.mark.parametrize("kw", [{"exit_high_pct": 0.0}, {"exit_ath_pct": 1.2}, {"exit_ema_period": 1}])
def test_invalid_keep_rules_are_refused(kw):
    with pytest.raises(ValueError):
        _bt(**kw)


def test_any_number_of_holdings_and_any_keep_rank():
    """Owner, 9 Oct: e.g. 23 holdings kept while ranked within 77."""
    res = _bt(top_n=23, buffer_n=77)
    assert res is not None and not res["equity_curve"].empty


def test_the_page_passes_the_keep_rules_and_rank_to_the_backtest(monkeypatch):
    seen = _page_run_keywords(monkeypatch, _SETTINGS)
    for key in ("exit_ema_period", "exit_high_pct", "exit_ath_pct", "buffer_n"):
        assert seen.get(key) == _SETTINGS[key], key


# ── The ATH rule waits for enough history on file (owner, 9 Oct 2026) ───────

def test_an_unreachable_minimum_history_is_the_same_as_no_ath_rule():
    """Every fixture stock trades from the file's first day, so with a 30-year
    minimum none of them is ever held to the rule."""
    none = _bt()
    waiting = _bt(ath_pct=0.99, ath_min_years=30)
    pd.testing.assert_series_equal(none["equity_curve"], waiting["equity_curve"])
    pd.testing.assert_frame_equal(none["tradebook"], waiting["tradebook"])


def test_with_no_minimum_the_ath_rule_applies():
    assert not _bt(ath_pct=0.99, ath_min_years=0)["equity_curve"].equals(_bt()["equity_curve"])


def test_which_stocks_the_ath_rule_applies_to():
    from src.engine.backtester import ath_history, ath_trusted

    idx = pd.bdate_range("2008-01-01", "2014-12-31")
    prices = pd.DataFrame(1.0, index=idx, columns=["OLD", "NEW"])
    prices.loc[:"2011-06-30", "NEW"] = np.nan          # lists mid-2011: whole history on file
    hist = ath_history(prices)
    early = ath_trusted(hist, "2010-06-30", 3)
    assert not early["OLD"], "priced from the file's first day: its real peak may be earlier"
    assert ath_trusted(hist, "2011-07-01", 3)["NEW"], "listed inside the file: trusted at once"
    assert ath_trusted(hist, "2011-01-03", 3)["OLD"], "three years on file"
    assert ath_trusted(hist, "2008-01-02", 0)["OLD"], "no minimum"


def test_the_minimum_history_is_validated():
    with pytest.raises(ValueError):
        _bt(ath_pct=0.8, ath_min_years=-1)


def test_the_page_labels_the_ath_with_where_the_history_starts():
    src = _view()
    assert "all-time high: the highest close since" in src
    assert 'key="bt_ath_years"' in src and 'ath_min_years=s["ath_min_years"]' in src


def test_rebalance_rule_defaults_to_the_live_rule():
    """Owner, 11 Nov 2026: the Backtest page must not reset every holding monthly
    by default when the record follows the six-monthly rule (TODO S111)."""
    from src.engine.track_record import TRACK_RECORD_CONFIG
    from src.ui.views.backtest_view import REBALANCE_RULES, rebalance_rule_kwargs

    assert list(REBALANCE_RULES)[0] == "live"
    src = _view()
    body = src[src.index('with st.form("bt_settings"'):src.index("st.form_submit_button(")]
    assert 'key="bt_rebalance_rule"' in body
    assert rebalance_rule_kwargs("live") == {
        "hold_cap": TRACK_RECORD_CONFIG["hold_cap"], "hold_cap_from": None,
        "buy_size": TRACK_RECORD_CONFIG["buy_size"],
        "weight_reset_months": tuple(TRACK_RECORD_CONFIG["weight_reset_months"])}
    assert rebalance_rule_kwargs("monthly") == {}
    assert "**rebalance_rule_kwargs(s[\"rule\"], s.get(\"hold_cap\")))" in src and "**engine_kwargs(s)" in src


# ── score_skip (owner, 20 Nov 2026; TODO S160) ──────────────────────────────

def test_score_skip_zero_is_the_live_system():
    base = _bt()
    explicit = _bt(score_skip=0)
    pd.testing.assert_series_equal(base["equity_curve"], explicit["equity_curve"])
    pd.testing.assert_frame_equal(base["tradebook"], explicit["tradebook"])


def test_score_skip_reaches_the_simulation():
    assert not _bt(score_skip=5)["equity_curve"].equals(_bt()["equity_curve"])


@pytest.mark.parametrize("bad", [-1, 2.5])
def test_score_skip_must_be_a_whole_number_of_sessions(bad):
    with pytest.raises(ValueError):
        _bt(score_skip=bad)


def test_score_skip_moves_only_the_score_not_the_gates(monkeypatch):
    """The composite is read `score_skip` sessions earlier; the signal (gates,
    membership, fill) stays on the rebalance session."""
    import src.engine.backtester as bt

    seen = []
    orig = bt._signal_scores

    def spy(prices, log_ret, idx, *a, on, **k):
        seen.append((idx, prices.index.get_loc(pd.Timestamp(on))))
        return orig(prices, log_ret, idx, *a, on=on, **k)

    monkeypatch.setattr(bt, "_signal_scores", spy)
    _bt(score_skip=5)
    assert seen and all(sig - idx == 5 for idx, sig in seen)


# ── The research gate (S243, 28 Nov 2026): a True/False frame read at the signal date ──

def test_an_all_true_gate_changes_nothing_and_an_unknown_mode_is_refused():
    prices = _prices()
    base = _bt()
    gate = pd.DataFrame(True, index=prices.index, columns=prices.columns)
    for mode in ("both", "entry", "exit"):
        assert _bt(extra_gate=gate, extra_gate_mode=mode)["equity_curve"].equals(base["equity_curve"])
    with pytest.raises(ValueError, match="extra_gate_mode"):
        _bt(extra_gate=gate, extra_gate_mode="sometimes")


def test_the_gate_modes_bind_where_they_say():
    """A gate that fails every name: 'both' empties the book; 'entry' buys nothing new but the first
    book is never formed, so it is cash too; 'exit' lets names be bought and sells them each month."""
    prices = _prices()
    none = pd.DataFrame(False, index=prices.index, columns=prices.columns)
    def held(r):  # an empty book's trade log has no columns at all
        tb = r["tradebook"]
        return int(tb["Action"].str.contains("BUY").sum()) if "Action" in tb else 0
    assert held(_bt(extra_gate=none, extra_gate_mode="both")) == 0
    assert held(_bt(extra_gate=none, extra_gate_mode="entry")) == 0
    assert held(_bt(extra_gate=none, extra_gate_mode="exit")) > 0
