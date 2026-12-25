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
from tests._synthetic import mixed_walk

_RUN = run_backtest
while hasattr(_RUN, "__wrapped__"):
    _RUN = _RUN.__wrapped__


def test_plain_return_is_the_same_window_without_the_volatility_division():
    prices = mixed_walk()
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
    prices = mixed_walk()
    with pytest.raises(ValueError):
        period_sharpe_at(prices, np.log(prices / prices.shift(1)), 400, 3, metric="sortino")


def _bt(**kw):
    return _RUN("t", mixed_walk(), backtest_months=12, stateful_history=True, **kw)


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
PAGE_PROBE = Path(__file__).with_name("_backtest_page_probe_app.py")

SETTING_KEYS = ("bt_top_n", "bt_keep_rank", "bt_rebal_days", "bt_weight_scheme", "bt_cost", "bt_ema_period",
                "bt_exit_ema", "bt_52w_off", "bt_exit_52w", "bt_ath_off", "bt_exit_ath", "bt_score",
                "btw_1", "btw_2", "btw_3", "btw_4", "btw_5", "bt_hist_index", "bt_hist_months", "bt_hist_floor",
                "bt_rebalance_rule", "bt_hold_cap", "bt_ath_years", "bt_score_skip", "bt_no_buy")
# Every kind of input AppTest reads; a button is not a setting.
_INPUT_KINDS = ("number_input", "selectbox", "select_slider", "slider", "radio", "checkbox", "toggle", "text_input",
                "text_area", "multiselect", "date_input", "time_input", "datetime_input", "color_picker",
                "button_group", "file_uploader")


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


def _page():
    """The whole Backtest page drawing a canned run in AppTest (tests/_backtest_page_probe_app.py)."""
    from streamlit.testing.v1 import AppTest

    from src.ui.views import backtest_view as bv
    bv._derived.clear()
    at = AppTest.from_file(str(PAGE_PROBE), default_timeout=120)
    at.run()
    assert not at.exception, at.exception
    return at


def _apply(at, **values):
    """Set form widgets by key and press Apply, as a reader does; returns the settings the form gave."""
    for key, value in values.items():
        next(w for kind in _INPUT_KINDS for w in getattr(at, kind) if w.key == key).set_value(value)
    at.button(key="FormSubmitter:bt_settings-Apply").click().run()
    assert not at.exception, at.exception
    return at.session_state["_probe_settings"]


def _form_ids(at) -> dict:
    """Each input widget's key and the form it sits in ("" = outside every form)."""
    return {w.key: w.proto.form_id for kind in _INPUT_KINDS for w in getattr(at, kind)}


def test_every_setting_sits_inside_the_apply_form():
    """Read on the whole page as it draws a run (S264 T01-014): an input anywhere on it outside the
    form (in a popover, in the sidebar, under the figures) reruns the page on every change. One stands outside: the
    rule to compare with (S329), which changes no setting of the run and reruns its own section only."""
    from src.ui.views import backtest_rules_view
    ids = _form_ids(_page())
    for key in SETTING_KEYS:
        assert ids.get(key) == "bt_settings", key
    assert ids.pop("bt_compare") == ""
    assert "@st.fragment\ndef compare(" in Path(backtest_rules_view.__file__).read_text(encoding="utf-8")
    assert set(ids.values()) == {"bt_settings"}, {k: v for k, v in ids.items() if v != "bt_settings"}


# Configuration's Buy and sell rules (rule_settings) and the form field each opens.
_RULE_FIELDS = {"cfg_r_top_n": "bt_top_n", "cfg_r_keep": "bt_keep_rank", "cfg_r_ema": "bt_ema_period",
                "cfg_r_exit_ema": "bt_exit_ema", "cfg_r_52w": "bt_52w_off", "cfg_r_exit_52w": "bt_exit_52w",
                "cfg_r_ath": "bt_ath_off", "cfg_r_exit_ath": "bt_exit_ath", "cfg_r_ath_years": "bt_ath_years",
                "cfg_r_score": "bt_score", "cfg_r_skip": "bt_score_skip", "cfg_r_no_buy": "bt_no_buy"}
