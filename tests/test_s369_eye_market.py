"""Market after the eye check of 2 January 2027: people who had never seen the site read it on a phone (rows M1 to M32). Each test holds one thing that could come back."""
from __future__ import annotations

import re
from pathlib import Path

from tests.test_s409_missing_files_b import market, words_of_market, world  # noqa: F401  (the fixture)

PAGE = Path(__file__).resolve().parents[1] / "static" / "newlook" / "pages" / "market"
JS, HTML, CSS = ((PAGE / f"page.{k}").read_text(encoding="utf-8") for k in ("js", "html", "css"))
plain = lambda t: " ".join(t.replace("\u2060", "").split())  # noqa: E731


def flow(to="2026-12-31", now=("2026-12", 29155, 25927), last=("2026-11", 162177, -57114), record=(-389000, 1335000)):
    part = lambda f, i: {"foreign": f, "exchange": f - 10000, "new": 10000, "indian": i}  # noqa: E731
    return {"to": to, "rows": [["2026-10", 1, 2, 3, 4], [last[0], 1, 2, last[1], last[2]], [now[0], 1, 2, now[1], None]], "now": {"month": now[0], **part(*now[1:]), "indian_to": "2026-12-30", "whole": to[8:] > "29"},
            "last": {"month": last[0], **part(*last[1:])}, "twelve": part(-147632, 576000), "record": {**part(*record), "from": "2024-10"}, "indian_since": {"from": "2021-01", "foreign": -220000, "indian": 2025000},
            "largest": False, "times_the_next": 1, "sold_before": None, "all": part(5000, None), "opposite": 9, "of_value": None, "by_report": 28400, "twenty_one": {"from": "2026-12-02"}}


def test_who_bought_has_one_unit_in_the_whole_column(world):  # noqa: F811
    """December stood as "+₹29,200 Cr, exchange +12,800" over November's "+₹1.62 lakh Cr, exchange +1.52" (M9): the unit stands once, in the head."""
    table, month = words_of_market({**market(world), "flow": flow()}, "moneyTable", "flowMonthSay")
    assert "Cr" not in table and "," not in re.sub(r", new shares|, in part", "", table), table
    assert "December+0.29exchange +0.19, new shares +0.10+0.26to the 30th, in part" in plain(table) and "November+1.62" in plain(table) and "+20.25" in plain(table), table
    assert "net, in ₹ lakh crore</h3>" in HTML and "₹0.29 lakh Cr" in month


def test_a_month_or_a_year_that_has_only_begun_is_no_answer(world):  # noqa: F811
    """"In January, to the 1st, it did 0.2 points worse" was the answer to "month by month?" (M19)."""
    fifth = {"part": True, "late": False, "month": "2026-11", "lo": -2.3, "hi": 2.9, "usual": .9, "led": 43, "of": 62, "windows": {"1": 4.66, "3": 4.56, "12": 17.2}, "rows": [["2026-10", .2], ["2026-11", 4.66], ["2026-12", -.28]]}
    d = {**market(world), "fifth": fifth}
    answer, lately = words_of_market(d, "fifthAnswer", "fifthLately")
    assert answer == "In November it did 4.7 points better than the average share, over 12 months 17.2 better."
    assert lately.endswith("December, to the 31st: 0.3 points worse.")                       # a month of 15 trading days or more may be told, after the whole one
    young = {**d, "as_of": "2026-12-04", "wait": {**d["wait"], "rows": [r for r in d["wait"]["rows"] if r[0] <= "2026-12-04"]}}
    assert words_of_market(young, "fifthLately")[0].endswith("bring −2.3 to +2.9.")
    assert "R=G.part?grown(G.rows):G.rows" in JS


