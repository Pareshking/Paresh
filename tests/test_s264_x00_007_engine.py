"""S264 X00-007: src/engine functions no test ran (coverage, 3 Dec 2026).

Each test names the function it covers and checks it against hand-worked values or an independent
definition, on small synthetic inputs. Nothing here reads the repository's data folder, the network or R2:
files go to tmp_path and module paths are monkeypatched.
"""
from __future__ import annotations

import json
import math
import sys
from datetime import date

import numpy as np
import pandas as pd
import pytest

from tests._synthetic import mixed_walk

# ── after_tax ───────────────────────────────────────────────────────────────


def _tax_case(monkeypatch):
    from src.engine import after_tax

    frame = mixed_walk(700, 40, 5)
    bench = pd.Series(100 * np.exp(np.linspace(0, 0.2, len(frame))), index=frame.index)
    members = list(frame.columns[:30])
    hist = {"baseline": {"date": "2022-01-03", "symbols": members}, "changes": [], "aliases": {}}
    monkeypatch.setattr(after_tax.iu, "index_history", lambda key, full=None: hist)
    return after_tax, frame, bench, members


def test_after_tax_run_replay_before_tax_matches_the_backtest(monkeypatch):
    """after_tax.run: the untaxed share-lot replay ends within the weekly builder's stop limit
    (scripts/build_backtest_reference.py REPLAY_GAP_STOP_PTS, 0.5 pts a year) of the backtest's own curve;
    tax is charged only on the taxed replay, and only stocks in the index are traded."""
    after_tax, frame, bench, members = _tax_case(monkeypatch)
    res, (pre, post) = after_tax.run(frame, bench, "nifty_500", "2022-06-01", after_tax.LIVE_RULE,
                                     sector_map=lambda cols: {})
    eq = pd.Series(res["equity_curve"]).dropna()
    eq.index = pd.DatetimeIndex(eq.index)
    years = (eq.index[-1] - eq.index[0]).days / 365.25
    curve_cagr = ((eq.iloc[-1] / eq.iloc[0]) ** (1 / years) - 1) * 100
    replay_cagr = ((pre["value"] / after_tax.CAPITAL) ** (1 / years) - 1) * 100
    assert abs(replay_cagr - curve_cagr) < 0.5
    assert pre["tax_paid"] == 0.0 and "after_liquidation" not in pre
    assert post["tax_paid"] > 0
    assert post["value"] <= pre["value"]
    assert post["after_liquidation"] <= post["value"]
    traded = set(res["tradebook"]["Symbol"])
    assert traded and traded <= set(members)


def test_after_tax_run_restores_the_backtester_hooks_on_failure(monkeypatch):
    """after_tax.run swaps two backtester functions for one run; a failing run must put them back."""
    import src.engine.backtester as bt

    after_tax, frame, bench, _ = _tax_case(monkeypatch)
    drift, step = bt._drift_holdings, bt._step_portfolio_allocation

    def broken(cols):
        raise LookupError("no sectors")

    with pytest.raises(LookupError):
        after_tax.run(frame, bench, "nifty_500", "2022-06-01", after_tax.LIVE_RULE, sector_map=broken)
    assert bt._drift_holdings is drift and bt._step_portfolio_allocation is step


# ── backtest_page ───────────────────────────────────────────────────────────


def test_backtest_page_index_file_industries_strips_nse_headers(monkeypatch, tmp_path):
    """backtest_page.index_file_industries: NSE's list file writes headers with spaces (" Symbol")."""
    from src.engine import backtest_page as bp
    from src.loaders import former_members

    csv = tmp_path / "ind_niftytotalmarket_list.csv"
    csv.write_text("Company Name, Industry, Symbol,Series\n"
                   "Alpha Ltd,Banks,ALPHA,EQ\nBeta Ltd,Oil Gas & Consumable Fuels,BETA,EQ\n")
    monkeypatch.setattr(former_members, "INDEX_FILE", csv)
    assert bp.index_file_industries() == {"ALPHA": "Banks", "BETA": "Oil Gas & Consumable Fuels"}


def _four_year_curve() -> pd.Series:
    # 1 Jan 2020 to 1 Jan 2024 is 1461 days, exactly 4 x 365.25: 100 -> 146.41 is 10% a year.
    idx = pd.to_datetime(["2020-01-01", "2021-01-01", "2022-01-01", "2023-01-01", "2024-01-01"])
    return pd.Series([100.0, 120.0, 90.0, 110.0, 146.41], index=idx)


