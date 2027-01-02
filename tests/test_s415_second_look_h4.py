"""S415, the stock page looked at a second time: what was found on 1 January 2027, each mended for all shares. The share it was seen on is named beside each."""
from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace as NS

import pandas as pd
import pytest

from src.newlook.figures import stock
from src.newlook.lib import paid, stock_words
from tests.test_s388_second_reader import cut
from tests.test_s388_second_reader import said as run
from tests.test_s388_stock import said
from tests.test_s404_stock_page import ENDS, page, quarter, share

T = pd.Timestamp
DAY = T("2027-01-01")


# ── how far it can fall before the line (row 1) ───────────────────────────────

def test_the_distance_to_the_line_is_how_far_it_can_fall():
    """Anand Rathi: "14% above the line"; its close stood 16% above it, and a fall of 14% reaches it."""
    piece = cut("stock", "{const g=selling();put('room'", "$('#ruled .near1')") + "}"
    got = run(piece, [{"g_": {"gap": 13.6, "out": []}}, {"g_": {"gap": 0, "out": ["It left"]}}], "let out='';const selling=()=>g_,put=(k,t)=>{out=t},un=(v,d)=>v.toFixed(d)+'%';")
    assert "<span>It can fall <b>14%</b> before it reaches its selling limit. " in got[0] and "above the line" not in got[0] and "It left" in got[1]


# ── a handful of closes of an older share (row 2) ─────────────────────────────

OLD = dict(whole_life=False, on=False, lists=[], price__sessions=8, price__from="2026-12-22", price__ever="2026-12-22", price__top=[35.05, "2027-01-01"], price__hi=[35.05, "2027-01-01"], price__first="2027-01-01", price__close=35.05, price__last="2027-01-01",
           day="2027-01-01", d__per=[], d__ch=4.2, d__c0=33.65)


def test_eight_closes_of_an_older_share_are_neither_its_change_nor_its_high():
    """Globe International Carriers: "At its highest close", 31% under its close of February. We have its closes since 22 December."""
    w, _ = said(**OLD, traded_since=T("2026-02-10"))
    assert w["few"] and w["k1"] == "We have eight closes of it" and w["h1a"] == "We have only its last eight closes."
    assert w["s1"] == "The highest of them, \u20b935.05, is of 1 January. It has been on the NSE since February 2026, so it may have stood much higher before."
    assert not [k for k, v in w.items() if isinstance(v, str) and ("its highest close" in v.lower() or "since December 2026" in v)]


def test_a_share_listed_last_week_keeps_its_high_and_its_change():
    w, _ = said(**OLD | {"whole_life": True})
    assert not w["few"] and w["k1"].startswith("Up 4% since it was listed")
    assert not said()[0]["few"]


@pytest.mark.parametrize(("few", "ath", "has"), [(True, None, "the highest of these"), (False, None, "its highest close"), (False, [70, "2020-07-03"], "the highest of these")])
def test_the_word_at_the_last_close_of_the_picture(few, ath, has):
    """"its highest close" stood beside the last close of a line that holds only a part of its life, while the page names a higher one (Siemens)."""
    f = share([quarter(ENDS[-1], 2.0)], px=[[i * 7, 20 + i, None, None, None, None, 5] for i in range(40)], d0="2026-03-31", ath=ath or [59, "2026-12-29"], hi=[59, "2026-12-29"], first="2026-12-25")
    f["W"]["AAA"]["few"] = few
    texts = page(f, "span='all';life();return seen('c-life',1280).texts.map(t=>t.t)")
    assert has in texts and {"the highest of these": "its highest close", "its highest close": "the highest of these"}[has] not in texts
    phone = page(f, "span='all';life();return seen('c-life',390).texts.map(t=>t.t)")
    assert ("highest" in phone) == (has == "its highest close") and "highest here" not in phone           # that word was cut at the edge of a phone


# ── a payment of the larger company (row 3) ───────────────────────────────────

