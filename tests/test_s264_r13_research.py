"""Research scripts' statistics after the S264 group 1 audit (round 13).

Each test pins the rule a finding asked for: halves that chain to the whole (C14-005), indicators
named for what they compute (C14-007), industry means over the day's members with a print
(C14-008), slices ranked on t0 alone (C14-012), dividends bucketed by the adjuster's own verdict
and booked to the ex-date's year (C14-015), a max drawdown from 1.0 (C14-021) and the cash sleeve
paid each month's own T-bill rate (C14-022).
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

RESEARCH = Path(__file__).resolve().parents[1] / "scripts" / "research"


def _load(name: str):
    """Import scripts/research/<name>.py. residual_momentum reads its window from sys.argv[1] at import,
    so the import runs with a bare argv (pytest's own arguments are not a window)."""
    argv = sys.argv
    sys.argv = [argv[0]]
    try:
        if str(RESEARCH) not in sys.path:
            sys.path.insert(0, str(RESEARCH))
        spec = importlib.util.spec_from_file_location(f"research_{name}", RESEARCH / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.argv = argv


# ── C14-005: the two halves chain to the whole ──────────────────────────────────────────────────

def test_the_move_into_2018_belongs_to_the_second_half():
    rs = _load("rs_supertrend")
    idx = pd.bdate_range("2016-01-01", "2019-12-31")
    eq = pd.Series(1.0, index=idx)
    eq[idx >= pd.Timestamp("2018-01-01")] = 2.0          # the whole gain is the first 2018 session
    h1, h2 = rs.halves(eq)
    assert h2.index[0] == idx[idx < pd.Timestamp("2018-01-01")][-1]
    assert (h1.iloc[-1] / h1.iloc[0]) * (h2.iloc[-1] / h2.iloc[0]) == pytest.approx(eq.iloc[-1] / eq.iloc[0])
    s = rs.stats(eq)
    assert s["2010-17 %"] == pytest.approx(0.0)
    assert s["2018-26 %"] > 30                            # doubled in about two years; it read 0


# ── C14-007: indicators named for what they compute ─────────────────────────────────────────────

def test_indicator_names_say_what_is_computed():
    ind = _load("indicator_screen")
    assert {"macd_line_pct", "rsi14_pct", "mdd_252_peak"} <= set(ind.SPEC)
    assert not {"macd_hist", "rsi14", "mdd_126"} & set(ind.SPEC)
    rng = np.random.default_rng(3)
    idx = pd.bdate_range("2015-01-01", periods=400)
    pf = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, 0.01, (400, 4)), axis=0)), index=idx,
                      columns=list("ABCD"))
    bench = pf.mean(axis=1)
    val = pd.DataFrame(1e7, index=idx, columns=pf.columns)
    built = ind.build(pf, bench, val, {s: "X" for s in pf.columns})
    # build() gives every indicator but the two industry ones, which need the day's members (C14-008)
    assert set(built) == set(ind.SPEC) - {"industry_3m", "vs_industry_6m"}


# ── C14-008: an industry's mean is over the day's members with a close in the window ────────────

def test_an_industry_mean_leaves_out_stale_and_non_member_names():
    ind = _load("indicator_screen")
    idx = pd.bdate_range("2020-01-01", "2020-12-31")
    prices = pd.DataFrame(np.nan, index=idx, columns=["LIVE", "GONE", "OUT", "OTHER"])
    prices["LIVE"] = np.linspace(100, 130, len(idx))
    prices.loc[:"2020-03-31", "GONE"] = 50.0                 # delisted in March: no close since
    prices["OUT"] = np.linspace(100, 200, len(idx))         # trades, but is not in the index
    prices["OTHER"] = np.linspace(100, 90, len(idx))
    pf = prices.ffill()
    counts = prices.notna().cumsum().to_numpy()
    i = len(idx) - 1
    members = pd.Series({"LIVE": True, "GONE": True, "OUT": False, "OTHER": True})
    sector = {"LIVE": "Banks", "GONE": "Banks", "OUT": "Banks", "OTHER": "Power"}
    got = ind.industry_at(pf, counts, i, members, sector)
    j3 = int(ind.months_back(pf.index, 3)[i])
    live_3m = pf["LIVE"].iloc[i] / pf["LIVE"].iloc[j3] - 1
    assert got["industry_3m"]["LIVE"] == pytest.approx(live_3m)   # not pulled toward GONE's 0% or OUT's gain
    assert got["vs_industry_6m"]["LIVE"] == pytest.approx(0.0)
    assert got["industry_3m"]["OTHER"] == pytest.approx(pf["OTHER"].iloc[i] / pf["OTHER"].iloc[j3] - 1)