def test_backtest_page_window_a_year_and_largest_fall():
    """backtest_page.window: compounded a year and the largest fall for the rule and each index over the
    same days; an index with no close at the start reads (None, None)."""
    from src.engine import backtest_page as bp

    curve = _four_year_curve()
    idx = pd.Series([100.0, 80.0, 100 * 1.05 ** 4], index=pd.to_datetime(["2019-12-31", "2021-06-30", "2023-12-31"]))
    late = pd.Series([100.0, 110.0], index=pd.to_datetime(["2021-06-01", "2024-01-01"]))
    w = bp.window(curve, {"idx": idx, "late": late}, "2020-01-01")
    assert w["from"] == pd.Timestamp("2020-01-01") and w["to"] == pd.Timestamp("2024-01-01")
    assert w["years"] == pytest.approx(4.0)
    assert w["rule"][0] == pytest.approx(0.10)
    assert w["rule"][1] == pytest.approx(-0.25)          # 120 -> 90
    assert w["idx"][0] == pytest.approx(0.05)            # 100 -> 121.55 over the same four years
    assert w["idx"][1] == pytest.approx(-0.20)           # 100 -> 80, carried to the curve's days
    assert w["late"] == (None, None)


def test_backtest_page_window_start_edges():
    """backtest_page.window: the window opens on the last session on or before `start` (S211), or on the curve's first
    when `start` comes before it; under a year the rate is None; fewer than two sessions gives {}."""
    from src.engine import backtest_page as bp

    curve = _four_year_curve()
    w = bp.window(curve, {}, "2021-06-01")
    assert w["from"] == pd.Timestamp("2021-01-01")       # not 2022-01-01, the first on or after
    assert w["rule"][1] == pytest.approx(-0.25)
    assert bp.window(curve, {}, "2019-06-01")["from"] == pd.Timestamp("2020-01-01")
    short = bp.window(curve, {}, "2023-06-01")          # opens 1 Jan 2023: 365 days, under 365.25
    assert short["from"] == pd.Timestamp("2023-01-01")
    assert short["rule"][0] is None and short["rule"][1] == pytest.approx(0.0)
    assert bp.window(curve, {}, "2024-06-01") == {}      # opens on the last session: one session


def test_backtest_page_window_opens_on_the_month_end_session():
    """Nifty Total Market went live 14 Oct 2021; its window starts at the month's end, 31 Oct 2021, a Sunday. It opens on
    Friday 29 Oct, the month's last session, as the reference row "This rule, Nifty Total Market" does, not on 1 Nov."""
    from src.engine import backtest_page as bp

    days = pd.to_datetime(["2021-10-28", "2021-10-29", "2021-11-01", "2021-11-02", "2022-11-02"])
    curve = pd.Series([100.0, 101.0, 102.0, 103.0, 120.0], index=days)
    tm = pd.Series([50.0, 50.5, 51.0, 51.5, 55.0], index=days)
    w = bp.window(curve, {"tm": tm}, pd.Timestamp("2021-10-14") + pd.offsets.MonthEnd(0))
    assert w["from"] == pd.Timestamp("2021-10-29")
    assert w["rule"][0] == pytest.approx((120 / 101) ** (365.25 / 369) - 1)


# ── book_exposure ───────────────────────────────────────────────────────────


def test_book_exposure_save_round_trips_with_plain_dates(tmp_path):
    """book_exposure.save: dates written YYYY-MM-DD, read back by load as written; the frame is not changed."""
    from src.engine import book_exposure as bx

    frame = pd.DataFrame({"date": pd.to_datetime(["2024-03-01", "2024-03-01", "2024-04-01"]),
                          "kind": ["industry", "size", "size"], "name": ["Banks", "Large", "Mid"],
                          "weight": [25.0, 60.5, 39.5]})
    before = frame.copy()
    out = tmp_path / "book_exposure.csv"
    bx.save(frame, out)
    lines = out.read_text().splitlines()
    assert lines[0] == "date,kind,name,weight"
    assert lines[1] == "2024-03-01,industry,Banks,25.0"
    pd.testing.assert_frame_equal(frame, before)
    back = bx.load(out)
    pd.testing.assert_frame_equal(back, frame, check_dtype=False)
    assert bx.merge(back, frame).shape == frame.shape   # the kept dates are not added twice


# ── breadth ─────────────────────────────────────────────────────────────────


def _hl_prices() -> pd.DataFrame:
    idx = pd.bdate_range(end="2024-03-08", periods=60)    # 18 Dec 2023 .. 8 Mar 2024
    t = np.arange(60, dtype=float)
    rising = 100 * 1.01 ** t
    d = rising.copy()
    d[59] = d[58] * 0.9995        # 0.05% under the high: within the 0.1% tolerance, still a high
    e = rising.copy()
    e[59] = e[58] * 0.998         # 0.2% under: not a high
    c = np.where(t % 2 == 0, 100.0, 110.0)
    c[55:] = 105.0                # inside the range: neither
    return pd.DataFrame({"A": rising, "B": 100 * 0.99 ** t, "C": c, "D": d, "E": e}, index=idx)