def changes(*rows) -> pd.DataFrame:
    return pd.DataFrame(rows, columns=["date", "kind", "factor", "status"]).assign(date=lambda x: pd.to_datetime(x["date"]))


def payments(*rows) -> pd.DataFrame:
    return pd.DataFrame(rows, columns=["date", "rupees"]).assign(date=lambda x: pd.to_datetime(x["date"]))


def test_a_dividend_from_before_a_split_off_is_set_against_the_price_as_the_older_closes_are():
    """Vedanta: 11 rupees of March 2026, at a price of 649, were told as a part of today's 226: 7.1% in place of 4.0%."""
    got = paid.against_today(payments(("2026-03-30", 11.0), ("2026-07-07", 5.0)), changes(("2026-04-30", "demerger", .3618, "ok")), DAY)
    assert got == (pytest.approx(11 * .3618 + 5), 11)
    both = paid.against_today(payments(("2026-03-30", 10.0)), changes(("2026-04-30", "demerger", .5, "ok"), ("2026-08-03", "split", .2, "ok")), DAY)
    assert both == (pytest.approx(1.0), pytest.approx(2.0))          # the payment itself is told in today's shares
    for c in (changes(("2026-03-02", "demerger", .5, "ok")), changes(("2026-04-30", "split", .5, "ok")), changes(("2026-04-30", "demerger", None, "ok"))):
        assert paid.against_today(payments(("2026-03-30", 11.0)), c, DAY) is None
    w, _ = said(price__close=226.25, pay={"year": [16.0, None, None, "off", 0], "today": [8.98, 11.0]})
    assert w["divi"] == "<b>It paid \u20b916 a share in twelve months,</b> \u20b911 of it before a part of the company left. Lowered for that as the older prices are, it is \u20b98.98, 4.0% of today\u2019s price."
    assert said(price__close=226.25, pay={"year": [16.0, 1.0, -6.0, "", 0], "today": None})[0]["divi"] == "<b>It paid \u20b916 a share in twelve months,</b> 7.1% of today\u2019s price."


# ── a share that is not listed any more (row 4) ───────────────────────────────

def test_nothing_ahead_is_said_of_a_share_that_left_the_exchange():
    """Hindware: "40 in 100 were back within a year" and what its year will be on 15 January, of a share that is not traded any more."""
    k = dict(whole_life=False, on=False, lists=[], price__close=72.0, price__top=[100.0, "2026-06-01"], price__hi=[100.0, "2026-06-01"], price__first="2024-12-30", studies={"back": [40, 43, 71], "since": 2010},
             d__per=[[1, "2026-11-30", 1.0, 1.0], [12, "2025-12-30", -29.0, 1.0]])
    assert said(**k)[0]["back"] and said(**k)[0]["backhead"].startswith("40 in 100")
    w, _ = said(**k, who={"kind": "gone", "last": "2026-12-08", "why": "", "into": None})
    assert w["back"] == w["backhead"] == ""


# ── what the year will be at the same price (row 5) ───────────────────────────

@pytest.mark.parametrize(("now", "then", "has"), [(-14, (-15, -4), "changes"), (-13, (-6, -7), "shrinks"), (20, (24, 31), "grows"), (20, (17, 31), "changes"), (-14, (-3, 16), "changes"), (1, (-5, -12), "changes"), (.3, (8, 12), "changes"), (9, (.2, 3), "changes"), (-7, (-4, .4), "changes")])
def test_a_year_that_grows_first_and_then_shrinks_is_said_to_change(now, then, has):
    """Concord Biotech: "The \u221214% shrinks even at the same price: to \u221215% by 15 January and \u22124% by 29 January"."""
    f = NS(stands=[["2027-01-15", then[0]], ["2027-01-29", then[1]]])
    assert f"% {has} even at the same price:</b> to " in stock_words._leaves(f, {12: [12, "2026-01-01", now, None]})


# ── it was first this high, or today's price was reached (row 8) ──────────────

