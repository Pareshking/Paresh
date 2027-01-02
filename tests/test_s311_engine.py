"""S311, the audit's leftovers in the engine: the weight code on arrays gives the bits the Series version gave, the
index lists are read once a run, and the Backtest's download says whose list a book was ranked on (U02-07, U02-09)."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.engine import backtester, membership, portfolio
from src.engine import rebalance_calendar as rc


def _caps_as_it_was(weights, sector_map, *, sector_cap, stock_cap):
    """portfolio.apply_caps' projection before S311 (hard caps, more than one name), on label-indexed Series. A name without
    an industry stands alone here too since S458 (portfolio.industry_group); it was one shared "Other"."""
    w = weights.copy().fillna(0.0).astype(float)
    n = len(w)
    groups: dict[str, list[str]] = {}
    for sym in w.index:
        groups.setdefault(sector_map.get(sym, f"_{sym}"), []).append(sym)
    if float(w.sum()) <= 0:
        w = pd.Series(1.0 / n, index=w.index)
    excluded = w <= 0
    for _ in range(200):
        w = w.clip(upper=stock_cap)
        for syms in groups.values():
            total = float(w[syms].sum())
            if total > sector_cap:
                w[syms] *= sector_cap / total
        total = float(w.sum())
        if total > 1.0 + 1e-12:
            w /= total
            continue
        deficit = 1.0 - total
        if deficit <= 1e-12:
            break
        room = (stock_cap - w).clip(lower=0.0)
        if excluded.any() and float(room[~excluded].sum()) > deficit:
            room[excluded] = 0.0
        for syms in groups.values():
            sector_room = sector_cap - float(w[syms].sum())
            wanted = float(room[syms].sum())
            if sector_room <= 0:
                room[syms] = 0.0
            elif wanted > sector_room:
                room[syms] *= sector_room / wanted
        available = float(room.sum())
        if available <= 1e-15:
            break
        w = w + room * min(1.0, deficit / available)
    total = float(w.sum())
    out = w / total if total > 1.0 else w.copy()
    return pd.Series(min(1.0 / n, stock_cap), index=w.index) if total <= 0 else out


def _buys_as_they_were(target, standing, prev_holdings, hold_cap, buy_w, sector_map, sector_cap):
    """backtester._fixed_buys before S311."""
    names = list(target.index)
    prev = set(prev_holdings)
    ind = pd.Series({s: sector_map.get(s, f"_{s}") for s in names})
    kept = [s for s in names if s in prev and float(standing.get(s, 0.0)) > 0]
    buys = [s for s in names if s not in kept]
    w = pd.Series(0.0, index=names)
    if kept:
        w[kept] = standing.reindex(kept).astype(float).clip(upper=hold_cap).to_numpy()
        by = w.groupby(ind).sum()
        for g, tot in by[by > sector_cap].items():
            w[ind.index[ind == g]] *= sector_cap / tot
    free = max(1.0 - float(w.sum()), 0.0)
    if buys:
        each = min(float(buy_w), free / len(buys), hold_cap)
        for s in buys:
            room = sector_cap - float(w[ind == ind[s]].sum())
            w[s] = max(min(each, room), 0.0)
    return w.astype(float)


@pytest.mark.parametrize("seed", range(4))
def test_the_weights_are_the_same_bits_as_before(seed):
    """A frozen month is replayed through both functions: a last-place difference would be a changed record. Before the
    change went in, 25,000 random books went through the caps and 14,000 through the buys with no bit different."""
    rng = np.random.default_rng(seed)
    capped = 0
    for _ in range(120):
        n = int(rng.integers(2, 45))
        names = [f"S{i}" for i in rng.permutation(200)[:n]]
        w = rng.random(n) ** int(rng.integers(1, 5))
        w[rng.random(n) < 0.1] = 0.0
        target = pd.Series(w / w.sum() if w.sum() else w, index=names)
        sectors = {s: f"I{rng.integers(0, 9)}" for s in names if rng.random() < 0.95}
        caps = {"sector_cap": float(rng.choice([0.1, 0.25, 0.3])), "stock_cap": float(rng.choice([0.05, 0.06, 0.1]))}
        new = portfolio.apply_caps(target, sectors, **caps)
        old = _caps_as_it_was(target, sectors, **caps)
        assert list(new.index) == list(old.index) and new.to_numpy().tobytes() == old.to_numpy().tobytes()
        assert new.attrs["cash"] == max(0.0, 1.0 - float(old.sum()))
        capped += bool(new.attrs["cash"] > 0)

        held = [s for s in names if rng.random() < 0.7] + ["GONE"]
        standing = pd.Series(rng.random(len(held)) * 0.12, index=held)
        args = (float(rng.choice([0.1, 0.15])), 0.05, sectors, caps["sector_cap"])
        new = backtester._fixed_buys(new, standing, held, *args)
        old = _buys_as_they_were(old, standing, held, *args)
        assert list(new.index) == list(old.index) and new.to_numpy().tobytes() == old.to_numpy().tobytes()
    assert capped, "no case met a binding cap"


def test_the_industry_sum_is_pandas_own_over_the_names():
    """Found by that comparison: grouped by industry numbers instead of names, pandas' sum of these three weights
    differs in its last place, and so did every weight in the industry (1 book in about 300 at these sizes)."""
    standing = pd.Series({"S0": 0.11513974372101171, "S1": 0.1976289988375308, "S2": 0.22529639981243815,
                          "S3": 0.258500592308739, "S4": 0.027471722027058852})
    sectors = {"S0": "I2", "S1": "I2", "S2": "I0", "S3": "I0", "S4": "I0"}
    target = pd.Series(0.2, index=list(standing.index))
    args = (0.15, 0.05, sectors, 0.25)
    new = backtester._fixed_buys(target, standing, list(standing.index), *args)
    old = _buys_as_they_were(target, standing, list(standing.index), *args)
    assert new.to_numpy().tobytes() == old.to_numpy().tobytes()


HISTORY = {"baseline": {"date": "2024-01-01", "symbols": ["A", "B", "OLD"]},
           "changes": [{"date": "2024-03-28", "added": ["C"], "removed": ["A"]},
                       {"date": "2024-09-30", "added": ["A"], "removed": ["B"]}],
           "aliases": {"OLD": {"new_symbol": "NEW"}}}


def test_a_run_reads_each_index_list_once_and_gets_the_same_mask(monkeypatch):
    cols = pd.Index(["A", "B", "C", "NEW"])
    days = pd.date_range("2023-12-15", "2024-12-31", freq="7D").append(pd.DatetimeIndex(["2024-03-27", "2024-03-28"]))
    plain = {d: backtester._index_mask(HISTORY, cols, d) for d in days}
    reads = []
    real = membership.members_on
    monkeypatch.setattr(backtester, "members_on", lambda *a, **k: reads.append(1) or real(*a, **k))
    memo: dict = {}
    for d in days:
        got = backtester._index_mask(HISTORY, cols, d, memo)
        assert (got is None) == (plain[d] is None), d
        if got is not None:
            pd.testing.assert_series_equal(got, plain[d])
    assert plain[pd.Timestamp("2023-12-15")] is None and len(memo) == 3
    assert len(reads) == 3 + sum(m is None for m in plain.values())


def _spec(**kw):
    from src.engine.backtest_export import RunSpec
    base = dict(mode="History from 2010", universe="Nifty 500", benchmark="Nifty 500", first_fill=None, last_session=None,
                top_n=20, rebal_freq=21, buffer_n=40, weight_method="Equal Weight", cost_bps=30.0, stock_cap=0.05,
                sector_cap=0.25, weights=(1, 1, 1, 1), liquidity_floor_cr=0.0, price_basis="", has_industry_map=True)
    return RunSpec(**{**base, **kw})


def test_the_download_says_whose_list_a_book_was_ranked_on():
    """It said "Membership on the signal date" for every run; a monthly run reads the list of the first day of the
    month the book holds, which is a session or more after the signal."""
    from src.engine.backtest_export import _member_words
    monthly = _member_words(_spec())
    assert "first day of the month the book holds" in monthly and "signal date" not in monthly
    assert rc.member_day(pd.Timestamp("2026-11-27"), rc.THROUGHOUT) == pd.Timestamp("2026-12-01")     # as the engine does
    assert _member_words(_spec(rebal_freq=10)) == "Membership on the signal date"
    both = _member_words(_spec(fill_rule_from=rc.LAST_SESSION_FILL_FROM))
    assert "to the December 2026 book, on the signal date" in both