def test_breadth_get_recent_hl_events_rows_and_counts():
    """breadth.get_recent_hl_events: one row per stock and session at a new high or low in the last
    `lookback` sessions, newest first, highs before lows; industry/rank from the ranking, "–"/NaN when absent;
    Count 1M/3M are the sessions at a new extreme in the calendar month / three months to the last day."""
    from src.engine import breadth

    px = _hl_prices()
    rank = pd.DataFrame({"Symbol": ["A", "D"], "Industry": ["Banks", "IT"], "3M Return": [12.5, 3.0],
                         "Rank": [1, 7]})
    out = breadth.get_recent_hl_events(px, rank, window=30, lookback=5)
    assert len(out) == 19         # A, B, D on 5 sessions; E on 4 (not 8 Mar)
    first = out.iloc[:3]
    assert list(first["Date"]) == ["8 Mar 2024"] * 3
    assert list(first["Symbol"]) == ["A", "D", "B"]
    assert list(first["Event"]) == ["New 30D high", "New 30D high", "New 30D low"]
    assert list(out["Date"].drop_duplicates()) == ["8 Mar 2024", "7 Mar 2024", "6 Mar 2024", "5 Mar 2024",
                                                   "4 Mar 2024"]   # no leading zero
    assert "C" not in set(out["Symbol"])
    assert (out["Symbol"] == "E").sum() == 4
    a = out[out["Symbol"] == "A"].iloc[0]
    assert a["Industry"] == "Banks" and a["Rank"] == 1 and a["3M Return"] == 12.5
    assert a["CMP"] == pytest.approx(100 * 1.01 ** 59)
    # A rising stock is at a new high from its 20th close (the window's 3/5 warm-up): 21 sessions from
    # 9 Feb to 8 Mar, 41 from 12 Jan.
    assert (a["Count 1M"], a["Count 3M"]) == (21, 41)
    b = out[out["Symbol"] == "B"].iloc[0]
    assert b["Industry"] == "–" and math.isnan(b["Rank"]) and (b["Count 1M"], b["Count 3M"]) == (21, 41)
    e = out[out["Symbol"] == "E"].iloc[0]
    assert e["Date"] == "7 Mar 2024" and (e["Count 1M"], e["Count 3M"]) == (20, 40)


def test_breadth_get_recent_hl_events_empty_prices():
    """breadth.get_recent_hl_events: no prices, no rows."""
    from src.engine import breadth

    assert breadth.get_recent_hl_events(pd.DataFrame(), pd.DataFrame()).empty
    assert breadth.get_recent_hl_events(None, pd.DataFrame()).empty


# ── dashboard_insights ──────────────────────────────────────────────────────


def test_dashboard_insights_losing_streak_counts_trailing_months():
    """dashboard_insights.losing_streak: months in a row, newest first, that momentum trailed, the month so
    far included; a month with no reading is skipped, a lead of zero ends the streak."""
    from src.engine import dashboard_insights as di

    spreads = pd.DataFrame({"month": ["2024-04", "2024-01", "2024-05", "2024-03", "2024-02"],
                            "top": [1.0, 3.0, 2.0, np.nan, 0.5],
                            "nifty500": [3.0, 2.0, 2.5, 1.0, 1.5]})   # leads: Jan +1, Feb -1, Apr -2, May -0.5
    assert di.losing_streak(spreads, -0.3) == 4
    assert di.losing_streak(spreads, None) == 3
    assert di.losing_streak(spreads, 0.0) == 0
    assert di.losing_streak(spreads, 0.2) == 0
    assert di.losing_streak(spreads.iloc[0:0], None) == 0


def test_dashboard_insights_size_breadth_by_list():
    """dashboard_insights.size_breadth: % of each size list above its 200D EMA 3 months ago, a month ago and
    now; symbols without prices are left out and a list with none is skipped."""
    from src.engine import dashboard_insights as di

    idx = pd.bdate_range("2023-01-02", periods=400)        # to 12 Jul 2024; 3m ago is row 334, 1m ago row 377
    t = np.arange(400, dtype=float)
    up = 100 * 1.002 ** t
    falls = up.copy()
    falls[350:] = up[349] * 0.97 ** (t[350:] - 349)          # falls 3% a session from row 350
    px = pd.DataFrame({"A": up, "B": 100 * 0.998 ** t, "C": up, "D": falls}, index=idx)
    out = di.size_breadth(px, {"Large": ["A", "B"], "Mid": ["Z"], "Small": ["C", "D", "X"]}, idx[-1])
    assert [name for name, _ in out] == ["Large", "Small"]
    assert out[0][1] == pytest.approx([50.0, 50.0, 50.0])
    assert out[1][1] == pytest.approx([100.0, 50.0, 50.0])


# ── exit_watch ──────────────────────────────────────────────────────────────


