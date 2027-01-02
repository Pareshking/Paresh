"""Stocks the index once held and has since dropped must have prices.

The deep price history is the CURRENT constituents' only. Scored on the index as
it stood, a backtest could then pick from the survivors alone: in 2026, 54 to 98
of the 750 members at each month end had no prices at all, and the ones missing
are the stocks that fell out of the index, which flatters the result.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

import src.engine.pipeline  # noqa: F401  (pipeline first: it and momentum import each other)
from src.engine.membership import load_history, members_on
from src.engine.track_record import finalize_months
from src.loaders import former_members as fm

ROOT = Path(__file__).resolve().parents[1]
IDX = pd.bdate_range("2025-12-01", "2026-03-31")


def _history(aliases=None):
    h = {"baseline": {"date": "2025-12-31", "symbols": ["AAA", "OLDX", "GONE"]},
         "changes": [{"date": "2026-03-30", "added": ["NEWY"], "removed": ["GONE"]}]}
    if aliases:
        h["aliases"] = aliases
    return h


def _frame(*cols):
    return pd.DataFrame({c: np.linspace(100, 110, len(IDX)) for c in cols}, index=IDX).astype("float32")


# ── ticker changes ───────────────────────────────────────────────────────────

def test_a_ticker_change_is_one_continuous_member_when_asked_canonically():
    h = _history({"OLDX": {"new_symbol": "NEWX", "effective": "2026-03-01"}})
    assert members_on(h, "2026-01-30") == {"AAA", "OLDX", "GONE"}                # the raw record
    assert members_on(h, "2026-01-30", canonical=True) == {"AAA", "NEWX", "GONE"}  # prices' name
    assert members_on(_history(), "2026-01-30", canonical=True) == {"AAA", "OLDX", "GONE"}


def test_the_committed_history_treats_heg_as_hegam_throughout():
    h = load_history()
    for day in ("2026-01-30", "2026-08-31", "2026-09-22"):
        raw, canon = members_on(h, day), members_on(h, day, canonical=True)
        assert "HEG" in raw and "HEG" not in canon and "HEGAM" in canon
    assert len(members_on(h, "2026-09-22", canonical=True)) == 750


# ── what needs prices ────────────────────────────────────────────────────────

def test_symbols_needed_is_every_member_ever_the_frame_lacks():
    assert fm.symbols_needed(_history(), ["AAA"]) == ["GONE", "NEWY", "OLDX"]
    assert fm.symbols_needed(_history(), ["AAA", "GONE", "NEWY", "OLDX"]) == []
    assert fm.symbols_needed(None, ["AAA"]) == []


def test_out_of_date_names_an_exit_and_a_return_and_nothing_else():
    # S135: IGLSPIRITS left the index on 13 Nov 2026, between monthly runs.
    assert fm.out_of_date(["GONE", "OLDX"], ["GONE"], ["OLDX"]) == []
    assert fm.out_of_date(["GONE", "OLDX", "IGLSPIRITS"], ["GONE"], ["OLDX"]) == ["IGLSPIRITS"]
    # a name listed unavailable that has rejoined the index is no longer needed
    assert fm.out_of_date(["GONE"], ["GONE"], ["OLDX"]) == ["OLDX"]
    # a priced name that rejoined is harmless: the frame's own column wins
    assert fm.out_of_date(["GONE"], ["GONE", "BACK"], []) == []


def test_the_nightly_sync_rebuilds_the_former_member_file_after_membership():
    wf = (ROOT / ".github" / "workflows" / "daily_sync.yml").read_text(encoding="utf-8")
    step = wf.index("sync_former_member_prices.py --only-if-out-of-date")
    assert wf.index("build_membership_history.py") < step < wf.index("git add -A data/")


def test_with_former_members_adds_only_names_the_record_lists():
    current = _frame("AAA", "NEWY")
    stored = _frame("GONE", "OLDX", "STRAY")           # STRAY was never a member
    out = fm.with_former_members(current, _history(), stored=stored)
    assert list(out.columns) == ["AAA", "NEWY", "GONE", "OLDX"]
    assert out.index.equals(current.index) and str(out["GONE"].dtype) == "float32"


def test_with_no_membership_record_nothing_is_added():
    current = _frame("AAA")
    assert fm.with_former_members(current, None, stored=_frame("GONE")).equals(current)
    assert fm.with_former_members(current, {}, stored=_frame("GONE")).equals(current)


def test_a_name_the_frame_already_has_is_never_overwritten():
    current = _frame("AAA", "GONE")
    out = fm.with_former_members(current, _history(), stored=_frame("GONE", "OLDX").mul(2))
    assert out["GONE"].equals(current["GONE"]) and "OLDX" in out.columns


def test_stored_history_is_aligned_to_the_frames_dates_and_gaps_stay_gaps():
    short = _frame("GONE").iloc[10:30]
    out = fm.with_former_members(_frame("AAA"), _history(), stored=short)
    assert out.index.equals(IDX) and out["GONE"].iloc[:10].isna().all() and out["GONE"].iloc[10:30].notna().all()


# ── industries for the sector cap ────────────────────────────────────────────

def test_industry_follows_the_majority_of_current_members_with_the_same_tv_industry(tmp_path):
    (tmp_path / "idx.csv").write_text(
        "Company Name,Industry,Symbol,Series,ISIN Code\n"
        "a,Healthcare,A1,EQ,x\nb,Healthcare,A2,EQ,x\nc,Chemicals,A3,EQ,x\nd,Metals,B1,EQ,x\n")
    (tmp_path / "tv.csv").write_text(
        "Symbol,TV_Sector,TV_Industry\nA1,Health,Pharma\nA2,Health,Pharma\nA3,Health,Pharma\n"
        "B1,Mat,Steel\nF1,Health,Pharma\nF2,Mat,Steel\nF3,Mat,Other\nF4,Z,Q\n")
    out = fm.industry_for(["F1", "F2", "F3", "F4", "NOPE"], tv_file=tmp_path / "tv.csv",
                          index_file=tmp_path / "idx.csv")
    assert out == {"F1": "Healthcare", "F2": "Metals", "F3": "Metals", "F4": "Other", "NOPE": "Other"}


# ── the committed supplement ─────────────────────────────────────────────────

def test_the_committed_file_prices_every_former_member_it_can_and_names_the_rest():
    meta = json.loads((ROOT / "data" / "former_member_prices.json").read_text(encoding="utf-8"))
    stored = fm.load()
    assert meta["symbols"] == stored.shape[1] and stored.shape[1] > 90
    assert set(meta["unavailable"]).isdisjoint(stored.columns)
    # nothing the record needs is silently absent: it is priced or it is listed
    idx = pd.read_csv(ROOT / "data" / "indices" / "ind_niftytotalmarket_list.csv")
    needed = set(fm.symbols_needed(load_history(), idx["Symbol"]))
    assert needed - set(stored.columns) == set(meta["unavailable"])
    assert stored.index.min() <= pd.Timestamp("2025-01-02")   # a 12-month window before 2026


def test_a_month_end_pool_is_now_almost_entirely_priced():
    h = load_history()
    idx = pd.read_csv(ROOT / "data" / "indices" / "ind_niftytotalmarket_list.csv")
    priced = set(idx["Symbol"]) | set(fm.load().columns)
    for day in ("2025-12-31", "2026-02-27", "2026-05-29", "2026-08-31"):
        pool = members_on(h, day, canonical=True)
        assert len(pool - priced) <= 4, (day, sorted(pool - priced))   # only the merged-away names


# ── a rebuild says it is one ─────────────────────────────────────────────────

def _curve():
    idx = pd.bdate_range("2026-01-01", "2026-03-31")
    return pd.Series(np.linspace(1.0, 1.1, len(idx)), index=idx)


def test_a_forced_rewrite_labels_every_month_a_reconstruction():
    led = {"months": {}, "inception": "2026-01"}
    kw = dict(fingerprint="fp", as_of=pd.Timestamp("2026-04-02"))
    normal, _, _ = finalize_months(led, _curve(), _curve(), **kw)
    forced, added, _ = finalize_months(led, _curve(), _curve(), force=True, **kw)
    assert normal["months"]["2026-03"]["origin"] == "recorded"       # the month that just closed
    assert {forced["months"][k]["origin"] for k in added} == {"backfill"}


def test_the_rebuilt_ledger_is_one_regime_on_the_index_as_it_stood():
    led = json.loads((ROOT / "data" / "track_record.json").read_text(encoding="utf-8"))
    months = led["months"]
    # One regime: each month under the config that governs it. A forward-dated rule (the EMA
    # warm-up from the December 2026 book) gives the months it governs their own fingerprint, so
    # "one config for every month" would fail on the first such freeze (S264).
    from src.engine.track_record import TRACK_RECORD_CONFIG, config_fingerprint_for_month
    assert {k: m["config"] for k, m in months.items()} == {
        k: config_fingerprint_for_month(dict(TRACK_RECORD_CONFIG), k) for k in months}
    assert {m["universe"] for m in months.values()} == {"point_in_time"}
    # The rebuilt months are reconstructions; a month frozen as it closed afterwards is recorded.
    assert {m["origin"] for k, m in months.items() if k <= "2026-08"} == {"backfill"}
    assert {m["origin"] for k, m in months.items() if k > "2026-08"} <= {"recorded", "backfill"}
    first, last = led["rebuilds"][0], led["rebuilds"][-1]
    assert first["membership"].startswith("point in time") and "5b356a6ba93b" in first["replaced_configs"]
    assert set(first["months"]) <= set(months) and first["former_members_unpriceable"]   # Yahoo had none
    assert last["config"] == next(iter(months.values()))["config"]                      # the NSE rebuild


def test_the_nifty_1000s_former_members_are_priced_too(tmp_path, monkeypatch):
    # S194 L2: ENNATURE and IGLSPIRITS were in the Nifty 1000 in November 2026 and left; the
    # former-member file read only the Total Market's record, so their sale had no price.
    import importlib.util

    import pandas as pd

    spec = importlib.util.spec_from_file_location("sfm", ROOT / "scripts" / "sync_former_member_prices.py")
    sfm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sfm)
    listed = tmp_path / "ind_nifty1000_list.csv"
    pd.DataFrame({"Symbol": ["A", "STAY"]}).to_csv(listed, index=False)
    monkeypatch.setattr("src.loaders.extra_universe_loader.NIFTY_1000_PATH", str(listed))
    h1000 = {"baseline": {"date": "2026-10-30", "symbols": ["A", "STAY", "GONE"]},
             "changes": [{"date": "2026-11-17", "added": [], "removed": ["GONE"]}]}
    monkeypatch.setattr("src.engine.index_universe.index_history", lambda key, full: h1000)
    full = {"baseline": {"date": "2021-10-29", "symbols": ["A"]}}
    # A name that left the 1000 and that the Total Market does not list.
    assert sfm.nifty_1000_former(full, ["A"]) == ["GONE"]
    # A name both lists hold is not a former member.
    assert sfm.nifty_1000_former(full, ["A", "STAY"]) == ["GONE"]
    monkeypatch.setattr("src.loaders.extra_universe_loader.NIFTY_1000_PATH", str(tmp_path / "missing.csv"))
    assert sfm.nifty_1000_former(full, ["A"]) == []


def _nifty_1000_former_on(tmp_path, monkeypatch, listed_csv: str):
    import importlib.util

    spec = importlib.util.spec_from_file_location("sfm", ROOT / "scripts" / "sync_former_member_prices.py")
    sfm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sfm)
    listed = tmp_path / "ind_nifty1000_list.csv"
    listed.write_text(listed_csv, encoding="utf-8")
    monkeypatch.setattr("src.loaders.extra_universe_loader.NIFTY_1000_PATH", str(listed))
    h1000 = {"baseline": {"date": "2026-10-30", "symbols": ["A", "STAY", "INDIAGLYCO"]},
             "changes": [{"date": "2026-12-31", "added": [], "removed": ["INDIAGLYCO"]}]}
    monkeypatch.setattr("src.engine.index_universe.index_history", lambda key, full: h1000)
    return lambda current: sfm.nifty_1000_former({"baseline": {"date": "2021-10-29", "symbols": ["A"]}}, current)


def test_a_name_out_of_the_1000_and_still_in_total_market_is_priced(tmp_path, monkeypatch):
    # S278, rehearsal 2: ind_prs11122026.pdf takes INDIAGLYCO out of the Nifty 1000 and the Total Market from 31 Dec.
    # Step 2b applies it to the 1000's list; NSE's Total Market file can still list it that night. Without its price
    # the 1000's frame (its list plus these prices) had no close for it, so its book read it as unpriced, warned
    # "formed without 1 member" and left December unchained (value -0.71% on the 1 Jan clock).
    former = _nifty_1000_former_on(tmp_path, monkeypatch, "Symbol\nA\nSTAY\n")
    assert former(["A", "STAY", "INDIAGLYCO"]) == ["INDIAGLYCO"]   # Total Market lags the notice
    assert former(["A", "STAY"]) == ["INDIAGLYCO"]                 # Total Market follows it


def test_a_1000_list_that_cannot_be_read_adds_no_name(tmp_path, monkeypatch):
    # Without the list every name the 1000 ever held would read as gone: add none, as with no file.
    for unreadable in ("Symbol\n", "Company Name\nA Ltd.\n", ""):
        assert _nifty_1000_former_on(tmp_path, monkeypatch, unreadable)(["A"]) == []


def test_a_750_frame_that_has_the_column_keeps_its_own_prices():
    # S278: A adds names the 750 still holds to the former-member file; the 750's frame keeps its own column.
    current = _frame("AAA", "GONE")
    stored = _frame("GONE").mul(2)
    out = fm.with_former_members(current, _history(), stored=stored)
    assert out.equals(current)


def test_the_file_is_behind_when_it_ends_before_the_newest_close():
    # 1 Dec 2026: the file sat on 13 Nov while NSE's closes ran to 30 Nov; membership alone never rebuilt it.
    stored = _frame("GONE")
    last = stored.index.max()
    assert fm.dates_behind(stored, last + pd.Timedelta(days=17))
    assert not fm.dates_behind(stored, last)
    assert not fm.dates_behind(stored, None) and not fm.dates_behind(pd.DataFrame(), last)


def test_the_nightly_sync_also_rebuilds_on_dates():
    src = (ROOT / "scripts" / "sync_former_member_prices.py").read_text(encoding="utf-8")
    assert "dates_behind(old, newest)" in src and "if not stale and not behind and not short:" in src   # + S263 C-F1


def test_a_stock_that_left_only_the_nano_list_is_a_former_member(monkeypatch):
    # S261, 1 Dec 2026: the former-member file took leavers from the 750's and the Nifty 1000's histories only,
    # so a stock that left only Nano Cap's list had no prices and a replay could not buy it (STLNETWORK in
    # October; PASHUPATI, a 30 Oct member out on 30 Nov, in November).
    import scripts.sync_former_member_prices as sync
    from src.engine import systems
    from src.engine.membership import record_snapshot
    from src.loaders import extra_universe_loader

    h, _ = record_snapshot({}, "2026-09-30", ["KEEP", "LEFT", "HELD750"])
    h, _ = record_snapshot(h, "2026-10-30", ["KEEP", "HELD750"])
    monkeypatch.setattr(systems, "nano_history", lambda *a, **k: h)
    monkeypatch.setattr(extra_universe_loader, "members", lambda *a, **k: pd.DataFrame({"Symbol": ["KEEP"]}))
    # HELD750 counts too (S198 (e), 5 Dec 2026): the Nano pages' frame is Nano's list only, so a former Nano member
    # the 750 holds today (PFIZER, 30 Sep list) had no price for a replay of a month it was eligible in.
    assert sync.nano_former(["HELD750"]) == ["HELD750", "LEFT"]
    monkeypatch.setattr(systems, "nano_history", lambda *a, **k: None)
    assert sync.nano_former(["HELD750"]) == []


def test_a_share_that_left_only_the_nifty_500_is_a_former_member(monkeypatch):
    """S446: a share the Nifty 500 held when NSE took it off, still in the 750, had no price on the pages of the Nifty 500 until the next check."""
    import scripts.sync_former_member_prices as sync
    from src.engine import systems
    from src.engine.extra_universe import SYSTEM_500
    from src.loaders import extra_universe_loader

    h = {"baseline": {"date": "2010-01-01", "symbols": ["KEEP", "HELD750", "LONGGONE"]},
         "changes": [{"date": "2015-03-30", "added": ["LEFT"], "removed": ["LONGGONE"]}, {"date": "2026-03-30", "added": [], "removed": ["LEFT"]},
                     {"date": "2027-01-11", "added": [], "removed": ["HELD750"]}]}
    monkeypatch.setattr(systems, "membership_for", lambda system: h if system == SYSTEM_500 else None)
    monkeypatch.setattr(extra_universe_loader, "nifty_500_members", lambda *a, **k: pd.DataFrame({"Symbol": ["KEEP"]}))
    assert sync.nifty_500_former() == ["HELD750", "LEFT"]           # one gone before the record's first book is not asked for
    monkeypatch.setattr(extra_universe_loader, "nifty_500_members", lambda *a, **k: pd.DataFrame({"Symbol": []}))
    assert sync.nifty_500_former() == []                            # without the list every name would read as gone
    assert "nifty_500_former()" in (ROOT / "scripts" / "sync_former_member_prices.py").read_text(encoding="utf-8").split("def main(")[1]


def test_a_leavers_series_is_carried_on_by_nses_moves(monkeypatch):
    # S263 C-F1, 1 Dec 2026: Screener stops a stock the night it leaves the list; its sale at the next fill read
    # the stale close (13 Nano leavers of 30 Oct ended 29 Oct). NSE's later moves now carry it on, joined by ratio.
    import scripts.sync_former_member_prices as sync

    idx = pd.to_datetime(["2026-10-28", "2026-10-29", "2026-10-30", "2026-11-02"])
    scr = pd.Series([100.0, 110.0, None, None], index=idx)
    nse = pd.Series([50.0, 55.0, 60.5, 66.55], index=idx)          # +10% a day after the join
    out = sync.extend_from_nse(scr, nse)
    assert round(float(out.loc["2026-10-30"]), 2) == 121.0 and round(float(out.loc["2026-11-02"]), 2) == 133.1
    # No NSE close on the join day: left as it was.
    assert sync.extend_from_nse(scr, nse.drop(pd.Timestamp("2026-10-29"))).dropna().index.max() == pd.Timestamp("2026-10-29")
    assert sync.extend_from_nse(scr, None) is scr


def test_fetch_carries_on_only_recent_stale_screener_series(monkeypatch):
    import scripts.sync_former_member_prices as sync

    idx = pd.to_datetime(["2026-10-28", "2026-10-29", "2026-10-30"])
    cols = pd.MultiIndex.from_tuples([("LEFT", "Close"), ("HELD", "Close")])
    store = pd.DataFrame([[10.0, 1.0], [11.0, 1.1], [None, 1.2]], index=idx, columns=cols)
    monkeypatch.setattr(sync.nse_prices, "screener_store", lambda: store)
    monkeypatch.setattr(sync.nse_prices, "middle_close", lambda syms: None)
    monkeypatch.setattr(sync, "newest_close", lambda: pd.Timestamp("2026-10-30"))
    asked = {}

    def tail(symbols, since, until):
        asked["symbols"], asked["since"] = list(symbols), pd.Timestamp(since)
        return pd.DataFrame({"LEFT": [5.5, 6.05]}, index=pd.to_datetime(["2026-10-29", "2026-10-30"]))
    frame, source = sync.fetch(["LEFT", "HELD"], start="2026-10-01", tail=tail)
    assert asked == {"symbols": ["LEFT"], "since": pd.Timestamp("2026-10-29")}
    assert source["LEFT"] == "screener+nse" and round(float(frame.loc["2026-10-30", "LEFT"]), 2) == 12.1
    assert source["HELD"] == "screener"


def test_nse_tail_reads_daily_rows_into_adjusted_closes():
    # The real path in CI: nse_history.read_r2 rows -> one close per stock and day -> adjusted for actions.
    import scripts.sync_former_member_prices as sync
    from src.loaders import nse_history as nh

    rows = []
    for d, c in (("2026-10-29", 55.0), ("2026-10-30", 60.5), ("2026-11-02", 66.55)):
        rows.append({k: None for k in nh.KEEP} | {"date": pd.Timestamp(d), "series": "EQ", "symbol": "LEFT",
                                                  "close": c, "prev_close": c, "high": c, "low": c,
                                                  "volume": 1.0, "value": 1.0})
    prices = pd.DataFrame(rows)[nh.KEEP]
    got = sync.nse_tail(["LEFT"], "2026-10-29", "2026-11-02",
                        read=lambda since, until: (prices, pd.DataFrame(), []))
    assert list(got.columns) == ["LEFT"] and round(float(got.loc["2026-11-02", "LEFT"]), 2) == 66.55

    def no_r2(since, until):
        raise RuntimeError("no credentials")
    assert sync.nse_tail(["LEFT"], "2026-10-29", read=no_r2) is None


def test_nse_tail_adjusts_a_bonus_inside_the_window():
    # PASHUPATI's shape: 3:2 bonus ex 13 Nov 2026 (x0.4); NSE's raw 83.69 -> 35.10 is a +4.8% day, not -58%.
    import scripts.sync_former_member_prices as sync
    from src.loaders import nse_history as nh

    raw = (("2026-11-11", 88.09, 92.72), ("2026-11-12", 83.69, 88.09), ("2026-11-13", 35.10, 33.48), ("2026-11-16", 33.35, 35.10))
    prices = pd.DataFrame([{k: None for k in nh.KEEP} | {"date": pd.Timestamp(d), "series": "EQ", "symbol": "PASH",
                            "close": c, "prev_close": p, "high": c, "low": c, "volume": 1.0, "value": 1.0}
                           for d, c, p in raw])[nh.KEEP]
    acts = pd.DataFrame([{"symbol": "PASH", "series": "EQ", "kind": "bonus", "ex_date": pd.Timestamp("2026-11-13"),
                          "purpose": "Bonus 3:2", "price_factor": 0.4, "face_value": 1.0}])
    got = sync.nse_tail(["PASH"], "2026-11-11", "2026-11-16", read=lambda a, b: (prices, acts, []))["PASH"]
    assert abs(float(got.loc["2026-11-13"]) / float(got.loc["2026-11-12"]) - 1.0488) < 0.002


def test_short_columns_names_recent_leavers_only():
    import scripts.sync_former_member_prices as sync

    idx = pd.date_range("2026-07-01", "2026-11-30", freq="B")
    f = pd.DataFrame({"CURRENT": 1.0, "RECENT": 1.0, "LONGGONE": 1.0}, index=idx)
    f.loc[f.index > "2026-10-29", "RECENT"] = None
    f.loc[f.index > "2026-07-10", "LONGGONE"] = None
    assert sync.short_columns(f, pd.Timestamp("2026-11-30")) == ["RECENT"]


def test_one_sector_map_for_the_record_and_the_backtest(monkeypatch):
    # S263 C-F3/F4 (owner, 2 Dec 2026): today's list, then NSE's own past sector, then TradingView's vote,
    # then a group of its own; never one shared "Other".
    from src.engine import backtest_page as bp
    monkeypatch.setattr(bp, "historical_sectors", lambda: {"LEFTCO": "Realty", "BOTH": "Power"})
    monkeypatch.setattr(fm, "industry_for", lambda syms: {s: ("Chemicals" if s == "VOTED" else "Other") for s in syms})
    sec, unlabelled = bp.industry_map(["NOW", "LEFTCO", "VOTED", "NOPE", "BOTH"], {"NOW": "Healthcare", "BOTH": "Textiles"})
    assert sec["NOW"] == "Healthcare" and sec["BOTH"] == "Textiles"        # today's list first
    assert sec["LEFTCO"] == "Realty"                                       # NSE's past sector before the vote
    assert sec["VOTED"] == "Chemicals" and sec["NOPE"] == "Unlabelled · NOPE" and unlabelled == 1
