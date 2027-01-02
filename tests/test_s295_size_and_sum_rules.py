"""S295, second part (owner, 24 Dec 2026): an index list is held back when it breaks NSE's own size or sum rules
(src/engine/index_rules.py), not for how many names it changes. The lists here are the record's own last members."""
import importlib.util
import json
import pathlib

import pytest

from src.core import membership_history as mh
from src.engine import index_rules as ir
from src.engine.nifty1000_backfill import members_at
from src.loaders.nse_identity import symbol_changes

ROOT = pathlib.Path(__file__).resolve().parents[1]
NAMES = {k: k.upper().replace("_", " ") for k in ir.SIZES}
HISTORY = mh.load_history()["indices"]
NOW = {k: set(members_at(HISTORY[k], "2026-12-20")) for k in ir.SIZES}


def _script():
    spec = importlib.util.spec_from_file_location("umh_rules", ROOT / "scripts" / "update_membership_history.py")
    umh = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(umh)
    return umh


def _renames():
    changes = symbol_changes()
    return dict(zip(changes["old"], changes["new"]))


def _judge(**changed):
    return ir.judge({**NOW, **changed}, NOW, renames=_renames())


def _swap(key: str, gone: str, new: str) -> set[str]:
    return (NOW[key] - {gone}) | {new}


def test_every_change_on_file_is_accepted():
    dates = sorted({c["date"] for e in HISTORY.values() for c in e["changes"]})
    refused, judged = [], 0
    # As the night judges it: a name NSE's own notice has taken out of the Nifty 1000 may still stand in the Total Market
    # file for a night (INDIAGLYCO, out from 31 Dec 2026, recorded on the 30th).
    left_by = _script().names_out_by_notice
    for day in dates:
        current = {k: members_at(e, day) for k, e in HISTORY.items() if e["baseline"]["date"] <= day}
        previous = {k: members_at({**e, "changes": [c for c in e["changes"] if c["date"] < day]}, day)
                    for k, e in HISTORY.items() if e["baseline"]["date"] < day}
        judged += sum(any(c["date"] == day for c in e["changes"]) for e in HISTORY.values())
        refused += [(day, k, why) for k, why in ir.judge(current, previous, renames=_renames(), left=left_by(day)).items()]
    assert refused == []
    assert judged == sum(len(e["changes"]) for e in HISTORY.values()) >= 400


def test_todays_lists_pass():
    assert _judge() == {}


@pytest.mark.parametrize("key, wrong", [
    ("nifty_500", NOW["nifty_total_market"]),                          # the 750 under the Nifty 500's name
    ("nifty_smallcap_250", set(sorted(NOW["nifty_smallcap_250"])[:249])),   # a cut file, by one name
    ("nifty_total_market", set()),                                     # an empty file
    ("nifty_smallcap_250", NOW["nifty_microcap_250"]),                 # another index of the same size
    ("nifty_microcap_250", NOW["nifty_smallcap_250"]),
    ("nifty_next_50", NOW["nifty_50"]),
    ("nifty_1000", {f"X{i}" for i in range(1000)}),
])
def test_a_wrong_file_is_held_back_and_no_other(key, wrong):
    assert list(_judge(**{key: wrong})) == [key]


def test_a_swap_that_keeps_the_size_but_breaks_the_sum_is_held_back():
    out = _judge(nifty_midcap_150=_swap("nifty_midcap_150", sorted(NOW["nifty_midcap_150"])[0], "STRANGER"))
    assert list(out) == ["nifty_midcap_150"] and "1 in the parts only (STRANGER)" in out["nifty_midcap_150"]


def test_a_move_between_two_indices_is_accepted():
    a, b = sorted(NOW["nifty_midcap_150"])[0], sorted(NOW["nifty_smallcap_250"])[0]
    assert _judge(nifty_midcap_150=_swap("nifty_midcap_150", a, b),
                  nifty_smallcap_250=_swap("nifty_smallcap_250", b, a)) == {}


def test_a_demerged_company_beside_its_parent_is_accepted_two_and_not_three():
    for n, held in ((2, []), (3, ["nifty_smallcap_250", "nifty_total_market"])):
        extra = {f"DEMERGED{i}" for i in range(n)}
        out = _judge(nifty_smallcap_250=NOW["nifty_smallcap_250"] | extra,
                     nifty_total_market=NOW["nifty_total_market"] | extra)
        assert sorted(k for k in out if k != "nifty_1000") == held