def test_exit_watch_least_room_on_the_common_scale():
    """exit_watch.least_room: a full rank buffer counts as a 20% fall; 24 places inside the 40 is 12.0%,
    tighter than a 12.6% EMA cushion (the PVRINOX / LAURUSLABS case, 7 Nov 2026)."""
    from src.engine.exit_watch import Rules, least_room

    row = pd.Series({"Rank room": 24, "EMA cushion": 0.126, "High cushion": 0.30})
    assert least_room(row) == pytest.approx(0.12)
    assert least_room({"Rank room": 24, "EMA cushion": 0.30}, Rules(buffer_n=20)) == pytest.approx(0.24)
    assert least_room({"Rank room": np.nan, "EMA cushion": 0.05, "High cushion": None}) == pytest.approx(0.05)
    assert least_room({}) is None


# ── freeze_bundle ───────────────────────────────────────────────────────────


def test_freeze_bundle_publish_files_the_zip_under_its_protected_key(monkeypatch, tmp_path):
    """freeze_bundle.publish (and key_root): the zip is written to the workdir and published as an immutable
    revision of record/freezes/<system> under archive/record/freezes/<system>, a prefix R2 retention protects."""
    import src.storage.publish as r2_publish      # freeze_bundle publishes through the library (S264 C12-016)
    from scripts.r2_retention import PROTECTED_DATASETS
    from src.engine import freeze_bundle

    seen = {}

    def fake_publish(path, **kw):
        seen["path"], seen["bytes"], seen["kw"] = path, path.read_bytes(), kw
        return "f" * 64

    monkeypatch.setattr(r2_publish, "publish", fake_publish)
    sha = freeze_bundle.publish(b"PK-bundle", system="750", month="2026-10", code_sha="0123456789abcdef0123",
                                workdir=tmp_path)
    assert sha == "f" * 64
    assert seen["path"] == tmp_path / "freeze_750_2026-10.zip" and seen["bytes"] == b"PK-bundle"
    assert seen["kw"] == {"dataset": "record/freezes/750", "source": "monthly_track_record",
                          "key_root": "archive/record/freezes/750", "pipeline_version": "s185-0123456789ab",
                          "as_of": "2026-10"}
    assert freeze_bundle.key_root("nano") == "archive/record/freezes/nano"
    assert any(seen["kw"]["dataset"].startswith(p) for p in PROTECTED_DATASETS)


def test_freeze_bundle_fetch_reads_the_current_revision_of_the_month(monkeypatch):
    """freeze_bundle.fetch: the current revision of record/freezes/<system> as of the month, from R2."""
    from src.engine import freeze_bundle
    from src.loaders import app_source

    r2_module = sys.modules[app_source.R2Archive.__module__]
    reader_module = sys.modules[app_source.R2DatasetReader.__module__]
    calls = {}

    class Config:
        @classmethod
        def from_env(cls):
            return "config"

    class Archive:
        def __init__(self, config):
            calls["archive"] = config

    class Reader:
        def __init__(self, archive):
            calls["reader"] = type(archive).__name__

        def resolve_current(self, dataset, as_of=None):
            calls["resolve"] = (dataset, as_of)
            return "ref"

        def read_bytes(self, ref):
            calls["read"] = ref
            return b"bundle"

    monkeypatch.setattr(r2_module, "R2Config", Config)
    monkeypatch.setattr(r2_module, "R2Archive", Archive)
    monkeypatch.setattr(reader_module, "R2DatasetReader", Reader)
    assert freeze_bundle.fetch("nano", "2026-10") == b"bundle"
    assert calls == {"archive": "config", "reader": "Archive", "resolve": ("record/freezes/nano", "2026-10"),
                     "read": "ref"}


# ── momentum_health ─────────────────────────────────────────────────────────


def _calendar(monkeypatch, holidays: dict | None = None):
    from src.loaders import nse_calendar

    monkeypatch.setattr(nse_calendar, "_lists", lambda: (dict(holidays or {}), set(), set()))


def _spread_prices(n: int = 100) -> pd.DataFrame:
    """Jan 2025 at 100, February up (99 - i) / 10 %, March flat; the frame ends Friday 28 Mar."""
    idx = pd.bdate_range("2025-01-01", "2025-03-28")
    cols = [f"S{i:03d}" for i in range(n)]
    feb = 100 * (1 + (99 - np.arange(n)) / 1000)
    rows = [np.full(n, 100.0) if d.month == 1 else feb for d in idx]
    return pd.DataFrame(rows, index=idx, columns=cols)


def _stub_snapshots(monkeypatch):
    from src.engine import momentum_health as mh

    calls = []

    def snapshots(prices, dates, membership=None, config_weights=None):
        calls.append(list(dates))
        n = len(prices.columns)
        return pd.concat([pd.DataFrame({"date": d, "symbol": prices.columns, "score": 100.0 - np.arange(n),
                                        "in_index": True, "qualifies": np.arange(n) < 30}) for d in dates],
                         ignore_index=True)

    monkeypatch.setattr(mh, "snapshots", snapshots)
    return mh, calls


