"""S458, the engine's leftovers of S264: one rule for a share no list places, a day for every all-time high, and the past
places of the table as the count of that day's prices alone gives them."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.engine import backtester, portfolio
from src.engine.backtester import _exit_reason, _fixed_buys, _let_winners_run, _rules_broken, _select_holdings
from src.engine.portfolio import apply_caps, industry_group


# ── C04-002: a share no list places is a group of its own, in all six places ──

NO_LABEL = [{}, {"A": "Other"}, {"A": ""}, {"A": np.nan}, {"A": None}]


@pytest.mark.parametrize("labels", NO_LABEL)
def test_a_share_no_list_places_is_a_group_of_its_own(labels):
    assert industry_group(labels, "A") == "Unlabelled · A"
    assert industry_group({"A": "Metals"}, "A") == "Metals" and industry_group(None, "A") == "Unlabelled · A"


def _five(label):
    """Five shares, two with an industry; the other three as `label` writes a missing one (None: not in the map)."""
    named = {"S0": "Metals", "S1": "Metals"}
    return named if label is None else {**named, **{s: label for s in ("S2", "S3", "S4")}}


@pytest.mark.parametrize("label", [None, "Other", "", float("nan")])
def test_the_limit_never_binds_on_unplaced_shares_together(label):
    """Before, selection and the caps put the three in one "Other" while the weights kept and bought gave each its own, so
    one book was chosen under one rule and sized under another."""
    labels, names = _five(label), [f"S{i}" for i in range(5)]
    ranked = pd.Series(range(5, 0, -1), index=names, dtype=float)
    assert _select_holdings(ranked, [], 5, 5, sector_map=labels, max_per_sector=1) == ["S0", "S2", "S3", "S4"]
    capped = apply_caps(pd.Series(.2, index=names), labels, sector_cap=.2, stock_cap=.2)
    assert capped.loc[["S2", "S3", "S4"]].tolist() == pytest.approx([.2] * 3) and capped[["S0", "S1"]].sum() == pytest.approx(.2)
    target = pd.Series(.2, index=names)
    for weights in (_fixed_buys(target, pd.Series(dtype=float), [], .2, .2, labels, .2), _let_winners_run(target, pd.Series(dtype=float), [], .2, labels, .2)):
        assert weights.loc[["S2", "S3", "S4"]].tolist() == pytest.approx([.2] * 3)
    yes = pd.Series(True, index=names)
    say = dict(new_book=["S3", "S4"], sector_map=labels, max_per_sector=2)
    assert "industry cap" not in _exit_reason("S2", ranked, yes, yes, 5, 50, .8, **say)
    assert _rules_broken("S2", ranked, pd.Series(1., index=names), yes, yes, 5, **say) == ("full",)


def test_no_place_in_the_engine_has_its_own_word_for_a_missing_industry():
    import inspect
    for module in (backtester, portfolio):
        assert '.get(s, "Other")' not in inspect.getsource(module) and '.get(sym, "Other")' not in inspect.getsource(module)


# ── the day of the all-time high ─────────────────────────────────────────────

def _table(monkeypatch, prices, highs, days):
    import src.loaders.ath_loader as al
    from src.engine import momentum as mom
    monkeypatch.setattr(al, "ath_series", lambda p=None: pd.Series(highs, dtype=float))
    monkeypatch.setattr(al, "ath_date_series", lambda p=None: pd.Series(days, dtype=object))
    info = pd.DataFrame({"Symbol": list(prices.columns), "Industry": ["IT"] * prices.shape[1]})
    engine = mom.MomentumEngine(prices, close_df=prices, volume_df=pd.DataFrame(1e5, index=prices.index, columns=prices.columns))
    return engine.get_rankings(info, pd.Series(dtype=float), close_prices_df=prices).set_index("Symbol")


def test_every_high_has_the_day_of_the_close_that_gave_it(monkeypatch):
    """The snapshot of highs holds the 750 only: all 468 smaller shares of 1 January 2027 had a high and no day."""
    days = pd.bdate_range(end="2026-12-31", periods=300)
    up, peak = np.linspace(100, 200, 300), np.r_[np.linspace(100, 300, 200), np.linspace(299, 250, 100)]
    prices = pd.DataFrame({"HELD": up, "ABSENT": peak, "PASSED": up * 2}, index=days)
    t = _table(monkeypatch, prices, {"HELD": 5000., "PASSED": 350.}, {"HELD": "2007-01-08", "PASSED": "2026-06-01"})
    assert t.at["HELD", "ATH Date"] == "2007-01-08"                                         # the snapshot's high, its day
    assert t.at["ABSENT", "ATH Date"] == str(days[199].date()) and t.at["ABSENT", "ATH"] == pytest.approx(300.)
    assert t.at["PASSED", "ATH Date"] == str(days[-1].date())                                # higher since the snapshot


# ── the table's past places ──────────────────────────────────────────────────

def test_a_past_place_is_the_count_of_that_days_prices_alone():
    """Rank (−6M) of four smaller shares was "unexplained": a count of that day's prices under the returns in force then
    (before 1 December 2026 a hole in a share's prices lost both its days) gives other places. Under today's rule every one is
    the same: 418 of 418 on 1 January 2027, 365 of 365 on 24 December 2026."""
    from src.engine.calendar_momentum import daily_log_returns, gap_log_returns, rank_by_score
    from src.engine.momentum import MomentumEngine
    rng, days = np.random.default_rng(3), pd.bdate_range(end="2026-12-31", periods=520)
    prices = pd.DataFrame(100 * np.exp(rng.normal(.0005, .02, (520, 30)).cumsum(axis=0)), index=days, columns=[f"S{i:02d}" for i in range(30)])
    for i in range(6):                                                                       # a hole of two days and a step across it, as thin shares have
        prices.iloc[300 + i * 4: 302 + i * 4, i] = np.nan
        prices.iloc[302 + i * 4:, i] *= 1.25
    table = MomentumEngine(prices).get_rankings(pd.DataFrame({"Symbol": prices.columns, "Industry": "IT"}), pd.Series(dtype=float),
                                                close_prices_df=prices).set_index("Symbol")
    then = prices[:days[-1] - pd.DateOffset(months=6)]
    counted = {}
    for rule in (gap_log_returns, daily_log_returns):
        m = MomentumEngine(then)
        m.score_ret = rule(m.prices)
        m.calculate_sharpe_momentum()
        counted[rule.__name__] = rank_by_score(m.momentum_scores.iloc[-1]).reindex(table.index)
    assert (counted["gap_log_returns"] == table["Rank (-6M)"]).all()
    assert (counted["daily_log_returns"] != table["Rank (-6M)"]).any()


# ── C05-029: what the fingerprint of the prices can and cannot see ───────────

def test_the_fingerprint_sees_every_change_of_two_paise_even_in_the_dearest_share():
    """It reads each price to seven figures (float32), so the published table still matches prices held either way. Only above
    Rs 1,31,072 can one paisa go unseen: MRF, 286 of the 10,42,021 closes held on 1 January 2027, and no other ranked share."""
    from src.engine.pipeline import price_fingerprint
    days = pd.bdate_range("2026-12-28", periods=3)
    held = pd.DataFrame({"MRF": [134870., 134870., 134870.], "RELIANCE": [1500.05, 1500.1, 1500.15]}, index=days)
    mark = price_fingerprint(held)
    for share, step in (("MRF", .02), ("RELIANCE", .01)):
        moved = held.copy()
        moved.loc[days[0], share] += step
        assert price_fingerprint(moved) != mark, share
    assert price_fingerprint(held.astype("float32")) == mark