# ── C14-012: a slice is ranked on t0 alone; a name with no close on t1 is held at its last ─────────

def _one_month_frame(n: int = 120):
    idx = pd.bdate_range("2025-01-01", "2025-03-31")
    names = [f"S{k:03d}" for k in range(n)]
    prices = pd.DataFrame({s: np.linspace(100, 100 * (1 + 0.001 * (n - k)), len(idx)) for k, s in enumerate(names)},
                          index=idx)
    t0 = idx[idx.month == 1][-1]
    # The best name at t0 is suspended mid-February: its last close is 5% above t0's, then nothing.
    stop = idx[(idx.month == 2)][10]
    prices.loc[t0:, "S000"] = prices.loc[t0, "S000"] * 1.05
    prices.loc[stop:, "S000"] = np.nan

    def fake_snapshots(px, dates, membership=None):
        rows = [{"date": d, "symbol": s, "in_index": True, "score": float(n - k)}
                for d in dates for k, s in enumerate(names)]
        return pd.DataFrame(rows)
    return prices, names, fake_snapshots


def test_decile_slices_do_not_depend_on_the_month_ahead(monkeypatch):
    ds = _load("decile_split")
    from src.engine import index_universe as iu
    from src.engine import rank_history
    from src.loaders import nse_long

    prices, names, fake = _one_month_frame()
    monkeypatch.setattr(nse_long, "load", lambda with_value=False: (prices,))
    monkeypatch.setattr(iu, "index_history", lambda key: {})
    monkeypatch.setattr(iu, "ever_members", lambda m: set(names))
    monkeypatch.setattr(iu, "first_month", lambda m: None)
    monkeypatch.setattr(rank_history, "snapshots", fake)
    out = ds.monthly_slices().set_index("month")
    feb = out.loc["2025-02"]
    filled = prices.ffill()
    t0, t1 = prices.index[prices.index.month == 1][-1], prices.index[prices.index.month == 2][-1]
    ret = filled.loc[t1] / filled.loc[t0] - 1
    assert feb["n"] == len(names)
    assert feb["top20"] == pytest.approx(ret[names[:20]].mean() * 100)   # S000 in, at +5%


def test_long_only_legs_rank_on_t0_alone(monkeypatch):
    lo = _load("long_only_momentum_health")
    prices, names, fake = _one_month_frame()
    monkeypatch.setattr(lo, "snapshots", fake)
    out = lo.legs(prices, {}, pd.Period("2025-01", "M")).set_index("month")
    filled = prices.ffill()
    t0, t1 = prices.index[prices.index.month == 1][-1], prices.index[prices.index.month == 2][-1]
    ret = filled.loc[t1] / filled.loc[t0] - 1
    k = int(len(names) * 0.2)
    assert out.loc["2025-02", "top"] == pytest.approx(ret[names[:k]].mean() * 100)


def test_residual_fifths_keep_a_name_with_no_return_at_zero():
    rm = _load("residual_momentum")
    x = pd.Series(np.arange(10, 0, -1, dtype=float), index=list("ABCDEFGHIJ"))   # A best ... J worst
    fwd = pd.Series({"A": np.nan, "B": 0.10, "C": 0.50, "I": -0.02, "J": -0.04})
    ls, top = rm.fifths(x, fwd)
    assert top == pytest.approx((0.0 + 0.10) / 2)        # A held at 0%; C does not move up into the fifth
    assert ls == pytest.approx(0.05 - (-0.03))


# ── C14-015: in prices only when the adjuster applied it; booked to the ex-date's year ─────────

