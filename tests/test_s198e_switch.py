"""S198 (e) PR 2: the January 2027 switch in the list, the membership, the record's cap and the freeze.

- scripts/build_extra_universe.py builds the 30 Dec 2026 list by the Ultra Nano Cap rule (₹1,000 Cr and more
  outside the Nifty 1000; tracked to ₹500 Cr), never on a short Nifty 1000 file; the lists to December stay the
  ₹2,000 Cr list outside the 750 (plan: docs/archive/S198E_PLAN_2026-12-05.md, D1, D5).
- nano's industry cap reads NSE's sector from the January 2027 book, in the record (model_record.record_cap) and in
  Actions' plan (actions.system_industry); every earlier book keeps the labels it was struck with (S226, D2).
- Combined ends with December 2026: it never takes an Ultra Nano Cap list, and no later month is frozen (D4).
"""
from __future__ import annotations

import json
from datetime import date
from types import SimpleNamespace

import pandas as pd
import pytest

import scripts.build_extra_universe as bxu
from src.engine import model_record as mr
from src.engine import systems
from src.engine import ultra_nano as un
from src.engine.extra_universe import SYSTEM_750, SYSTEM_1000, SYSTEM_COMBINED, SYSTEM_NANO

CR = 1e7


def _caps(rows):
    return pd.DataFrame(rows, columns=["symbol", "series", "mcap", "category", "security"])


# ── The list ──────────────────────────────────────────────────────────────────


def test_the_ultra_nano_rule_starts_with_the_list_that_signals_january_2027():
    assert not bxu.ultra_nano_rule(date(2026, 11, 30))     # the December book's list: ₹2,000 Cr outside the 750
    assert bxu.ultra_nano_rule(date(2026, 12, 30))         # the January book's (S245: the second-last session)
    assert bxu.ultra_nano_rule(date(2027, 1, 28))


def test_the_last_lists_members_carry_into_the_tracked_band():
    assert bxu.previous_states([]) == {}
    # December's ₹2,000 Cr list: its members count as eligible, so one at ₹500-1,000 Cr on 30 Dec is tracked (D5).
    assert bxu.previous_states([{"symbols": ["OLD"]}, {"symbols": ["A", "B"]}]) == {"A": un.ELIGIBLE, "B": un.ELIGIBLE}
    assert bxu.previous_states([{"symbols": ["A"], "tracked": ["T"]}]) == {"A": un.ELIGIBLE, "T": un.TRACKED}


def test_the_list_holds_the_eligible_stocks_and_names_the_tracked_ones():
    caps = _caps([
        ("IN1000", "EQ", 5_000 * CR, "Listed", "In 1000 Ltd"),     # its own system, whatever its size
        ("BIG", "EQ", 3_000 * CR, "Listed", "Big Ltd"),
        ("ELIG", "EQ", 1_200 * CR, "Listed", "Elig Ltd"),
        ("KOVAI", "EQ", 1_100 * CR, "Permitted", "Kovai Ltd"),     # on BSE, traded on NSE by permission (owner, 27 Dec 2026)
        ("PRICED", "EQ", 900 * CR, "Listed", "Priced Ltd"),        # priced, never listed
        ("WAS", "EQ", 600 * CR, "Listed", "Was Ltd"),              # a member last month: tracked, not listed
        ("NEVER", "EQ", 600 * CR, "Listed", "Never Ltd"),          # never a member, under ₹800 Cr: nothing
        ("WASSMALL", "EQ", 400 * CR, "Listed", "Gone Ltd"),        # under ₹500 Cr: out
    ])
    listed, tracked = bxu.ultra_nano_list(caps, {"IN1000"}, {"WAS": un.ELIGIBLE, "WASSMALL": un.ELIGIBLE},
                                          {"BIG": {"TV_Sector": "Finance"}})
    assert list(listed["Symbol"]) == ["BIG", "ELIG", "KOVAI"]
    assert "KOVAI" not in set(bxu.xu.members(caps, set())["Symbol"])          # the lists to December 2026 keep their screen
    assert tracked == ["WAS"]
    assert list(listed.columns) == list(bxu.xu.members(caps, set()).columns)