def test_momentum_health_monthly_spreads_fifths_and_deciles(monkeypatch):
    """momentum_health.monthly_spreads: the top and bottom fifth by score, its two deciles and the equal-weighted
    average, in % of the next month; NSE did not trade on Mon 31 Mar 2025 (Id-Ul-Fitr), so a frame ending
    Fri 28 Mar holds a finished March."""
    _calendar(monkeypatch, {date(2025, 3, 31): "Id-Ul-Fitr"})
    mh, calls = _stub_snapshots(monkeypatch)
    out = mh.monthly_spreads(_spread_prices())
    assert calls == [[pd.Timestamp("2025-01-31"), pd.Timestamp("2025-02-28")]]
    assert list(out["month"]) == ["2025-02", "2025-03"]
    feb = out.iloc[0]
    assert feb["date"] == pd.Timestamp("2025-01-31")
    # Score 100 - i, return (99 - i) / 10 %: top fifth i 0-19 averages 8.95, bottom i 80-99 0.95.
    assert feb["top"] == pytest.approx(8.95) and feb["bottom"] == pytest.approx(0.95)
    assert feb["spread"] == pytest.approx(8.0)
    assert feb["top50"] == pytest.approx(9.45) and feb["d2"] == pytest.approx(8.45)
    assert feb["ew"] == pytest.approx(4.95)
    assert feb["n"] == 100 and feb["qualified"] == pytest.approx(0.3)
    assert out.iloc[1][["top", "bottom", "spread", "ew"]].tolist() == pytest.approx([0.0, 0.0, 0.0, 0.0])


def test_momentum_health_monthly_spreads_month_in_progress_and_first_month(monkeypatch):
    """momentum_health.monthly_spreads: with Mon 31 Mar a session, March is still trading and is left out;
    `first_month` drops the months before the membership answers; under 100 scored stocks is no reading."""
    _calendar(monkeypatch)
    mh, _ = _stub_snapshots(monkeypatch)
    assert list(mh.monthly_spreads(_spread_prices())["month"]) == ["2025-02"]
    _calendar(monkeypatch, {date(2025, 3, 31): "Id-Ul-Fitr"})
    later = mh.monthly_spreads(_spread_prices(), first_month=pd.Period("2025-02", "M"))
    assert list(later["month"]) == ["2025-03"] and later.iloc[0]["date"] == pd.Timestamp("2025-02-28")
    assert mh.monthly_spreads(_spread_prices(99)).empty


def _qualify_prices() -> pd.DataFrame:
    """60 stocks rising (above the 50D EMA, at their high) and 60 falling, 1 Jan 2024 to Fri 21 Feb 2025."""
    idx = pd.bdate_range("2024-01-01", "2025-02-21")
    t = np.arange(len(idx), dtype=float)
    up = {f"R{i:03d}": 100 * (1 + 0.001 * (1 + i / 100)) ** t for i in range(60)}
    down = {f"F{i:03d}": 100 * (1 - 0.002 * (1 + i / 100)) ** t for i in range(60)}
    return pd.DataFrame({**up, **down}, index=idx)


def _members(symbols) -> dict:
    return {"baseline": {"date": "2024-01-01", "symbols": list(symbols)}, "changes": [], "aliases": {}}


def test_momentum_health_qualified_on_shares(monkeypatch):
    """momentum_health.qualified_on: the share of that day's members passing both gates, on any session;
    non-members are not counted, a day given as None is skipped, under 100 members is no reading."""
    from src.engine import momentum_health as mh

    px = _qualify_prices()
    days = [pd.Timestamp("2024-12-31"), None, pd.Timestamp("2025-02-21")]
    assert mh.qualified_on(px, days) == pytest.approx({pd.Timestamp("2024-12-31"): 0.5,
                                                       pd.Timestamp("2025-02-21"): 0.5})
    members = [f"R{i:03d}" for i in range(50)] + [f"F{i:03d}" for i in range(60)]
    assert mh.qualified_on(px, days[:1], membership=_members(members)) == pytest.approx(
        {pd.Timestamp("2024-12-31"): 50 / 110})
    assert mh.qualified_on(px, days[:1], membership=_members(members[:90])) == {}
    assert mh.qualified_on(px, [None]) == {}
    assert mh.qualified_on(px.iloc[0:0], days) == {}


def test_momentum_health_latest_qualified_reads_the_last_finished_month_end(monkeypatch):
    """momentum_health.latest_qualified: the share at the newest finished month-end; a frame ending Fri 21 Feb
    2025 reads 31 Jan (February still trades); under 100 members is None."""
    from src.engine import momentum_health as mh

    _calendar(monkeypatch)
    px = _qualify_prices()
    assert mh.latest_qualified(px) == {"date": "2025-01-31", "qualified": 0.5, "n": 120}
    members = [f"R{i:03d}" for i in range(50)] + [f"F{i:03d}" for i in range(60)]
    got = mh.latest_qualified(px, _members(members))
    assert got["n"] == 110 and got["qualified"] == pytest.approx(50 / 110)
    assert mh.latest_qualified(px, _members(members[:90])) is None
    assert mh.latest_qualified(px, first_month=pd.Period("2025-02", "M")) is None


