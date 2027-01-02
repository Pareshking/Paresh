"""Sectors after the eye check of 2 January 2027: people who had never seen the site read it on a phone (rows S1 to S21). Each test holds one thing that could come back."""
from __future__ import annotations

import re
from pathlib import Path

from tests.test_s388_second_reader import cut, said

PAGE = Path(__file__).resolve().parents[1] / "static" / "newlook" / "pages" / "sectors"
JS, HTML, CSS = ((PAGE / f"page.{k}").read_text(encoding="utf-8") for k in ("js", "html", "css"))
plain = lambda html: " ".join(re.sub(r"<[^>]*>", " ", html).split())  # noqa: E731


def test_then_and_now_are_two_columns_and_no_span():
    """An opened sector said "Six-month lead +14 to +19 points": read as "between 14 and 19" (S5)."""
    piece = cut("sectors", "const month=(()=>{", "+facts([") + ";const out=month;"
    stubs = "const NA='–',M1='2026-12-01',LEADS=true,day=s=>'1 Dec',pt0=v=>(v>0?'+':'')+Math.round(v),ALL={n:750},num=n=>n===1?'one':String(n),ord=n=>n+'th';"
    o = {"n": 67, "p6": 14.2, "sp": {"6": [19.1]}, "up": [[50, 67], [47, 67]], "b50": [13, 9], "mp": [171.0, 252.0]}
    got = [plain(h) for h in said(piece, [{"o": o}, {"o": {**o, "n": 68, "p6": None, "sp": {}, "up": [[50, 67], [0, 0]], "b50": [0, 9]}}], stubs)]
    assert got[0] == "1 Dec Now Lead, 6M, points +14 +19 Above their 200-day average 47 of 67 50 of 67 In the best 50 of the 750 9 13 Place of its middle share, of 750 252th 171th"
    assert got[1] == ("1 Dec Now Lead, 6M, points none of its companies was in the 750 six months ago – – Above their 200-day average one is too new to have one – 50 of 67 "
                      "In the best 50 of the 750 9 none Place of its middle share, of 750 252th 171th")
    assert "'Six-month lead'" not in JS and "} to ${o.b50" not in JS


def test_the_buttons_say_what_they_do():
    """"Fell 15%": since when, which ones? "Largest": the largest sectors? (S2)"""
    assert "<span>Largest company</span>" in HTML and "<span>If mine fell 15%</span>" in HTML and "<span>Fell 15%</span>" not in HTML
    css = (PAGE / "page.css").read_text(encoding="utf-8")
    assert ".chips.four{display:grid" in css, "on a phone the fourth choice was cut off at the right edge"


def test_a_sector_picked_at_the_map_leaves_a_typed_share_alone():
    """ITC was typed under "My share"; technology picked at the map emptied the box and kept its -18%, now against technology (S11)."""
    assert "follow.push(k=>{if(mine)return;keep(k);" in JS


def test_the_picture_of_leads_has_one_count_and_the_longest_wait_has_its_name():
    """"5 of 11" over "56 of 100" for the same years (S17); state banks "needed 94 months" under a picture where Media waits 108 (S20)."""
    assert "monthly starts, ${v.starts} in all" not in JS and "'Of 100 monthly starts, which overlap'" in JS
    piece = cut("sectors", "const mths=(a,b)=>", "/* who lifted the market") + cut("sectors", "const E=Object.entries(HELD.falls)", "});\n") + ";"
    row = lambda fall, wait, to, start="2012-01": {"start": start, "worst_fall": fall, "longest_wait_months": wait, "wait_from": "2015-01-01", "wait_to": to, "high": "2015-01-01", "back": to}  # noqa: E731
    n5 = {**row(-38, 27, None), "high": "2020-01-17", "back": "2020-11-05"}
    stubs = "let out;const put=(k,v)=>{out=v},low=s=>s[0].toLowerCase()+s.slice(1),ixn=n=>n,half=v=>Math.round(v),num=n=>'ten',un=(v,d)=>Math.abs(v).toFixed(d)+'%',dt=s=>new Date(s);"
    got = said(piece, [{"HELD": {"falls": {"State banks": row(-75, 94, "2022-11-01"), "Media": row(-70, 108, None), "Nifty 500": n5}}}], stubs)[0]
    assert got == "Since 2012 state banks fell 75% and needed 94 months for a new high. Media waited longest: 108 months so far. The Nifty 500 fell 38% and was back in under ten months."