def test_a_rename_that_reaches_one_file_first_is_accepted():
    old = sorted(NOW["nifty_midcap_150"])[0]
    lists = {**NOW, "nifty_midcap_150": _swap("nifty_midcap_150", old, "NEWNAME")}
    assert ir.judge(lists, NOW, renames={old: "NEWNAME"}) == {}


def test_the_nifty_50_and_next_50_served_as_each_other_are_not_seen():
    # The known gap: the same parts make the same sum.
    assert _judge(nifty_50=NOW["nifty_next_50"], nifty_next_50=NOW["nifty_50"]) == {}


def test_the_nightly_step_holds_an_empty_file_and_records_the_others(tmp_path, monkeypatch, capsys):
    umh = _script()
    hist = tmp_path / "membership_history.json"
    hist.write_text(json.dumps({"schema_version": 2, "indices": {
        k: {"baseline": {"date": "2026-12-01", "symbols": sorted(v)}, "changes": []} for k, v in NOW.items()}}))
    monkeypatch.setattr(mh, "HISTORY_FILE", str(hist))
    monkeypatch.setattr(umh, "india_today", lambda: "2027-03-30")
    monkeypatch.setattr(umh, "NOTICES", {})
    monkeypatch.setattr(umh, "committed_list", lambda path: None)
    a, b = sorted(NOW["nifty_midcap_150"])[0], sorted(NOW["nifty_smallcap_250"])[0]
    lists = {**NOW, "nifty_midcap_150": _swap("nifty_midcap_150", a, b),
             "nifty_smallcap_250": _swap("nifty_smallcap_250", b, a)}
    paths = {}
    for key, symbols in lists.items():
        path = tmp_path / f"{key}.csv"
        path.write_text("" if key == "nifty_next_50" else "Symbol\n" + "\n".join(sorted(symbols)) + "\n")
        paths[NAMES[key]] = str(path)
    monkeypatch.setattr(umh, "RECORDED", paths)
    assert umh.main() == ["nifty_next_50"]
    after = json.loads(hist.read_text())
    assert after["held_back"]["nifty_next_50"]["why"].startswith("0 names, not 50")
    assert after["indices"]["nifty_next_50"]["changes"] == []
    assert after["indices"]["nifty_midcap_150"]["changes"][0]["added"] == [b]
    assert "NOT RECORDED nifty_next_50: today's list breaks NSE's rules" in capsys.readouterr().out


def test_the_nifty_1000_follows_its_notice_while_the_total_markets_file_is_late(tmp_path, monkeypatch):
    # 30 Dec 2026: NSE's 11 Dec notice takes INDIAGLYCO out of the Nifty 1000 from the 31st, and the Total Market's
    # file may still list it. The right list must not be held back for that.
    umh = _script()
    before = {**NOW, "nifty_1000": set(members_at(HISTORY["nifty_1000"], "2026-12-20"))}
    assert "INDIAGLYCO" in before["nifty_1000"] & before["nifty_total_market"]
    hist = tmp_path / "membership_history.json"
    hist.write_text(json.dumps({"schema_version": 2, "indices": {
        k: {"baseline": {"date": "2026-12-01", "symbols": sorted(v)}, "changes": []} for k, v in before.items()}}))
    monkeypatch.setattr(mh, "HISTORY_FILE", str(hist))
    monkeypatch.setattr(umh, "india_today", lambda: "2026-12-30")
    monkeypatch.setattr(umh, "committed_list", lambda path: None)
    paths = {}
    for key, symbols in before.items():
        path = tmp_path / f"{key}.csv"
        path.write_text("Symbol\n" + "\n".join(sorted(symbols)) + "\n")
        paths[NAMES[key]] = str(path)
    monkeypatch.setattr(umh, "RECORDED", paths)
    assert "INDIAGLYCO" in umh.names_out_by_notice("2026-12-30")
    assert "INDIAGLYCO" not in umh.names_out_by_notice("2026-12-29")
    assert umh.main() == []
    after = json.loads(hist.read_text())
    assert after["held_back"] == {}
    now = set(members_at(after["indices"]["nifty_1000"], "2026-12-31"))
    assert "INDIAGLYCO" not in now and "MILKYMIST" in now and len(now) == 1000