# A distinct value for each, none of them the live rule's, so a field opened on the wrong rule shows.
_SET_RULES = {"cfg_r_top_n": 23, "cfg_r_keep": 77, "cfg_r_ema": 33, "cfg_r_exit_ema": 44, "cfg_r_52w": 12.5,
              "cfg_r_exit_52w": 31.0, "cfg_r_ath": 7.5, "cfg_r_exit_ath": 9.5, "cfg_r_ath_years": 4.5,
              "cfg_r_score": "return", "cfg_r_skip": 5, "cfg_r_no_buy": "nifty_100"}


def _rule_fields(at) -> dict:
    kinds = {"bt_score": at.radio, "bt_no_buy": at.selectbox}
    return {cfg: kinds.get(key, at.number_input)(key=key).value
            for cfg, key in _RULE_FIELDS.items()}


def test_no_in_sample_recommendation_and_the_defaults_stay():
    """Owner, 12 Oct 2026: the defaults stay the record's. Owner, 21 Nov 2026 (Backtest
    decision F): the sweep's "Recommendation" caption is gone; the shadow book is named."""
    from src.ui import rule_settings

    # A ban on the words in any branch of the page, so it reads the whole file (a render shows one branch).
    assert "Recommendation: 30 holdings" not in _view()
    at = _form()
    words = " ".join(c.value for c in at.get("form")[0].caption)
    assert "shadow book" in words and "flatters the result" in words
    assert "Recommendation" not in " ".join(e.value for e in [*at.caption, *at.markdown])
    # The form opens on Configuration's Buy and sell rules (owner, 29 Nov 2026): the live rules when the
    # reader set none, and the reader's own when they did.
    assert _rule_fields(at) == {cfg: rule_settings.live()[cfg] for cfg in _RULE_FIELDS}
    assert _rule_fields(_form(_SET_RULES)) == _SET_RULES


# Settings with a distinct value each, so a keyword wired to the wrong setting shows.
_SETTINGS = dict(top_n=23, rebal_freq=17, weight_method="Inverse Volatility", weights=(0.1, 0.2, 0.3, 0.25, 0.15),
                 cost_bps=12.0, buffer_n=77, ema_period=33, high_pct=0.71, score_method="return", ath_pct=0.66,
                 ath_min_years=2.5, exit_ema_period=44, exit_high_pct=0.61, exit_ath_pct=0.55, score_skip=5,
                 rule="live", hold_cap=0.20, no_buy_index="nifty_100")
_TO_ENGINE = dict(top_n="top_n", rebal_freq="rebal_freq", weight_method="weight_method", config_weights="weights",
                  cost_bps="cost_bps", buffer_n="buffer_n", ema_period="ema_period", high_pct="high_pct",
                  score_method="score_method", ath_pct="ath_pct", ath_min_years="ath_min_years",
                  exit_ema_period="exit_ema_period", exit_high_pct="exit_high_pct", exit_ath_pct="exit_ath_pct",
                  score_skip="score_skip", hold_cap="hold_cap", no_buy_index="no_buy_index")