def test_the_day_todays_price_was_first_reached_is_not_told_of_the_high():
    """Bank of Baroda: "Its highest close, 324.45, was on 26 February 2026. The price was first this high in June 2024." """
    k = dict(whole_life=False, price__close=272.9, price__last="2027-01-01", day="2027-01-01", price__from="2024-01-01", price__top=[324.45, "2026-02-26"], price__hi=[324.45, "2026-02-26"], price__first="2024-06-03")
    assert said(**k)[0]["s1"] == "Its highest close, \u20b9324.45, was on 26 February 2026. Today\u2019s price was first reached in June 2024."


@pytest.mark.parametrize(("ever", "told"), [({"ev": 288.0, "evd": "2007-12-12", "evw": None}, False), ({"ev": 190.0, "evd": "2012-03-01", "evw": None}, True), ({}, True)])
def test_no_day_is_the_first_this_high_where_the_highest_close_is_older_than_the_line(monkeypatch, ever, told):
    """Steel Authority: "Its price was first this high on 1 Jan 2008" in the picture, under "all-time high 288, 12 Dec 2007"."""
    day = T("2026-12-31")
    p = pd.Series(100.0, index=pd.bdate_range("2008-01-01", day))
    p["2012-03-01"], p["2012-03-02":] = 190.0, 120.0
    p.iloc[-1], none = 150.0, pd.Series(float("nan"), index=p.index)
    monkeypatch.setattr(stock, "lines_of", lambda *_: (none, none))
    got = stock.price(NS(all=NS(day=day, index=p), rupees=pd.DataFrame(), highs={"AAA": ever}), "AAA", p)
    assert got["first"] == ("2012-03-01" if told else "2026-12-31")
    words = said(whole_life=False, day="2026-12-31", **{f"price__{k}": got[k] for k in ("close", "last", "from", "first", "top", "hi")})[0]
    assert ("first" in words["h1a"] + words["s1"] or "No higher now than in March 2012; 14 years of dividends are not counted." in words["h1a"]) == told
    f = share([quarter(ENDS[-1], 2.0)], px=got["px"], d0=got["from"], ath=[*got["top"], None], hi=got["hi"], first=got["first"])
    drawn = " ".join(page(f, "span='all';life();return seen('c-life',1280).texts.map(t=>t.t)"))
    assert ("first this high" in drawn) == told and "1 Jan 2008" not in drawn


def test_the_highest_close_of_a_share_we_hold_in_part_says_since_when():
    """Amal: "At its highest close." of a company listed for decades, of which we had eight closes."""
    k = OLD | {"d__per": [[1, "2026-11-30", 22.0, -3.9]], "price__sessions": 100, "price__ever": "2026-08", "price__from": "2026-08-10", "price__close": 36.0, "price__top": [36.0, "2027-01-01"], "price__hi": [36.0, "2027-01-01"]}
    assert said(**k)[0]["s1"].startswith("At its highest close since August 2026.")
    assert said(**k | {"whole_life": True, "price__ever": None})[0]["s1"].startswith("At its highest close. ")


# ── from another exchange (row 12) ────────────────────────────────────────────

def test_a_share_that_came_from_another_exchange_was_not_listed_that_day():
    """EFC: "Up 1% since it was listed"; it was traded elsewhere since 2008 and came here in August 2025."""
    k = dict(price__ever="2008-01", price__from="2025-08-06", price__top=[352.13, "2025-07-15"], price__hi=[340.0, "2026-06-01"], price__first="2025-07-14", price__close=300.0)
    w, _ = said(**k)
    assert "before it came to the NSE in August 2025" in w["s1"] and w["spanall"] == "All we have" and "since it was listed" not in w["k1"] + w["h1a"]
    assert said()[0]["spanall"] == "Since listing"
    p = pd.Series(100.0, index=pd.bdate_range("2025-08-06", "2025-08-20"))
    g = NS(all=NS(changed=pd.DataFrame(columns=["code", "date", "kind", "factor", "status"])))
    told = [stock.notes_of(g, "EFCIL", {"was": None, "code": "EFCIL"}, p, True, None, c)[0][2] for c in (True, False)]
    assert told == ["It came to the NSE, first close \u20b9100 in today\u2019s shares.", "Listed, first close \u20b9100 in today\u2019s shares."]


