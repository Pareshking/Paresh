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