def _wire_build(tmp_path, monkeypatch, *, day, n1000, caps, months=None):
    listing = tmp_path / "ind_nanocap_list.csv"
    listing.write_text("Symbol\nOLD\n")
    history = tmp_path / "nanocap_membership.json"
    history.write_text(json.dumps({"schema_version": 1, "months": months or {"2026-11-30": {
        "effective_from": "2026-12-01", "count": 2, "unclassified": 0, "symbols": ["BIG", "WAS"]}}}))
    n1000_file = tmp_path / "ind_nifty1000_list.csv"
    n1000_file.write_text("Symbol\n" + "\n".join(n1000) + "\n")
    from src.engine import index_notices    # made-up lists: NSE's real notices (S309 L0) are not theirs
    monkeypatch.setattr(index_notices, "NIFTY_1000_LEDGER", tmp_path / "no_notices.json")

    class Reader:
        def __init__(self, archive):
            pass

        def resolve_current(self, dataset, as_of):
            return "key"

        def read_parquet(self, key):
            return caps

    import src.storage.r2 as r2
    import src.storage.reader as reader
    monkeypatch.setattr(bxu, "LIST_PATH", listing)
    monkeypatch.setattr(bxu, "HISTORY_PATH", history)
    monkeypatch.setattr(bxu, "NIFTY_1000", n1000_file)
    monkeypatch.setattr(bxu, "BAND", tmp_path / "no_band.csv")
    monkeypatch.setattr(bxu, "EQUITY_LIST", tmp_path / "absent.csv")
    monkeypatch.setattr(r2, "R2Config", SimpleNamespace(from_env=lambda: None))
    monkeypatch.setattr(r2, "R2Archive", lambda config: None)
    monkeypatch.setattr(reader, "R2DatasetReader", Reader)
    monkeypatch.setattr(bxu, "present_dates", lambda archive, dataset: [])
    monkeypatch.setattr(bxu, "_total_market", lambda day=None: {"TM750"})
    monkeypatch.setattr(bxu, "_classification", lambda: {})
    monkeypatch.setattr(bxu.xu, "membership_day", lambda dates, today: day)
    # The made-up history is not judged by the machine's date (S309 L3, tested in test_s309_freeze_guards.py): from
    # 22:30 IST on 30 Dec 2026 it lacks the list then due, and main() says so with exit 2.
    monkeypatch.setattr(bxu, "due_signal_day", lambda now=None: None)
    return listing, history


_SWITCH_CAPS = _caps([
    ("TM750", "EQ", 9_000 * CR, "Listed", "In the 750"),
    ("NOWIN1000", "EQ", 4_000 * CR, "Listed", "Joins the Nifty 1000"),
    ("BIG", "EQ", 3_000 * CR, "Listed", "Big Ltd"),
    ("NEW", "EQ", 1_100 * CR, "Listed", "New Ltd"),
    ("WAS", "EQ", 700 * CR, "Listed", "Was Ltd"),
])
_FULL_1000 = ["NOWIN1000"] + [f"N{i}" for i in range(bxu.NIFTY_1000_MIN)]


def test_the_30_dec_list_is_built_by_the_ultra_nano_rule(tmp_path, monkeypatch, capsys):
    listing, history = _wire_build(tmp_path, monkeypatch, day=date(2026, 12, 30), n1000=_FULL_1000,
                                   caps=_SWITCH_CAPS)
    assert bxu.main([]) == 0
    entry = json.loads(history.read_text())["months"]["2026-12-30"]
    assert entry["effective_from"] == "2027-01-01"
    assert entry["symbols"] == ["BIG", "NEW"]                   # the 750 and the Nifty 1000 left out
    assert entry["rule"] == bxu.ULTRA_NANO and entry["floor_cr"] == un.BUY_FLOOR_CR
    assert entry["tracked"] == ["WAS"]                           # on December's list, ₹700 Cr on 30 Dec
    assert list(pd.read_csv(listing)["Symbol"]) == ["BIG", "NEW"]
    assert "by the Ultra Nano Cap rule" in capsys.readouterr().out


def test_a_december_list_is_the_2000_cr_list_and_needs_no_nifty_1000(tmp_path, monkeypatch):
    listing, history = _wire_build(tmp_path, monkeypatch, day=date(2026, 11, 30), n1000=[], caps=_SWITCH_CAPS,
                                   months={"2026-10-30": {"effective_from": "2026-11-02", "count": 2,
                                                          "unclassified": 0, "symbols": ["BIG", "NOWIN1000"]}})
    assert bxu.main([]) == 0
    entry = json.loads(history.read_text())["months"]["2026-11-30"]
    assert entry["symbols"] == ["NOWIN1000", "BIG"]              # ₹2,000 Cr and more outside the 750 only
    assert "rule" not in entry and "tracked" not in entry


