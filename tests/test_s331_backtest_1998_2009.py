"""S331: the account of the 1998-2009 test: whole shares, no trade on a day the share did not trade, the plan's costs."""
import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

RESEARCH = Path(__file__).resolve().parents[1] / "scripts" / "research"


@pytest.fixture
def bt(monkeypatch):
    monkeypatch.setattr(sys, "path", [str(RESEARCH), *sys.path])
    spec = importlib.util.spec_from_file_location("s331_backtest", RESEARCH / "backtest_1998_2009.py")
    mod = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, "s331_backtest", mod)
    spec.loader.exec_module(mod)
    return mod


def _world(bt, price, traded=None):
    """Shares from October 1998 (no reset month) that all pass, best first; each falls out of the rules when its price is under 50."""
    dates = pd.bdate_range("1998-10-01", "1998-12-31")
    px = np.broadcast_to(np.asarray(price, float), (len(dates), len(price))).copy()
    fresh = np.ones(px.shape, bool) if traded is None else traded(dates, px)
    row = pd.DataFrame(np.where(fresh, np.arange(len(dates))[:, None], np.nan)).ffill().to_numpy()
    per = dates.to_period("M")
    ones, none = np.ones(px.shape, bool), np.zeros(px.shape, bool)
    lab = SimpleNamespace(px=px, dates=dates, fresh=fresh, silent=np.arange(len(dates))[:, None] - row, member=ones,
                          month_last=np.flatnonzero(np.r_[per[1:] != per[:-1], True]))
    bt.E = SimpleNamespace(lab=lab, end=len(dates), raw=px, score={0: np.broadcast_to(-np.arange(px.shape[1], dtype=float), px.shape)}, over={50: ones, 200: ones},
                           fall=np.where(px < 50, 0.9, 0.0), gapped=none, share=np.full(px.shape, 99.0), large=none, doubt=none, sector=np.broadcast_to(np.arange(px.shape[1]), px.shape),
                           cost=np.full(len(dates), 0.015), months=dates.month.to_numpy(), day=np.arange(len(dates)), march=set())
    return dates


def test_only_whole_shares_and_none_dearer_than_a_place(bt):
    _world(bt, [6000.0, 3000.0])                     # a place is Rs 5,000: the first cannot be bought, one of the second can
    facts: dict = {}
    end = bt.simulate(bt.Run(start="1998-10-02", idle=0.0, tax=False), facts=facts)
    assert [j for j, *_ in facts["open"]] == [1]
    assert end.iloc[-1] == pytest.approx(100_000 - 3000 * 0.015)
    bt.simulate(bt.Run(start="1998-10-02", idle=0.0, tax=False, money=None), facts=facts)
    assert {j for j, *_ in facts["open"]} == {0, 1}  # an account of any size buys both


def test_a_sale_waits_for_a_day_the_share_trades(bt):
    def traded(dates, px):
        px[dates >= "1998-11-16", 0] = 40.0          # it breaks the rules before the November ranking
        fresh = np.ones(px.shape, bool)
        fresh[(dates >= "1998-11-30") & (dates < "1998-12-04"), 0] = False
        return fresh
    dates = _world(bt, [100.0], traded)
    log: list = []
    bt.simulate(bt.Run(start="1998-10-02", idle=0.0, tax=False), log=log)
    assert [(str(dates[b].date()), gone) for _, _, b, _, gone in log] == [("1998-12-04", False)]


def test_the_costs_are_the_plans(bt):
    assert bt.COSTS == (("1998-01-01", 0.015), ("2001-01-01", 0.006), ("2004-10-01", 0.005))
    assert (bt.Run().floor, bt.Run().money, bt.Run().gone) == (10.0, 100_000.0, 0.5)