def test_a_sign_says_what_its_figures_are(world):  # noqa: F811
    """"A jump in the shares above their 50-day average: by 15 of 100 ...: 16, 60, 37, no": 37 is how many are above (M28)."""
    row = lambda *was: {"was": list(was), "there": 1, "lower": 40, "of": "days", "since": 2009, "to": None}  # noqa: E731
    signs = {"rows": {k: row(16.4, 60, 37) for k in ("above200", "above10", "few200", "fewpass", "foreign", "jump", "rebound")}, "on": ["2026-10-01", "2026-12-01", "2026-12-31"],
             "cut": {"few": 40, "jump": 15, "up": 5, "near": 3, "pass": 27.4, "flow": 14748}}
    got = words_of_market({**market(world), "signs": signs}, "sevenSigns")[0]
    for name in ("how far above it: now", "how many are above: now", "how many pass: now", "₹ lakh Cr: now", "how many are above, not the jump: now", "how far from the high, not the rebound: now"):
        assert name in got, name
    assert "The sign1 Oct1 DecNowsign there?" in got
    assert "in the second half</td>" not in HTML and HTML.count(">the opposite</td>") == 7


def test_the_first_answers_are_plain_sentences_from_the_figures(world):  # noqa: F811
    """"38 of 100 are above their average" (of what?), "Only the 250 small companies cost more ... than on their middle day", "they swapped", "their lead is at its best now" (M2, M7, M8, M18)."""
    d = market(world)
    dear = {"to": "2026-12-31", "rows": [["Nifty 50", 20, 22, 1, 2], ["Next 50", 17, 22, 1, 2], ["Midcap 150", 27, 29, 1, 2], ["Smallcap 250", 32, 29, 1, 2], ["Microcap 250", 24, 29, 1, 2]]}
    fold, answer, money = words_of_market({**d, "dear": dear, "flow": flow()}, "foldline", "dearAnswer", "moneyHead")
    assert re.fullmatch(r"\d+ of 100 shares are above their average price of the last 200 days; \d+ is usual\.", fold), fold
    assert answer == "No: four of five sizes cost less for their profit than usual, the Smallcap 250 more."
    assert money == "Foreigners sold since the record, but bought in November and December. Indian institutions bought, but sold in November."
    up = {**dear, "rows": [[r[0], 30, 22, 1, 2] for r in dear["rows"]]}
    assert words_of_market({**d, "dear": up}, "dearAnswer")[0] == "Yes: every size costs more for its profit than usual."


def test_smaller_or_larger_is_answered_by_index_and_by_the_middle_share(world):  # noqa: F811
    """Three answers stood in three places (M16): the index of the small ones up, their middle share down. The Nifty 100's own index comes with the pairs of each year."""
    d = market(world)
    y = 2025
    assert all(len(p) == 6 for p in d["by_year"]["pairs"])
    rows = [[y, "Smallcap 250", 250, -40, -11.9, 55, 38, 5.6]]
    for ix, mid, want in ((-2.1, -11.9, "By the index yes, by the middle share no."), (9, -11.9, "No, neither by the index nor by the middle share."), (-2.1, 4, "Yes, by the index and by the middle share."), (9, 4, "By the index no, by the middle share yes.")):
        by = {"pairs": [[y, .1, .1 + mid, mid, -1, ix]], "rows": rows}
        head, say = words_of_market({**d, "by_year": by}, "bysizeHead", "bysizeSay")
        assert head == want and "By index the Smallcap 250 rose 5.6%, the Nifty 100" in say, (head, say)


def test_a_year_of_one_day_is_not_drawn_and_not_told():
    """"in 2027, so far, it was 0.1%, on 1 January" beside whole years, "Hatched: the year is not over" under a bar nobody sees (M24, figures 8)."""
    assert "PAIR=grown(S0('Y','pairs')||[])" in JS and "Y=deepYear(all)===all.length-1?all:grown(all)" in JS and "const PR=grown(D.by_year.pairs)" in JS
    assert "${begun(run[0])&&run[1]>-5?''" in JS and "G.part&&!begun(END.slice(0,7))" in JS