def test_the_first_ultra_nano_list_is_checked_against_the_band_not_decembers_list(tmp_path, monkeypatch, capsys):
    """December's ₹2,000 Cr list follows another rule; the nightly band follows this one."""
    listing, history = _wire_build(tmp_path, monkeypatch, day=date(2026, 12, 30), n1000=_FULL_1000,
                                   caps=_SWITCH_CAPS)
    band = tmp_path / "band.csv"
    pd.DataFrame({"Symbol": ["B1", "B2", "B3", "P1"], "State": [un.ELIGIBLE] * 3 + [un.PRICED]}).to_csv(band, index=False)
    assert bxu.band_eligible(band) == 3 and bxu.band_eligible(tmp_path / "none.csv") == 0
    monkeypatch.setattr(bxu, "BAND", band)
    assert bxu.main([]) == 1                                     # 2 against the band's 3: refused
    assert "gave 2 stocks against 3" in capsys.readouterr().out
    assert "2026-12-30" not in json.loads(history.read_text())["months"]


def test_a_short_nifty_1000_file_builds_no_ultra_nano_list(tmp_path, monkeypatch, capsys):
    listing, history = _wire_build(tmp_path, monkeypatch, day=date(2026, 12, 30), n1000=_FULL_1000[:500],
                                   caps=_SWITCH_CAPS)
    before = (listing.read_bytes(), history.read_bytes())
    assert bxu.main([]) == 1
    assert (listing.read_bytes(), history.read_bytes()) == before
    assert f"holds 500 stocks, under {bxu.NIFTY_1000_MIN}" in capsys.readouterr().out


# ── The ranking's list and the membership ─────────────────────────────────────


def test_the_ranking_drops_a_list_member_now_in_the_nifty_1000_only_under_the_new_rule(tmp_path, monkeypatch):
    from src.loaders import extra_universe_loader as xl
    path = tmp_path / "nanocap_membership.json"
    path.write_text(json.dumps({"months": {"2026-11-30": {"effective_from": "2026-12-01", "symbols": ["A"]}}}))
    assert xl.list_rule(str(path)) == ""
    path.write_text(json.dumps({"months": {"2026-12-30": {"effective_from": "2027-01-01", "symbols": ["A"],
                                                          "rule": "ultra_nano"}}}))
    assert xl.list_rule(str(path)) == xl.ULTRA_NANO == bxu.ULTRA_NANO
    nano = pd.DataFrame({"Symbol": ["A", "JOINED", "B"]})
    monkeypatch.setattr(xl, "fetch_nifty_1000_members", lambda: pd.DataFrame({"Symbol": ["JOINED", "X"]}))
    assert list(xl.outside_nifty_1000(nano)["Symbol"]) == ["A", "B"]
    monkeypatch.setattr(xl, "fetch_nifty_1000_members", lambda: pd.DataFrame(columns=["Symbol"]))
    assert list(xl.outside_nifty_1000(nano)["Symbol"]) == ["A", "JOINED", "B"]   # no file: ranked as built


def _nano_file(tmp_path):
    path = tmp_path / "nanocap_membership.json"
    path.write_text(json.dumps({"months": {
        "2026-11-30": {"effective_from": "2026-12-01", "symbols": ["OLD1", "OLD2"]},
        "2026-12-30": {"effective_from": "2027-01-01", "symbols": ["NEW1"], "rule": "ultra_nano",
                       "tracked": ["OLD2"]},
    }}))
    return path


def test_combined_never_takes_an_ultra_nano_list(tmp_path):
    path = _nano_file(tmp_path)
    full = systems.nano_history(path)
    early = systems.nano_history(path, before_switch=True)
    assert len(full["changes"]) > len(early["changes"]) or full != early
    assert "NEW1" not in json.dumps(early)
    assert "NEW1" in json.dumps(full)


def test_combined_ends_with_december_2026_and_the_others_run_on():
    assert systems.last_month(SYSTEM_COMBINED) == pd.Period("2026-12", freq="M")
    assert all(systems.last_month(s) is None for s in (SYSTEM_750, SYSTEM_1000, SYSTEM_NANO))


def test_no_month_after_a_systems_last_is_frozen():
    from src.engine.track_record import finalize_months
    days = pd.bdate_range("2026-11-02", "2027-02-26")
    curve = pd.Series(1.0 + 0.001 * pd.RangeIndex(len(days)), index=days)
    def ledger():
        return {"schema_version": 1, "inception": "2026-11", "months": {}}
    _, added, _ = finalize_months(ledger(), curve, curve, lambda p: "cfg", pd.Timestamp("2027-02-26"),
                                  until=pd.Period("2026-12", freq="M"))
    assert added == ["2026-11", "2026-12"]
    _, added, _ = finalize_months(ledger(), curve, curve, lambda p: "cfg", pd.Timestamp("2027-02-26"))
    assert added == ["2026-11", "2026-12", "2027-01"]


