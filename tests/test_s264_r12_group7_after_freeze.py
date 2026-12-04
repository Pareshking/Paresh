"""S264 round 12, group 7: the three fixes in files the 1-5 Dec freeze locks (held to its end).

C11-034 the NSE history audit names the sessions R2 could not serve and stops counting them as held;
C12-017 `--skip-if-published` checks that the object and manifest its pointer names still exist;
C07-036 the Screener store is written beside itself and renamed over it.

Nothing here touches the network or R2.
"""
from __future__ import annotations

import json
from datetime import date

import pandas as pd
import pytest

from scripts import nse_history_audit as audit
from src.loaders import screener_loader as sl
from tests import _r2_stub as stub
from tests.test_r2_publish_call_budget import _payload, _publish, _wire

DAYS = [d.date() for d in pd.bdate_range("2010-01-04", "2010-01-29")]
UNREAD = date(2010, 1, 13)


def _prices(days, symbols=("AAA", "BBB")):
    rows = []
    for s in symbols:
        last = 100.0
        for d in days:
            close = last * 1.01
            rows.append({"date": pd.Timestamp(d), "mkt": "N", "series": "EQ", "symbol": s,
                         "close": close, "prev_close": last, "high": close, "low": close,
                         "volume": 1.0, "value": close})
            last = close
    return pd.DataFrame(rows)


NO_ACTIONS = pd.DataFrame(columns=["symbol", "ex_date", "kind", "price_factor", "purpose"])


def _read_all_but_one():
    """R2 holds every day of DAYS; the 13 Jan file never reads (throttled after the retries)."""
    p = _prices(DAYS)
    return p[p["date"] != pd.Timestamp(UNREAD)]


# ── C11-034 ─────────────────────────────────────────────────────────────────

def test_c11_034_an_unread_session_is_named_not_held_and_not_a_gap_day(tmp_path):
    prices = _read_all_but_one()
    unread = audit.unread_sessions(set(DAYS), prices)
    assert unread == [UNREAD]
    r = audit.audit(prices, NO_ACTIONS, set(DAYS), set(), DAYS[0], DAYS[-1], unread=unread)
    # Not counted as a session held, nor as a missing weekday (R2 has it) ...
    assert r["per_year"].loc[2010] == len(DAYS) - 1
    assert r["missing"] == []
    # ... and 14 Jan, whose previous close is 13 Jan's, is not reported as a session missing before it.
    assert pd.Timestamp("2010-01-14") not in set(pd.to_datetime(r["gap_days"].index))
    text = audit.write(r, tmp_path, DAYS[0], DAYS[-1])
    assert "Sessions on R2 that could not be read: 1" in text and "2010-01-13" in text
    assert json.loads((tmp_path / "summary.json").read_text())["unread_sessions"] == 1


def test_c11_034_the_audit_exits_1_when_a_session_could_not_be_read(tmp_path, monkeypatch, capsys):
    import src.storage.r2 as r2
    import src.storage.reader as rd

    monkeypatch.setattr(r2.R2Config, "from_env", classmethod(lambda cls: None))
    monkeypatch.setattr(r2, "R2Archive", lambda config: object())
    monkeypatch.setattr(rd, "R2DatasetReader", lambda archive: object())
    monkeypatch.setattr(audit.nh, "r2_days",
                        lambda archive, dataset: set(DAYS) if dataset == audit.nh.R2_PRICES else set())
    monkeypatch.setattr(audit, "read_history", lambda reader, days, workers=16, log=print: _read_all_but_one())
    monkeypatch.setattr(audit, "read_actions", lambda reader, archive, since, until: NO_ACTIONS)
    rc = audit.main(["--since", "2010-01-04", "--until", "2010-01-29", "--out", str(tmp_path)])
    assert rc == 1, "an audit that could not read a session R2 holds passed as a clean one"
    assert "::error::1 sessions on R2 could not be read (2010-01-13)" in capsys.readouterr().out
    assert (tmp_path / "report.md").exists(), "the report is written before the exit"


def test_c11_034_a_full_read_is_unchanged(tmp_path):
    prices = _prices(DAYS)
    r = audit.audit(prices, NO_ACTIONS, set(DAYS), set(), DAYS[0], DAYS[-1],
                    unread=audit.unread_sessions(set(DAYS), prices))
    assert r["unread"] == [] and r["per_year"].loc[2010] == len(DAYS)
    assert "could not be read" not in audit.write(r, tmp_path, DAYS[0], DAYS[-1])


# ── C12-017 ─────────────────────────────────────────────────────────────────

POINTER = "archive/manifests/prices/screener/2026-09-19/current.json"


@pytest.mark.parametrize("gone", ["object", "manifest"])
def test_c12_017_a_pointer_whose_object_or_manifest_was_deleted_is_repaired(monkeypatch, tmp_path, capsys, gone):
    client = stub.Client()
    _wire(monkeypatch, client)
    path = _payload(tmp_path)
    _publish(path, skip_if_published=True)
    pointer = json.loads(client.store[POINTER])
    key = pointer["object_key"] if gone == "object" else pointer["manifest_key"]
    del client.store[key]                       # retention, or a manual clean
    capsys.readouterr()

    _publish(path, skip_if_published=True)

    assert "ALREADY PUBLISHED" not in capsys.readouterr().out
    assert key in client.store, f"the re-run left the deleted {gone} missing behind a pointer that names it"


# ── C07-036 ─────────────────────────────────────────────────────────────────

def _frame(dates, closes, sym="AAA"):
    idx = pd.to_datetime(dates)
    return pd.concat({sym: pd.DataFrame({"Close": closes, "Volume": [1.0] * len(closes)}, index=idx)}, axis=1)


def test_c07_036_a_write_that_fails_halfway_leaves_the_store_as_it_was(tmp_path, monkeypatch):
    p = str(tmp_path / "store.parquet")
    sl.merge_into_store(_frame(["2026-01-02", "2026-02-02"], [10.0, 11.0]), path=p)
    before = pd.read_parquet(p)

    def half_written(self, target, *args, **kwargs):
        with open(target, "wb") as fh:
            fh.write(b"PAR1 half a file")
        raise OSError("No space left on device")

    monkeypatch.setattr(pd.DataFrame, "to_parquet", half_written)
    with pytest.raises(OSError):
        sl.merge_into_store(_frame(["2026-03-02"], [12.0]), path=p)
    monkeypatch.undo()

    pd.testing.assert_frame_equal(pd.read_parquet(p), before)
    assert not (tmp_path / "store.parquet.tmp").exists(), "the half-written file is cleaned up"


def test_c07_036_a_good_write_still_lands_on_the_store(tmp_path):
    p = str(tmp_path / "store.parquet")
    sl.merge_into_store(_frame(["2026-01-02"], [10.0]), path=p)
    merged, new_rows, _ = sl.merge_into_store(_frame(["2026-02-02"], [11.0]), path=p)
    assert new_rows == 1 and len(sl.closes(pd.read_parquet(p))["AAA"]) == 2
    assert sorted(x.name for x in tmp_path.iterdir()) == ["store.parquet"]
