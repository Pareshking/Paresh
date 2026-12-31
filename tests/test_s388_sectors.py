"""S388: the counts of Sectors on closes made for them, and held together with Market's where both show one figure."""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.newlook.lib import sector_counts as sc
from src.newlook.lib import share_past as sp

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "static" / "newlook" / "pages" / "sectors"
DAYS = pd.bdate_range("2024-01-01", periods=300)


def _prices(seed=5, shares=24):
    rng = np.random.default_rng(seed)
    px = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, .02, (300, shares)), axis=0)), index=DAYS, columns=[f"S{i:02}" for i in range(shares)])
    px.iloc[200:, 0] = np.nan           # one company left
    px.iloc[:50, 1] = np.nan            # one came later
    px.iloc[95:103, 2] = np.nan         # one was not dealt in for eight days
    return px


def test_a_change_counted_for_many_days_at_once_is_markets_own():
    px = _prices()
    moves = sc.Moves(px)
    for a, b in ((100, 299), (100, 150), (20, 60), (210, 299), (0, 299)):
        want = sp.moved(px, px.columns, DAYS[a], DAYS[b]).sort_index()
        got = moves(px.columns, DAYS[a], DAYS[b])
        assert list(got.index) == list(want.index)
        assert np.allclose(got, want, atol=1e-3)


def test_the_middle_company_of_a_sector_is_the_one_market_prints():
    change = sp.moved(_prices(), _prices().columns, DAYS[100], DAYS[299])
    group = {s: "A" if i % 2 else "B" for i, s in enumerate(change.index)}
    ours = sc.lead(change, group)
    assert {g: v[1] for g, v in ours.items()} == pytest.approx({g: m for g, m, _ in sp.middles(change, group)}, abs=.06)
    assert ours["A"][0] == pytest.approx(ours["A"][1] - change.median(), abs=1e-3)


def test_the_giant_is_taken_out_by_value():
    value, change = pd.Series({"BIG": 900.0, "A": 50.0, "B": 50.0}), pd.Series({"BIG": 10.0, "A": -20.0, "B": 0.0})
    assert sc.with_and_without(value, change, "BIG") == [8.0, -10.0, 0.0, 3]
    assert sc.lifted(value, change) == [8.0, [["BIG", 9.0, 10.0], ["B", 0.0, 0.0]]]


def test_a_group_that_explains_everything_and_one_that_explains_nothing():
    change = pd.Series([20.0] * 10 + [-20.0] * 10, index=[f"S{i}" for i in range(20)])
    change += np.tile([.1, -.1], 10)
    n, part = sc.explained(change, {f"S{i}": "up" if i < 10 else "down" for i in range(20)})
    assert n == 20 and part > 99
    assert sc.explained(change, {f"S{i}": "even" if i % 2 else "odd" for i in range(20)})[1] < 1       # luck taken out


def test_companies_dealt_out_blind_lead_too():
    change = pd.Series(np.random.default_rng(1).normal(0, 20, 100), index=range(100))
    out = sc.dealt_blind(change, [20, 20, 20, 20, 20], [40.0, -1.0], deals=500)
    assert out["groups"] == 5 and 2 < out["best"] < 12 and out["first_holds"] and not out["last_holds"]
    assert out == sc.dealt_blind(change[::-1], [20, 20, 20, 20, 20], [40.0, -1.0], deals=500)         # the same day prints the same words, in whatever order the shares come
    assert sc.dealt_blind(change[:10], [20], [1.0]) is None


def test_a_half_year_that_is_not_over_is_not_counted():
    days = pd.bdate_range("2021-01-01", "2024-09-13")
    group = {f"S{i:02}": f"G{i % 6}" for i in range(48)}
    drift = np.array([(i % 6 - 2.5) * 1e-3 for i in range(48)])          # the same groups lead all the time
    px = pd.DataFrame(100 * np.exp(np.outer(np.arange(len(days)), drift)), index=days, columns=list(group))
    out = sc.lead_lasts(sc.Moves(px), lambda d: list(group), group)["since 2021"]
    # starts July 2021 to February 2024: the six months after March 2024 end with September, which is not over
    assert out["starts"] == 32 and (out["won"], out["half_years"]) == (5, 5) and out["best_beat_worst"] == 100


def test_the_deepest_fall_and_the_longest_wait_can_be_two_stretches():
    s = pd.Series([100, 50, 101, 99, 98, 97, 99.0], index=pd.to_datetime(["2020-01-01", "2020-02-01", "2020-03-01", "2020-06-01", "2021-01-01", "2021-06-01", "2021-07-01"]))
    v = sc.deepest(s)
    assert (v["worst_fall"], v["high"], v["low"], v["back"]) == (-50.0, "2020-01-01", "2020-02-01", "2020-03-01")
    assert v["wait_from"] == "2020-03-01" and v["wait_to"] is None and v["longest_wait_months"] == pytest.approx(16, abs=.1)


def test_forty_below_the_high_is_one_case_until_a_new_high():
    v = [100, 59, 70, 55, 101, 60, 100] + [100] * 5
    close = pd.DataFrame({"nifty_media": v, "nifty_500": [100.0] * 12}, index=pd.date_range("2015-01-01", periods=12, freq="180D")).astype(float)
    cases, spells = sc.forty_down(close, "nifty_500")
    assert [c["day"] for c in cases] == [str(close.index[1].date()), str(close.index[5].date())] and spells == 2
    assert cases[0]["further"] == pytest.approx((55 / 59 - 1) * 100, abs=.1) and cases[0]["m1"] == 0


def test_what_is_not_held_is_named_and_no_day_is_written_into_the_page():
    from src.newlook.figures import sectors
    assert set(sectors.NOT_HELD) == {"lift"}
    text = "".join((PAGE / f).read_text(encoding="utf-8") for f in ("page.js", "page.html"))
    typed = re.findall(r"\b\d{1,2} (?:September|October|November|December)(?: 20\d\d)?|\b2026\b|\b2025\b", re.sub(r"/\*.*?\*/", "", text, flags=re.S))
    assert not typed, typed
    assert "?missing" not in text and json.loads((PAGE / "page.json").read_text(encoding="utf-8"))["title"] == "Sectors"