# ── a share the exchange's list of ours leaves out (row 6) ────────────────────

def test_no_split_is_denied_of_a_share_our_list_leaves_out():
    """BN Agrochem split its shares in ten in November 2026, and its page said "no split or new shares to adjust for": our list does not hold it. So for 1,110 shares."""
    assert said(taken="", unlisted=True)[0]["checks"].endswith("; not checked for splits and new shares, which our list does not have for it")
    assert said(taken="", unlisted=False)[0]["checks"].endswith("; no split or new shares to adjust for") and "the split of March" in said(taken="the split of March 2026", unlisted=True)[0]["checks"]


# ── a quarter with an odd tax (row 7) ─────────────────────────────────────────

@pytest.mark.parametrize(("tax", "other", "before", "is_"), [(25, 1, 9, False), (0, 1, 9, False), (60, 1, 9, False), (-5, 1, 9, "tax"), (71, 0, 9, "tax"), (71, 1, None, True), (None, 1, 9, True), (25, None, 9, True), (float("nan"), 1, 9, True)])
def test_what_stands_as_filed_says_why(tax, other, before, is_):
    from src.newlook.lib import profits
    assert profits.as_filed(tax, other, before) is is_ or profits.as_filed(tax, other, before) == is_


TAXED = [quarter(e, 1.0, .9) for e in ENDS[:-3]] + [quarter(ENDS[-3], 1.36, .37, asfiled="tax"), quarter(ENDS[-2], 1.0, .9), quarter(ENDS[-1], -3.97, .45, asfiled="tax")]


def test_a_quarter_with_an_odd_tax_is_drawn_as_the_year_counts_it():
    """Madhya Bharat Agro Products, January to March 2026: 0.37 rupees in the year and in the times, and a full dark bar of 1.36 by quarter under "full is the business"."""
    got = page(share(TAXED), "what='share';by='q';pairs();return seen('c-quarters',1200)")
    at = len(TAXED) - 3
    assert [r[1:3] for r in got["tip"][at]["r"]] == [["\u20b90.37", "from the business, with 25% for tax; not compared"], ["\u20b90.99", "other income, one-off costs and the odd tax"], ["\u20b91.36", "as filed"]]
    assert "January to March 2026 and July to September 2026 had a tax under 0 or over 60 of 100: the full part counts 25 of 100 there, and nothing is compared with them." in got["how"] and "the costs or the tax were larger" in got["how"]
    row = dict(zip(got["table"]["head"], got["table"]["rows"][2]))
    assert (row["Profit from the business"], row["Other income less one-off costs"], row["Profit as filed"], row["On a year before"]) == ("4", "10", "14", "not compared")
    one = page(share(TAXED[:-1]), "what='share';by='q';pairs();return PIC['c-quarters'].how")
    assert "January to March 2026 had a tax under 0 or over 60 of 100: the full part counts 25 of 100 there, and nothing is compared with it." in one
    told = page(share([quarter(e, 1.0, .9) for e in ENDS[:-1]] + [quarter(ENDS[-1], 1.0, .9, asfiled=True)]), "what='share';by='q';pairs();return PIC['c-quarters'].how")
    assert told.endswith("July to September 2026 stands as filed: what the business alone made cannot be told, so nothing is compared with it.")


# ── splits by their terms, and the factor that is drawn (rows 9, 11) ──────────

def noted(monkeypatch, rows, p=None, **g) -> list[str]:
    p = pd.Series(100.0, index=pd.bdate_range("2026-01-01", "2027-01-01")) if p is None else p
    monkeypatch.setattr(stock, "changed", lambda *_: rows)
    return [n[2] for n in stock.notes_of(NS(**g), "AAA", {"was": None, "code": "AAA"}, p, False)]