def test_the_sizes_have_the_exchanges_names_and_price_to_profit_its_kind(world):  # noqa: F811
    """Decided for all pages on 2 January 2027: Midcap 150, Smallcap 250, Microcap 250; "as filed" at each price to profit."""
    old = re.compile(r"150 middle-sized|250 small|250 micro|micro (?:ones|companies|index)|the next 50")
    assert not old.search(JS) and not old.search(HTML)
    made = repr(market(world))
    assert not old.search(made) and "'Smallcap 250'" in made
    assert "Price to profit<small>as filed</small>" in JS and "Price to profit, as filed." in HTML and "Price to profit, as filed: ${nf(p0[3],1)} then, " in JS


def test_what_a_frame_means_is_said_where_the_first_one_stands():
    """One row is framed in nine pictures and nobody said why (M31)."""
    assert "Framed: the month read out above; touch another." in JS and "<b>A frame round a row, a month or a year:</b>" in HTML
    assert HTML.index('class="chips per"') < HTML.index('id="c-breadth"')                    # both choices stand over the picture they change


def test_the_index_behind_healthcare_has_its_own_name(world):  # noqa: F811
    """"Its medicine index" stood beside "Healthcare" on Sectors: it is the Nifty Pharma, and it holds medicine makers only."""
    leads = {"name": "Healthcare", "word": "medicine", "index": "Nifty Pharma", "rows": [["2026-01-01", 100, 100], ["2027-01-01", 138, 92]], "price": 38, "profit": -8, "middle": 20}
    answer, index = words_of_market({**market(world), "leads": leads}, "sectorAnswer", "sectorIndex")
    assert plain(answer).startswith("Healthcare, by price only: the profit behind the Nifty Pharma fell.")
    assert plain(index) == "The Nifty Pharma, medicine makers only, is up 38% over the last 12 months. The profit behind it fell 8%; the middle medicine company earned 20% more."
    answer, index = words_of_market({**market(world), "leads": {**leads, "name": "Power", "word": "power", "index": None}}, "sectorAnswer", "sectorIndex")
    assert plain(answer).startswith("Power, by price only: the profit behind its index fell.") and plain(index).startswith("The power index is up 38% ")
    from src.newlook.figures.market import NARROWER
    assert all(len(v) == 4 and v[3].startswith("Nifty ") for v in NARROWER.values())


def test_every_wait_has_the_year_it_began_in():
    """Only the two longest said "from 2000", "from 2008"; over the others stood a bare 17, 16, 13 (row 34)."""
    piece = JS[JS.index("W.forEach(v=>{const now=v===LAST,long"):JS.index("return{h,svg:up+")]
    assert piece.count("from,'n'") == 5 and "sm||e-a<50?from:'from '+from" in piece, "long, running (phone, narrow, wide), short"


def test_the_sentence_and_the_table_have_one_figure_and_a_sign_stays_with_it(world):  # noqa: F811
    """"Put in \u20b913.3 lakh Cr" stood over "+13.35", and a line ended in "+" with "\u20b90.26 lakh Cr" on the next."""
    say, table = words_of_market({**market(world), "flow": flow()}, "moneySay", "moneyTable")
    assert "sold \u20b93.89 lakh Cr" in plain(say) and "put in \u20b913.35 lakh Cr" in plain(say) and "+13.35" in plain(table) and "3.89" in table
    assert not re.search(r"(:mi\(v\)\)|'\+'|'\\u2212')\+('\\u20B9'|R\$)", JS), "a sign is joined to the rupee sign by signed()"


def test_a_year_that_is_level_is_told_as_level(world):  # noqa: F811
    """2012 was +0.2 points with the newest prices and \u22120.2 with the older ones: "8 of 17" and "7 of 17" hung on it."""
    line = next(x for x in JS.splitlines() if "put('yearsCount'" in x)
    above = next(x for x in JS.splitlines() if "const OV=overYears(PR)" in x)
    assert "q[3]>=.5" in above and "q[3]<=-.5" in above and "q[3]>0)" not in above and "lev=n-b-wo" in above
    assert "level in&nbsp;${lev}" in line and "worse in&nbsp;${wo}" in line