def test_a_large_dividend_the_adjuster_rejected_is_not_in_prices():
    dg = _load("dividend_gap")
    idx = pd.bdate_range("2021-01-01", "2021-03-31")
    close = pd.DataFrame(100.0, index=idx, columns=["APPL", "REJ", "SMALL", "DUP"])
    when = pd.Timestamp("2021-02-10")
    divs = pd.DataFrame({"symbol": ["APPL", "REJ", "SMALL", "DUP"], "date": [when] * 4,
                         "amount": [12.0, 12.0, 2.0, 12.0]})
    verdicts = pd.DataFrame({"symbol": ["APPL", "REJ", "SMALL", "DUP"], "date": [when] * 4,
                             "kind": ["dividend"] * 4,
                             "verdict": ["large dividend", "no move", "small dividend", "duplicate"]})
    got = dg.classify(divs, close, verdicts).set_index("symbol")
    assert "DUP" not in got.index
    assert got.loc["APPL", "bucket"] == "large, in prices"
    assert got.loc["REJ", "bucket"] == "large, not applied"
    assert got.loc["SMALL", "bucket"] == "small"
    assert got.loc["REJ", "y"] == pytest.approx(0.12)


def test_a_dividend_is_booked_to_its_ex_date_year():
    dg = _load("dividend_gap")
    divs = pd.DataFrame({"symbol": ["A", "B"], "date": pd.to_datetime(["2020-12-20", "2021-01-15"]),
                         "y": [0.02, 0.03], "bucket": ["small", "large, not applied"]})
    into: dict = {}
    dg.book_by_year(divs, pd.Series({"A": 0.5, "B": 0.5}), into)
    assert into[2020]["small"] == pytest.approx(0.01)
    assert into[2021]["large, not applied"] == pytest.approx(0.015)
    assert into[2021]["small"] == 0.0


# ── C14-021: max drawdown from a base of 1.0 ────────────────────────────────────────────────────

def test_a_first_month_loss_is_in_the_residual_max_drawdown():
    rm = _load("residual_momentum")
    r = pd.Series([-0.10] + [0.02] * 13, index=pd.period_range("2020-01", periods=14, freq="M"))
    assert rm.stats(r)["maxdd"] == pytest.approx(-0.10)


def test_a_first_month_loss_is_in_the_overlay_max_drawdown():
    ov = _load("momentum_abc_overlays")
    idx = pd.bdate_range("2020-01-01", "2021-03-31")
    month = idx.to_period("M")
    level = pd.Series(1.0, index=idx)
    level[month >= pd.Period("2020-01", "M")] = 0.9                  # January's loss
    for k, m in enumerate(pd.period_range("2020-02", "2021-03", freq="M")):
        level[month == m] = 0.9 * 1.02 ** (k + 1)
    rf = pd.Series(0.005, index=pd.period_range("2019-01", "2021-12", freq="M"))
    s = ov.stats(level, rf, "2020-01", "2021-03")
    assert s["maxdd"] == pytest.approx(-0.10)


# ── C14-022: cash earns each month's own T-bill rate ────────────────────────────────────────────

def test_cash_earns_the_month_s_own_rate_not_the_sample_mean():
    ov = _load("momentum_abc_overlays")
    rf = pd.Series({pd.Period("2020-01", "M"): 0.010, pd.Period("2020-02", "M"): 0.002})
    rate = ov.cash_rates(rf, arb_spread=0.005)
    assert rate(pd.Period("2020-01", "M")) == pytest.approx((1 + 0.12 - 0.005) ** (1 / 252) - 1)
    assert rate(pd.Period("2020-02", "M")) == pytest.approx((1 + 0.024 - 0.005) ** (1 / 252) - 1)
    assert rate(pd.Period("2020-05", "M")) == rate(pd.Period("2020-02", "M"))   # the last known, not a later one

    idx = pd.bdate_range("2019-12-31", "2020-02-28")
    dates = [idx[0], idx[idx.month == 1][-1], idx[-1]]
    close = pd.DataFrame({"X": 100.0}, index=idx)
    empty = {d: pd.Series(dtype=float) for d in dates}
    eq, _ = ov.run(close, dates, empty, {d: [] for d in dates}, {d: set() for d in dates}, {}, rate)
    jan = eq[eq.index.month == 1]
    feb = eq[eq.index.month == 2]
    n_jan = len(jan)
    assert jan.iloc[-1] == pytest.approx((1 + rate(pd.Period("2020-01", "M"))) ** n_jan)
    assert feb.iloc[-1] / jan.iloc[-1] == pytest.approx((1 + rate(pd.Period("2020-02", "M"))) ** len(feb))