def test_free_shares_are_told_in_whole_shares(monkeypatch):
    """City Union Bank: "one share became 1.33". Three became four."""
    got = noted(monkeypatch, [[f"2026-0{i + 2}-10", "bonus", f, "ok"] for i, f in enumerate((.75, .666667, .4, .583333, .595238, .5))])
    assert [t.split(":")[1].split(".")[0].strip() for t in got] == ["three shares became four", "two shares became three", "two shares became five", "seven shares became twelve", "25 shares became 42", "one share became two"]
    assert got[0] == "Free shares (a bonus issue): three shares became four. Older prices count \u00d7 0.750."


def test_a_split_and_free_shares_of_one_day_are_two_lines(monkeypatch):
    """Bosch, 23 December 2026: 10 rupees to 2, and three free shares for each: "A split: one share became 20"."""
    from src.newlook.lib import changes as c
    two = c.of_one_day([{"symbol": "BOSCHLTD", "ex_date": "2026-12-23", "session": "2026-12-23", "terms": ["Face Value Split (Sub-Division) - From Rs 10/- Per Share To Rs 2/- Per Share", "Bonus 3:1"]}])
    assert two["BOSCHLTD", "2026-12-23"] == [("split", .2), ("bonus", .25)]
    row = [["2026-12-23", "split", .05, "ok"]]
    assert noted(monkeypatch, row, same_day={("AAA", "2026-12-23"): [("split", .2), ("bonus", .25)]}) == ["A split: one share became five.<br>Free shares (a bonus issue): one share became four. Together older prices count \u00d7 0.050."]
    assert noted(monkeypatch, row, same_day={("AAA", "2026-12-23"): [("split", .2), ("bonus", .5)]}) == noted(monkeypatch, row) == ["A split: one share became 20. Older prices count \u00d7 0.050."]


def test_the_factor_told_is_the_one_the_line_is_drawn_with(monkeypatch):
    """Vedanta: "Older prices count \u00d7 0.351", and the line above it lowered by 0.362; the exchange's two closes give the one, our closes the other."""
    days = pd.bdate_range("2026-04-01", "2026-05-29")
    cut_ = T("2026-04-30")
    raw = pd.Series([700.0 if d < cut_ else 250.0 for d in days], index=days)
    ours = pd.Series([700.0 * .362 if d < cut_ else 250.0 for d in days], index=days)
    row = lambda f: [["2026-04-30", "demerger", f, "ok"]]  # noqa: E731
    g = {"all": NS(printed=pd.DataFrame({"AAA": raw}))}
    assert noted(monkeypatch, row(.351), ours, **g) == ["A part became a company of its own. Older prices count \u00d7 0.362."]
    assert noted(monkeypatch, row(.351), ours, all=NS(printed=pd.DataFrame())) == ["A part became a company of its own. Older prices count \u00d7 0.351."]
    assert noted(monkeypatch, row(.7), ours, **g)[0].endswith("\u00d7 0.700.")          # two ways of measuring one thing stand near each other; this is another


# ── names that read as a whole sector (row 10) ────────────────────────────────

def test_no_company_is_called_by_the_name_of_a_sector_or_a_thing():
    """HCG: "Healthcare stands 19% below its highest close", beside the page of the sector of that name."""
    from src.newlook.lib import names
    full = {"HCG": "Healthcare Global Enterprises", "ACGL": "Automobile Corporation of Goa", "ANGELONE": "Angel One", "IDEA": "Vodafone Idea", "RELTD": "Ravindra Energy", "GERMAN": "German Green Steel and Power",
            "WEALTH": "Wealth First Portfolio Managers", "CHOICEIN": "Choice International", "CONCOR": "Container Corporation of India", "ENERGYDEV": "Energy Development Company"}
    got = names.shorts(full)
    assert list(got.values()) == ["HCG", "ACGL", "Angel One", "Vodafone Idea", "Ravindra Energy", "German Green", "Wealth First", "Choice Intl.", "Concor", "Energy Dev."]
    assert max(map(len, names.SHORT.values())) <= names.LONGEST


