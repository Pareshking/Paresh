"""The index with dividends on the Backtest (owner, 27 Dec 2026: "add the index with dividends")."""
from __future__ import annotations

import re

import numpy as np
import pandas as pd
import pytest

from scripts import sync_index_total_return as sync
from src.engine import backtest_page as bp
from src.loaders import index_total_return as tr
from src.ui.views import backtest_view as bv
from tests.test_backtest_page import _chart_spec, _fake_run, _universe_page
from tests.test_s329_backtest_default import _h
from tests.test_s329_backtest_rules import SETTINGS


def test_the_committed_file_covers_every_session_and_every_universe():
    f = tr.read()
    price = pd.read_csv(tr.FILE.parents[2] / "benchmarks.csv", parse_dates=["date"]).set_index("date")
    # the two are written by different jobs, so only the days up to the older one's last are compared
    assert not price.index[price.index <= f.index[-1]].difference(f.index).size
    assert set(bp.UNIVERSE_INDEX) | {"nifty_500"} == set(tr.INDICES)
    sync.check(f, price)
    # NSE's own history page, read 27 Dec 2026
    assert f.at[pd.Timestamp("2026-12-24"), "nifty_500"] == 38102.76 and f.at[pd.Timestamp("2005-01-03"), "nifty_500"] == 2282.29


def test_it_gains_on_the_price_index_by_the_dividends():
    f, price = tr.read(), pd.read_csv(tr.FILE.parents[2] / "benchmarks.csv", parse_dates=["date"]).set_index("date")
    a, b = pd.Timestamp("2009-12-31"), pd.Timestamp("2026-11-30")
    y = (b - a).days / 365.25
    with_, without = ((s[b] / s[a]) ** (1 / y) - 1 for s in (f.nifty_500, price.nifty500))
    assert 100 * (with_ - without) == pytest.approx(1.25, abs=.15)     # NSE's own yield: 1.25% a year since Feb 2012


def test_a_series_that_does_not_cover_the_run_is_not_shown(monkeypatch):
    days = pd.bdate_range("2010-01-01", "2020-12-31")
    monkeypatch.setattr(tr, "read", lambda: pd.DataFrame({"nifty_500": 100.}, index=days))
    assert tr.over("nifty_500", days[5], days[-1] + pd.Timedelta(days=5)) is not None
    assert tr.over("nifty_500", days[5], days[-1] + pd.Timedelta(days=30)) is None
    assert tr.over("nifty_500", days[0] - pd.Timedelta(days=9), days[-1]) is None


def test_a_day_already_held_is_never_rewritten():
    held = pd.DataFrame({"nifty_500": [100., 101.]}, index=pd.to_datetime(["2026-12-23", "2026-12-24"]))
    new = pd.DataFrame({"nifty_500": [101., 102.]}, index=pd.to_datetime(["2026-12-24", "2026-12-28"]))
    assert sync.merged(held, new).nifty_500.tolist() == [100, 101, 102]
    with pytest.raises(ValueError, match="2026-12-24"):
        sync.merged(held, new * 1.01)


def test_a_level_that_leaves_the_price_index_is_refused():
    days = pd.bdate_range("2026-12-01", periods=5)
    price = pd.DataFrame({"nifty500": 100., "nifty50": 100.}, index=days)
    level = pd.DataFrame({"nifty_500": 200., "nifty_50": 200.}, index=days)
    sync.check(level, price)
    level.iloc[3, 0] = 210.
    with pytest.raises(ValueError, match="nifty_500"):
        sync.check(level, price)


# ── the style indices of the Indices page (S461) ──────────────────────────────

def _store():
    from src.engine.indices_page import frames
    from src.loaders import nse_indices
    return frames(nse_indices.read_compact(), nse_indices.groups())


