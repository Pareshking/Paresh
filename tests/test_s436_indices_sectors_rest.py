"""S436, Indices and Sectors: what was left of the trial of the four blind checkers (2 January 2027)."""
from __future__ import annotations

from tests.test_s388_second_reader import cut, said
from tests.test_s447_market_indices_sectors import HTML, JS


def test_the_map_of_the_sectors_has_an_answer_for_its_headline():
    """It was "Ahead or behind, and how many of its companies are above their average": the question of a picture, not what it shows."""
    piece = cut("sectors", "const mapSay=", "\nlet pick=") + "const out=mapSay();"
    case = lambda *ups: {"K": [str(i) for i in range(len(ups))], "M1": "2026-12-01", "UPS": ups}  # noqa: E731
    before = "const SX=k=>({up:UPS[+k]});const longDay=d=>'1 December';"
    got = said(piece, [case([[6, 10], [6, 10]], [[5, 10], [6, 10]], [[9, 12], [1, 12]]), case([[1, 10], [0, 0]], [[2, 10], [1, 10]]), case([[8, 10], [1, 10]], [[2, 10], [1, 10]])], before)
    assert got == ["Two of the 3 sectors have more than half of their companies above their average; on 1 December it was two.",
                   "None of the 2 sectors has more than half of its companies above their average; on 1 December there was none.",
                   "One of the 2 sectors has more than half of its companies above their average; on 1 December there was none."]
    assert 'data-t="maph2"' in HTML["sectors"] and 'data-t="m1"' not in HTML["sectors"] and "put('m1'" not in JS["sectors"]


def test_a_name_that_stands_apart_from_its_square_gets_a_line():
    assert "far:own>(near?5.5:7.5)" in JS["sectors"] and "names.forEach(q=>{if(!q.at.far)return;" in JS["sectors"]


def test_stripes_mean_one_thing_on_a_page():
    """They said "worked out afterwards" too; since S453 words say that where it matters, and a box is filled or empty. What is left on
    Indices is the year that is not over, and its picture says so."""
    for page in ("sectors", "indices"):
        assert "Hatched:" not in JS[page] and "Dashed" not in HTML[page] and "atched" not in HTML[page], page
    assert "url(#hat" not in JS["sectors"] and JS["indices"].count("url(#hat") == 1 == JS["indices"].count("yr===OPEN?'url(#hatB)':I2")
    assert "`The last column, ${OPEN}, is not over" in JS["indices"] or "` The last column, ${OPEN}, is not over" in JS["indices"]
    assert "Filled: the three leaders stayed ahead; empty: they did not." in JS["sectors"] and "Counted on past prices, from the middle company" in JS["sectors"]
    assert "Black and grey: the sectors." in HTML["sectors"]


def test_the_styles_say_ahead_and_behind_before_the_first_line():
    """Since S369 in the words over them: inside the picture they stood like a fourth column, and at 820 px on the bars."""
    at = HTML["indices"].index
    assert at("Above the blue line: points ahead") < at("Filled: an index chosen from the Nifty 500.") < at('id="stylerows"')
    assert "'ahead','ax'" not in JS["indices"] and "hh=Math.abs(q)<.05?0:" in JS["indices"] and "return(hh?box(" in JS["indices"]      # 0.0 has no bar