# ── pit_breadth ─────────────────────────────────────────────────────────────


def test_pit_breadth_load_one_universe(tmp_path):
    """pit_breadth.load: one universe's rows by date, sorted, without the universe column; None when the
    file or the universe is missing."""
    from src.engine import pit_breadth

    f = tmp_path / "breadth_history.csv"
    f.write_text("date,universe,above_200,above_50\n"
                 "2024-02-02,nifty_500,41.0,55.0\n2024-01-05,nifty_500,38.5,47.0\n"
                 "2024-01-05,nifty_total_market,35.0,44.0\n")
    got = pit_breadth.load("nifty_500", f)
    assert list(got.columns) == ["above_200", "above_50"]
    assert list(got.index) == [pd.Timestamp("2024-01-05"), pd.Timestamp("2024-02-02")]
    assert got["above_200"].tolist() == [38.5, 41.0]
    assert pit_breadth.load("nifty_1000", f) is None
    assert pit_breadth.load("nifty_500", tmp_path / "absent.csv") is None


# ── portfolio_history ───────────────────────────────────────────────────────


def test_portfolio_history_portfolio_months_is_the_records_rule_on_members(monkeypatch):
    """portfolio_history.portfolio_months: the record's configuration (track_record.run_backtest_kwargs, the
    one builder of the record's arguments) run on the index's members only, month-end to month-end; the
    Nifty 500 column is the benchmark's month, here exactly 1%."""
    import src.engine.backtester as bt
    from src.engine import index_universe as iu
    from src.engine import model_record, portfolio_history
    from src.engine import track_record as tr

    frame = mixed_walk(700, 40, 5)
    members = list(frame.columns[:30])
    frame["ZZZ"] = 100 * 1.05 ** np.arange(len(frame))        # never a member: would lead every ranking
    k = frame.index.to_period("M")
    bench = pd.Series(100 * 1.01 ** np.array([(p - k[0]).n for p in k], dtype=float), index=frame.index)
    hist = {"baseline": {"date": "2022-01-03", "symbols": members}, "changes": [], "aliases": {}}
    monkeypatch.setattr(iu, "index_history", lambda key, full=None: hist)
    monkeypatch.setattr(model_record, "record_sector_map", lambda cols: {})
    out = portfolio_history.portfolio_months(frame, bench)

    fn = bt.run_backtest
    while hasattr(fn, "__wrapped__"):
        fn = fn.__wrapped__
    own = frame[sorted(members)].astype("float64")
    res = fn("x00-007 independent", own, **tr.run_backtest_kwargs(tr.TRACK_RECORD_CONFIG), sector_map={},
             _benchmark_close=bench, backtest_months=(pd.Period(own.index[-1], "M") - pd.Period("2010-01", "M")).n,
             _membership=hist, stateful_history=True, history_start=pd.Timestamp("2010-01-01"), _actions=[])
    eq = pd.Series(res["equity_curve"]).dropna()
    eq.index = pd.DatetimeIndex(eq.index)
    month_end = eq.groupby(eq.index.to_period("M")).last()
    expected = ((month_end / month_end.shift(1) - 1) * 100).dropna()
    assert list(out["month"]) == [str(p) for p in expected.index]
    assert out["portfolio"].to_numpy() == pytest.approx(expected.to_numpy())
    assert out["nifty500"].to_numpy() == pytest.approx(np.full(len(out), 1.0))
    assert "ZZZ" not in set(res["tradebook"]["Symbol"])


# ── portfolio_report ────────────────────────────────────────────────────────


def _book_and_market(n_days: int, early: int = 0):
    idx = pd.bdate_range("2024-01-01", periods=n_days + 1)
    m = np.where(np.arange(n_days) % 2 == 0, 0.01, -0.01)
    b = np.where(m > 0, 0.02, -0.005)
    b[:early] = m[:early]
    market = pd.Series(100 * np.concatenate([[1.0], np.cumprod(1 + m)]), index=idx)
    book = pd.Series(100 * np.concatenate([[1.0], np.cumprod(1 + b)]), index=idx)
    return book, market


def test_portfolio_report_capture_up_and_down():
    """portfolio_report.capture: the book's average day over the market's, on up days and on down days, over
    the last n sessions only: +2% on +1% days is 200, -0.5% on -1% days is 50."""
    from src.engine import portfolio_report as pr

    book, market = _book_and_market(100, early=40)       # the first 40 sessions the book is the market
    assert pr.capture(book, market) == pytest.approx((200.0, 50.0))
    # All 100: up days 20 at 1% and 30 at 2% (1.6x), down days 20 at -1% and 30 at -0.5% (0.7x).
    assert pr.capture(book, market, n=100) == pytest.approx((160.0, 70.0))