def test_every_style_index_of_the_page_has_the_exchanges_own_level_from_its_first_public_day():
    from src.newlook.lib import index_counts as ic
    ix, held = _store(), tr.read_styles()
    wanted = sync.styles_wanted(ix.close, ix.names, ix.groups)
    own = pd.concat([held, tr.read()], axis=1, sort=True)
    rows = {r["key"]: r for r in ic.clever(ix.close, ix.dy, ix.names, [k for k, g in ix.groups.items() if g == "Strategy" and k in ix.close], "nifty_500",
                                           ix.close.index[-1], ix.close.index[0], own=own)}
    missing = [k for k, first in wanted.items() if k not in held or held[k].first_valid_index() != first]
    # an index comes of age on a day of its own: until the next run it is estimated, and the page says so
    assert set(missing) <= {k for k in wanted if (ix.close.index[-1] - wanted[k]).days / 365.25 < 5.05}, missing
    assert set(rows) <= set(wanted) and not [k for k, r in rows.items() if r["estimated"] and k not in missing]
    for k in set(wanted) - set(missing):
        sync.check(held[[k]], ix.close[[k]], {k: k})
    # the exchange's own history page, read 2 Jan 2027, and what its level says of the two dates beside the estimate's 22.4%
    v = held["nifty500_value_50"]
    a, b = pd.Timestamp("2018-10-24"), pd.Timestamp("2027-01-01")
    years = (b - a).days / 365.25
    assert ((v[b] / v[a]) ** (1 / years) - 1) * 100 == pytest.approx(19.6, abs=.05)
    guess = ic.with_dividends(ix.close["nifty500_value_50"][:b], ix.dy["nifty500_value_50"])
    assert ((guess[b] / guess[a]) ** (1 / years) - 1) * 100 == pytest.approx(22.4, abs=.05)


def test_the_exchanges_own_level_stands_before_the_estimate():
    from src.newlook.lib import index_counts as ic
    days = pd.bdate_range("2012-02-21", "2027-01-01")
    close = pd.DataFrame({"m": np.linspace(100, 300, len(days)), "s": np.linspace(100, 300, len(days))}, index=days)
    close.loc[:days[9], "s"] = np.nan
    dy = pd.DataFrame({"m": 1., "s": 6.}, index=days)
    grew = pd.Series(1.01 ** ((days - days[0]).days / 365), index=days)           # both were paid 1% a year, whatever the yield says
    own = pd.DataFrame({"m": close.m * grew, "s": close.s * grew})
    ask = lambda own: ic.clever(close, dy, {}, ["s"], "m", days[-1], days[0], own=own)[0]  # noqa: E731
    told, guess, late, old = ask(own), ask(None), ask(own[:-10]), ask(own[:-40])
    assert (told["lead_points_a_year"], told["estimated"]) == (pytest.approx(0, abs=.02), False) and guess["lead_points_a_year"] > 4.5 and guess["estimated"]
    assert late["lead_points_a_year"] == pytest.approx(0, abs=.02) and not late["estimated"]        # a file ten days behind is still the better witness
    assert old["estimated"] and old["lead_points_a_year"] == guess["lead_points_a_year"]
    assert ask(own[["m"]])["estimated"] and ask(own[["s"]])["estimated"]                              # either side missing is an estimate
    later = own.assign(s=own.s.where(own.index > days[40]))
    assert ask(later)["estimated"]                                                                    # not from its first public day: not its own record


def test_a_missing_or_broken_file_of_styles_leaves_the_estimate(tmp_path, caplog):
    assert tr.read_styles(tmp_path / "none.csv").empty
    (tmp_path / "broken.csv").write_text("date,a\n2026-01-01,abc\n")
    assert tr.read_styles(tmp_path / "broken.csv").empty
    (tmp_path / "good.csv").write_text("date,a,b\n2026-01-01,5.10,\n2026-01-02,5.20,7.00\n")
    assert tr.read_styles(tmp_path / "good.csv").b.dropna().tolist() == [7.0]


def _styles(monkeypatch, answers, held=None, last="2027-01-01"):
    days = pd.bdate_range("2015-01-01", last)
    close = pd.DataFrame({"old": 100., "a": 100., "b": 100., "young": 100., "gone": 100., "size": 100.}, index=days) * np.linspace(1, 2, len(days))[:, None]
    for k, first in (("a", "2018-01-01"), ("b", "2019-01-01"), ("young", "2024-01-01"), ("gone", "2016-01-01"), ("size", "2016-01-01")):
        close.loc[:pd.Timestamp(first) - pd.Timedelta(days=1), k] = np.nan
    close.loc["2024-01-01":, "gone"] = np.nan
    names, groups, asked = {k: k for k in close}, dict.fromkeys(close, "Strategy") | {"size": "Broad market"}, []

    def ask(web, name, start, end):
        asked.append((name, start))
        x = answers.get(name, 1.0)
        if isinstance(x, Exception):
            raise x
        return (close[name.lower()].dropna() * np.linspace(1, 1 + .1 * x, close[name.lower()].notna().sum())).round(2)[start:]
    monkeypatch.setattr(sync, "ask", ask)
    out, wrong = sync.styles(None, pd.DataFrame(dtype=float) if held is None else held, close, names, groups)
    return out, wrong, asked, close