def test_a_month_of_one_day_is_not_drawn_and_a_repeated_day_stands_once():
    """January, one day old, had its own column of squares; "15 Jun 2026" stood in 11 of 14 rows (S19, S21)."""
    assert "young&&HELD.months.at(-1).slice(0,7)===NOW.slice(0,7)?HELD.months.slice(0,-1):HELD.months" in JS and "v[1]===most?'':" in JS and ">First day<" not in JS
    piece = cut("sectors", "const WHOLE=15,young=", "\nlater('c-mon'") + ";const out=young;"
    assert said(piece, [{"NOW": d, "MONTHEND": e} for d, e in (("2027-01-01", False), ("2027-01-22", False), ("2027-01-29", True))], "const dt=s=>new Date(s+'T00:00Z');") == [True, False, False]


def test_every_square_of_the_months_has_its_own_name_and_figure():
    """The squares of a month left out were still drawn: thirteen points to a row against twelve names, so a finger read another month."""
    piece = cut("sectors", "const WHOLE=15,young=", "\nlater('c-mon'") + ";" + cut("sectors", "later('c-mon',", "\n/* falls: how deep")
    stubs = """const dt=s=>new Date(s+'T00:00Z'),K=['A','B'],SEC={A:'A',B:'B'},MON='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' '),SE=0,SF='',NA='',
      HELD={months:['2026-11-30','2026-12-31',NOW]},SX=k=>({mm:k==='A'?[1,2,3]:[-4,-5,-6]}),ptw=v=>v,against=()=>'',pt0=v=>v,ord=n=>n+'th',T=()=>'',H=()=>'',named=()=>'',around=()=>'';
      let out;const later=(id,f)=>f(0),picks=(f,o,at)=>{const d=o.draw(358,60,0);out=[o.n,d.pts.length,(d.svg.match(/<rect/g)||[]).length,o.table.head.length,...o.table.rows.map(r=>r.length),o.tip(at).h,o.tip(o.n-1).r[0][1]]};"""
    days = [{"NOW": d, "MONTHEND": e} for d, e in (("2027-01-01", False), ("2027-01-22", False), ("2027-01-29", True))]
    assert said(piece, days, stubs) == [[4, 4, 4, 3, 3, 3, "A, Dec 2026", -5], [6, 6, 6, 4, 4, 4, "A, Dec 2026", -6], [6, 6, 6, 4, 4, 4, "A, Jan 2027", -6]]


def test_sizes_have_the_exchanges_names_and_price_to_profit_its_kind():
    for old in ("largest 50", "next 50 large", "150 middle-sized", "250 small", "250 micro"):
        assert old not in HTML + JS, f"{old!r}: the size has the exchange's own name"
    assert "without other income" in JS and "as filed" in JS


def test_the_count_of_companies_has_its_reason_where_it_stands():
    """ "67 companies", "52 of 72": the 73 of a year ago stood only at the foot of the page; and no one understood "with other companies of the kind"."""
    piece = "const out=" + cut("sectors", "`for its middle company; of ", "]:null,priced(o,k)]") + ";"
    days = [{"o": {"yr": [0] * n, "py": [20, 70, more, both]}} for n, more, both in ((73, 52, 72), (35, 30, 35))]
    assert said(piece, days, "const num=n=>({1:'one'})[n]||String(n);") == ["for its middle company; of 73 in the 750 a year ago 52 earned more, one cannot be compared",
                                                                         "for its middle company; of 35 in the 750 a year ago 30 earned more"]
    assert "companies of the kind" not in HTML and "could move by chance" in HTML
