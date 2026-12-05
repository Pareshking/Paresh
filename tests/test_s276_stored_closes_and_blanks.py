"""S276: the append keeps stored closes whatever the order, fills a blank on file, and both R2 checks see blanks.

Found 5 Dec 2026 while tracing NSE closes missing from the two-year file: merge_sessions put the stored file and
the re-read in one frame, sorted it and kept the first row of each date. sort_index's default sort is not stable,
so on a long overlap the re-read replaced the stored close on about half the dates; and the two R2 checks
(--rehearse-append, --verify-r2) compared closes by difference, which cannot see a value against a blank.
"""
from __future__ import annotations

import sys
import types

import pandas as pd

from src.loaders import nse_history as nh
from src.loaders import nse_prices as npx

NO_ACTIONS = pd.DataFrame(columns=npx.ACTION_COLS)


def _snp(monkeypatch, needed=("AAA", "BBB")):
    from scripts import sync_nse_prices as snp

    monkeypatch.setattr(snp, "needed", lambda notes, nifty_1000=False: list(needed))
    return snp


def _rows(frame: pd.DataFrame) -> pd.DataFrame:
    """A wide close frame as the long rows read_r2 returns (blank cells are not rows)."""
    out = [[day, "CM", "EQ", sym, c, c, c, c, 1, 1.0]
           for day, row in frame.iterrows() for sym, c in row.items() if pd.notna(c)]
    return pd.DataFrame(out, columns=nh.KEEP)


def test_stored_closes_win_on_a_long_overlap(monkeypatch):
    # 40 overlapping dates: the old concat + sort_index + keep="first" let the re-read win on 23 of them.
    snp = _snp(monkeypatch, needed=("AAA",))
    days = pd.bdate_range("2026-01-01", periods=40)
    stored = pd.DataFrame({"AAA": [100.0 + i for i in range(40)]}, index=days)
    reread = _rows(stored + 1000.0)
    merged, _, added = snp.merge_sessions(stored, NO_ACTIONS, reread, pd.DataFrame(), {})
    assert added == 0
    pd.testing.assert_series_equal(merged["AAA"], stored["AAA"], check_freq=False, check_names=False)


def test_a_blank_on_file_is_filled_and_no_stored_close_moves(monkeypatch):
    snp = _snp(monkeypatch)
    days = pd.DatetimeIndex(["2026-12-01", "2026-12-02"])
    stored = pd.DataFrame({"AAA": [10.0, 10.5], "BBB": [None, 20.5]}, index=days)   # 1 Dec BBB blank on file
    reread = pd.concat([_rows(pd.DataFrame({"AAA": [99.0, 99.0], "BBB": [20.0, 99.0]}, index=days)),
                        _rows(pd.DataFrame({"AAA": [11.0], "BBB": [21.0]}, index=pd.DatetimeIndex(["2026-12-03"])))])
    merged, _, added = snp.merge_sessions(stored, NO_ACTIONS, reread, pd.DataFrame(), {})
    assert added == 1 and merged.index.is_monotonic_increasing
    assert list(merged["AAA"]) == [10.0, 10.5, 11.0]       # stored closes kept
    assert list(merged["BBB"]) == [20.0, 20.5, 21.0]       # the blank filled from the re-read


def test_presence_counts_both_ways(monkeypatch):
    snp = _snp(monkeypatch)
    days = pd.DatetimeIndex(["2026-12-01", "2026-12-02"])
    stored = pd.DataFrame({"AAA": [10.0, None], "BBB": [20.0, 20.5]}, index=days)
    read = pd.DataFrame({"AAA": [10.0, 10.5], "BBB": [None, 20.5]}, index=days)
    assert snp.presence(read, stored) == (1, 1)            # BBB 1 Dec lost; AAA 2 Dec blank on file
    assert snp.presence(stored, stored) == (0, 0)


def _stub_r2(monkeypatch, snp, committed: pd.DataFrame, on_r2: pd.DataFrame):
    monkeypatch.setattr(snp.npx, "load", lambda: {"closes": committed, "actions": NO_ACTIONS, "notes": {}})
    monkeypatch.setattr(snp.nh, "r2_days", lambda archive, dataset=None: {d.date() for d in on_r2.index})
    monkeypatch.setattr(snp.nh, "read_r2", lambda since, until, **kw: (_rows(on_r2), NO_ACTIONS, []))
    fake = types.ModuleType("src.storage.r2")
    fake.R2Archive = lambda config: object()
    fake.R2Config = types.SimpleNamespace(from_env=lambda: None)
    monkeypatch.setitem(sys.modules, "src.storage.r2", fake)


def test_the_rehearsal_fails_on_a_blank_the_re_read_fills(monkeypatch, capsys):
    snp = _snp(monkeypatch)
    days = pd.bdate_range("2026-11-25", periods=5)
    on_r2 = pd.DataFrame({"AAA": [10.0, 10.1, 10.2, 10.3, 10.4], "BBB": [20.0, 20.1, 20.2, 20.3, 20.4]}, index=days)
    committed = on_r2.copy()
    committed.iloc[-1, 1] = None                           # BBB blank on the last session, R2 has 20.4
    _stub_r2(monkeypatch, snp, committed, on_r2)
    assert snp.rehearse_append(sessions=5) == 1
    assert "0 closes differ" in capsys.readouterr().out    # the old check would have passed
    _stub_r2(monkeypatch, snp, on_r2, on_r2)
    assert snp.rehearse_append(sessions=5) == 0


def test_verify_r2_fails_on_a_close_r2_lacks(monkeypatch, capsys):
    snp = _snp(monkeypatch)
    days = pd.bdate_range("2026-11-25", periods=5)
    committed = pd.DataFrame({"AAA": [10.0, 10.1, 10.2, 10.3, 10.4], "BBB": [20.0, 20.1, 20.2, 20.3, 20.4]},
                             index=days)
    on_r2 = committed.copy()
    on_r2.iloc[2, 0] = None                                # R2 lacks AAA on one session the file has
    _stub_r2(monkeypatch, snp, committed, on_r2)
    assert snp.verify_r2(days=5) == 1
    out = capsys.readouterr().out
    assert "0 closes differ" in out and "1 on file but not on R2" in out
    _stub_r2(monkeypatch, snp, committed, committed)
    assert snp.verify_r2(days=5) == 0
