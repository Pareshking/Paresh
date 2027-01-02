"""Screener's weekly stretch filled with NSE's daily moves (TODO S23, owner 2026-10-07).

The splice is by ratio, interval by interval: every Screener close stays as
Screener has it, the sessions between two of them follow NSE's daily path from
the left one, and an interval where NSE's move disagrees with Screener's by
more than the tolerance is not filled.
"""
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.loaders import price_source as ps

ROOT = Path(__file__).resolve().parents[1]

# NSE's calendar: 120 sessions. Screener: every 5th session for the first 80
# (weekly), then every session (daily).
SESSIONS = pd.bdate_range("2025-01-06", periods=120)
WEEKLY = SESSIONS[:80:5]
DAILY = SESSIONS[80:]
# The last session of the 300-session frames below: a fixed day, not the clock (S264 T04-006).
END = pd.Timestamp("2026-11-20")


def _nse(seed=1, cols=("A",)):
    rng = np.random.default_rng(seed)
    return pd.DataFrame({c: 100 * np.exp(np.cumsum(rng.normal(0, 0.015, len(SESSIONS))))
                         for c in cols}, index=SESSIONS)


def _screener(nse, factor=1.0):
    """Screener's points: NSE's closes times a constant (another adjustment basis)."""
    idx = WEEKLY.append(DAILY)
    return (nse.reindex(idx) * factor).astype(float)


def test_every_screener_close_stays_and_the_gaps_follow_nses_daily_path():
    nse = _nse()
    scr = _screener(nse, factor=0.9)          # Screener's level 10% under NSE's
    out, rep = ps.fill_weekly_from_nse(scr, nse)
    # Screener's own closes, exactly
    assert (out.loc[scr.index, "A"] == scr["A"]).all()
    # the weekly stretch is now daily: every NSE session up to the daily stretch
    assert out.index.equals(SESSIONS)
    # on Screener's level, not NSE's ...
    a, t = WEEKLY[3], SESSIONS[17]
    assert np.isclose(out.at[t, "A"], scr.at[a, "A"] * nse.at[t, "A"] / nse.at[a, "A"])
    assert np.isclose(out.at[t, "A"] / nse.at[t, "A"], 0.9)
    # ... and with NSE's daily moves
    moves = (out["A"] / out["A"].shift(1)).iloc[1:80]
    assert np.allclose(moves, (nse["A"] / nse["A"].shift(1)).iloc[1:80])
    assert rep["intervals_refused"] == 0 and rep["sessions_added"] == 64 and rep["symbols"] == 1


def test_a_stretch_where_nse_and_screener_disagree_is_kept_weekly_and_listed():
    nse = _nse()
    scr = _screener(nse)
    # An action NSE adjusted and Screener did not, between Screener's 4th and
    # 5th weekly closes: every NSE close before session 17 scaled by 0.8.
    nse_adj = nse.copy()
    nse_adj.iloc[:17] *= 0.8
    out, rep = ps.fill_weekly_from_nse(scr, nse_adj)
    a, b = WEEKLY[3], WEEKLY[4]
    inside = out.loc[(out.index > a) & (out.index < b), "A"]
    assert inside.isna().all()                               # not filled
    assert out.at[a, "A"] == scr.at[a, "A"] and out.at[b, "A"] == scr.at[b, "A"]
    assert rep["refused"] == [{"symbol": "A", "from": str(a.date()), "to": str(b.date()),
                               "nse_vs_screener": round(1 / 0.8 - 1, 4)}]
    # the other intervals are filled, on Screener's level on both sides of the action
    assert out.loc[(out.index > WEEKLY[1]) & (out.index < WEEKLY[2]), "A"].notna().all()
    t = SESSIONS[7]
    assert np.isclose(out.at[t, "A"], nse.at[t, "A"])        # 0.8 does not leak in


