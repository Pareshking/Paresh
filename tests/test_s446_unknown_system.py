"""S446, point 1: a key no system has is an error. It was another system, in silence: membership_for("500") answered with
Combined's companies, and the monthly freeze's dry run wrote twelve months of them under the Nifty 500's name."""
from __future__ import annotations

import ast
from pathlib import Path

import pandas as pd
import pytest

from src.engine import extra_universe as xu
from src.engine import systems
from src.loaders import extra_universe_loader as xl

ROOT = Path(systems.__file__).resolve().parents[2]
NOBODY = ["nobody", "", "NANO", "nifty_500", None]
LIST = pd.DataFrame({"Symbol": ["A", "B"], "Company Name": ["A Ltd", "B Ltd"], "Industry": ["X", "X"], "Indices": ["N50", "N50"]})


@pytest.mark.parametrize("key", NOBODY)
def test_an_unknown_key_is_an_error_wherever_a_system_is_chosen(key):
    for ask in (systems.membership_for, xl.extra_members, xl.added_list, systems.inception, systems.ledger_path,
                lambda k: xl.system_universe(k, LIST, LIST.iloc[:0]), lambda k: xl.split_symbols(k, LIST)):
        with pytest.raises((ValueError, KeyError)):
            ask(key)


def test_the_nifty_500_ranks_its_own_500_and_no_page_offers_it():
    """Known to the programs; what a page offers and an address may ask for stays the four (S446, part A)."""
    assert (*xu.SYSTEMS, xu.SYSTEM_500) == xu.RUN and xu.SYSTEM_500 not in xu.SYSTEMS
    own = xl.nifty_500_members()
    assert len(own) == 500 and own["Symbol"].is_unique
    base = pd.DataFrame({"Symbol": [*own["Symbol"], "OUTSIDE"], "Indices": "x"})
    got = xl.system_universe(xu.SYSTEM_500, base, own)
    assert list(got["Symbol"]) == list(own["Symbol"]) and list(got.columns) == list(base.columns)
    assert xl.split_symbols(xu.SYSTEM_500, got) == (list(own["Symbol"]), [])
    assert xl.system_universe(xu.SYSTEM_500, base, own.iloc[:0]).empty, "without NSE's list: none, never the 750"
    dated = systems.members_on(systems.membership_for(xu.SYSTEM_500), pd.Timestamp("2027-01-01"), canonical=True)
    assert dated == set(own["Symbol"])


def test_a_month_before_a_system_was_live_is_worked_out_whenever_it_is_closed():
    """December 2026 of the Nifty 500 would be "recorded" at its freeze; it was worked out. January is the first live month (the user, 2 Jan 2027)."""
    from src.engine import track_record as tr
    days = pd.bdate_range("2026-11-30", "2027-03-02")
    line = pd.Series(range(100, 100 + len(days)), index=days, dtype=float)
    def origins(system, as_of):
        ledger = {"months": {}, "inception": "2026-12"}
        return {k: m["origin"] for k, m in tr.finalize_months(ledger, line[:as_of], line[:as_of], "x", pd.Timestamp(as_of),
                                                              recorded_from=systems.recorded_from(system))[0]["months"].items()}
    assert origins(xu.SYSTEM_500, "2027-01-04") == {"2026-12": "backfill"}
    assert origins(xu.SYSTEM_500, "2027-02-02") == {"2026-12": "backfill", "2027-01": "recorded"}
    assert origins(xu.SYSTEM_500, "2027-03-02")["2026-12"] == "backfill", "also when it is written later"
    for s in xu.SYSTEMS:
        assert systems.recorded_from(s) is None and origins(s, "2027-01-04") == {"2026-12": "recorded"}


