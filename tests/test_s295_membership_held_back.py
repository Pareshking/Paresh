"""S295. A list that breaks NSE's size or sum rules (tests/test_s295_size_and_sum_rules.py) is held back: the history keeps the list before it, the committed list
is put back so today's ranking reads the same one, and the change is written under the history's `held_back` key for
the person who checks it. A person records it by naming NSE's notice in data/reference/membership_accepted.json."""
import importlib.util
import json
import pathlib

from src.core import membership_history as mh

ROOT = pathlib.Path(__file__).resolve().parents[1]
OLD = [f"S{i:03d}" for i in range(500)]
WIDE = OLD + [f"N{i:03d}" for i in range(250)]                # 750 names served as the Nifty 500


def _script():
    spec = importlib.util.spec_from_file_location("umh_s295", ROOT / "scripts" / "update_membership_history.py")
    umh = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(umh)
    return umh


def _setup(tmp_path, monkeypatch, committed=None):
    umh = _script()
    hist = tmp_path / "membership_history.json"
    hist.write_text(json.dumps({"schema_version": 2, "indices": {
        "nifty_500": {"baseline": {"date": "2026-12-01", "symbols": OLD}, "changes": []}}}))
    monkeypatch.setattr(mh, "HISTORY_FILE", str(hist))
    monkeypatch.setattr(umh, "ACCEPTED_FILE", tmp_path / "membership_accepted.json")
    monkeypatch.setattr(umh, "NOTICES", {})                     # a made-up list, which no real notice speaks of (S446)
    monkeypatch.setattr(umh, "committed_list", lambda path: committed)
    path = tmp_path / "ind_nifty500list.csv"
    monkeypatch.setattr(umh, "RECORDED", {"NIFTY 500": str(path)})
    return umh, hist, path


def _night(umh, monkeypatch, path, day, symbols):
    monkeypatch.setattr(umh, "india_today", lambda: day)
    path.write_text("Symbol\n" + "\n".join(symbols) + "\n")
    return umh.main()


def _held(tmp_path):
    return json.loads((tmp_path / "membership_history.json").read_text())["held_back"]


def test_a_list_that_breaks_a_rule_is_held_back_and_written_down(tmp_path, monkeypatch, capsys):
    committed = ("Symbol\n" + "\n".join(OLD) + "\n").encode()
    umh, hist, path = _setup(tmp_path, monkeypatch, committed=committed)
    assert _night(umh, monkeypatch, path, "2027-03-29", WIDE) == ["nifty_500"]
    assert json.loads(hist.read_text())["indices"]["nifty_500"]["changes"] == []
    held = _held(tmp_path)["nifty_500"]
    assert held["index"] == "NIFTY 500" and held["members"] == 500 and held["why"] == "750 names, not 500 (to 502 in a demerger)"
    assert held["first_refused"] == held["last_checked"] == "2027-03-29"
    assert len(held["added"]) == 250 and held["removed"] == [] and held["added"][0] == "N000"
    assert path.read_bytes() == committed                       # today's ranking reads the list the history holds
    out = capsys.readouterr().out
    assert "put back" in out and "membership_accepted.json" in out


def test_it_stays_held_from_its_first_night_and_clears_when_a_night_records(tmp_path, monkeypatch):
    umh, hist, path = _setup(tmp_path, monkeypatch)
    _night(umh, monkeypatch, path, "2027-03-29", WIDE)
    _night(umh, monkeypatch, path, "2027-03-30", WIDE)
    held = _held(tmp_path)["nifty_500"]
    assert held["first_refused"] == "2027-03-29" and held["last_checked"] == "2027-03-30"
    assert _night(umh, monkeypatch, path, "2027-03-31", OLD[5:] + ["Z1", "Z2", "Z3", "Z4", "Z5"]) == []
    assert _held(tmp_path) == {}


def test_without_a_committed_copy_it_says_the_ranking_reads_the_download(tmp_path, monkeypatch, capsys):
    umh, hist, path = _setup(tmp_path, monkeypatch, committed=None)
    _night(umh, monkeypatch, path, "2027-03-29", WIDE)
    out = capsys.readouterr().out
    assert any(line.startswith("::warning::nifty_500: the committed list could not be put back") for line in
               out.splitlines())