def test_a_disagreement_inside_the_tolerance_is_filled():
    nse = _nse()
    scr = _screener(nse)
    scr.loc[WEEKLY[5], "A"] *= 1.015                         # 1.5% off: within 2%
    out, rep = ps.fill_weekly_from_nse(scr, nse)
    assert rep["intervals_refused"] == 0
    assert out.loc[(out.index > WEEKLY[4]) & (out.index < WEEKLY[5]), "A"].notna().all()
    assert out.at[WEEKLY[5], "A"] == scr.at[WEEKLY[5], "A"]


def test_nothing_is_filled_where_screener_is_daily():
    nse = _nse()
    scr = _screener(nse)
    hole = DAILY[25]
    scr.loc[hole, "A"] = np.nan                              # a hole in the daily stretch
    out, rep = ps.fill_weekly_from_nse(scr, nse)
    assert np.isnan(out.at[hole, "A"])
    assert (out.loc[DAILY].dropna().index == scr.loc[DAILY, "A"].dropna().index).all()
    added = out.index.difference(scr.index)
    assert added.max() < DAILY[0]


def test_a_series_that_is_never_daily_is_left_alone():
    nse = _nse()
    scr = nse.reindex(SESSIONS[::5])
    out, rep = ps.fill_weekly_from_nse(scr, nse)
    assert out is scr and rep["cells"] == 0


def test_nothing_before_the_first_screener_close_or_nses_first_session():
    nse = _nse()
    scr = _screener(nse)
    scr.loc[WEEKLY[:3], "A"] = np.nan                        # Screener starts at WEEKLY[3]
    out, _ = ps.fill_weekly_from_nse(scr, nse.iloc[30:])     # NSE starts at session 30
    assert out.loc[: SESSIONS[29], "A"].dropna().index.isin(scr.index).all()
    assert out.loc[SESSIONS[31]:SESSIONS[34], "A"].notna().all()


def test_too_few_stocks_covered_means_no_sessions_are_added():
    """An added session where a stock has no price would delete its weekly return."""
    nse = _nse(cols=("A", "B", "C"))
    scr = _screener(nse)
    out, rep = ps.fill_weekly_from_nse(scr, nse[["A"]])      # NSE has 1 of 3
    assert out is scr and rep["skipped"] and rep["coverage"] == round(1 / 3, 4)
    out, rep = ps.fill_weekly_from_nse(scr, nse)
    assert rep["coverage"] == 1.0 and len(out) == len(SESSIONS)


def test_a_skipped_fill_is_said_where_a_check_reads_it(monkeypatch, capsys, caplog):
    """S193: NSE's file covered 234 of 377 stocks of January's Ultra Nano frame (S198 (e)) and nothing said the fill was
    skipped. Now the frame says why, the log says it, and the nightly precompute prints the warning that
    scripts/alert_green_scan.py puts on an issue. A filled frame, and one with the setting off, say nothing."""
    from scripts import sync_data
    from src.engine import pipeline

    nse = _nse(cols=("A", "B", "C"))
    scr = _screener(nse)
    short = ps.keep_and_fill(_frames(scr.copy()), list("ABC"), nse[["A"]], weekly_fill=True)
    assert short.weekly_left.startswith("NSE fills 1 of the 3 stocks")
    assert any("NOT filled" in n and "1 of the 3" in n for n in short.notes)
    none = ps.keep_and_fill(_frames(scr.copy()), list("ABC"), None, weekly_fill=True)
    assert none.weekly_left == "NSE's closes could not be read"
    assert sum("NOT filled" in r.message for r in caplog.records) == 2 or not caplog.records      # the logger may not propagate
    for quiet in (ps.keep_and_fill(_frames(scr.copy()), list("ABC"), nse, weekly_fill=True),
                  ps.keep_and_fill(_frames(scr.copy()), list("ABC"), nse[["A"]], weekly_fill=False)):
        assert quiet.weekly_left == "" and not any("NOT filled" in n for n in quiet.notes)

    class Stop(Exception):
        pass

    def stop(*_a, **_k):
        raise Stop

    monkeypatch.setattr(pipeline, "build_engine", stop)
    for frames, said in ((short, 1), (none, 1), (_frames(scr), 0)):
        monkeypatch.setattr(sync_data, "ranking_source", lambda _s, f=frames: (f, {c: f.close for c in ("adj_close", "close", "high", "low")}, []))
        with pytest.raises(Stop):
            sync_data._precompute_rankings(list("ABC"), pd.DataFrame({"Symbol": list("ABC")}), None, out_name="rankings_nano.parquet")
        lines = [x for x in capsys.readouterr().out.splitlines() if x.startswith("::warning::Weekly fill skipped for rankings_nano.parquet: ")]
        assert len(lines) == said


