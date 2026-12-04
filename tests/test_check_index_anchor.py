"""Guards for scripts/check_index_anchor.py.

Three-letter symbols: the check keeps what `is_tradeable_symbol` keeps, and that refuses one letter (S264 C10-042)."""
import json

from scripts import check_index_anchor as a

H = {"indices": {"x": {"baseline": {"date": "2020-01-01", "symbols": ["AAA", "BBB", "DUMMYZ"]},
                       "changes": [{"date": "2020-02-01", "added": ["CCC"], "removed": ["BBB"]}]}}}


def test_current_members_replays_changes_and_drops_dummies():
    assert a.current_members(H, "x") == {"AAA", "CCC"}


def test_parse_symbols_handles_bom_blank_and_dummy_rows():
    raw = "﻿Company Name,Industry,Symbol\nAcme,x,AAA\nDum,x,DUMMYQ\nNone,x,\nCo,x, CCC \n".encode()
    assert a.parse_symbols(raw) == {"AAA", "CCC"}


def test_compare_flags_differences_on_either_host():
    ok = a.compare(H, "x", {"niftyindices": {"AAA", "CCC"}, "nsearchives": {"AAA", "CCC"}})
    assert ok["agrees"] and ok["history"] == 2
    bad = a.compare(H, "x", {"niftyindices": {"AAA", "CCC"}, "nsearchives": {"AAA", "DDD"}})
    assert not bad["agrees"] and bad["only_nsearchives"] == ["DDD"] and bad["only_history_vs_nsearchives"] == ["CCC"]


def test_fetch_fails_loudly_on_empty_or_bad_response():
    class R:
        status_code = 200
        content = b""

    class S:
        def get(self, *args, **kwargs):
            return R()

    import pytest
    from unittest import mock
    with mock.patch.object(a.time, "sleep"), pytest.raises(a.AnchorError):
        a.fetch("https://example.invalid/x.csv", tries=2, session=S())


def test_record_is_json_serialisable():
    rec = a.compare(H, "x", {"niftyindices": {"AAA", "CCC"}, "nsearchives": {"AAA", "CCC"}})
    assert json.loads(json.dumps(rec, sort_keys=True))["index"] == "x"


def test_the_nifty_1000_is_anchored_on_the_host_that_publishes_it(monkeypatch, tmp_path, capsys):
    # S196: tracked like the other indices; nsearchives does not publish it (404 on 22 Nov 2026).
    import json

    assert a.FILES["nifty_1000"] == "ind_nifty1000_list.csv" and a.NOT_ON["nifty_1000"] == ("nsearchives",)
    hist = {"indices": {"nifty_1000": {"baseline": {"date": "2026-10-30", "symbols": ["AAA", "BBB"]}, "changes": []}}}
    p = tmp_path / "h.json"
    p.write_text(json.dumps(hist))
    monkeypatch.setattr(a, "HISTORY", p)
    monkeypatch.setattr(a, "FILES", {"nifty_1000": "ind_nifty1000_list.csv", "nifty_50": "x.csv"})
    asked = []
    monkeypatch.setattr(a, "fetch", lambda url: asked.append(url) or b"Symbol\nAAA\nBBB\n")
    assert a.main(["--dry-run"]) == 0
    assert asked == ["https://www.niftyindices.com/IndexConstituent/ind_nifty1000_list.csv"]   # nifty_50 not recorded: skipped
    assert "not published on nsearchives" in capsys.readouterr().out


def test_the_check_keeps_what_the_live_loader_keeps():
    """S264 C10-042: one filter for a constituent, `is_tradeable_symbol`, not a DUMMY test of the script's own."""
    from src.core.tickers import is_tradeable_symbol

    raw = b"Company Name,Industry,Symbol\nAcme,x,AAA\nJunk,x,nan\nJunk,x,X\nDum,x,DUMMYQ\n"
    assert a.parse_symbols(raw) == {"AAA"} == {s for s in ("AAA", "nan", "X", "DUMMYQ") if is_tradeable_symbol(s)}
    h = {"indices": {"x": {"baseline": {"date": "2020-01-01", "symbols": ["AAA", "NONE", "DUMMYZ"]}, "changes": []}}}
    assert a.current_members(h, "x") == {"AAA"}
