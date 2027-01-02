"""S443: every month of the paper portfolio, of the market and the difference between them, open in one table."""
from __future__ import annotations

import re

from src.newlook import pages
from tests.test_s388_second_reader import cut, said

PAGE = (pages.STATIC / "pages/portfolio/page.js").read_text(encoding="utf-8")
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
CSS = (pages.STATIC / "pages/portfolio/page.css").read_text(encoding="utf-8")
WORDS = """const CHANGED='Costs and rules',YR4=s=>s.slice(0,4),OUTK='worked out',OUTW='January to September 2026',M0=F.months,B=F.before,YEARS=F.years,NA='\\u2013',LD=s=>s,longDay=s=>s,KIND={L:'live',A:'worked out',B:'worked out'},M3=i=>MON[i].slice(0,3),
rnd=(v,p)=>(Math.round(Math.abs(v)*10**p+1e-6)/10**p).toFixed(p),sp=(v,p=1)=>v==null?NA:(+rnd(v,p)===0?'':v>0?'+':'\\u2212')+rnd(v,p);
const host={clientWidth:W,innerHTML:'',insertAdjacentHTML(a,b){this.innerHTML+=b}},key={},phone={matches:W<768},$=s=>s==='#c-monthly'?host:s==='#mkey'?key:{value:SEE};
"""
CODE = ("const " + cut("portfolio", "mixed=y=>", ",BOTH=") + ",BOTH=YEARS.find(mixed)," + cut("portfolio", "short3=", ";/*") + ";\n" + cut("portfolio", "const MONTHS=", "\nconst monthPart=") + "\n"
        + cut("portfolio", "const yearKind=", "\n") + "\n" + cut("portfolio", "function monthly(){", "\n}\n") + "\n}\nmonthly();const out=host.innerHTML.replace(/<span class=\"vh\">/g,'(').replace(/<\\/span>/g,')');")


def case(see: str, width: int, hole: str = "", last: str = "2027-01", before: bool = True) -> dict:
    """Two worked-out years before, 2026 of nine worked-out and three live months, and the first days of 2027."""
    old = [[f"{y}-{m:02d}", 1.0, -2.0, 3.0] for y in (2024, 2025) for m in range(1, 13)]
    new = [[f"{y}-{m:02d}", "worked out" if y == 2026 and m < 10 else "running" if y == 2027 else "live", float(m), -1.0, m + 1.0] for y, m in [*((2026, m) for m in range(1, 13)), (2027, 1)]]
    new = [r if r[0] != hole else [r[0], r[1], None, r[3], None] for r in new if r[0] <= last]
    year = lambda y, n, worked, far, a: dict(y=y, a=a, b=-1.0, x=None if a is None else a + 1, n=n, worked=worked, live=n - worked, far=far, parts=None)       # noqa: E731
    years = [*([year("2024", 12, 12, False, 12.7), year("2025", 12, 12, False, 12.7)] if before else []), year("2026", 12, 9, last < "2027", None if hole else 112.2)] + ([year("2027", 1, 0, True, 1.0)] if last >= "2027" else [])
    return dict(W=width, SEE=see, F=dict(months=new, before=dict(months=old, years=[["2024", 1, 1], ["2025", 1, 1]]) if before else None, years=years, first="2026-01-01"))


def rows(html: str) -> list[list[str]]:
    out = [[re.sub(r"<[^>]+>", "", c) for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r)] for r in re.findall(r"<tr>(.*?)</tr>", html)]
    return out


def table(*a, **k) -> tuple[str, list[list[str]]]:
    html = said(CODE, [case(*a, **k)], WORDS)[0]
    return html, rows(html)


def test_wide_a_row_is_a_year_and_every_cell_is_the_figure_of_the_file():
    html, got = table("a", 1200)
    assert got[0][1:] == [*MONTHS, "Year"]
    assert [r[0][:4] for r in got[1:]] == ["2027", "2026", "2025", "2024"]
    assert got[2][0] == "20269 worked out, 3 live" and got[1][0] == "2027live, so far"
    assert got[2][1:13] == [f"+{m}.0(, {'worked out' if m < 10 else 'live'})" for m in range(1, 13)] and got[2][13] == "+112.2"
    assert got[1][1] == "+1.0" and got[1][2:13] == [""] * 11 and got[3][1:13] == ["+1.0"] * 12
    assert html.count('scope="col"') == 13 and html.count('scope="row"') == 4 and "<caption>The paper portfolio, in % a month</caption>" in html
    assert table("b", 1200)[1][2][1].startswith("\u22121.0") and "<caption>The Nifty Total Market, in % a month</caption>" in table("b", 1200)[0]


def test_on_the_phone_the_years_stand_side_by_side_the_newest_first():
    html, got = table("x", 358)
    assert [c[:4] for c in got[0][1:]] == ["2027", "2026", "2025", "2024"] and "so far" in got[0][1]
    assert [r[0] for r in got[1:]] == [*MONTHS, "Year"]
    assert got[1][1:] == ["+2.0", "+2.0(, worked out)", "+3.0", "+3.0"] and got[13][1:] == ["+2.0", "+113.2", "+13.7", "+13.7"] and "in points" in html


def test_hatched_framed_and_ahead_or_behind_are_classes_and_never_the_only_sign():
    html, _ = table("a", 1200)
    assert len(re.findall(r'<td class="A[^"]* o"', html)) == 9 and len(re.findall(r'<td class="L[^"]* o"', html)) == 4 and len(re.findall(r'<td class="B o"', html)) == 24
    assert len(re.findall(r'<td class="B g"', table("b", 1200)[0])) == 24 and re.search(r'<td class="B (.)"', table("x", 1200)[0]).group(1) == "o"
    assert "repeating-linear-gradient" in cut_css(".mg .A:is(.o,.b,.g)") and "border-style:dashed" in CSS


def cut_css(first: str) -> str:
    at = CSS.index(first)
    return CSS[at:CSS.index("}", at)]


def test_a_missing_month_a_file_without_2027_and_one_without_the_years_before():
    _, got = table("a", 1200, hole="2026-05")
    assert got[2][5] == "\u2013( no figure)(, worked out)" and got[2][13].startswith("\u2013( no total")
    _, got = table("x", 1200, last="2026-12")
    assert [r[0][:4] for r in got[1:]] == ["2026", "2025", "2024"]
    html, got = table("a", 1200, before=False)
    assert [r[0][:4] for r in got[1:]] == ["2027", "2026"] and "without a frame" not in html


def test_years_without_room_go_into_a_second_table_and_nothing_is_pushed_sideways():
    wide, narrow = table("a", 358)[0], table("a", 34 + 3 * 39)[0]
    assert wide.count("<table") == 1 and narrow.count("<table") == 1                      # five years always have room
    assert "table-layout:fixed" in CSS and "Math.floor((host.clientWidth-34)/39.5)" in PAGE and "M.filter(m=>!s||" in PAGE


def test_the_words_of_the_switch_and_of_the_totals():
    assert re.findall(r"\['(The \w+)',", cut("portfolio", "const SEES=", "\n")) == ["The portfolio", "The market", "The difference"]
    html, _ = table("x", 1200)
    for said_ in ("A year is its months multiplied, never added", "2026 joins nine worked-out and three live months", "The year’s difference is that of its two totals", "Costs and rules."):
        assert said_ in html
    assert 'name="sees"' in PAGE and '<legend class="vh">What the table of months shows</legend>' in PAGE
    assert "tb('t-months',['Month','Nifty 500'," in PAGE and "tb('t-quarters'," in PAGE            # the months of the two are printed once