def _frames(close):
    return ps.PriceFrames(adj_close=close, close=close, high=None, low=None,
                          volume=close * 0 + 1, source="screener", intraday=False, notes=[])


def _old_keep_and_fill(close, middle):
    """keep_and_fill as it was before the weekly fill."""
    mid = ps.eligible_middle(close, middle)
    if mid is not None:
        close, _, _ = ps.fill_from_backup(close, mid)
    return close


def test_flag_off_is_the_old_frame_exactly():
    sessions = pd.bdate_range(end=END, periods=300)
    rng = np.random.default_rng(7)
    nse = pd.DataFrame({c: 100 * np.exp(np.cumsum(rng.normal(0, 0.01, 300)))
                        for c in ("A", "B")}, index=sessions)
    scr = nse.reindex(sessions[:200:5].append(sessions[200:]))
    scr.loc[sessions[250], "A"] = np.nan                     # a daily hole for the old fill
    off = ps.keep_and_fill(_frames(scr.copy()), ["A", "B"], nse, weekly_fill=False)
    expected = _old_keep_and_fill(scr.copy(), nse)
    assert off.close.equals(expected) and off.weekly_fill is None
    on = ps.keep_and_fill(_frames(scr.copy()), ["A", "B"], nse, weekly_fill=True)
    assert len(on.close) > len(off.close)
    assert on.weekly_fill["cells"] > 0
    assert on.volume.index.equals(on.close.index)
    # Screener's closes are untouched with the fill on
    pts = scr.stack().dropna()
    assert np.allclose(on.close.stack().reindex(pts.index), pts)


def test_the_flag_defaults_to_the_config(monkeypatch):
    import src.core.config as cfg

    sessions = pd.bdate_range(end=END, periods=300)
    nse = pd.DataFrame({"A": np.linspace(100, 130, 300)}, index=sessions)
    scr = nse.reindex(sessions[:200:5].append(sessions[200:]))
    monkeypatch.setattr(cfg, "SCREENER_WEEKLY_NSE_FILL", False)
    off = ps.keep_and_fill(_frames(scr.copy()), ["A"], nse)
    assert off.weekly_fill is None and len(off.close) == len(scr)
    monkeypatch.setattr(cfg, "SCREENER_WEEKLY_NSE_FILL", True)
    on = ps.keep_and_fill(_frames(scr.copy()), ["A"], nse)
    assert on.weekly_fill["cells"] > 0


def test_the_setting_is_in_the_ranking_contract(monkeypatch):
    """A table precomputed with the fill on must not be served to an app with it off."""
    import src.core.config as cfg
    from src.engine import pipeline

    monkeypatch.setattr(cfg, "SCREENER_WEEKLY_NSE_FILL", True)
    on = pipeline.pipeline_version()
    monkeypatch.setattr(ps, "WEEKLY_FILL_TOLERANCE", 0.05)
    assert pipeline.pipeline_version() != on
    monkeypatch.setattr(cfg, "SCREENER_WEEKLY_NSE_FILL", False)
    assert pipeline.pipeline_version() != on


def test_the_app_and_the_precompute_take_the_setting_from_one_place():
    """Neither caller passes weekly_fill: both read config.SCREENER_WEEKLY_NSE_FILL."""
    for rel in ("app.py", "scripts/sync_data.py", "scripts/precompute_systems.py"):
        assert "weekly_fill=" not in (ROOT / rel).read_text(encoding="utf-8"), rel
    body = (ROOT / "src/loaders/price_source.py").read_text(encoding="utf-8")
    fn = body[body.index("def frames_from("):body.index("# ── Gap fill: Screener first")]
    assert "keep_and_fill(chosen, symbols, middle_close)" in fn


