"""S453, Portfolio (the user, 2 January 2027: "All these worked out, live rules etc not required in any pages, my family members will get confused"): no word and no mark of
how a month was made, but one line on the first screen. What left the page, and where it still stands: docs/archive/S453/PORTFOLIO.md."""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pytest

from src.newlook import pages
from src.newlook.figures import portfolio
from src.newlook.lib import record
from tests.test_s388_second_reader import cut, said

ROOT = Path(__file__).resolve().parents[1]
FOLDER = pages.STATIC / "pages/portfolio"
PAGE, CSS, HTML = [(FOLDER / f"page.{k}").read_text(encoding="utf-8") for k in ("js", "css", "html")]
LINE = "This site’s record begins in October 2026; earlier months were calculated from past prices."
GONE = re.compile(r"worked[ -]?out|\bafterwards\b|\b(?:live|recorded|tested|dashed|hatched|hatching)\b|broken rim|went live|\b(?:old|older|new|newer) (?:rules?|ones by)\b"
                  r"|\brules (?:for selling |of that time |used )?(?:until|from|since|by then)\b|\brules for selling\b|what changed then", re.I)
KEYS = {record.OUT: 1, record.LIVE: 1, "bought in a worked-out month, sold live": 1, record.WAITING: 2}        # the kinds as the figures name them: compared, never printed
DATES = "const YR4=s=>s.slice(0,4),MN=s=>MON[+s.slice(5,7)-1],MY4=s=>MN(s)+' '+YR4(s),MYR=MN,flat=v=>Math.abs(v).toFixed(1),pc=v=>sg(v);"


def texts(code: str) -> list[str]:
    """Every piece of text that the script holds: what stands in quotes, and what stands between the ${…} of a template, each piece for itself. No comment, no name, no pattern."""
    out, stack, i, before = [], [], 0, "("
    while i < len(code):
        c = code[i]
        if stack and stack[-1] == "`":
            at = i
            while code[i] != "`" and not code.startswith("${", i):
                i += 2 if code[i] == "\\" else 1
            out.append(code[at:i])
            if code[i] == "`":
                stack.pop()
                before = "x"
            else:
                stack.append("{")
                i += 1
                before = "("
        elif code.startswith("/*", i) or code.startswith("//", i):
            i = code.find("*/", i) + 1 if code[i + 1] == "*" else code.find("\n", i)
        elif c in "'\"" or c == "/" and before in "(,=:[!&|?{};>+":
            j, group = i + 1, False
            while code[j] != c or group:
                group = c == "/" and (code[j] == "[" or group and code[j] != "]")
                j += 2 if code[j] == "\\" else 1
            if c != "/":
                out.append(code[i + 1:j])
            i, before = j, "x"
        else:
            if c in "`{":
                stack.append(c)
            elif c == "}":
                stack.pop()
            if not c.isspace():
                before = c
        i += 1
    assert not stack, "the script could not be read to its end"
    return out


def test_the_reader_of_the_script_finds_the_words_and_only_the_words():
    got = texts("const live=F.worst.live,a=`x ${live?'was live':`so ${n} far`} y`,r=/live/g;/* worked out */\nconst b=\"old rules\";//live\n")
    assert got == ["x ", "was live", "so ", " far", " y", "old rules"]
    assert [bool(GONE.search(t)) for t in ("It went live", "24 of 64, worked-out", "the older rules", "rules from January 2027", "the old rules for selling", "recorded on 1 October")] == [True] * 6
    assert not any(GONE.search(t) for t in ("This site’s record begins", "a better rule from luck", "an older portfolio", "what it holds", "delivery only since "))


def test_no_word_of_how_a_month_was_made_stands_on_the_page():
    """Every text of the script: sentences, heads, tables, readings, words for a screen reader, the three files."""
    found = [t for t in texts(PAGE) if GONE.search(t)]
    for key, n in KEYS.items():
        assert found.count(key) == n, key
    left = [t[max(0, GONE.search(t).start() - 50):GONE.search(t).end() + 50] for t in found if t not in KEYS]
    assert not left, left
    seen = re.sub(r"<[^>]+>", " ", HTML[:HTML.index('<p class="fine legal">')])
    assert not GONE.search(seen) and "What the colours mean" in seen


def test_the_one_line_stands_once_and_takes_its_month_from_the_data():
    """It says what the months before October 2026 are. Never that somebody earned them."""
    piece = DATES + cut("portfolio", "const BEGINS=", "\n") + "\nconst out=BEGINS;"
    assert said(piece, [dict(M1="2026-10", OUT=[1], B=None), dict(M1="2026-10", OUT=[], B={}), dict(M1="2027-02", OUT=[], B=None)]) == [LINE, LINE, "This site’s record begins in February 2027."]
    assert PAGE.count("${BEGINS}") == 1 and sum(t.count("calculated from past prices") for t in texts(PAGE)) == 2 and PAGE.count("${RECBEGINS(y)}") == 1 and not any("2026" in t and "record begins" in t for t in texts(PAGE))
    first = cut("portfolio", "const first=()=>`", "const young=id=>")
    assert first.index("${headline()}") < first.index("${BEGINS}") < first.index('<div class="cards">')