def test_portfolio_report_capture_needs_20_sessions_and_both_kinds_of_day():
    """portfolio_report.capture: under 20 sessions, or no down day, is None."""
    from src.engine import portfolio_report as pr

    book, market = _book_and_market(19)
    assert pr.capture(book, market) is None
    book, market = _book_and_market(20)
    assert pr.capture(book, market) == pytest.approx((200.0, 50.0))
    rising = pd.Series(100 * 1.01 ** np.arange(30), index=pd.bdate_range("2024-01-01", periods=30))
    assert pr.capture(rising * 1.5, rising) is None
    assert pr.capture(None, rising) is None


# ── results_calendar ────────────────────────────────────────────────────────


def test_results_calendar_fetched_on(tmp_path):
    """results_calendar.fetched_on: the meta file's fetch time; None when the file, the key or the JSON is bad."""
    from src.engine import results_calendar as rc

    meta = tmp_path / "results_calendar_meta.json"
    meta.write_text(json.dumps({"fetched_on": "2026-11-30T21:05:00+05:30", "rows": 12}))
    assert rc.fetched_on(meta) == pd.Timestamp("2026-11-30T21:05:00+05:30")
    assert rc.fetched_on(tmp_path / "absent.json") is None
    meta.write_text(json.dumps({"rows": 12}))
    assert rc.fetched_on(meta) is None
    meta.write_text("{not json")
    assert rc.fetched_on(meta) is None
    meta.write_text(json.dumps({"fetched_on": "not a date"}))
    assert rc.fetched_on(meta) is None


# ── signal_tests ────────────────────────────────────────────────────────────


def test_signal_tests_lead_by_month_and_month_end_values():
    """signal_tests.lead_by_month: top less the Nifty 500 by the month earned, unreadable months dropped.
    signal_tests.month_end_values: each month's last reading, NaN skipped, months after `through` dropped."""
    from src.engine import signal_tests as stt

    spreads = pd.DataFrame({"month": ["2024-01", "2024-02", "2024-03"], "top": [3.0, "n/a", 1.0],
                            "nifty500": [1.5, 2.0, 2.5]})
    lead = stt.lead_by_month(spreads)
    assert list(lead.index) == [pd.Period("2024-01", "M"), pd.Period("2024-03", "M")]
    assert lead.tolist() == [1.5, -1.5]

    s = pd.Series([5.0, 1.0, np.nan, 3.0, 2.0],
                  index=pd.to_datetime(["2024-03-05", "2024-01-10", "2024-02-29", "2024-02-15", "2024-01-31"]))
    got = stt.month_end_values(s)
    assert dict(got) == {pd.Period("2024-01", "M"): 2.0, pd.Period("2024-02", "M"): 3.0,
                         pd.Period("2024-03", "M"): 5.0}
    assert list(stt.month_end_values(s, pd.Period("2024-02", "M")).index) == [pd.Period("2024-01", "M"),
                                                                             pd.Period("2024-02", "M")]


def _signal_inputs():
    months = pd.period_range("2010-01", "2013-12", freq="M")       # 48 months
    weak = np.arange(48) % 4 == 0                                    # 12 months momentum trailed by 3 pts
    spreads = pd.DataFrame({"month": months.astype(str), "top": np.where(weak, -1.0, 4.0),
                            "nifty500": 2.0, "qualified": np.where(weak, 0.1, 0.5)})
    n500 = pd.Series(100 * 1.0003 ** np.arange(1630), index=pd.bdate_range("2008-01-01", periods=1630))
    rows = []
    for i, p in enumerate(months):
        before = p - 1                                               # the month-end that signals month p
        rows.append((before.start_time + pd.Timedelta(days=9), 10.0))  # mid-month: never the month's reading
        rows.append((before.end_time.normalize(), 30.0 if weak[i] else 60.0))
    breadth = pd.DataFrame(rows, columns=["date", "above_200"]).set_index("date")
    breadth["above_50"] = 50.0
    return spreads, n500, breadth


