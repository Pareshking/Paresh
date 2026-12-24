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
    for day in dates:
        current = {k: members_at(e, day) for k, e in HISTORY.items() if e["baseline"]["date"] <= day}
        previous = {k: members_at({**e, "changes": [c for c in e["changes"] if c["date"] < day]}, day)
                    for k, e in HISTORY.items() if e["baseline"]["date"] < day}
        judged += sum(any(c["date"] == day for c in e["changes"]) for e in HISTORY.values())
        refused += [(day, k, why) for k, why in ir.judge(current, previous, renames=_renames()).items()]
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
    assert "::error::nifty_next_50: today's list breaks NSE's rules" in capsys.readouterr().out
