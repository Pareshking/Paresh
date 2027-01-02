"""S369, the eye check of 2 January 2027: what two people who had never seen the Backtest page stumbled over."""
from __future__ import annotations

import json
import re

import numpy as np

from tests.test_s434_backtest_finds import SCRIPT, WHOLE, page


def test_the_head_over_a_change_is_the_verdict_of_the_list():
    """30 shares (29 and 47 of 100) stood under "No: behind before 2010 and since.", while the scale on the same screen and the list of every change said that we cannot tell."""
    got = page("Object.entries(C).map(([k,c])=>[k,c[3],...verdict(facts(c))]).concat(OW.sets.filter(s=>s.v!=='live').map(s=>[s.n,s.v,...verdict(s)]))")
    assert len(got) == len(WHOLE["chg"]) + len([s for s in WHOLE["own"]["sets"] if s["v"] != "live"])
    for name, v, head, why in got:
        assert head.startswith({"passes": "Yes, ", "worse": "No: worse", "cannot tell": "Cannot tell: "}[v]), name
        assert why and why.count(":") <= 1 and "only" not in head + (why if v == "cannot tell" else ""), name
    told = {k: (head, why) for k, _, head, why in got}
    assert told["stocks: 30"] == told["stocks: 15"] == ("Cannot tell: a little behind before 2010 and since.", "Luck alone often makes a gap like this.")
    assert told["stocks: 10"] == ("Cannot tell: behind before 2010 and since.", "Since 2010 clearly; before 2010 it may be luck.")
    assert "Of everything else we cannot tell." in SCRIPT and "Not shown" not in SCRIPT


def test_the_first_table_says_what_the_first_half_year_made():
    """27.2% a year, 33.8 before 2010: only a grey line under the long picture said that the last six months of 1999 alone made 116%."""
    table, still = page("[$('#pairs').innerHTML,SAID['still-3']]", "AFTER=false;say();")
    months = WHOLE["months"]
    a_year = lambda j, lo, hi: (lambda v: 100 * (np.prod([1 + r[j] / 100 for r in v]) ** (12 / len(v)) - 1))([r for r in months if lo <= r[0] <= hi])
    row = re.search(r'<tr class="sub">.*?</tr>', table).group(0)
    assert f"{a_year(1, '2000-01', '2009-12'):.1f}%" in row and f"{a_year(3, '2000-01', '2009-12'):.1f}%" in row and table.count('class="sub"') == 1
    half = np.prod([1 + r[1] / 100 for r in months[:6]]) - 1
    assert f"which made {100 * half:.0f}%" in row and f"without 1999 ({100 * half:.0f}%)" in row and months[5][0] == "1999-12"
    assert f"{a_year(1, '2000-01', '2099-12'):.1f}% without the first six months" in table
    assert f"({WHOLE['R']['jan']['three5']:.1f}% on the average of five buying days)" in still and "five buying days" not in table and "The first six months alone made" not in SCRIPT
