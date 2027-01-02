"""S445 (owner, 2 January 2027: "Don't have other industries or sectors. Similarly we need indices contribution for example N50, NN50 etc"): where every one of the 50
strongest shares was, month by month, by sector and by index."""
import pandas as pd
import pytest

from src.engine.index_universe import index_history
from src.newlook.figures import dashboard
from src.newlook.lib import market_figures as mf
from tests.test_s388_second_reader import PAGES, cut, said

D = [pd.Timestamp(d) for d in ("2026-08-31", "2026-09-30", "2026-10-30")]


def timeline(start: list[str], *changes: tuple[str, list[str], list[str]], aliases: dict | None = None) -> dict:
    return {"baseline": {"date": "2026-01-01", "symbols": start}, "changes": [{"date": d, "added": a, "removed": r} for d, a, r in changes],
            "aliases": {old: {"new_symbol": new} for old, new in (aliases or {}).items()}}


def best(*days: list[str]) -> pd.DataFrame:
    return pd.DataFrame([(d, s) for d, held in zip(D, days) for s in held], columns=["date", "symbol"])


# ── the index a share was in on the day ───────────────────────────────────────

def test_a_share_counts_where_it_stood_on_the_day_not_where_it_is_now():
    small, micro = timeline(["A", "B"], ("2026-09-30", ["M"], ["B"])), timeline(["M", "N"], ("2026-09-30", ["B"], ["M"]))
    count, even = mf.by_index(D, best(["A", "M"], ["A", "M"], ["A", "B"]), {"Small": small, "Micro": micro})
    assert count.loc["Small"].tolist() == [1, 2, 1] and count.loc["Micro"].tolist() == [1, 0, 1]
    assert list(count.index) == ["Small", "Micro"] and even == {"Small": 1.0, "Micro": 1.0}


def test_a_share_listed_under_its_old_code_is_found_under_its_new_one():
    count, _ = mf.by_index(D[:1], best(["NEW"]), {"Next": timeline(["OLD", "X"], aliases={"OLD": "NEW"})})
    assert count.loc["Next"].tolist() == [1] and len(count) == 1


def test_a_share_in_no_list_is_counted_apart_so_that_the_sum_holds():
    count, _ = mf.by_index(D[:2], best(["A", "?"], ["A", "B"]), {"Small": timeline(["A", "B"]), "Gone": None})
    assert count.loc[mf.UNPLACED].tolist() == [1, 0] and count.loc["Gone"].tolist() == [0, 0] and count.sum().tolist() == [2, 2]


def test_an_even_spread_goes_by_the_number_of_companies():
    lists = {n: timeline([f"{n}{i}" for i in range(k)]) for n, k in zip([n for n, _ in dashboard.INDICES], (50, 50, 150, 250, 250))}
    _, even = mf.by_index(D[:1], best([f"Nifty 50{i}" for i in range(50)]), lists)
    assert [round(v, 1) for v in even.values()] == [3.3, 3.3, 10.0, 16.7, 16.7] and sum(even.values()) == pytest.approx(50)


def test_the_five_indices_hold_every_company_of_the_market_once():
    """By the site's own record of members: on the last day of each quarter of 2026 no company is in two of the five, and together they are the market's (one
    company stands under its old code in the market's list until March 2026)."""
    from src.engine.membership import members_on
    market = index_history("nifty_total_market")
    for day in ("2026-03-30", "2026-06-30", "2026-09-30", "2026-12-31"):
        five = [members_on(index_history(k), day, canonical=True) for _, k in dashboard.INDICES]
        assert [len(f) for f in five[:3]] == [50, 50, 150] and sum(map(len, five)) == len(set().union(*five))
        assert set().union(*five) == members_on(market, day, canonical=True)


# ── all of them, largest now first ────────────────────────────────────────────