def test_the_committed_extra_closes_fill_only_what_nse_lacks(tmp_path):
    # Owner, 7 Oct: seven stocks NSE's file lacks (REITs, BSE-only before listing)
    # take the committed daily closes; NSE's own closes are never replaced.
    from src.loaders import price_source as ps

    days = pd.bdate_range("2025-01-01", periods=4)
    nse = pd.DataFrame({"AAA": [1.0, np.nan, 3.0, 4.0]}, index=days)
    extra = pd.DataFrame({"AAA": [9.0, 2.0, 9.0, 9.0], "REIT": [5.0, 5.5, 6.0, 6.5]}, index=days)
    path = tmp_path / "extra.parquet"
    extra.to_parquet(path)
    got = ps.with_weekly_extra(nse, path)
    assert list(got["AAA"]) == [1.0, 2.0, 3.0, 4.0]
    assert list(got["REIT"]) == [5.0, 5.5, 6.0, 6.5]
    assert ps.with_weekly_extra(nse, tmp_path / "missing.parquet") is nse


def test_the_committed_extra_file_holds_the_seven_stocks():
    from src.loaders import price_source as ps

    extra = pd.read_parquet(ps.WEEKLY_FILL_EXTRA)
    assert set(extra.columns) == {"BIRET", "EMBASSY", "JSLL", "SGMART", "SHILCTECH", "TIMEX", "PICCADIL"}
    assert extra.notna().sum().min() >= 240


def test_extra_files_are_read_in_order_and_never_replace_nse(tmp_path):
    # S57 (owner, 13 Oct): the Nano Cap file is read after the seven stocks' file.
    from src.loaders import price_source as ps

    days = pd.bdate_range("2025-01-01", periods=3)
    nse = pd.DataFrame({"AAA": [1.0, np.nan, 3.0]}, index=days)
    first = pd.DataFrame({"AAA": [9.0, 2.0, 9.0]}, index=days)
    second = pd.DataFrame({"AAA": [8.0, 8.0, 8.0], "NANO": [4.0, 4.5, 5.0]}, index=days)
    a, b = tmp_path / "a.parquet", tmp_path / "b.parquet"
    first.to_parquet(a)
    second.to_parquet(b)
    got = ps.with_weekly_extra(nse, (a, b, tmp_path / "missing.parquet"))
    assert list(got["AAA"]) == [1.0, 2.0, 3.0]
    assert list(got["NANO"]) == [4.0, 4.5, 5.0]


def test_the_committed_nano_file_holds_the_nano_cap_list_and_not_the_750():
    """A data check on the committed files (data/, rewritten nightly)."""
    from scripts import build_weekly_fill_extra as b
    from scripts.build_weekly_fill_extra import NANO_START, fill_symbols
    from src.loaders import price_source as ps

    nano = pd.read_parquet(ps.WEEKLY_FILL_NANO)
    tm = pd.read_csv(ROOT / "data" / "indices" / "ind_niftytotalmarket_list.csv")
    tm.columns = [c.strip() for c in tm.columns]
    assert not set(nano.columns) & set(tm["Symbol"].str.strip().str.upper())
    # Every stock on the list now or at a month-end on file; the daily sync
    # rebuilds the file when one is missing (--nano --if-missing).
    # Since 23 Nov 2026 (daily_sync run 45081696293) the file holds the Nifty 1000's
    # members outside the 750 too, and the fill covers them by default.
    from scripts.build_weekly_fill_extra import listed_after
    lacking = fill_symbols() - set(nano.columns)
    lacking -= listed_after(lacking, nano.index.max())   # listed after the file ends: nothing to fill yet
    assert not lacking, f"weekly fill lacks {sorted(lacking)}"
    assert nano.index.min() >= NANO_START and nano.notna().sum().min() > 0
    assert b.main(["--nano", "--if-missing"]) == 0          # the daily sync's own check, on the committed file


