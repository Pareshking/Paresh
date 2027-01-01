"""S415, part 2: the code of the new pages read by someone who did not write it (2 January 2027)."""
from __future__ import annotations

from tests.test_s388_second_reader import cut, said


def test_only_a_symbol_of_the_exchange_is_taken_from_a_holdings_file():
    """A broker's file also has lines such as a total or a note: they were kept as shares, and written into the page as they stood."""
    sym = cut("actions", "const SYM=", "/* what can be a symbol")
    take = cut("actions", "function csv(text){", "\n\n/* ---------- 6.")
    files = ["Instrument,Qty.,Avg. cost\nTITAN-EQ,5,3500\nM&M,2,\nBAJAJ-AUTO,1,9000\nTotal (3 shares),8,\n<b>note</b>,1,1\n", "a,b\n1,2\n"]
    got = said("const all=csv(FILE),out=all&&[all.filter(m=>SYM.test(m.s)).map(m=>[m.s,m.q,m.price]),all.filter(m=>!SYM.test(m.s)).map(m=>m.s)];out",
               [{"FILE": f} for f in files], before=f"const F={{was:{{}}}},known=()=>false;{sym}{take};")
    assert got == [[[["TITAN", 5, 3500], ["M&M", 2, None], ["BAJAJ-AUTO", 1, 9000]], ["TOTAL (3 SHARES)", "<B>NOTE</B>"]], None]
    page = cut("actions", "function load(){", "function own(){") + cut("actions", "if(e.target.id!=='csv'", "'The file could not be read'")
    assert page.count("SYM.test(m.s)") == 3 and "this line was left out" in page       # what the browser kept, the file, and the words for what was left out