def _page_run_keywords(monkeypatch, settings: dict) -> dict:
    """The keywords the page's own run (backtest_view._run) hands run_backtest, captured."""
    from src.ui.views import backtest_view as bv

    seen: dict = {}
    monkeypatch.setattr(bv, "run_backtest", lambda *a, **k: seen.update(k) or {})
    monkeypatch.setattr(bv.compute_gate, "busy", lambda: False)
    h = {"close": mixed_walk(30, 3), "close_fingerprint": "probe", "traded_value": None, "membership": {},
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
    # S245 (owner, 1 Dec 2026): the page runs the record's fill day throughout, and since S309 D1 (user, 24 Dec 2026)
    # scores each stock against that date's members only, throughout.
    page = {"fill_rule_from": "1990-01", "members_only_scoring_from": "1990-01"}
    assert {k: v for k, v in kw.items() if k not in ("score_skip", *page)} == before
    assert kw["score_skip"] == 0 and {k: kw[k] for k in page} == page
    old, new = _bt(**before, **page), _bt(**kw)
    np.testing.assert_equal(new["stats"]["ann_return"], old["stats"]["ann_return"])  # NaN under a year
    assert new["stats"]["total_return"] == old["stats"]["total_return"]
    pd.testing.assert_series_equal(old["equity_curve"], new["equity_curve"])
    pd.testing.assert_frame_equal(old["tradebook"], new["tradebook"])


def test_never_buy_from_an_index_reads_its_dated_list_and_says_so(monkeypatch):
    """S329, user 25 Dec 2026: the practice record "Best mix" can be the page's own run. The list goes to the engine with its
    fingerprint in the run's key; without the rule nothing is passed, so the stored default run is untouched."""
    from src.ui.views import backtest_view as bv

    s, keys, lists = _form_defaults(), [], {"n": {"index": "nifty_100", "changes": []}}
    monkeypatch.setattr(bv, "index_history", lambda key: {**lists["n"], "asked": key})
    monkeypatch.setattr(bv.compute_gate, "busy", lambda: False)
    seen: dict = {}
    monkeypatch.setattr(bv, "run_backtest", lambda ph, *a, **k: keys.append(ph) or seen.clear() or seen.update(k) or {})
    h = {"close": mixed_walk(30, 3), "close_fingerprint": "probe", "traded_value": None, "membership": {},
         "sector_map": {}, "months": None, "start": pd.Period("2022-01", "M"), "floor": 0.0}
    bv._run(s, h, pd.Series(dtype=float), 0.10, 0.30)
    assert "no_buy_index" not in seen and "_no_buy_list" not in seen
    on = {**s, "no_buy_index": "nifty_100"}
    bv._run(on, h, pd.Series(dtype=float), 0.10, 0.30)
    assert seen["no_buy_index"] == "nifty_100" and seen["_no_buy_list"]["asked"] == "nifty_100"
    lists["n"] = {"index": "nifty_100", "changes": [{"date": "2026-12-31", "added": ["X"], "removed": []}]}
    bv._run(on, h, pd.Series(dtype=float), 0.10, 0.30)
    assert len(set(keys)) == 3                                              # a changed list is another run
    line = {"name": "Nifty 500", "start": pd.Period("2010-01", "M"), "end": pd.Period("2026-10", "M"), "floor": 0.0,
            "close": pd.DataFrame(index=pd.to_datetime(["2008-01-01"]))}
    assert "nothing bought from the Nifty 100" in bv.tested_items(on, line)
    assert not any("nothing bought" in t for t in bv.tested_items(s, line))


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


def _open_or_shut(at, opened: bool):
    """What the browser sends when the reader opens or shuts "Change the test": AppTest's own run with the
    expander's state added (AppTest 1.67 has no call that clicks an expander, so its on_change would not fire).
    It uses AppTest's private _run and _tree: a Streamlit upgrade that renames them makes this error, not pass."""
    from streamlit.proto.WidgetStates_pb2 import WidgetState

    states = at._tree.get_widget_states()
    states.widgets.append(WidgetState(id=at.expander[0].proto.id, bool_value=opened))
    at._run(states)
    assert not at.exception, at.exception
    return at


def test_change_the_test_remembers_whether_it_is_open():
    from src.ui.views.backtest_view import OPEN_MIRROR

    at = _form()
    assert at.expander[0].label == "Change the test" and at.expander[0].proto.expanded is False
    assert at.expander[0].proto.id.endswith("-bt_change_open")
    # Opening it records the state in the session (on_change) and the run draws it open; shutting it is recorded too.
    _open_or_shut(at, True)
    assert at.session_state[OPEN_MIRROR] is True and at.expander[0].proto.expanded is True
    _open_or_shut(at, False)
    assert at.session_state[OPEN_MIRROR] is False and at.expander[0].proto.expanded is False
    # The expander opens as the session left it (rendered, S264 T01-014).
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


def test_the_page_labels_the_ath_with_where_the_history_starts(monkeypatch):
    """The settings line dates the all-time high from the first close on file, and the form's years field
    reaches the run (S264 T01-014: the label and the run are read, not the source)."""
    from src.ui.views import backtest_view as bv

    h = {"name": "Nifty 500", "start": pd.Period("2010-01", "M"), "end": pd.Period("2026-10", "M"),
         "floor": 0.0, "close": pd.DataFrame(index=pd.to_datetime(["2008-01-01", "2009-06-01"]))}
    items = bv.tested_items({**_form_defaults(), "ath_pct": 0.9, "ath_min_years": 5.5}, h)
    assert "all-time high: the highest close since Jan 2008, applied after 5.5 years on file" in items
    s = _apply(_form(), bt_ath_off=10.0, bt_ath_years=5.5)
    assert s["ath_min_years"] == 5.5 and s["ath_pct"] == pytest.approx(0.9)
    seen = _page_run_keywords(monkeypatch, s)
    assert seen["ath_min_years"] == 5.5 and seen["ath_pct"] == pytest.approx(0.9)


def test_rebalance_rule_defaults_to_the_live_rule(monkeypatch):
    """Owner, 11 Nov 2026: the Backtest page must not reset every holding monthly
    by default when the record follows the six-monthly rule (TODO S111)."""
    from src.engine.track_record import TRACK_RECORD_CONFIG
    from src.ui.views.backtest_view import REBALANCE_RULES, rebalance_rule_kwargs

    assert list(REBALANCE_RULES)[0] == "live"
    assert rebalance_rule_kwargs("live") == {
        "hold_cap": TRACK_RECORD_CONFIG["hold_cap"], "hold_cap_from": None,
        "buy_size": TRACK_RECORD_CONFIG["buy_size"],
        "weight_reset_months": tuple(TRACK_RECORD_CONFIG["weight_reset_months"])}
    assert rebalance_rule_kwargs("monthly") == {}
    # The form opens on the live rule and the page's run is handed its keywords; the monthly reset hands none.
    at = _form()
    assert at.selectbox(key="bt_rebalance_rule").value == "live"
    assert at.session_state["_probe_settings"]["rule"] == "live"
    seen = _page_run_keywords(monkeypatch, at.session_state["_probe_settings"])
    assert {k: seen.get(k) for k in rebalance_rule_kwargs("live")} == rebalance_rule_kwargs("live")
    monthly = _page_run_keywords(monkeypatch, _apply(at, bt_rebalance_rule="monthly"))
    assert not {"buy_size", "weight_reset_months", "hold_cap"} & set(monthly)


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
    prices = mixed_walk()
    base = _bt()
    gate = pd.DataFrame(True, index=prices.index, columns=prices.columns)
    for mode in ("both", "entry", "exit"):
        assert _bt(extra_gate=gate, extra_gate_mode=mode)["equity_curve"].equals(base["equity_curve"])
    with pytest.raises(ValueError, match="extra_gate_mode"):
        _bt(extra_gate=gate, extra_gate_mode="sometimes")


def test_the_gate_modes_bind_where_they_say():
    """A gate that fails every name: 'both' empties the book; 'entry' buys nothing new but the first
    book is never formed, so it is cash too; 'exit' lets names be bought and sells them each month."""
    prices = mixed_walk()
    none = pd.DataFrame(False, index=prices.index, columns=prices.columns)
    def held(r):  # an empty book's trade log has no columns at all
        tb = r["tradebook"]
        return int(tb["Action"].str.contains("BUY").sum()) if "Action" in tb else 0
    assert held(_bt(extra_gate=none, extra_gate_mode="both")) == 0
    assert held(_bt(extra_gate=none, extra_gate_mode="entry")) == 0
    assert held(_bt(extra_gate=none, extra_gate_mode="exit")) > 0