def test_a_change_accepted_with_nse_s_notice_is_recorded_although_it_breaks_a_rule(tmp_path, monkeypatch, capsys):
    umh, hist, path = _setup(tmp_path, monkeypatch)
    _night(umh, monkeypatch, path, "2027-03-29", WIDE)
    held = _held(tmp_path)["nifty_500"]
    (tmp_path / "membership_accepted.json").write_text(json.dumps({"accepted": [
        {"index": "nifty_500", "added": held["added"], "removed": held["removed"],
         "notice": "https://nsearchives.nseindia.com/content/indices/ind_prs_example.pdf",
         "quote": "example", "accepted_by": "test"}]}))
    assert _night(umh, monkeypatch, path, "2027-03-30", WIDE) == []
    event = json.loads(hist.read_text())["indices"]["nifty_500"]["changes"][-1]
    assert event["date"] == "2027-03-30" and len(event["added"]) == 250 and event["removed"] == []
    assert _held(tmp_path) == {}
    assert "membership_accepted.json accepts it" in capsys.readouterr().out


def test_an_acceptance_names_one_change_exactly_and_needs_a_notice(tmp_path, monkeypatch):
    umh, hist, path = _setup(tmp_path, monkeypatch)
    added, removed = sorted(set(WIDE) - set(OLD)), sorted(set(OLD) - set(WIDE))
    accepted = tmp_path / "membership_accepted.json"
    accepted.write_text(json.dumps({"accepted": [{"index": "nifty_500", "added": added, "removed": removed}]}))
    assert umh.accepted_change("nifty_500", added, removed) is None            # no notice named
    accepted.write_text(json.dumps({"accepted": [
        {"index": "nifty_500", "added": added, "removed": removed, "notice": "n"}]}))
    assert umh.accepted_change("nifty_500", added, removed)["notice"] == "n"
    assert umh.accepted_change("nifty_500", added + ["W1"], removed) is None   # a different change
    assert umh.accepted_change("nifty_50", added, removed) is None             # another index


def test_the_held_back_key_is_outside_the_freeze_s_hash():
    spec = importlib.util.spec_from_file_location("fh_s295", ROOT / "nse_index_rebuild" / "freeze_history.py")
    fh = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fh)
    hist = mh.load_history()
    held = {**hist, "held_back": {"nifty_500": {"added": ["X"], "removed": ["Y"]}}}
    assert fh.digest(fh.frozen_view(held)) == fh.digest(fh.frozen_view(hist))


def test_the_committed_copy_is_read_from_git():
    umh = _script()
    path = ROOT / "data" / "indices" / "ind_nifty50list.csv"
    text = umh.committed_list(str(path))
    assert text is not None and b"Symbol" in text
    assert umh.committed_list("/tmp/not-in-the-repo.csv") is None


def test_the_warning_the_green_scan_reads_names_the_counts(tmp_path, monkeypatch, capsys):
    """S293 (b), S289 item 53: the run exits 0, and the green-run alert (scripts/alert_green_scan.py) opens an issue for each
    kind of `::warning::` and, since S430, of `::error::`; so the one warning carries the counts itself and no other line is one."""
    umh, hist, path = _setup(tmp_path, monkeypatch)
    _night(umh, monkeypatch, path, "2027-03-29", WIDE)
    capsys.readouterr()
    _night(umh, monkeypatch, path, "2027-03-30", WIDE)
    out = capsys.readouterr().out
    warns = [ln for ln in out.splitlines() if ln.startswith("::warning::Membership NOT recorded")]
    assert "::error::" not in out and "NOT RECORDED nifty_500" in out
    assert len(warns) == 1
    assert "nifty_500 +250 -0 of 500 (750 names, not 500 (to 502 in a demerger); held back since 2027-03-29)" in warns[0]
    assert "membership_accepted.json" in warns[0] and "::error::" not in warns[0]
    scan = (ROOT / "scripts" / "alert_green_scan.py").read_text()
    assert 'r.get("annotation_level") in ("warning", "failure")' in scan       # what the scan reads; widen this test if it changes