# ── nano's cap on NSE's sector from the January 2027 book (S226) ──────────────


@pytest.fixture
def labels(monkeypatch):
    """Today's record labels, a recorded TradingView change, and NSE's sectors, for four stocks."""
    old = {"A": "Finance", "B": "Finance", "C": "Pharma", "D": "Unlabelled · D"}
    monkeypatch.setattr(mr, "record_sector_map", lambda syms, system=None: {s: old[s] for s in syms})
    history = {"2026-11-15": {"A": "Banks"}, "2026-12-10": {"C": "Chemicals", "D": "Old D"}}
    monkeypatch.setattr(mr, "record_sector_history", lambda syms, system=None, now=None: history)
    from src.loaders import nse_classification
    monkeypatch.setattr(nse_classification, "sector_map", lambda: {"A": "Financial Services", "B": "Capital Goods",
                                                                   "C": "Healthcare"})
    return old


def test_the_750_and_the_nifty_1000_cap_as_before(labels):
    for system in (SYSTEM_750, SYSTEM_1000, SYSTEM_COMBINED, None):
        now, before = mr.record_cap(list("ABCD"), system)
        assert now == labels and before == mr.record_sector_history(list("ABCD"))
        assert mr.nse_cap_since(system) is None


def test_nano_caps_on_nses_sector_from_the_january_book_and_earlier_books_keep_their_labels(labels):
    assert mr.nse_cap_since(SYSTEM_NANO) == pd.Timestamp("2026-12-01")
    now, before = mr.record_cap(list("ABCD"), SYSTEM_NANO)
    # From the January 2027 book: NSE's sector, today's label where NSE names none.
    assert now == {"A": "Financial Services", "B": "Capital Goods", "C": "Healthcare", "D": "Unlabelled · D"}
    # Every signal before 1 Dec 2026 caps under the old labels in force then, as whole maps.
    assert before["2026-11-15"] == {**labels, "A": "Banks"}
    assert before["2026-12-01"] == {**labels, "C": "Chemicals", "D": "Old D"}    # the old map just before 1 Dec
    # After the switch a TradingView change moves only the names NSE gives no sector.
    assert before["2026-12-10"] == {**now, "D": "Old D"}
    assert set(before) == {"2026-11-15", "2026-12-01", "2026-12-10"}


def test_without_the_key_nano_caps_as_before(labels):
    from src.engine.track_record import TRACK_RECORD_CONFIG
    cfg = {k: v for k, v in TRACK_RECORD_CONFIG.items() if k != "nse_sector_cap_from"}
    assert mr.record_cap(list("ABCD"), SYSTEM_NANO, cfg) == (labels, mr.record_sector_history(list("ABCD")))


def test_the_key_is_in_the_fingerprint_of_january_2027_and_no_earlier_month():
    from src.engine.track_record import BOOK_MONTH_KEYS, TRACK_RECORD_CONFIG as cfg, config_for_month
    assert "nse_sector_cap_from" in BOOK_MONTH_KEYS
    assert "nse_sector_cap_from" not in config_for_month(cfg, "2026-12")
    assert config_for_month(cfg, "2027-01")["nse_sector_cap_from"] == "2027-01"


def test_the_december_book_caps_under_the_old_labels_and_the_january_book_under_nses():
    """On the engine: a book signalled before 1 Dec 2026 (the December book, 30 Nov) replays exactly as under the
    old labels; the January book (signalled 30 Dec, bought 31 Dec, S245) is capped under NSE's."""
    from src.engine.backtester import run_backtest
    from tests._synthetic import walk

    # To February 2027: the reported window is the completed months, so January's book needs January's end.
    px = walk(800, 40, 11, end="2027-02-26", drift=0, vol=1, additive=True)
    cols = list(px.columns)
    nse = {c: ("A" if i < 20 else f"G{i}") for i, c in enumerate(cols)}       # 20 names in one sector: 8 kept
    old = {c: f"B{i}" for i, c in enumerate(cols)}                           # each its own group
    kw = dict(top_n=20, rebal_freq=21, ema_period=20, high_pct=0.0, cost_bps=30.0, buffer_n=30)
    was = run_backtest("s198e_cap_old", px, sector_map=old, **kw)["tradebook"]
    now = run_backtest("s198e_cap_new", px, sector_map=nse, sector_before={"2026-12-01": old}, **kw)["tradebook"]

    def books(tb):
        held = tb[tb["Action"].str.contains("BUY|HOLD")]
        return {pd.Timestamp(ps): sorted(g["Symbol"]) for ps, g in held.groupby("Period Start")}

    plain = books(run_backtest("s198e_cap_plain", px, sector_map=nse, **kw)["tradebook"])
    a, b = books(was), books(now)
    early = [ps for ps in a if ps <= pd.Timestamp("2026-12-01")]
    assert pd.Timestamp("2026-12-01") in early and len(early) >= 5
    assert all(a[ps] == b[ps] for ps in early)
    assert any(a[ps] != plain[ps] for ps in early)          # without the history the early books would move
    jan = pd.Timestamp("2026-12-31")
    assert sum(nse[s] == "A" for s in a[jan]) > 8 >= sum(nse[s] == "A" for s in b[jan])    # 11 uncapped, 8 capped