# ── one figure for one quarter (row 14) ───────────────────────────────────────

def test_the_profit_of_a_quarter_is_the_one_of_the_picture_and_the_compared_one_is_named():
    """Vedanta: "8.76 without other income" over a bar of 8.68. Gabriel: a bar of 6.16 beside one of 5.04, and "20% less": the year before has no filing, so both are compared by our file, at 4.03."""
    def told(ex, like, was):
        q = [quarter(e, was + 1, was, x=900.0) for e in ENDS[:-1]] + [quarter(ENDS[-1], ex + 1, ex, x=905.0, told=1, alt={"ex": like, "x": 905.5})]
        return page(share(q), "what='share';by='q';const t=twoProfits();pairs();return [t.h6,t.s6,seen('c-quarters',1200).tip.at(-1).r]")
    h6, s6, tip = told(8.68, 8.76, 3.2)
    assert "its own business 174% more; as filed" in h6 and "ts own business \u20b98.68; counted as the year before is, \u20b98.76 after \u20b93.20, as filed" in s6.replace("after 3.20", "after \u20b93.20")
    assert tip[0][1] == "\u20b98.68" and ["", "+174%", "on a year before, counted as that is, at \u20b98.76"] in tip
    h6, s6, tip = told(6.16, 4.03, 5.04)
    assert "its own business 20% less; as filed" in h6 and "ts own business \u20b96.16; counted as the year before is, \u20b94.03 after 5.04, as filed" in s6
    h6, s6, tip = told(4.404, 4.404, 3.2)
    assert "counted" not in s6 + str(tip)
    q = [quarter(e, 4.2, 3.2, x=900.0) for e in ENDS[:-1]] + [quarter(ENDS[-1], 9.68, 8.68, x=905.0, told=1, alt={"ex": 8.76, "x": 905.5})]
    assert page(share(q), "stepsC();return PIC['c-steps'].how").endswith("both are counted by our file here: \u20b98.76 for each share, by its own filing \u20b98.68.")


# ── the largest move after a result (row 15) ──────────────────────────────────

@pytest.mark.parametrize("w", [1200, 900, 390])
@pytest.mark.parametrize("moves", [(-19.9, 2, 3, -1, 2), (3, -15.5, 2, 1, -14), (1, 2, 3, -2, -9), (-4, 3, -4.1, 20, 1)])
def test_the_figure_of_the_deepest_fall_stands_clear_of_the_months(w, moves):
    """Concord Biotech: "\u221219.9%" was printed over "Feb"."""
    rd = [[f"2025-{m}", "", d, v] for (m, d), v in zip((("09", "2025-11-03"), ("12", "2026-02-10"), ("03", "2026-05-12"), ("06", "2026-08-11"), ("09", "2026-11-10")), moves)]
    got = page(share([quarter(ENDS[-1], 2.0)], rd=rd, mv=[], ordinary=[1.3, -.4, 15]), f"rdays(at('#c-rd'));return seen('c-rd',{w})")
    months = [t["y"] for t in got["texts"] if t["t"] in ("Nov", "Feb", "May", "Aug")]
    figures = [t["y"] for t in got["texts"] if "%" in t["t"]]
    assert months and figures and max(figures) <= min(months) - 18, (figures, months)


# ── the times on top beside the charts (row 7, S459) ──────────────────────────

def counted(mark="tax", t=50.0, ex=(.9, .37, .8, 1.3), each=True) -> str:
    """The words under "What is paid for it?" of a share at 209.02 whose quarter to March 2026 bore an odd tax."""
    ends = ("2025-12-31", "2026-03-31", "2026-06-30", "2026-09-30")
    q = [{"e": e, "eps": v, "ex": v, "x": v * 100, "asfiled": mark if i == 1 else False} for i, (e, v) in enumerate(zip(ends, ex))]
    return said(price__close=209.02, d__q=q, hundred=[[92.0, 4.0, 1.7, 2.3], 1.9, 44300], earn__timesx=t, each={e: (1.0, 100.0) for e in ends} if each else {})[0]["s8"]


