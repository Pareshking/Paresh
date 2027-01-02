"""S441: 2026 is a finished year on Portfolio, 2027 has begun, and the page still says the right year in January 2028 and 2029."""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np

from src.newlook import pages
from src.newlook.figures import portfolio
from src.newlook.lib import record
from tests.test_s388_second_reader import cut, said

PAGE = (pages.STATIC / "pages/portfolio/page.js").read_text(encoding="utf-8")
HELD = json.loads((Path(__file__).resolve().parents[1] / "data/rule_on_past_prices.json").read_text(encoding="utf-8"))["record_rule"]
WORDS = "const YR4=s=>s.slice(0,4),MN=s=>MON[+s.slice(5,7)-1],MNY=s=>MN(s)+' '+YR4(s),list3=and;"
DAYS = cut("portfolio", "mi=s=>12*", ",LIVE=")


def rows(first: str, n: int, a: float, b: float, out: int = 0, running: bool = False) -> list[dict]:
    y, m = int(first[:4]), int(first[5:])
    return [dict(m=f"{y + (m - 1 + i) // 12}-{(m - 1 + i) % 12 + 1:02d}", k=record.OUT if i < out else record.RUNNING if running and i == n - 1 else record.LIVE, a=a, b=b) for i in range(n)]


def test_a_year_is_its_months_multiplied_and_holds_both_kinds_apart():
    got = portfolio.years(rows("2026-01", 13, 10.0, -1.0, out=9, running=True), None)
    assert [y["y"] for y in got] == ["2026", "2027"]
    full, begun = got
    assert (full["a"], full["b"]) == (213.8, -11.4) and full["a"] != 120                # 1.1 to the twelfth, not twelve times ten
    assert (full["n"], full["worked"], full["live"], full["far"]) == (12, 9, 3, False)
    assert full["parts"] == [[135.8, -8.6], [33.1, -3.0]]
    assert (begun["n"], begun["far"], begun["parts"], begun["a"]) == (1, True, None, 10.0)


def test_a_december_still_running_is_no_finished_year_and_a_missing_month_gives_no_total():
    got = portfolio.years(rows("2026-01", 12, 1.0, 1.0, out=9, running=True), None)
    assert got[-1]["far"] and got[-1]["n"] == 12
    hole = rows("2026-01", 12, 1.0, 1.0, out=9)
    hole[4]["a"] = None
    got = portfolio.years(hole, None)[0]
    assert got["a"] is None and got["x"] is None and got["b"] == 12.7 and not got["far"] and got["parts"][0][0] is None


def test_the_years_before_are_those_of_the_held_file_and_their_months_multiplied():
    got = {y["y"]: y for y in portfolio.years(rows("2026-01", 13, 1.0, 1.0, out=9), HELD)}
    assert list(got) == ["2021", "2022", "2023", "2024", "2025", "2026", "2027"] and got["2021"]["n"] == 2
    for y, a, b in HELD["years"]:
        mine = [(np.prod([1 + r[j] / 100 for r in HELD["months"] if r[0][:4] == y]) - 1) * 100 for j in (1, 2)]
        assert (round(mine[0], 1), round(mine[1], 1)) == (got[y]["a"], got[y]["b"]) == (round(a, 1), round(b, 1))
        assert got[y]["worked"] == 12 and got[y]["parts"] is None


def test_a_day_of_nine_months_ago_names_its_year():
    """In January 2029 a page that says "1 December" for one of 2027 is wrong, one that says "1 December 2028" for last month is long."""
    got = said("const " + DAYS + ";const out=[LD(d),DY(d),DO(d),MYR(d)].map(x=>x.replace(/\\u00a0/g,' '));",
               [dict(END="2027-01-01", d="2026-12-01"), dict(END="2027-01-01", d="2026-03-02"), dict(END="2028-01-03", d="2026-12-01"), dict(END="2029-01-02", d="2028-12-01")], WORDS)
    assert got == [["1 December", "1 Dec", "1 Dec 2026", "December"], ["2 March 2026", "2 Mar 2026", "2 Mar 2026", "March 2026"],
                   ["1 December 2026", "1 Dec 2026", "1 Dec 2026", "December 2026"], ["1 December", "1 Dec", "1 Dec 2028", "December"]]


def test_many_recorded_months_are_a_span_and_a_few_have_their_names():
    got = said("const " + DAYS + ";" + cut("portfolio", "const inYears=", "\n") + "\nconst " + cut("portfolio", "monthsOf=a=>", ";\n") + ";const out=monthsOf(a);",
               [dict(END="2027-01-01", a=["2026-10", "2026-11", "2026-12"]), dict(END="2028-01-03", a=[f"2026-{m}" for m in (10, 11, 12)] + [f"2027-{m:02d}" for m in range(1, 13)])], WORDS)
    assert got == ["October, November and December", "October 2026 to December 2027"]


def test_no_year_of_the_page_is_fixed_to_the_turn_of_2026():
    for gone in ("no total for 2026", "just before 2026", "see Record", "'The years before", "the years before, worked", "in 2025 almost none", "since 30 September.'", "To November each", "Rules until 2026,"):
        assert gone not in PAGE, gone
    assert "WORST=" in PAGE and "BADB=" in PAGE and not re.search(r"==='2025'", PAGE)             # the shaded year is found, never named
    assert "A quarter is its months multiplied, never added" in PAGE and "A year is its months multiplied, never added" in PAGE
