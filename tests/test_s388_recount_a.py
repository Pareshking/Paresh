"""S388: what a second count of the Indices page found (1 January 2027): a week by its date, a record since the market's top, who had fallen of those
that left, and lists drawn by chance often enough that another draw says the same."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.newlook.figures import indices
from src.newlook.lib import index_counts as ic
from src.newlook.lib import studies
from tests.test_s388_second_reader import cut, said

T = pd.Timestamp


def sentence(first: str, asked: list[dict]) -> list[str]:
    """What one of the page's sentences reads for each day `asked`."""
    return said("let T='';const put=(k,v)=>{T=v};(" + cut("indices", first, ")},\n") + ")})();const out=T;", asked, "const " + cut("indices", "full=s=>", ",months=") + ";" + cut("indices", "const ofChance=", "\n"))


def test_a_week_with_a_holiday_goes_back_to_the_same_weekday():
    """Christmas Day 2026: five rows back from Thursday the 31st is Wednesday the 23rd, a week back is Thursday the 24th."""
    days = pd.bdate_range("2026-12-01", "2026-12-31").drop(T("2026-12-25"))
    close = pd.DataFrame({k: np.where(days < T("2026-12-24"), 110.0, 100.0) for k in indices.SIX.values()}, index=days)
    close.loc[days[-1]] = 101.0
    rows, _ = indices.six_now(close, {1: None, 3: None, 12: days[0]}, days[-1])
    assert [r["d"][1] for r in rows.values()] == [1.0] * 6


def test_ten_other_draws_say_the_same_whole_number():
    """500 members around a market that is beaten by 49 lists of 100: a year's own number is the seed, so ten years of the same moves are ten draws."""
    a, b, moves = T("2025-12-31"), T("2026-12-31"), np.random.default_rng(3).normal(0, 30, 500)
    px = pd.DataFrame([[100.0] * 500, 100 + moves], index=[a, b], columns=[f"S{i}" for i in range(500)])
    got = ic.blind(px, {y: (a, b, list(px.columns)) for y in range(2017, 2027)}, pd.Series([100.0, 100.17 + moves.mean()], index=[a, b]))
    assert {v["lists_ahead_of_100"] for v in got.values()} == {49}


def test_one_share_picked_at_random_is_each_of_them_once():
    """The draw of one share must say what a count of all the members says."""
    d = pd.bdate_range("2010-01-01", periods=256)
    px = pd.DataFrame(100.0, index=d, columns=[f"S{i}" for i in range(500)])
    px.loc[d[200]:, px.columns[:221]] = 80.0              # 221 of 500: 44.2 of 100
    got = studies.how_many(px, px.notna(), pd.Series(100.0, index=d))
    assert got["1"] == 44 and got["years"] == 1


def test_a_count_next_to_fifty_is_about_half():
    days = [dict(HELD=dict(blind={"2024": dict(lists_ahead_of_100=a), "2025": dict(lists_ahead_of_100=b)}), YEAR="2026", YEAREND=0, NOW="2026-12-31") for a, b in ((94, 15), (52, 15), (94, 48), (53, 1))]
    assert [t.replace("&nbsp;", " ") for t in sentence("()=>{const R=Object.entries(HELD.blind", days)] == [
        "One year decides too much. In 2024, 94 of 100 random portfolios beat the Nifty 500. In 2025 only 15 did.",
        "One year decides too much. In 2024, about half of the random portfolios beat the Nifty 500. In 2025 only 15 did.",
        "One year decides too much. In 2024, 94 of 100 random portfolios beat the Nifty 500. In 2025 about half did.",
        "One year decides too much. In 2024, 53 of 100 random portfolios beat the Nifty 500. In 2025 almost none did."]


def test_records_are_counted_from_the_day_of_the_markets_top():
    """The market's top was 26 September 2024; an index whose own came on the 27th has set one since. The day comes from the figures."""
    top, rest = "2024-09-26", ["2024-09-27", "2024-09-27", "2026-12-30", "2024-09-26", "2024-09-23"]
    row = lambda k, d: dict(k=k, rec=d, c=1.0)  # noqa: E731
    day = dict(B0=top, B1="2024-09-27", MKT="m", BY={"m": 1}, AGO1="2026-11-30", Y0="2026")
    got = sentence("()=>{const k=REC.filter(", [day | dict(REC=[row("m", top), *(row(f"i{i}", d) for i, d in enumerate(rest))]), day | dict(REC=[row("m", top), row("i", rest[-1])])])
    assert [t.split("</b>")[0].replace("\xa0", " ") for t in got] == ["<b>3 of 6 indices have set a record since the market’s top of 26 September 2024", "<b>None of 2 indices have set a record since the market’s top of 26 September 2024"]
    bands = said("const " + cut("indices", "band=r=>", ",MC=") + ";const out=D.map(d=>band({rec:d}));", [day | dict(D=rest)])
    assert bands == [[2, 2, 0, 3, 3]]           # the picture's four bands by the same day


def test_how_many_of_those_that_left_had_fallen():
    """71 of 99, not "because they had fallen": the word follows the count, and the count comes with the figures."""
    days = [dict(HELD=dict(left=dict(since="2025-12-31", left=99, stayed=651, mid=[-17.4, -8.0], after=[5, 15], fell=f))) for f in ([71, 99], [99, 99], [28, 99], [0, 99], [48, 96], [97, 97])]
    piece = cut("indices", "part('left',", "\npart('counted'")
    said_ = said("const at={},$=k=>at[k]??={},part=(k,f)=>f();" + piece + ";const out=[at['#leftsum'].textContent,at['#leftsay'].textContent];", days, cut("indices", "const p0=", "\n") + ";const " + cut("indices", "full=s=>", ",months=") + ";")
    assert [s for s, _ in said_] == ["99 companies. Most of them stand lower today than a year ago, 71 of 99.", "99 companies. All of them stand lower today than a year ago.", "99 companies. Fewer than half of them stand lower today than a year ago, 28 of 99.",
                                     "99 companies. None of them stand lower today than a year ago.", "99 companies. Half of the 96 whose prices we hold stand lower today than a year ago, 48 of 96.", "99 companies. All of the 97 whose prices we hold stand lower today than a year ago."]
    assert said_[0][1].replace("\xa0", " ") == "Since 31 December 2025, 99 companies left the 750. Most of them stand lower today than a year ago, 71 of 99: their middle share −17%, that of the 651 that stayed −8%."

    a, b = T("2025-12-31"), T("2026-12-31")
    px = pd.DataFrame([[100.0] * 5, [80.0, 90.0, 100.0, 130.0, 105.0]], index=[a, b], columns=["DOWN", "LESS", "SAME", "UP", "STAYS"])
    list_of = lambda who: {"baseline": {"date": "2025-12-01", "symbols": list(who)}}  # noqa: E731
    assert indices.who_left(px, {"STAYS"}, list_of([*px.columns, "NOPRICE"]), list_of(px.columns), a, b)["fell"] == [2, 4]