def test_actions_plan_groups_nano_by_nses_sector_once_given():
    from src.engine.actions import system_industry
    ind = pd.Series(["Finance", "Pharma", "Metals"])
    tv = pd.Series(["Banks", "", "Steel"])
    nse = pd.Series(["Financial Services", None, ""])
    assert list(system_industry(ind, tv, SYSTEM_NANO)) == ["Banks", "Pharma", "Steel"]
    assert list(system_industry(ind, tv, SYSTEM_NANO, nse)) == ["Financial Services", "Pharma", "Steel"]
    assert list(system_industry(ind, tv, SYSTEM_COMBINED, nse)) == ["Banks", "Pharma", "Steel"]
    assert system_industry(ind, tv, SYSTEM_750, nse) is ind


def test_the_app_switches_the_plan_with_the_record():
    """app.py gives the plan NSE's sector from model_record.nse_cap_since, the date record_cap switches on."""
    from pathlib import Path
    app = (Path(__file__).resolve().parents[1] / "app.py").read_text(encoding="utf-8")
    block = app[app.index("from src.engine.model_record import nse_cap_since"):app.index("system_name = SYSTEM_NAMES")]
    assert "fetch_sector_map()" in block and "adj_close.index.max() >= _nse_since" in block
    assert block.count("system_industry(") == 2       # Industry with NSE's sector; TV_Sector stays TradingView's


def test_only_ultra_nano_admits_the_shares_nse_permits():
    """Owner, 27 Dec 2026 (F97): from the January list, for Ultra Nano alone. A fund, an SME share or one under NSE's
    other series stays out, permitted or not; a holding NSE only permits is sold by the same floor as any other."""
    caps = _caps([
        ("KOVAI", "EQ", 8_000 * CR, "Permitted", "Kovai Ltd"), ("LISTED", "EQ", 3_000 * CR, "Listed", "Listed Ltd"),
        ("SMEP", "ST", 3_000 * CR, "Permitted", "Sme Ltd"), ("BZP", "BZ", 3_000 * CR, "Permitted", "Bz Ltd"),
        ("GOLDBEES", "EQ", 3_000 * CR, "Permitted", "Gold ETF"), ("LOWP", "EQ", 700 * CR, "Permitted", "Low Ltd")])
    assert list(bxu.xu.members(caps, set())["Symbol"]) == ["LISTED"]                    # the > ₹2,000 Cr list's screen
    exact = un.screened_caps(caps)
    assert set(exact.index) == {"KOVAI", "LISTED", "LOWP"}
    assert un.classify(exact, set(), {"LOWP": un.ELIGIBLE}) == {
        "KOVAI": un.ELIGIBLE, "LISTED": un.ELIGIBLE, "LOWP": un.TRACKED}
    assert set(un.sell_at_rebalance(["KOVAI", "LOWP"], un.classify(exact, set(), {"LOWP": un.ELIGIBLE}), set(), exact)) == {"LOWP"}


def test_a_list_built_for_december_leaves_them_out(tmp_path, monkeypatch):
    caps = _caps([("BIG", "EQ", 3_000 * CR, "Listed", "Big Ltd"), ("KOVAI", "EQ", 8_000 * CR, "Permitted", "Kovai Ltd"),
                  ("WAS", "EQ", 2_100 * CR, "Listed", "Was Ltd")])
    listing, _ = _wire_build(tmp_path, monkeypatch, day=date(2026, 11, 30), n1000=["X"], caps=caps, months={"2026-10-30": {
        "effective_from": "2026-11-01", "count": 2, "unclassified": 0, "symbols": ["BIG", "WAS"]}})
    assert bxu.build(["--force"]) == 0
    assert set(pd.read_csv(listing)["Symbol"]) == {"BIG", "WAS"}