def test_where_the_times_above_and_the_charts_part_both_are_named():
    """HCG: 181 times on top, 203 by its charts. The group's profit is one count in both; the outside owners' part and the number of shares are not."""
    way = ": the two count the outside owners\u2019 part and the number of shares in slightly different ways."
    assert counted().endswith(" By the charts of its profit it would be 62 times" + way) and counted(ex=(.9, -3.1, .8, 1.3)).endswith(" By the charts of its profit these four quarters made a loss" + way)
    for got in (counted(t=62.1), counted(mark=False, t=61.8), counted(mark=False, t=62.5), counted(each=False), said()[0]["s8"]):
        assert "By the charts" not in got and "above count" not in got           # both read the same, one in a hundred is no second figure, and without the count of each quarter nothing is said


def taxed(**last) -> pd.DataFrame:
    """Eight quarters of one company, 100 crore after 25 of 100 for tax, 40 of it other income; `last`: {days before the end: what is another}."""
    ends = pd.date_range("2024-12-31", "2026-09-30", freq="QE")
    q = pd.DataFrame({"symbol": "AAA", "quarter_end": ends, "fetched": DAY, "basis": "consolidated", "sales_label": "Sales", "sales": 1000.0, "operating_profit": 300.0, "pbt": 400.0, "other_income": 40.0, "tax_pct": 25.0, "net_profit": 300.0, "eps": 3.0})
    for name, v in last.items():
        q.loc[5, name] = v
    return q


@pytest.mark.parametrize(("tax", "net", "one"), [(-100.0, 800.0, 270.0), (90.0, 40.0, 270.0), (50.0, 200.0, 180.0), (30.0, 280.0, 252.0)])
def test_a_quarters_tax_is_counted_alike_on_top_and_in_the_charts(tax, net, one):
    """NTPC, January to March 2026: a tax credit of 31 of 100. The times counted it as profit and stood at 10.9, the charts with the usual 25 and made 12.7. Under 0 or over 60
    of 100 both count 25 now, and between 35 and 60 both count the tax as it was."""
    from src.newlook.lib import price_to_profit
    from tests.test_s398_filings_on_pages import inputs
    q = taxed(tax_pct=tax, net_profit=net, eps=net / 100)
    x = replace(inputs(q), shares_now=pd.Series({"AAA": 100.0}))
    got = price_to_profit.table(["AAA"], x).loc["AAA"]
    assert [v for _, v in got["each"].values()] == pytest.approx([270.0, one, 270.0, 270.0])
    assert sum(r["ex"] for r in stock.quarters_of(NS(quarters=q, inputs=x), "AAA")[0][-4:]) == pytest.approx(got["business_a_share"], rel=.005) == (810 + one) / 100


def test_the_count_of_the_times_gives_what_each_quarter_adds():
    from src.newlook.lib import price_to_profit
    from tests.test_s404_stock_figures import inputs
    ends = pd.date_range("2025-03-31", "2026-09-30", freq="QE")
    q = pd.DataFrame({"symbol": "AAA", "quarter_end": ends, "fetched": DAY, "basis": "consolidated", "sales_label": "Sales", "sales": 1000.0, "operating_profit": 300.0, "pbt": 400.0, "other_income": 40.0, "tax_pct": 25.0, "net_profit": 300.0, "eps": 3.0})
    got = price_to_profit.table(["AAA"], inputs(q)).loc["AAA"]
    assert list(got["each"]) == [f"{e:%Y-%m-%d}" for e in ends[-4:]] and sum(v for v, _ in got["each"].values()) == pytest.approx(got["business_a_share"])
    assert [w for _, w in got["each"].values()] == [270.0] * 4