def test_the_headline_is_the_result_since_october():
    piece = DATES + cut("portfolio", "const GR=(a,k=1)", ",outA=") + ";" + cut("portfolio", "const stands=", "\n/* ") + "\nconst out=headline();"
    live = [["2026-09-30", 100, 100, 100], ["2027-01-01", 102.2, 106.3, 107]]
    assert said(piece, [dict(LIVE=live, M1="2026-10")]) == ["4.1 points behind the market since October."]
    assert 'id="h1">${headline()}</h1>' in PAGE and "M1=LV.length?LV[0][0]" in PAGE and "LIVE=F.live||[]" in PAGE


def test_2026_still_made_48_3_per_cent():
    """All twelve months multiplied, as the record holds them, in one sentence and as one bar."""
    months = json.loads((ROOT / "data/track_record.json").read_text(encoding="utf-8"))["months"]
    rows = [dict(m=m, k=record.LIVE if r["origin"] == "recorded" else record.OUT, a=r["strategy"] * 100, b=-.8 if m.endswith("12") else 0.0) for m, r in months.items() if m < "2027"]
    assert len(rows) == 12 and (np.prod([1 + r["a"] / 100 for r in rows]) - 1) * 100 == pytest.approx(48.3, abs=.05)
    piece = DATES + "const SEES={};" + cut("portfolio", "const monthPart=()=>", "\n/* ---------- the parts") + "\nconst out=/<h2[^>]*>(.*?)<\\/h2>/.exec(monthPart())[1];"
    assert said(piece, [dict(YEARS=portfolio.years(rows, None))]) == ["In 2026 the paper portfolio made 48.3%. The market lost 0.8%."]
    assert ".parts" not in PAGE and "s+=stand(X1,r.a,'y')" in PAGE


def test_the_sum_of_a_period_is_named_by_its_dates():
    cards = re.findall(r'<article class="card (\w+)[^"]*"><p class="how"><b>(.*?)</b>(?: <span>(.*?)</span>)?</p>', cut("portfolio", "const first=()=>`", "const BM="))
    assert [c[0] for c in cards] == ["first", "second", "before"]
    assert cards[0][1:] == ("Since ${MN(M1)}", "${YR4(M1)}") and cards[1][1:] == ("${wide(OUTP)}${slim(short3(OUTP))}", "${OUTY}") and cards[2][1].startswith("${B?BYEARS:") and cards[2][2] == ""
    assert "Ahead in ${num(OUT.filter(r=>r[2]>r[3]).length)} of ${num(OUT.length)} months.</b></p></article>" in PAGE, "nothing more under the second"
    short = said("const " + cut("portfolio", "short3=", ";/*") + ";const out=['January to September 2026','Since October 2026','May to June'].map(short3);", [{}])
    assert short == [["Jan to Sep 2026", "Since Oct 2026", "May to Jun"]]


def test_one_solid_sign_for_the_portfolio_over_the_whole_time():
    """No hatching, no broken rim, no dashed line, no frame round some months: neither in the pictures nor in their keys."""
    assert not re.search(r"<pattern|stroke-dasharray|replay|rimline|nightline|'(?:hat|hol|dash)\b|class=\"sw[ \"]", PAGE)
    assert not re.search(r"repeating-linear-gradient|\.rimline|\.nightline|\.sw\b|\.hat\b|\.hol\b|\.card\.(?:work|live)", CSS)
    got = said(cut("portfolio", "const bar=(x,y,w,h,who,o='')", "\n") + "\nconst out=bar(1,2,10,20,'y');", [{}], "const YO='orange',MK='blue';")[0]
    assert got == '<rect x="1.0" y="2.0" width="10.0" height="20.0" rx="2" style="fill:orange;"/>'
    assert re.search(r"\.card:is\(\.first,\.second\)\{border-color:var\(--ink\)\}", CSS), "the same frame for the two parts of 2026"


def test_the_files_to_download_name_the_periods_by_their_dates():
    piece = DATES + "const OUTK='worked out',LIVEK='live',MIXK='bought in a worked-out month, sold live',OUTW='January to September 2026',M1='2026-10';" + \
        cut("portfolio", "const when=k=>", ",csv=") + ";const out=[OUTK,LIVEK,MIXK,'held','running','not recorded yet',''].map(when);"
    assert said(piece, [{}]) == [["January to September 2026", "since October 2026", "bought before October 2026, sold since", "still held", "since October 2026, still running",
                                 "since October 2026, not final yet", ""]]
    source = (ROOT / "src/newlook/lib/record.py").read_text(encoding="utf-8")
    assert '"bought in a worked-out month, sold live"' in source, "the key that is translated is the key that is sent"


def test_what_left_is_written_down():
    """A redesign removes nothing silently (the user, 28 November 2026)."""
    for name, most in (("PORTFOLIO.md", 7168), ("RULES_CHANGED.md", 3072)):
        text = (ROOT / "docs/archive/S453" / name).read_bytes()
        assert 500 < len(text) < most, name