def test_a_name_that_joined_the_total_market_tonight_does_not_hold_the_nifty_1000():
    gone, other = sorted(NOW["nifty_1000"] - NOW["nifty_total_market"])[0], sorted(NOW["nifty_microcap_250"])[0]
    out = _judge(nifty_1000=_swap("nifty_1000", gone, "NEWCO"),
                 nifty_microcap_250=_swap("nifty_microcap_250", other, "LISTED"),
                 nifty_total_market=_swap("nifty_total_market", other, "LISTED"))
    assert out == {}


def test_a_nifty_1000_list_without_a_standing_member_of_the_total_market_is_held_back():
    member = sorted(NOW["nifty_total_market"])[0]
    out = _judge(nifty_1000=_swap("nifty_1000", member, "STRANGER"))
    assert list(out) == ["nifty_1000"] and member in out["nifty_1000"]


def test_a_total_market_name_the_nifty_1000_never_held_does_not_hold_its_later_changes():
    # NSE's notice of 11 Dec 2026 (ind_prs11122026.pdf, B.1 f and g): from 31 Dec the Total Market swaps HEGAM and
    # INDIAGLYCO for DHOOTTRANS and MILKYMIST, the Nifty 1000 only INDIAGLYCO for MILKYMIST. So the record's Nifty 1000
    # lacks DHOOTTRANS from then on, and NSE's next change to the Nifty 1000 must not be held back for it.
    def moved(key, out, into):
        return (NOW[key] - set(out)) | set(into)
    assert {"HEGAM", "INDIAGLYCO"} <= NOW["nifty_total_market"] & NOW["nifty_1000"]
    assert "DHOOTTRANS" not in NOW["nifty_1000"] | NOW["nifty_total_market"]
    record = {**NOW,
              "nifty_500": moved("nifty_500", ["HEGAM"], ["DHOOTTRANS"]),
              "nifty_smallcap_250": moved("nifty_smallcap_250", ["HEGAM"], ["DHOOTTRANS"]),
              "nifty_microcap_250": moved("nifty_microcap_250", ["INDIAGLYCO"], ["MILKYMIST"]),
              "nifty_total_market": moved("nifty_total_market", ["HEGAM", "INDIAGLYCO"], ["DHOOTTRANS", "MILKYMIST"]),
              "nifty_1000": moved("nifty_1000", ["INDIAGLYCO"], ["MILKYMIST"])}
    assert ir.judge(record, record, renames=_renames()) == {}
    gone = sorted(record["nifty_1000"] - record["nifty_total_market"])[0]
    later = {**record, "nifty_1000": (record["nifty_1000"] - {gone}) | {"NEWCO"}}
    assert ir.judge(later, record, renames=_renames()) == {}
    # Dropping a member it held is still held back.
    member = sorted(record["nifty_total_market"] & record["nifty_1000"])[0]
    wrong = {**record, "nifty_1000": (record["nifty_1000"] - {member}) | {"STRANGER"}}
    out = ir.judge(wrong, record, renames=_renames())
    assert list(out) == ["nifty_1000"] and member in out["nifty_1000"] and "DHOOTTRANS" not in out["nifty_1000"]


def test_a_member_renamed_in_the_total_market_alone_was_held_and_dropping_it_is_still_held_back():
    # The Total Market already lists the company as NEWNAME, the record's Nifty 1000 as before: it held that company.
    member = sorted(NOW["nifty_total_market"] & NOW["nifty_1000"])[0]
    renames = {**_renames(), member: "NEWNAME"}
    part = next(k for k in ("nifty_50", "nifty_next_50", "nifty_midcap_150", "nifty_smallcap_250", "nifty_microcap_250") if member in NOW[k])
    record = {k: ({"NEWNAME" if s == member else s for s in v} if k in (part, "nifty_500", "nifty_total_market") else set(v)) for k, v in NOW.items()}
    assert ir.judge({**record, "nifty_1000": (record["nifty_1000"] - {member}) | {"NEWNAME"}}, record, renames=renames) == {}
    out = ir.judge({**record, "nifty_1000": (record["nifty_1000"] - {member}) | {"STRANGER"}}, record, renames=renames)
    assert list(out) == ["nifty_1000"] and "NEWNAME" in out["nifty_1000"]