def test_the_styles_are_those_with_years_of_public_life_and_each_keeps_the_days_it_has(monkeypatch):
    out, wrong, asked, close = _styles(monkeypatch, {})
    assert [n for n, _ in asked] == ["A", "B"] and not wrong                     # not older than the file, not young, not ended, not a size
    assert out.a.first_valid_index() == pd.Timestamp("2018-01-01") and out.b.first_valid_index() == pd.Timestamp("2019-01-01")
    held = out[["a"]].iloc[:-5]
    more, wrong, asked, _ = _styles(monkeypatch, {}, held)                        # the next night: the last days of the one, all days of the new one
    assert dict(asked) == {"A": held.index[-1] - pd.Timedelta(days=sync.OVERLAP), "B": pd.Timestamp("2019-01-01")} and not wrong
    pd.testing.assert_frame_equal(more, out, check_freq=False)


def test_one_style_that_is_refused_or_changed_keeps_what_it_has_and_the_others_go_on(monkeypatch):
    import requests
    out, *_ = _styles(monkeypatch, {})
    held = out.iloc[:-5]
    more, wrong, *_ = _styles(monkeypatch, {"A": 2.0}, held)                     # another figure for days held: never written over
    assert len(wrong) == 1 and wrong[0].startswith("a: ") and more.a.dropna().equals(held.a.dropna()) and more.b.dropna().equals(out.b.dropna())
    more, wrong, *_ = _styles(monkeypatch, {"A": requests.HTTPError("403")}, held)
    assert len(wrong) == 1 and more.a.dropna().equals(held.a.dropna()) and more.b.dropna().equals(out.b.dropna())
    monkeypatch.setattr(sync, "REFUSALS", 1)
    _, wrong, asked, _ = _styles(monkeypatch, {"A": requests.HTTPError("403")}, held)
    assert [n for n, _ in asked] == ["A"] and len(wrong) == 2                     # refused: the rest is not asked


def test_a_fault_in_one_file_does_not_hold_back_the_other(monkeypatch):
    done = []
    def changed(web, seed):
        done.append("universes")
        raise ValueError("NSE's figure changed")
    monkeypatch.setattr(sync, "site", lambda: None)
    monkeypatch.setattr(sync, "universes", changed)
    monkeypatch.setattr(sync, "style_indices", lambda web, seed: done.append("styles") or 0)
    assert sync.main([]) == 1 and done == ["universes", "styles"]               # said as a fault, and the styles are written all the same
    assert sync.main(["--styles"]) == 0 and done[2:] == ["styles"]


def _text(f):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", "".join(p for p in bv.section_lead(f) if isinstance(p, str))))


def test_the_page_shows_the_measured_lead_beside_the_price_one(monkeypatch):
    res, bench = _fake_run()
    with_ = bench * np.linspace(1, 1.2, len(bench))
    monkeypatch.setattr(bv.total_return, "over", lambda key, *a: with_ if key == "nifty_500" else None)
    monkeypatch.setattr(bv, "_store", lambda: None)
    f = bv.gather(res, dict(SETTINGS), _h(close=pd.DataFrame({"A": np.ones(len(bench))}, index=bench.index)), bench, True)
    sm, t = f["summary"], f["summary_tri"]
    assert t.a_year == sm.a_year and t.bench_a_year > sm.bench_a_year and t.lead < sm.lead
    text = _text(f)
    assert "With every dividend put back in" in text and "Nifty 500 with dividends" in text
    assert [x["name"] for x in _chart_spec(f)["series"]] == ["This rule", "Nifty 500", "Nifty 500 with dividends"]


def test_another_universe_is_shown_with_its_own_index_with_dividends(monkeypatch):
    monkeypatch.setattr(bv.total_return, "over", lambda key, first, last: pd.Series(
        np.linspace(100, 300, 900), index=pd.bdate_range("2010-01-04", periods=900)) if key == "nifty_smallcap_250" else None)
    f, text, _u, _b = _universe_page(monkeypatch, "nifty_smallcap_250", "Nifty Smallcap 250", "2010-01-01")
    assert f["summary_tri"] is not None and "Nifty Smallcap 250 with dividends" in text
    assert len(_chart_spec(f)["series"]) == 3          # a fourth line would not be read