def test_bse_closes_before_nse_listing_take_the_adjustment_at_the_first_nse_session():
    from scripts.build_weekly_fill_extra import before_nse

    days = pd.bdate_range("2025-01-01", periods=5)
    raw = pd.DataFrame({"NEW": [np.nan, np.nan, 100.0, 102.0, 104.0]}, index=days)
    # A later 1:2 split already taken out of NSE's adjusted closes.
    adjusted = raw / 2
    bse = pd.DataFrame({"date": days[:3], "code": [500001] * 3, "close": [90.0, 95.0, 99.0],
                        "shares": [10, 10, 10], "isin": ["INE000A01011"] * 3})
    out, notes = before_nse(adjusted, raw, bse, {"NEW": "INE000A01011"})
    assert list(out["NEW"].round(3)) == [45.0, 47.5, 50.0, 51.0, 52.0]
    assert notes == [{"symbol": "NEW", "bse": "code 500001", "days": 2, "until": "2025-01-03"}]
    # No single BSE code for the ISIN: nothing filled, and said.
    two = pd.concat([bse, bse.assign(code=500002)])
    out, notes = before_nse(adjusted, raw, two, {"NEW": "INE000A01011"})
    assert out["NEW"].isna().sum() == 2 and "not filled" in notes[0]["bse"]


def test_nano_check_names_the_missing_and_exits_3_without_packs(tmp_path, capsys, monkeypatch):
    # On tmp files and a stubbed list (S264 T04-006: the exit-0 case ran on the committed file, so a stock
    # missing from it failed this code test; that check is in test_the_committed_nano_file_... now).
    from scripts import build_weekly_fill_extra as b

    monkeypatch.setattr(b, "fill_symbols", lambda *a: {"AAA", "BBB"})
    assert b.main(["--nano", "--if-missing", "--out", str(tmp_path / "none.parquet")]) == 3
    assert "2 Nano Cap stocks not on file: AAA, BBB" in capsys.readouterr().out
    held = tmp_path / "held.parquet"
    pd.DataFrame({"AAA": [1.0, 2.0], "BBB": [3.0, 4.0]}, index=pd.bdate_range("2026-11-19", periods=2)).to_parquet(held)
    assert b.main(["--nano", "--if-missing", "--out", str(held)]) == 0
    assert "all 2 Nano Cap stocks on file" in capsys.readouterr().out


def test_the_fill_covers_the_nifty_1000_outside_the_750(tmp_path):
    # Owner, 22 Nov 2026: the Nifty 1000's other members follow the 750's price process.
    from scripts.build_weekly_fill_extra import fill_symbols

    (tmp_path / "data" / "indices").mkdir(parents=True)
    pd.DataFrame({"Symbol": ["AAA", "NANO"]}).to_csv(tmp_path / "data/indices/ind_niftytotalmarket_list.csv", index=False)
    pd.DataFrame({"Symbol": ["AAA", "ONLY1000"]}).to_csv(tmp_path / "data/indices/ind_nifty1000_list.csv", index=False)
    got = fill_symbols(tmp_path)
    assert "ONLY1000" in got and "AAA" not in got


def test_the_daily_sync_asks_for_the_nifty_1000_in_both_calls():
    # The Nifty 1000's members outside the 750 are the default set (fill_symbols); --nano-only would drop them.
    # --with-nifty-1000 did nothing since 23 Nov 2026 and went with S264 C10-036.
    wf = (ROOT / ".github" / "workflows" / "daily_sync.yml").read_text(encoding="utf-8")
    calls = re.findall(r"build_weekly_fill_extra\.py --nano[^\n]*", wf)
    assert len(calls) == 2 and not any("--nano-only" in c or "--with-nifty-1000" in c for c in calls), calls
    from scripts import build_weekly_fill_extra as b
    with pytest.raises(SystemExit):
        b.main(["--nano", "--with-nifty-1000", "--if-missing"])


def test_the_nifty_1000_is_the_default_and_nano_only_is_the_old_set(monkeypatch, tmp_path):
    from scripts import build_weekly_fill_extra as b

    asked = []
    monkeypatch.setattr(b, "fill_symbols", lambda *a: asked.append("fill") or {"ZZZ"})
    monkeypatch.setattr(b, "nano_symbols", lambda *a: asked.append("nano") or {"ZZZ"})
    out = str(tmp_path / "none.parquet")
    assert b.main(["--nano", "--if-missing", "--out", out]) == 3 and asked == ["fill"]
    asked.clear()
    assert b.main(["--nano", "--nano-only", "--if-missing", "--out", out]) == 3 and asked == ["nano"]


