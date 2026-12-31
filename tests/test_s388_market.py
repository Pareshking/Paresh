"""S388: Market's own counts, each on prices made for it, and held together with the Dashboard's where both show one figure."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.newlook.lib import index_past as ip
from src.newlook.lib import market_figures as mf
from src.newlook.lib import share_past as sp

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "static" / "newlook" / "pages" / "market"


def _daily(values, start="2020-01-01"):
    return pd.Series([float(v) for v in values], index=pd.bdate_range(start, periods=len(values)))


def test_a_wait_runs_from_one_record_to_the_next_and_the_last_one_is_open():
    s = _daily([100, *np.linspace(99, 60, 200), *np.linspace(61, 101, 200), *np.linspace(100, 90, 300)])
    a, b = ip.waits(s)
    assert (a["from"], a["to"]) == ("2020-01-01", str(s.index[396].date())) and a["deepest"] == -40.0
    assert b["to"] is None and b["deepest"] == -10.9 and b["on"] == str(s.index[-1].date())


def test_a_fall_is_counted_from_the_day_it_reached_the_limit():
    s = _daily([100, 90, 84, 63, 80, 101, 102])
    (f,) = ip.ten_falls(s)
    assert (f["day"], f["further"], f["back"]) == (str(s.index[2].date()), -25.0, str(s.index[5].date()))
    (f,) = ip.ten_falls(s[:5])
    assert f["back"] is None and f["months"] is None and f["year_later"] is None


def test_the_running_year_is_not_a_whole_one():
    s = pd.Series([100.0, 120, 96, 110, 99], index=pd.to_datetime(["2024-12-31", "2025-03-03", "2025-06-02", "2025-12-31", "2026-02-02"]))
    y = ip.by_year(s, first=2025)
    assert y["rows"] == [[2025, -20.0, 10.0], [2026, 0.0, -10.0]] and y["running"] and (y["with_a_fall"], y["higher"]) == (1, 1)


def test_the_same_sum_each_month_is_worth_what_its_shares_are_worth():
    s = pd.Series([100.0] * 24 + [150.0] * 24, index=pd.date_range("2022-01-31", periods=48, freq="ME"))
    one = ip.saving(s, years=(1,))["1"]
    assert one["now"] == 0.0 and one["loss_pct"] == 0 and one["worst"] == 0.0
    assert ip.years_kept(s, 2)[0][1] == 0


def test_a_low_spell_ends_when_the_usual_is_back():
    s = _daily([60, 39, 38, 50, 55, 60, 30, 20])
    seen = sp.spells(s, 40, 55)
    assert (seen["earlier"], seen["shortest"], seen["days"], seen["since"]) == (1, 4, 2, str(s.index[6].date()))


def _shares(n=30, days=600):
    rng = np.random.default_rng(3)
    idx = pd.bdate_range("2023-01-02", periods=days)
    px = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, .02, (days, n)), axis=0)), index=idx, columns=[f"S{i}" for i in range(n)])
    return px, pd.DataFrame(True, index=idx[260:], columns=px.columns), px.mean(axis=1)


def test_the_gap_is_the_dashboards():
    px, members, index = _shares()
    day = sp.gap_by_day(px, members, index)
    seen = mf.below_highs(px, members, index)["values"]
    assert float(day["gap"].iloc[-1]) == pytest.approx(seen["gap_points"], abs=.051)
    assert -float(day["middle"].iloc[-1]) == pytest.approx(seen["middle"], abs=.01)


def test_a_share_that_touched_its_old_price_came_back():
    px, members, _ = _shares(days=900)
    out = sp.come_back(px, members)
    assert out["rows"][0][0] == "10 to 20" and out["back"] == out["rows"][1][1] and 0 <= out["rose_as_much"] <= 100


def test_a_company_that_left_keeps_its_last_price_and_the_middle_share_is_the_dashboards():
    px, members, index = _shares(n=120)
    px.iloc[400:, 0] = np.nan
    r = sp.moved(px, px.columns, px.index[300], px.index[-1])
    assert len(r) == 120 and r["S0"] == pytest.approx((px["S0"].iloc[399] / px["S0"].iloc[300] - 1) * 100)
    assert mf.three_ways(px, set(px.columns), index, px.index[300], px.index[-1])["middle_share_pct"] == pytest.approx(r.median(), abs=.051)
    assert sum(sp.spread(r)["rows"]) == 120


def test_the_foreign_money_of_market_is_the_dashboards():
    from src.loaders import benchmark_store
    from src.newlook.figures.market import foreign
    nsdl, dii = (pd.read_csv(ROOT / "data" / n) for n in ("nsdl_fpi_daily.csv", "nse_dii.csv"))
    sessions = benchmark_store.read()["nifty500"].dropna().index
    a, b = foreign(nsdl, dii, sessions, "2024-10"), mf.foreign_money(nsdl, sessions)
    assert (a["to"], a["now"]["foreign"], a["now"]["exchange"], a["now"]["new"]) == (
        b["to"], b["month_crore"], b["on_the_exchange_crore"], b["new_share_sales_crore"])
    whole = [r for r in a["rows"] if r[4] is not None]
    assert a["record"]["from"] == "2024-10" and sum(r[3] for r in whole) == pytest.approx(a["record"]["foreign"], abs=len(whole))


def test_what_is_not_held_is_named_and_no_day_is_written_into_the_page():
    from src.newlook.figures import market
    assert set(market.NOT_HELD) == {"inside_sizes"} and all(len(v) > 60 for v in market.NOT_HELD.values())
    text = "".join((PAGE / f).read_text(encoding="utf-8") for f in ("page.js", "page.html"))
    assert text.count("Not here yet") + text.count("LATER+") >= 5 and "24 December" not in text and "30 December" not in text
    assert json.loads((PAGE / "page.json").read_text(encoding="utf-8"))["title"] == "Market"