def test_every_sector_is_there_and_each_month_adds_up():
    names = ["Financial Services", "Capital Goods", "Healthcare", "Power", "Oil, Gas & Consumable Fuels", "Oil Gas & Consumable Fuels", "Realty"]
    count = pd.DataFrame([[20, 10, 4], [3, 24, 5], [1, 2, 13], [4, 9, 5], [1, 0, 0], [0, 1, 0], [0, 0, 0]], columns=D, index=names)
    sizes, even = pd.DataFrame([[9, 20, 11], [20, 26, 16]], columns=D, index=["Nifty 50", "Nifty Next 50"]), {"Nifty 50": 13.5, "Nifty Next 50": 13.5}
    got = dashboard.lead(D, count, sizes, even)["all"]
    assert [s for s, _ in got["sectors"]] == ["Healthcare", "Capital goods", "Power", "Finance", "Oil and gas"]      # now, then the year's largest; none that never had one
    assert dict(got["sectors"])["Oil and gas"] == [1, 1, 0]                                    # one sector under two spellings
    assert [sum(v) for v in zip(*(v for _, v in got["sectors"]))] == got["n"] == [29, 46, 27] == [sum(v) for v in zip(*(v for _, v, _ in got["sizes"]))]
    assert got["sizes"][0] == ["Nifty 50", [9, 20, 11], pytest.approx(13.5, abs=1e-4)]
    assert dashboard.lead(D, count)["all"]["sizes"] is None


# ── what the page says of them ────────────────────────────────────────────────

SECTORS = [["Healthcare", [1, 15, 13]], ["Automobiles", [13, 6, 10]], ["Consumer services", [0, 2, 6]], ["Finance", [21, 7, 0]]]
SIZES = [["Nifty 50", [8, 0, 4], 3.3333], ["Nifty Next 50", [5, 2, 1], 3.3333], ["Smallcap 250", [13, 18, 22], 16.6667], ["Index not known", [0, 1, 0], None]]


def says(*cases: dict) -> list:
    return said(cut("dashboard", "function whereSays(", "\nfunction where50(") + ";const out=whereSays(S,I,of,on).map(s=>s.replace(/<[^>]*>/g,''));", list(cases))


def test_the_sentence_is_worked_out_from_the_figures():
    (sectors, sizes), alone, same = says(dict(S=SECTORS, I=SIZES, of=50, on="on 1 Jan"), dict(S=[["Finance", [3, 3, 2]]], I=None, of=2, on="today"),
                                         dict(S=SECTORS[:1] + [["Finance", [21, 7, 3]]], I=None, of=16, on="today"))
    assert sectors == "The 50 strongest shares are in 3 sectors on 1 Jan; a year ago they were in as many. Healthcare, automobiles and consumer services have 29 of them; a year ago the three largest had 35."
    assert sizes == ("The Nifty 50 and the Nifty Next 50 together have 5 of the 50 strongest shares on 1 Jan and had 13 a year ago; an even spread over the 750 companies would give about 7. "
                     "The Smallcap 250 has the most, 22; an even spread would give about 17.")
    assert alone[0].startswith("The 2 strongest shares are in 1 sector today; a year ago they were in as many. Finance has 2 of them;")
    assert " Healthcare and finance have 16 of them;" in same[0]


def test_the_table_of_all_sectors_stands_first_and_open_with_its_two_positions():
    """The user, 2 January 2027, 17:19, before the picture of three sectors: "It still shows 3 sectors". The whole stood one screen below it."""
    html, js = ((PAGES / "dashboard" / f).read_text(encoding="utf-8") for f in ("page.html", "page.js"))
    part = html[html.index('id="p-lead"'):html.index('id="p-lead"') + 2600]
    assert part.index('id="where-by"') < part.index('id="where"') < part.index('id="c-lead"') < part.index("<details")          # not in a fold
    assert 'value="sectors" checked><span>Sectors</span>' in part and 'value="sizes"><span>Indices</span>' in part
    assert '<th scope="row">All</th>${A.n.map(' in js and "leaders(cur,L);where50(cur);" in js      # the sum is the day's own; drawn again with every list


def test_the_tablets_rows_say_once_what_their_figures_are():
    css = (PAGES / "dashboard" / "page.css").read_text(encoding="utf-8")
    tablet = css[css.index("@media (min-width:48em) and (max-width:63.99em){\n  .row{"):]
    tablet = tablet[:tablet.index("\n}")]
    assert "display:inline" not in tablet and ".row.hd>.c-move" not in tablet and ".row.hd>.c-t{" not in tablet      # "this month", "traded a day": in the head, not in the rows