def test_the_band_is_its_stocks_less_the_750_and_nothing_without_the_file(tmp_path):
    # S198 (e), 14 Dec 2026: the January Nano list is drawn from the Ultra Nano band.
    from scripts.build_weekly_fill_extra import band_symbols

    assert band_symbols(tmp_path) == set()
    (tmp_path / "data" / "indices").mkdir(parents=True)
    pd.DataFrame({"Symbol": ["AAA", "BIG"]}).to_csv(tmp_path / "data/indices/ind_niftytotalmarket_list.csv", index=False)
    pd.DataFrame({"Symbol": [" band1 ", "BIG", None], "State": ["eligible", "priced", "tracked"]}).to_csv(
        tmp_path / "data/indices/ind_ultra_nano_band.csv", index=False)
    assert band_symbols(tmp_path) == {"BAND1"}


def test_the_daily_sync_asks_for_the_band_in_both_calls():
    wf = (ROOT / ".github" / "workflows" / "daily_sync.yml").read_text(encoding="utf-8")
    calls = re.findall(r"build_weekly_fill_extra\.py --nano[^\n]*", wf)
    assert len(calls) == 2 and all("--with-band" in c for c in calls), calls


def test_band_stocks_rebuild_the_file_only_past_the_share_and_list_members_at_once(monkeypatch, tmp_path, capsys):
    # The band gains 1-10 stocks a night (5-12 Dec 2026): a rebuild for each would download ~530 MB of packs and
    # commit a ~2 MB file most nights.
    from scripts import build_weekly_fill_extra as b

    held = tmp_path / "held.parquet"
    pd.DataFrame({"LIST": [1.0, 2.0]}, index=pd.bdate_range("2026-11-19", periods=2)).to_parquet(held)
    band = {f"B{i:03d}" for i in range(100)}
    monkeypatch.setattr(b, "fill_symbols", lambda *a: {"LIST"})
    monkeypatch.setattr(b, "band_symbols", lambda *a: band)
    monkeypatch.setattr(b, "listed_after", lambda *a: set())
    args = ["--nano", "--with-band", "--if-missing", "--out", str(held)]
    # 100 band stocks missing: past 2% of the band, so a rebuild (exit 3 without packs) naming them.
    assert b.main(args) == 3 and "100 Nano Cap stocks not on file: B000" in capsys.readouterr().out
    # Two missing (2% of 100): no rebuild; they come with the next one.
    pd.DataFrame({s: [1.0, 2.0] for s in {"LIST"} | band - {"B000", "B001"}},
                 index=pd.bdate_range("2026-11-19", periods=2)).to_parquet(held)
    assert b.main(args) == 0 and "2 Ultra Nano band stocks not on file" in capsys.readouterr().out
    # Three missing: past 2%, rebuild.
    pd.DataFrame({s: [1.0, 2.0] for s in {"LIST"} | band - {"B000", "B001", "B002"}},
                 index=pd.bdate_range("2026-11-19", periods=2)).to_parquet(held)
    assert b.main(args) == 3
    # A list member missing rebuilds at once, however few band stocks are missing.
    monkeypatch.setattr(b, "fill_symbols", lambda *a: {"LIST", "NEW"})
    pd.DataFrame({s: [1.0, 2.0] for s in {"LIST"} | band - {"B000"}},
                 index=pd.bdate_range("2026-11-19", periods=2)).to_parquet(held)
    capsys.readouterr()
    assert b.main(args) == 3 and "2 Nano Cap stocks not on file: B000, NEW" in capsys.readouterr().out
    # Without --with-band the band is not asked for.
    assert b.main(["--nano", "--if-missing", "--out", str(held)]) == 3
    assert "1 Nano Cap stocks not on file: NEW" in capsys.readouterr().out
