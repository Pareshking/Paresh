"""S331: NSE's main indices, when each existed and who was in it."""
import csv
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "nse_index_rebuild" / "main_indices"
spec = importlib.util.spec_from_file_location("s331_indices", DIR / "indices.py")
ix = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ix)


@pytest.fixture(scope="module")
def lists():
    return ix.timelines()  # raises when a row does not fit, or a list is the wrong size


def _tickers(members):
    return [set(t.split()) for t in members.values()]


def test_no_list_before_an_index_existed_unless_asked_for_ours():
    for index, day in (("nifty_200", "2010-06-30"), ("nifty_midcap_100", "2004-06-30"), ("crisil_midcap_200", "2003-06-30"),
                       ("nifty_100", "2004-06-30"), ("nifty_midsmallcap_400", "2009-06-30")):
        with pytest.raises(LookupError):
            ix.members(index, day)
    assert len(ix.members("nifty_100", "2004-06-30", reconstruction=True)) == 100
    with pytest.raises(LookupError):  # a Nifty 200 of 100 + Midcap 100 would be the wrong index, so ours has none
        ix.members("nifty_200", "2010-06-30", reconstruction=True)


def test_every_list_file_index_is_in_the_register_and_starts_when_it_says(lists):
    reg = ix.register()
    for index, days in lists.items():
        assert min(days) == reg[index]["lists_from"]
    assert set(json.loads(ix.HISTORY.read_text())["indices"]) - {"nifty_1000"} <= set(reg)  # the Nifty 1000 is ours, not NSE's


def test_the_midcap_walk_ends_on_the_list_nse_printed_at_launch(lists):
    with open(DIR / "midcap_100_launch_list.csv", encoding="utf-8", newline="") as f:
        printed = [set(r["nse_tickers"].split()) for r in csv.DictReader(f)]
    ours = _tickers(lists["nifty_midcap_100"]["2005-07-18"])
    assert len(printed) == len(ours) == 100
    assert all(sum(bool(p & o) for o in ours) == 1 for p in printed)


def test_the_large_caps_join_the_live_history_in_2010():
    live = json.loads(ix.HISTORY.read_text())["indices"]
    now = {n: r["ticker_in_2010_list"] for n, r in ix._pre2010().names().items()}
    for index in ("nifty_50", "nifty_next_50"):
        got = ix.members(index, "2009-12-31")
        ours = [set((now.get(n) or t).split()) for n, t in got.items()]
        assert len(ours) == 50 and all(sum(s in o for o in ours) == 1 for s in live[index]["baseline"]["symbols"])


def test_nifty_200_is_100_plus_midcap_100_only_from_april_2018():
    def left_over(day):
        big = {t for s in _tickers(ix.members("nifty_100", day) | ix.members("nifty_midcap_100", day)) for t in s}
        return [n for n, t in ix.members("nifty_200", day).items() if not big & set(t.split())]
    assert len(left_over("2017-12-29")) > 30
    assert len(left_over("2022-12-30")) <= 3  # renames since: the live history carries today's ticker


def test_mid_and_small_400_is_the_500_less_the_100():
    for day in ("2000-06-30", "2004-06-30", "2008-06-30", "2012-06-29", "2020-12-31"):
        assert 400 <= len(ix.members("nifty_midsmallcap_400", day, reconstruction=True)) <= 405
