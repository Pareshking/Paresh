"""S264 C07-037: the nightly membership update has its own bound. A list that would remove more of an index than
twice the most NSE has removed from it on one date is not recorded for that index; the other indices still are,
and the script exits 0 so the night's other data is committed (daily_sync.yml runs it with no `|| echo`)."""
import importlib.util
import json
import pathlib

from src.core import membership_history as mh

ROOT = pathlib.Path(__file__).resolve().parents[1]


def _script():
    spec = importlib.util.spec_from_file_location("umh_bound", ROOT / "scripts" / "update_membership_history.py")
    umh = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(umh)
    return umh


def _night(tmp_path, monkeypatch, lists):
    """Record 750 names in the Total Market and 250 in the Microcap 250, then run the update on `lists`."""
    umh = _script()
    tm = [f"T{i:03d}" for i in range(750)]
    micro = [f"M{i:03d}" for i in range(250)]
    hist = tmp_path / "membership_history.json"
    hist.write_text(json.dumps({"schema_version": 2, "indices": {
        "nifty_total_market": {"baseline": {"date": "2026-10-01", "symbols": tm}, "changes": []},
        "nifty_microcap_250": {"baseline": {"date": "2026-10-01", "symbols": micro}, "changes": []}}}))
    monkeypatch.setattr(mh, "HISTORY_FILE", str(hist))
    monkeypatch.setattr(umh, "india_today", lambda: "2027-03-30")
    paths = {}
    for name, symbols in lists(tm, micro).items():
        path = tmp_path / f"{name}.csv"
        path.write_text("Symbol\n" + "\n".join(symbols) + "\n")
        paths[name] = str(path)
    monkeypatch.setattr(umh, "RECORDED", paths)
    refused = umh.main()
    return refused, json.loads(hist.read_text())["indices"]


def test_a_review_sized_change_is_recorded(tmp_path, monkeypatch, capsys):
    # The largest reviews on record: 59 of 750 out of the Total Market (30 Mar 2026), 70 of 250 out of the
    # Microcap 250 (28 Mar 2024), each with as many in.
    refused, indices = _night(tmp_path, monkeypatch, lambda tm, micro: {
        "NIFTY TOTAL MARKET": tm[59:] + [f"N{i:03d}" for i in range(59)],
        "NIFTY MICROCAP 250": micro[70:] + [f"P{i:03d}" for i in range(70)]})
    assert refused == []
    assert len(indices["nifty_total_market"]["changes"][0]["removed"]) == 59
    assert len(indices["nifty_microcap_250"]["changes"][0]["removed"]) == 70
    assert "::error::" not in capsys.readouterr().out


def test_a_mass_loss_is_refused_for_that_index_and_the_others_are_recorded(tmp_path, monkeypatch, capsys):
    # A full-length list of other names (a wrong file, or symbols in a new form) for the Total Market; an
    # ordinary review for the Microcap 250 the same night.
    refused, indices = _night(tmp_path, monkeypatch, lambda tm, micro: {
        "NIFTY TOTAL MARKET": tm[:400] + [f"X{i:03d}" for i in range(350)],
        "NIFTY MICROCAP 250": micro[60:] + [f"P{i:03d}" for i in range(60)]})
    out = capsys.readouterr().out
    assert refused == ["nifty_total_market"]
    assert indices["nifty_total_market"]["changes"] == []          # nothing written for it
    assert len(indices["nifty_microcap_250"]["changes"][0]["removed"]) == 60
    error = next(line for line in out.splitlines() if line.startswith("::error::"))
    assert "nifty_total_market" in error and "350 of its 750" in error and "20%" in error and "150 names" in error
    assert any(line.startswith("::warning::") and "nifty_total_market" in line for line in out.splitlines())


# The one change on file a bound refuses: the owner set the Nifty 500 to 10% (8 Dec 2026, "We should have 10%
# limit"), below its March 2016 review (+76 / -75 of 500, in force 1 Apr 2016). A review that size now waits for a
# person; every other change on file, both ways, is recorded.
REFUSED_ON_FILE = {("nifty_500", "2016-04-01")}


def test_the_bound_is_above_every_change_on_record_but_the_one_the_owner_s_10_percent_refuses():
    umh = _script()
    history = mh.load_history()["indices"]
    refused = set()
    for key in umh.INDEX_KEYS.values():
        entry = history.get(key)
        if entry is None:
            continue
        members = set(entry["baseline"]["symbols"])
        for event in entry.get("changes", []):
            added, removed = set(event.get("added", [])), set(event.get("removed", []))
            if umh.removal_refused(key, members, removed) or umh.addition_refused(key, members, added):
                refused.add((key, event["date"]))
            members = (members | added) - removed
    assert refused == REFUSED_ON_FILE


def test_a_wider_list_under_an_index_s_name_is_refused(tmp_path, monkeypatch, capsys):
    # S295: the Total Market's 750 holds every Microcap 250 name, so it removes none; it adds 500.
    refused, indices = _night(tmp_path, monkeypatch, lambda tm, micro: {
        "NIFTY TOTAL MARKET": tm,
        "NIFTY MICROCAP 250": micro + [f"W{i:03d}" for i in range(500)]})
    out = capsys.readouterr().out
    assert refused == ["nifty_microcap_250"]
    assert indices["nifty_microcap_250"]["changes"] == []
    error = next(line for line in out.splitlines() if line.startswith("::error::"))
    assert "add 500 of its 250" in error