def test_a_live_month_waits_for_every_close_and_a_worked_out_one_does_not(monkeypatch):
    """RELINFRA had no close on 31 December 2025 and 30 January 2026: it traded on Mondays only."""
    import importlib
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    freeze = importlib.import_module("update_track_record")
    days = pd.bdate_range("2026-12-01", "2027-03-31")
    px = pd.DataFrame({"A": 1.0, "B": 1.0}, index=days)
    px.loc["2027-01-20":"2027-01-29", "B"] = float("nan")          # around the signal day of February's portfolio
    who = {"baseline": {"date": "2026-01-01", "symbols": ["A", "B"]}, "changes": [], "aliases": {}}
    def ask(live, frozen=()):
        return freeze._gaps(px, who, pd.Period("2027-01", "M"), 3, set(frozen), live)
    named, gaps = ask(None)
    assert not named and [v for v in gaps.values()] == [["B"]], "no such date: every month waits, as the Nifty 1000's"
    assert ask(pd.Period("2027-02", "M")) == (named, gaps), "February is live: it waits"
    assert ask(pd.Period("2027-03", "M")) == (gaps, named), "February worked out: named, and made"
    assert ask(None, ["2027-02"]) == ({}, {}), "a frozen month blocks nothing"


def test_every_system_is_known_and_answers_as_before():
    """The four there are: each with the list the scripts chose for it by hand until now."""
    for s in xu.SYSTEMS:
        assert xu.known(s) == s
        was = pd.DataFrame(columns=["Symbol"]) if s == xu.SYSTEM_750 else xl.nifty_1000_members() if s == xu.SYSTEM_1000 else xl.members()
        pd.testing.assert_frame_equal(xl.added_list(s), was)
        pd.testing.assert_frame_equal(xl.extra_members(s).reset_index(drop=True), was)
    base = xl.nifty_1000_members().iloc[:0]
    assert xl.system_universe(xu.SYSTEM_750, base, xl.members()).equals(xl.system_universe(xu.SYSTEM_750, base, xl.added_list(xu.SYSTEM_750)))


def test_no_script_chooses_a_list_with_an_otherwise():
    """`nifty_1000_members() if system == SYSTEM_1000 else members()` gives every other key the smaller companies."""
    for name in ("precompute_systems", "update_track_record", "nse_compare"):
        tree = ast.parse((ROOT / "scripts" / f"{name}.py").read_text(encoding="utf-8"))
        calls = {n.func.attr for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}
        assert "added_list" in calls and not calls & {"members", "nifty_1000_members"}, name


def test_the_500s_momentum_record_is_the_monthly_file_itself():
    # data/momentum_health.csv is the Nifty 500's own members against their average: a second file would be a copy.
    from src.engine import system_momentum as sm
    from src.engine.extra_universe import SYSTEM_500, SYSTEM_1000
    assert sm.path(SYSTEM_500).name == "momentum_health.csv" and SYSTEM_500 not in sm.SYSTEMS
    assert sm.path(SYSTEM_1000).name == "momentum_health_1000.csv"
    assert {"top", sm.BENCH_COLUMN} <= set(sm.read(SYSTEM_500).columns)


def test_the_live_months_note_leaves_the_worked_out_months_out(monkeypatch):
    # RELINFRA traded on Mondays only to January 2026: a worked-out month goes on without its close, so no page names it.
    import pandas as pd

    from src.engine import model_record as mr
    asked = {}
    monkeypatch.setattr(mr, "unpriced_members", lambda *a, skip=(), **k: asked.update(skip=list(skip)) or {})
    monkeypatch.setattr(mr, "run_backtest", lambda *a, **k: {"equity_curve": pd.Series(dtype=float)}, raising=False)
    days = pd.bdate_range("2025-06-02", "2027-01-29")
    close = pd.DataFrame({"AAA": 100.0}, index=days)
    monkeypatch.setattr(mr, "record_frame", lambda *a, **k: (close, {}))
    monkeypatch.setattr(mr.former_members, "with_former_members", lambda frame, membership: frame)
    mr.record_run_uncached(close, pd.Series(100.0, index=days), "500")
    assert asked["skip"] == [str(m) for m in pd.period_range("2026-01", "2026-12", freq="M")], "January 2027 is live: a member without a close is named"