def test_signal_tests_all_tests_hand_worked():
    """signal_tests.all_tests: a month-end share in the bottom quarter (0.1 against 0.5) is followed by a
    -3 pt month, every other month by +2: on -3, off +2, the same -5 in both halves, so 'few qualify' and
    'breadth thin' pass. Signals that are always on or never on (a steadily rising index) have no test."""
    from src.engine import signal_tests as stt

    spreads, n500, breadth = _signal_inputs()
    out = stt.all_tests(spreads, n500, None, breadth, pd.Period("2013-12", "M"))
    assert out["average"] == 0.75                    # (12 x -3 + 36 x 2) / 48
    assert out["through"] == "2013-12"
    assert set(out["tests"]) == {"qualify", "breadth_thin"}
    common = {"claim": "weaker", "on": -3.0, "off": 2.0, "n_on": 11, "n": 47, "halves": [-5.0, -5.0],
              "first": "2010-01", "last": "2013-11", "passed": True, "threshold": None}
    assert out["tests"]["qualify"] == {"key": "qualify", "name": "Few stocks qualify: bottom quarter of month-ends",
                                       **common}
    assert out["tests"]["breadth_thin"] == {"key": "breadth_thin",
                                            "name": "Breadth thin: 40% or fewer above the 200D EMA", **common}
    json.dumps(out)


def test_signal_tests_result_to_dict():
    """signal_tests.Result.to_dict: every field, the halves as a list (JSON has no tuple)."""
    from src.engine.signal_tests import Result

    r = Result("k", "Name", "stronger", 1.5, -0.5, 10, 40, (1.0, 3.0), "2010-01", "2013-04", True, 42.0)
    assert r.to_dict() == {"key": "k", "name": "Name", "claim": "stronger", "on": 1.5, "off": -0.5, "n_on": 10,
                           "n": 40, "halves": [1.0, 3.0], "first": "2010-01", "last": "2013-04", "passed": True,
                           "threshold": 42.0}


# ── system_momentum ─────────────────────────────────────────────────────────


def test_system_momentum_build_scores_ever_members_from_the_first_month(monkeypatch):
    """system_momentum.build: monthly_spreads on the closes of every stock the system's timeline ever lists
    (as floats), with that timeline, from the first formation it is valid at: a list dated 15 Jan serves February,
    which is formed at the 31 Jan close, so the formation filter starts in January (S310 F9)."""
    from src.engine import momentum_health as mh
    from src.engine import system_momentum as sm

    hist = {"baseline": {"date": "2024-01-15", "symbols": ["B", "A", "Q"]},
            "changes": [{"date": "2024-03-01", "added": ["C"], "removed": ["A"]}], "aliases": {}}
    close = pd.DataFrame({"Z": [1, 2], "C": [3, 4], "B": [5, 6], "A": [7, 8]},
                         index=pd.to_datetime(["2024-01-31", "2024-02-29"]))
    seen = {}

    def spreads(frame, membership=None, *, first_month=None):
        seen.update(columns=list(frame.columns), dtypes=set(map(str, frame.dtypes)), membership=membership,
                    first_month=first_month)
        return pd.DataFrame({"month": ["2024-02"]})

    monkeypatch.setattr(sm, "membership", lambda system: hist)
    monkeypatch.setattr(mh, "monthly_spreads", spreads)
    assert sm.build("750", close)["month"].tolist() == ["2024-02"]
    assert seen == {"columns": ["A", "B", "C"], "dtypes": {"float64"}, "membership": hist,
                    "first_month": pd.Period("2024-01", "M")}
    monkeypatch.setattr(sm, "membership", lambda system: None)
    empty = sm.build("1000", close)
    assert empty.empty and list(empty.columns) == ["month", "date", "top", "bottom", "spread", "n", "qualified",
                                                   "ew"]


def test_system_momentum_read(monkeypatch, tmp_path):
    """system_momentum.read: the system's record, or None when the file is missing, empty or only a header."""
    from src.engine import system_momentum as sm

    files = {s: tmp_path / f"momentum_health_{s}.csv" for s in ("750", "1000", "nano", "x")}
    monkeypatch.setattr(sm, "path", lambda system: files[system])
    files["750"].write_text("month,top,ew\n2026-11,2.5,1.0\n")
    files["1000"].write_text("month,top,ew\n")
    files["nano"].write_text("")
    got = sm.read("750")
    assert got.to_dict("records") == [{"month": "2026-11", "top": 2.5, "ew": 1.0}]
    assert sm.read("1000") is None
    assert sm.read("nano") is None
    assert sm.read("x") is None


def test_the_reference_row_says_its_own_days_when_they_differ():
    """The weekly reference ends a month behind the block for up to a week after a month's close (5 Dec 2026: to 30 Oct
    under a block to 30 Nov); the row then names its days, and reads as before when they match."""
    from src.ui.views import backtest_view as bv

    tu = {"from": "2021-10-29", "to": "2026-10-30", "rule": [0.2349, -0.3798]}
    lag = bv._reference_row(tu, pd.Timestamp("2021-10-29"), pd.Timestamp("2026-11-30"))
    assert lag == ("This rule, Nifty Total Market (29 Oct 2021 – 30 Oct 2026)", 0.2349, -0.3798)
    same = bv._reference_row(tu, pd.Timestamp("2021-10-29"), pd.Timestamp("2026-10-30"))
    assert same[0] == "This rule, Nifty Total Market"
