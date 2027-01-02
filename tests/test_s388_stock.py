"""S388: the stock page's figures, begun: which share an address means, its closes joined from two files, its price against its own ordinary days. Made-up shares."""
from __future__ import annotations

import re
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pandas as pd
import pytest

from src.loaders import nse_long, results_told
from src.newlook.figures import stock
from src.newlook.lib import price_to_profit, stock_words

ROOT = Path(__file__).resolve().parents[1]

DAYS = pd.bdate_range(end="2026-12-30", periods=400)


@pytest.fixture
def ground():
    rng = np.random.default_rng(2)
    px = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(.001, .01, (400, 2)), axis=0)), index=DAYS, columns=["AAA", "OLDB"])
    shares = NS(new_code={"OLDB": "NEWB"}, old_codes={"AAAOLD": "AAA"}, others={"SIDE": "Side Ltd"}, gone=lambda last: [["LEFT", "Left Ltd"]])
    beside = pd.DataFrame({"SIDE": [5.0, 6.0]}, index=DAYS[-2:])
    all_ = NS(day=DAYS[-1], index=pd.Series(1000.0, index=DAYS), shares=shares, beside=beside, printed=pd.DataFrame(), names={"two": [{"typed": "TWIN", "into": ["AAA", "SIDE"]}]})
    return NS(all=all_, px=px, lines=stock.Later(lambda k: px.drop(columns="OLDB")), order={"tm": {"AAA": [], "OLDB": []}}, rupees=px * 0 + 7.0, of={"AAA": {}, "OLDB": {}}, told=results_told.NONE, highs={})


def test_which_share_an_address_means(ground):
    kind = lambda s: {k: v for k, v in stock.which(ground, s).items()}  # noqa: E731
    assert kind("aaa") == {"s": "AAA", "code": "AAA", "kind": "ranked"}
    assert kind("NEWB") == kind("OLDB") == {"s": "OLDB", "code": "NEWB", "kind": "ranked"}      # its figures stand under the ranking's code, the page says today's
    assert kind("AAAOLD") == {"s": "AAA", "code": "AAA", "kind": "ranked", "typed": "AAAOLD"}
    assert kind("TWIN")["into"] == ["AAA", "SIDE"] and kind("SIDE")["kind"] == "listed" and kind("LEFT")["kind"] == "gone" and kind("NOPE")["kind"] == "unknown"


def test_the_older_closes_stand_in_the_newer_ones_measure(ground, monkeypatch):
    old = pd.concat([pd.Series(50.0, index=pd.bdate_range(end=DAYS[0] - pd.Timedelta(days=1), periods=10)), ground.px["AAA"] / 2])      # as before a split of one into two
    monkeypatch.setattr(nse_long, "load_columns", lambda c, **k: pd.DataFrame({"AAA": old}))
    p = stock.closes_of(ground, "AAA")
    assert len(p) == 410 and p.iloc[0] == pytest.approx(100.0) and p.iloc[-1] == ground.px["AAA"].iloc[-1]
    monkeypatch.setattr(nse_long, "load_columns", lambda c, **k: None)
    assert stock.closes_of(ground, "AAA").equals(ground.px["AAA"]) and len(stock.closes_of(ground, "SIDE")) == 2 and stock.closes_of(ground, "NOPE").empty


def test_closes_of_one_a_week_give_way_to_the_exchanges_own(ground, monkeypatch):
    """Before October 2024 the ranking's closes are one a week. The picture took them for days: an average of 200 of them was one of four years, and
    ITC's highest close was that of a Friday, 489.98, and not 480.47 of the day before."""
    own = ground.px["AAA"].copy()
    weeks = pd.bdate_range(end=DAYS[0] - pd.Timedelta(days=1), periods=300)
    old = pd.concat([pd.Series(np.linspace(20, 50, 300), index=weeks), own / 2])
    ground.px = pd.DataFrame({"AAA": pd.concat([old[:DAYS[0] - pd.Timedelta(days=1)][4::5] * 2.1, own])})
    mixed = ground.px["AAA"]
    since = stock.daily_from(mixed)
    assert DAYS[0] <= since <= DAYS[9] and stock.daily_from(own) == DAYS[0]
    monkeypatch.setattr(nse_long, "load_columns", lambda c, **k: pd.DataFrame({"AAA": old}))
    p = stock.closes_of(ground, "AAA")
    assert len(p) == 700 and p.iloc[299] == pytest.approx(100.0) and stock.daily_from(p) == p.index[0]
    ground.lines = stock.Later(lambda k: p.tail(500).to_frame("AAA"))
    e2, e5 = stock.lines_of(ground, "AAA", p)
    every, record = (x.ewm(span=200, min_periods=160).mean() for x in (p, p.tail(500)))
    assert e2.index.is_unique and e2.first_valid_index() == p.index[159] and e2.iloc[-1] == record.iloc[-1] and e2.iloc[550] == every.iloc[550]
    monkeypatch.setattr(nse_long, "load_columns", lambda c, **k: None)              # no long file of it: the weeks are drawn, no average is counted on them
    ground.lines = stock.Later(lambda k: pd.DataFrame())
    e2, e5 = stock.lines_of(ground, "AAA", stock.closes_of(ground, "AAA"))
    assert e5.first_valid_index() >= since + pd.Timedelta(days=30) and e2.first_valid_index() > since + pd.Timedelta(days=200)


def test_an_average_is_counted_for_the_list_a_share_is_asked_in(ground):
    made = []
    ground.lines, ground.order = stock.Later(lambda k: made.append(k) or ground.px * 2), {"tm": {"OLDB": []}, "small": {"AAA": []}}
    p = ground.px["AAA"]
    assert stock.averaged(ground, "AAA", p).equals(p * 2) and stock.averaged(ground, "AAA", p).equals(p * 2) and made == ["smaller_companies"]
    assert stock.averaged(ground, "SIDE", p) is p and made == ["smaller_companies"]


def test_the_price_against_its_own_ordinary_days(ground):
    p = ground.px["AAA"].copy()
    p.iloc[-1] = p.iloc[-2] * 1.2
    d = stock.price(ground, "AAA", p)
    assert d["move"] == 20 and d["larger"] == 100 and d["first"] == d["top"][1] == str(DAYS[-1].date()) and d["last"] == str(DAYS[-1].date())
    assert len(d["px"]) == 400 and d["px"][-1][1] == round(p.iloc[-1], 2) and d["px"][0][2] is None and d["px"][-1][5] == 7
    short = stock.price(ground, "SIDE", p.tail(30))
    assert short["ordinary"] is None and short["e200"] is None and short["larger"] is None            # thirty days have no ordinary one


def test_no_share_to_tell_apart_is_no_fault():
    q = pd.DataFrame({"symbol": ["AAA"], "quarter_end": [pd.Timestamp("2026-09-30")], "net_profit": [5.0], "eps": [1.0]})
    assert price_to_profit.growth_a_share(["AAA"], NS(quarters=q, day=DAYS[-1])) == {}


def test_what_the_site_does_not_hold_is_named_with_the_file_it_needs():
    assert set(stock.NOT_HELD) == {"half", "bank", "parts", "makes"}
    assert all("MB" in need or "file" in need or "filed" in need or "by hand" in need for need, _ in stock.NOT_HELD.values()) and all("DATA." in shape or "W." in shape for _, shape in stock.NOT_HELD.values())


# ── the sentences: one share, moved into each state the page knows ────────────

def share(**k):
    """What figures/stock.py hands to the words for a share held since 2 November, at 2,230 with a high of 2,250."""
    lists = [{"k": "tm", "of": 750, "place": 2, "among": 2, "pass": 200, "held": True, "known": True, "since": "2026-11-02", "bought": [1542.0, 44.6], "buffer": 90, "plan": None, "at": {"high": 1800.48, "averages": 1489.87, "e50": 1898.99, "e200": 1489.87}}]
    q = [{"e": e, "eps": x, "ex": x - .1, "asfiled": False} for e, x in (("2025-09-30", 4.0), ("2025-12-31", 4.5), ("2026-03-31", 4.7), ("2026-06-30", 3.4), ("2026-09-30", 4.6))]
    d = {"cap": 47364, "per": [[1, "2026-11-30", 22.0, -3.9], [12, "2025-12-30", 145.0, -.6]], "c0": 764.65, "ch": 191.6, "mk": 1.9, "sec": ["Healthcare", 67, 2, 41], "q": q, "y": [], "rd": [], "ordinary": [1.3, -.45, 15], "row": 5, "group": True, "mid": 51.5, "use": [192.6, 20.6],
         "week": [["2026-12-18", 95, 203, ""], ["2026-12-24", None, 201, "over 20% under its high"], ["2026-12-30", 2, 200, ""]]}
    price = {"close": 2230.0, "last": "2026-12-30", "from": "2024-12-18", "first": "2026-12-24", "top": [2250.6, "2026-12-24"], "hi": [2250.6, "2026-12-24"], "ordinary": 1.3, "move": -.45, "larger": 15, "sessions": 502}
    earn = {"lender": False, "times": 126.1, "timesx": 132.0, "times_kind": None, "times_wo": None, "times_why": None, "loss_without_other": False}
    paid = {"when": "a year", "ago": "a year ago", "t": [75, 132], "g": [145, 39, 76], "why1": None}
    f = NS(name="Sai Life", full="Sai Life Sciences", who={"kind": "ranked"}, day="2026-12-30", on=True, new=False, whole_life=True, price=price, lists=lists, sector="Healthcare", d=d, pay=None, earn=earn, paid=paid,
           check=pd.Timestamp("2027-01-28"), fill=pd.Timestamp("2026-12-31"), decided=True, fails=[], hundred=[[71, 9, 5, 15], []], field="Pharmaceuticals", was=None, studies={}, still=[60, 14], keeps=8, main=750, limited=False, stuck=None, stands=None,
           first_check=None, reported="2026-11-05", next_result=None, due=pd.Timestamp("2027-02-14"), missing=0, taken="", notes=[], codes=[], left=[], sold=[], unread=[], ahead=[],
           young=None, company=None, trade=None, state=False, stored=False, many=None, parted=[], hours=False, later=None, traded=20)
    for name, v in k.items():
        at, _, key = name.partition("__")
        if key:
            (f.lists[0] if at == "list" else getattr(f, at))[key] = v
        else:
            setattr(f, at, v)
    return f


def said(**k):
    return stock_words.words(share(**k))


def test_the_selling_rules_stand_nearest_first_and_the_buying_ones_as_the_rule_reads_them():
    w, r = said()
    assert [x[1] for x in r["sell"]] == ["\u20b91,800", "\u20b91,490", "90th"] and [x[0].split()[0] for x in r["buy"]] == ["Above", "Within"]
    assert w["rule"].index("1,800") < w["rule"].index("90th place") < w["rule"].index("it is 2nd now") and "1,490" not in w["rule"]           # the nearer price alone beside the bar (S453); both stand in the fold
    assert "In the paper portfolio since 2 November:" in w["rule"] and "It stayed at the check of 30 December" in w["rule"]
    w, r = said(list__at={"high": 1800.48, "averages": 1900.0, "e50": 1950.0, "e200": 1900.0})
    assert [x[1] for x in r["sell"]] == ["\u20b91,900", "\u20b91,800", "90th"] and "below <b>\u20b91,900</b>" in w["rule"]           # the nearer line comes first, whichever it is
    ahead = [["2026-12-31", "dividend of \u20b92"], ["2027-01-08", "split"], ["2027-01-20", "results"]]
    assert said(ahead=ahead)[0]["when"][2:] == [["Dividend of \u20b92 a share", "31 December, for those who own it before"], ["Split", "8 January"]]
    assert [x[0] for x in w["when"]] == ["Reported", "Next result"] and w["when"][1][1] == "by 14 February; not announced"


@pytest.mark.parametrize(("k", "has"), [
    ({"list__plan": "sell"}, "It did not pass the check of 30 December and is sold at the close of 31 December."),
    ({"decided": False, "list__at": {"high": 2300.0, "averages": 1489.0, "e50": 1900.0, "e200": 1489.0}}, "At \u20b92,230 it is below its selling limit of <b>\u20b92,300.</b> If it still is at the next check, on 28 January, it is sold."),
    ({"on": False, "list__held": False}, "<b>Not in the paper portfolio.</b>"),
    ({"on": False, "list__held": False, "list__plan": "buy"}, "it is bought at the close of 31 December"),
    ({"on": False, "list__held": False, "list__among": None, "fails": ["high"]}, "For Sai Life that high sets a line of <b>\u20b91,800</b>; it closed at \u20b92,230"),
    ({"on": False, "list__held": False, "list__among": None, "fails": ["average"]}, "For Sai Life the average is <b>\u20b91,899</b>"),
    ({"on": False, "list__held": False, "list__among": None, "fails": ["average", "high"]}, "fails both"),
    ({"on": False, "list__held": False, "price__sessions": 101, "first_check": pd.Timestamp("2027-02-25")}, "it cannot be bought yet:</b> that takes a one-year high of at least 126 trading days, and this share has 101. The first check it can pass is at the end of February"),
    ({"on": False, "lists": []}, "<b>Not in the paper portfolio, and it cannot be bought:</b>"),
])
def test_the_rule_line_in_each_state(k, has):
    w, r = said(**k)
    assert has in w["rule"] and w["rule"].count("<b>") == w["rule"].count("</b>") and (r is None) == (k.get("lists") == [])
    assert ("nobook" in w) == (r is not None and r["sell"] is None) and (w.get("rulehead") == "None looks at it.") == (r is None)


@pytest.mark.parametrize(("k", "key", "is_"), [
    ({}, "h1", '<em class="li">Sai Life</em> closed at \u20b92,230. <span>\u22120.5%, a calm day for it.</span>'),
    ({"price__move": 0.0}, "h1", '<em class="li">Sai Life</em> closed at \u20b92,230. <span>Unchanged.</span>'),
    ({"price__last": "2026-12-24"}, "h1", 'We have no price of <em class="li">Sai Life</em> for 30 December. <span>Its last: \u20b92,230, on 24 December.</span>'),
    ({"price": None, "who": {"kind": "gone"}, "on": False, "lists": []}, "h1", "Sai Life: <span>it is no longer listed on the NSE.</span>"),
    ({"price": None, "who": {"kind": "listed"}, "on": False, "lists": []}, "h1", "Sai Life: <span>we have no price of it.</span>"),
    ({}, "h1a", "0.9% below its highest close ever."),
    ({"price__top": [2230.0, "2026-12-30"]}, "h1a", "At its highest since it was listed."),
    ({"price__ever": "day"}, "h1a", "0.9% below its one-year high."),
    ({"price__ever": "day"}, "l1", "The Nifty Total Market fell 0.6%. Sai Life stands 0.9% below its one-year high."),
    ({"price__ever": "day"}, "s1", "Its one-year high, \u20b92,250.60, was on 24 December 2026. Its highest close ever is not certain, as our records do not agree on it."),
    ({"price__ever": "day", "price__hi": [2230.0, "2026-12-30"]}, "h1a", "At its one-year high."),
    ({"price__ever": "day", "price__hi": [2230.0, "2026-12-30"]}, "s1", "Its highest close ever is not certain, as our records do not agree on it."),
    ({"price__ever": "2024-12", "price__top": [2230.0, "2026-12-30"]}, "h1a", "At its highest close since December 2024."),
    ({"price__ever": "2024-12"}, "s1", "Its highest close since December 2024, \u20b92,250.60, was on 24 December 2026; our prices begin in December 2024."),
    ({}, "h8", "Over a year it earns 39% more. The rest is a higher price for that profit."),
    ({"paid__g": [-21, 39, -43]}, "h8", "Over a year it earns 39% more, and yet the price fell 21%."),
    ({"paid__g": [-21, -40, 31]}, "h8", "Over a year it earns 40% less, and the price fell 21%."),
    ({"paid__g": [-33, -8, -28]}, "h8", "Over a year it earns 8% less. The rest is a lower price for that profit."),
    ({"paid__g": [54, 88, -18]}, "h8", "Over a year it earns 88% more, and the price rose 54%."),
    ({"paid__g": [20, 0, 20]}, "h8", "Over a year it earns about the same, and the price rose 20%."),
    ({"paid__g": [18, 16, 2]}, "h8", "Over a year it earns 16% more, and the price rose 18%."),
    ({"paid": {"why": "loss"}}, "s8", "Not compared with a year ago: it made a loss then."),
    ({"earn__times": None, "earn__timesx": None, "earn__times_why": "loss"}, "h8", "It made a loss, so there is no profit to set its price against."),
    ({"earn": None, "d__q": []}, "h8", "What is paid for it cannot be said."),
    ({"hundred": [[80, 20, 9, -9], []]}, "h2", "In a year its business loses \u20b99 on each \u20b9100 it sells."),
    ({"hundred": [[80, 18, 1.7, .3], []]}, "k2", "Keeps less than \u20b91 of each \u20b9100 it sells"),
    ({"hundred": [[80, 18, 2.3, -.3], []]}, "k2", "Loses less than \u20b91 on each \u20b9100 it sells"),              # Eternal and 13 more were said to keep it (S399)
    ({"hundred": [[80, 18, 2.3, -.3], []]}, "h2", "In a year its business loses less than \u20b91 on each \u20b9100 it sells."),
    ({"d__use": [None, None]}, "h12", "Whether it can be sold cannot be said."),
    ({"d__use": [.4, .3]}, "h12", "Hardly: \u20b90.4\u00a0Cr is traded on a usual day, a year ago 0.3."),
    ({}, "s12", "That can go back: its trading grew ninefold in a year."),
])
def test_a_sentence_and_its_opposites(k, key, is_):
    assert said(**k)[0][key] == is_


def test_a_share_that_outgrew_its_list_is_still_held_and_is_sold():
    """On 30 December 2026 eleven of the twenty smaller companies the test held had come into the Nifty 1000: ranked there, held by the other rule."""
    x = {"k": "small", "of": 464, "held": True, "since": "2026-11-02", "bought": [100.0, 12.0], "plan": "sell"}
    w, r = said(list__held=False, left=[x])
    assert w["rule"] == "<b>In the paper portfolio of smaller companies since 2 November:</b> bought at \u20b9100, now <b>+12%.</b> It is no longer one of the smaller companies, so it is sold at the close of 31 December. The Total Market portfolio does not hold it."
    assert w["offlist"] and w["goes"].endswith("31 December") and r["sell"] == [["No longer one of the smaller companies", "\u2013", "it is sold at the close of 31 December"]] and "nobook" not in w
    w, r = said(lists=[], left=[x | {"k": "tm", "plan": None}], decided=False)
    assert r is None and "It is no longer in the Nifty Total Market, so it is sold at the next check, on 28 January." in w["rule"] and w["goes"] == "it is sold at the next check"
    assert w["rulehead"] == "One: it is no longer in the Nifty Total Market, so it is sold."
    w, _ = said(lists=[], left=[x])        # the smaller companies are a list of our own, no index (found in the January rehearsal, S458)
    assert w["rulehead"] == "One: it is no longer one of the smaller companies, so it is sold."
    w, _ = said(left=[x])
    assert w["rule"].startswith("<b>In the paper portfolio since") and not w["offlist"] and w["rule"].endswith("The portfolio of smaller companies holds it too; it is no longer one of the smaller companies, so it is sold at the close of 31 December.")


def test_a_held_share_without_a_close_did_not_leave_its_list():
    """28 January 2027, rehearsed: a smaller company held, on its list, without a close that day, so without a row in the ranking. The page said it was
    no longer one of the smaller companies and would be sold in February; it is sold the next day, for the missing close (S458)."""
    x = {"k": "small", "of": 464, "held": True, "since": "2026-11-02", "bought": [100.0, 12.0], "plan": "sell", "no_close": True}
    w, r = said(lists=[], left=[x])
    assert r is None and not w["offlist"] and w["rulehead"] == "One: a share without a close on the day of the check is sold."
    assert w["rule"].endswith("It had no close on 30 December, the day of the check, and is sold at the close of 31 December.")
    assert "no longer" not in w["rule"] + w["norules"]
    w, _ = said(lists=[], left=[x | {"plan": None}], decided=False)
    assert w["rule"].endswith("It has no place now, as we have no price of 30 December. A share without a close on the day of the check is sold; the next check is on 28 January.")


def test_what_could_not_be_read_is_never_said_to_be_so():
    """With no record to read the page said "does not hold it"; with a list missing, "it is on none of our lists"."""
    w, r = said(list__held=False, list__known=False, on=False)
    assert "could not be read just now,</b> so whether it holds this share is not known" in w["rule"] and "Not in" not in w["rule"] and "does not hold" not in w["rule"] and "could not be read" in w["nobook"] and r["sell"] is None
    w, r = said(lists=[], unread=["small"], on=False)
    assert r is None and w["rule"].startswith("<b>Whether a paper portfolio holds it is not known just now:</b> one of our three could not be read") and w["h5"] == "Its place is not known just now." and "none" not in w["rule"] + w["s5"] + w["norules"]


def test_a_share_two_rules_hold():
    n1000 = share().lists[0] | {"k": "n1000", "of": 1000, "since": "2026-12-01"}
    f = lambda a, b: share(lists=[share().lists[0] | {"plan": a}, n1000 | {"plan": b}])  # noqa: E731
    end = lambda a, b: stock_words.words(f(a, b))[0]["rule"].split("The Nifty 1000 portfolio ")[1]  # noqa: E731
    assert end(None, None) == "holds it too." and end("sell", "sell") == "holds it too, and sells it too." and end(None, "sell") == "holds it too, and sells it at the close of 31 December."


def test_the_evening_of_a_sale_says_which_rule_sold_it_and_on_which_list():
    """On 31 December 2026 the page said of Cupid, sold at that very close, "The rule does not hold it"."""
    x = lambda k, why, n=467: {"k": k, "of": n, "why": why}  # noqa: E731
    high, both, gone = "more than 20% below its one-year high", "below its 200-day average and not above its 50-day one", "left the companies it chooses from"
    off = {"day": "2026-12-31", "price__last": "2026-12-31", "decided": False, "fill": None, "on": False, "list__held": False, "list__among": None, "list__plan": None, "fails": ["high"]}
    line = lambda sold, **k: stock_words.words(share(**off | k, sold=sold))[0]["rule"]  # noqa: E731
    cupid = line([x("tm", high), x("n1000", high)])
    assert cupid.startswith("<b>Sold from the paper portfolio at the close of 31 December:</b> at the check it was more than 20% below its one-year high. "
                            "The Nifty 1000 portfolio sold it too, for the same reason. Free places go to the strongest shares") and "does not hold" not in cupid and cupid.endswith("it closed at \u20b92,230.")
    assert "at the close of 31 December:</b> at the check it was below its 200-day average. The Total Market portfolio does not hold it. Free places" in line([x("small", both)])
    assert "<b>Sold from the paper portfolio of smaller companies at the close of 31 December:</b> it is no longer one of the smaller companies." in line([x("small", gone)])
    assert ": at the check it was out of the best 90, place 112. It cannot be bought again: Sai Life is in none of our three groups of companies." in line([x("tm", "out of the best 90, place 112")], lists=[]).replace("</b>", "")
    held = line([x("small", gone)], on=True, list__held=True)
    assert "In the paper portfolio since" in held and held.endswith("or past 90th place; it is not among the shares counted now. The portfolio of smaller companies sold it at the close of 31 December: it is no longer one of the smaller companies.")
    assert "sold at this close" in said(**off, sold=[x("tm", high)])[0]["nobook"] and "<b>Not in the paper portfolio.</b>" in line([])


def test_the_evening_of_a_purchase_says_it_was_bought():
    now = {"day": "2026-12-31", "decided": False, "fill": None, "list__since": "2026-12-31", "list__bought": [2230.0, 0.0]}
    w, _ = said(**now)
    assert w["rule"].startswith("<b>Bought for the paper portfolio at the close of 31 December</b>, at \u20b92,230. It is sold if it is below <b>\u20b91,800</b> at the next check, on 28 January") and "level" not in w["rule"]
    n1000 = share().lists[0] | {"k": "n1000", "of": 1000}
    both = lambda a, b: stock_words.words(share(day="2026-12-31", decided=False, lists=[share().lists[0] | {"since": a}, n1000 | {"since": b}]))[0]["rule"].split("The Nifty 1000 portfolio ")[1]  # noqa: E731
    assert both("2026-12-31", "2026-12-31") == "bought it too, at the same close." and both("2026-11-02", "2026-12-31") == "bought it at the close of 31 December."


def test_what_was_sold_comes_from_the_records_own_trades():
    t = pd.DataFrame({"Period Start": pd.to_datetime(["2026-11-02", "2026-12-31", "2026-12-31", "2026-12-31"]), "Symbol": ["OLD", "CUPID", "SAILIFE", "BLISSGVS"], "Action": ["\U0001f534 SELL (Exit)", "\U0001f534 SELL (Exit)", "\u26aa HOLD (Retained)", "\U0001f534 SELL (Exit)"],
                      "Reason / Signal": ["x", "Failed 52W High Filter (< 80%)", "Buffer Zone Retention (Rank #2)", "Not in the index on 30 Dec 2026"]})
    y = NS(record={"tradebook": t}, book=pd.DataFrame({"Symbol": ["SAILIFE"]}), ranking=pd.DataFrame(index=range(750)), system="x")
    assert stock.sold_now({"total_market": y}, pd.Timestamp("2026-12-31")) == {"CUPID": [{"k": "tm", "of": 750, "why": "more than 20% below its one-year high"}], "BLISSGVS": [{"k": "tm", "of": 750, "why": "left the companies it chooses from"}]}


def test_every_place_for_a_sentence_is_filled():
    """`rdnot`, why the days of the results are not here, had a place and no sentence in it."""
    from src.newlook.pages import STATIC
    html, js = ((STATIC / "pages" / "stock" / n).read_text(encoding="utf-8") for n in ("page.html", "page.js"))
    names = set(re.search(r"const NAMES=\[(.*?)\]", js).group(1).replace("'", "").split(","))
    asked = set(re.findall(r'data-t="(\w+)"', html))
    assert not {n for n in asked - names if f"put('{n}'" not in js and f"['{n}'," not in js}
    assert not names - asked - {"twice"}


def test_what_the_price_did_after_each_result():
    rd = [["2026-03", "2026-05-05 14:10", "2026-05-05", 4.0], ["2026-06", "2026-08-04 18:00", "2026-08-05", -2.0], ["2026-09", "2026-11-05 23:21", "2026-11-06", 6.0]]
    w = said(hours=True, d__rd=rd)[0]
    assert w["rdhead"] == "The middle move is 4.0%, on an ordinary day 1.3%." and "The price rose two times in three." in w["rdnot"]
    assert said(hours=True)[0]["rdhead"] == "We do not have it." and said(hours=True, d__rd=rd[:1])[0]["rdhead"] == "One result so far."


def test_each_result_stands_at_the_session_that_answered_it(ground):
    p, days = ground.px["AAA"], pd.DatetimeIndex(DAYS)
    ground.all.sessions = days
    ground.lines = stock.Later(lambda k: pd.DataFrame())
    a, b = days[-40], days[-5]
    ground.told = pd.DataFrame({"symbol": ["AAA", "AAA", "SIDE"], "quarter": pd.to_datetime(["2026-06-30", "2026-09-30", "2026-09-30"]),
                                "told": [a + pd.Timedelta(hours=14), b + pd.Timedelta(hours=18), b]})
    got = stock.told_of(ground, "AAA", p)
    assert [r[0] for r in got] == ["2026-06", "2026-09"] and [r[2] for r in got] == [str(a.date()), str(days[-4].date())]
    assert got[1][3] == round((p[days[-4]] / p[b] - 1) * 100, 4) and stock.told_of(ground, "OLDB", p) == []


def test_a_name_from_outside_is_made_safe_and_what_is_not_held_says_so():
    w, _ = said(name="<b>X & Y", on=False)
    assert "&lt;b&gt;X &amp; Y" in w["h1"] and "<b>X" not in w["h1"] + w["rule"]
    assert [w[k] for k in ("h9", "h11", "rdhead", "rochead", "agown", "agcash")] == ["Its money in and out is not here yet.", "Who holds it is not here yet.", *["Not here yet."] * 2, *["Not here yet"] * 2]
    assert all(len(w[k]) > 60 and "not" in w[k] for k in ("s9", "s11", "rdnot", "roc"))            # each says in words what is missing
    lender = said(earn__lender=True, trade="a lender")[0]
    assert lender["h9"] == "Of a lender this is another question." and lender["rochead"] == "" and lender["k2"] == "15% more for each share"


# ── the lists of figures, each in its order ───────────────────────────────────

def test_the_months_of_trading_the_times_and_the_line_that_sells(ground, monkeypatch):
    v = ground.rupees
    v.loc[DAYS[-20]:, "AAA"] = 21.0
    tr, use = stock.usual_months(ground, "AAA", False)
    assert [m for m, _ in tr] == sorted({m for m, _ in tr}) and tr[0][0] == "2025-12" and tr[-1] == ["2026-12", 21.0] and use == [21.0, 7.0] and len(tr) == 13
    p = pd.Series(100.0, index=DAYS)
    q = [{"e": e, "ex": x} for e, x in (("2025-06-30", 1.0), ("2025-09-30", 1.0), ("2025-12-31", 1.0), ("2026-03-31", 1.0), ("2026-06-30", 2.0), ("2026-09-30", 1.0))]
    t = stock.times_by_day(ground, p, q, 19.5)
    assert [d for d, _ in t] == sorted(d for d, _ in t) and t[-1] == ["2026-12-30", pytest.approx(19.5, abs=1e-4)] and dict(t)["2026-08-13"] == 25.0 and dict(t)["2026-08-17"] == 20.0          # a quarter counts from the last lawful day of filing
    ground.told = pd.DataFrame({"symbol": ["AAA"], "quarter": [pd.Timestamp("2026-09-30")], "told": [pd.Timestamp("2026-10-19 18:10")]})
    q[-1]["ex"] = 2.0
    t = dict(stock.times_by_day(ground, p, q, 100 / 6, {"AAA", "NEWA"}))
    assert t["2026-10-19"] == 20.0 and t["2026-10-20"] == t["2026-12-30"] == pytest.approx(100 / 6, abs=1e-3)       # or from the session that answered it: no jump on the last day
    ground.told = results_told.NONE
    own = pd.Series(np.linspace(100, 200, 400), index=DAYS)
    e2, e5 = own.ewm(span=200, min_periods=160).mean(), own.ewm(span=50, min_periods=30).mean()
    line = stock.sells_below(own, e2, e5)
    assert line.iloc[-1] == pytest.approx(max(min(e2.iloc[-1], e5.iloc[-1]), 160.0))               # the higher of the two lines is met first


def test_the_check_and_the_day_its_trades_are_made():
    assert [str(d and d.date()) for d in stock.next_check(pd.Timestamp("2026-12-30"))] == ["2027-01-28", "2026-12-31"]          # the check was made at these very closes
    d = stock.next_check(pd.Timestamp("2026-12-24"))
    assert str(d[0].date()) == "2026-12-30" and d[1] is None


def test_the_notes_stand_by_their_day_and_only_the_last_six(ground, monkeypatch):
    p = ground.px["AAA"]
    rows = [[f"2026-{m:02d}-10", "split", .5, "ok"] for m in (9, 3, 7, 5, 8, 4, 6)] + [["2026-02-10", "split", .5, "refused"]]
    monkeypatch.setattr(stock, "changed", lambda g, s: rows)
    out = stock.notes_of(ground, "AAA", {"was": ["OLD", "Old Name", "2026-10-01", "2026-10-02"]}, p, True)
    assert [r[0] for r in out] == [f"2026-{m:02d}-10" for m in (5, 6, 7, 8, 9)] + ["2026-10-02"] and out[0][2].startswith("A split: one share became two") and "before it OLD, Old Name" in out[-1][2]


def test_a_check_that_failed_opens_its_fold_and_six_months_is_a_choice():
    """Rows 37 and 48 of the approved table: the shortest view is back, and a day without a price is not left behind a closed fold."""
    whole, holes = said(missing=0)[0], said(missing=2)[0]
    assert not whole["amiss"] and holes["amiss"] and "2 trading days without a price" in holes["checks"]
    page = (ROOT / "static/newlook/pages/stock/page.html").read_text(encoding="utf-8")
    assert [v for v in ("183", "365", "1096", "1826", "all") if f'name="span" value="{v}"' in page] == ["183", "365", "1096", "1826", "all"]
    assert "$('#ages').open=!!w.amiss" in (ROOT / "static/newlook/pages/stock/page.js").read_text(encoding="utf-8")


def test_four_shares_have_a_name_a_reader_knows():
    from src.newlook.lib import names
    full = {"PINELABS": "Pine Labs", "ANUP": "The Anup Engineering", "ARCIL": "Asset Reconstruction Company (India)", "GRAUWEIL": "Grauer & Weil (India)"}
    assert list(names.shorts(full).values()) == ["Pine Labs", "Anup Eng.", "Arcil", "Grauer & Weil"]


# four faults a second reader found on 1 January 2027 (issue #914)

def test_a_quarter_has_the_day_of_its_own_results(ground, monkeypatch):
    """Jai Balaji's newest quarter in the file was September 2025: the page gave it the day of the results of September 2026. From 12 January TCS's
    September quarter would have had the day of its December results."""
    from src.engine import results_calendar
    day = pd.Timestamp("2027-01-14")
    cal = pd.DataFrame({"symbol": ["A", "A", "A", "B", "B"], "results": [1, 1, 1, 1, 0], "date": pd.to_datetime(["2026-11-05", "2027-01-12", "2027-02-05", "2026-10-20", "2026-10-10"])})
    monkeypatch.setattr(results_calendar, "load", lambda: cal)
    g = NS(all=NS(day=day), told=pd.DataFrame({"symbol": ["OLDB"], "quarter": [pd.Timestamp("2026-09-30")], "told": [pd.Timestamp("2026-10-19 18:10")]}))
    ends = [pd.Timestamp(x) for x in ("2025-09-30", "2026-09-30", "2026-12-31")]
    assert [stock.meetings(g, {"A"}, e) for e in ends] == [(None, "2027-02-05"), ("2026-11-05", "2027-02-05"), ("2027-01-12", "2027-02-05")]
    assert stock.meetings(g, {"B"}, ends[1]) == ("2026-10-20", None) and stock.meetings(g, {"B", "OLDB"}, ends[1]) == ("2026-10-19", None) and stock.meetings(g, {"B"}, None) == (None, None)
    monkeypatch.setattr(results_calendar, "load", lambda: None)
    assert stock.meetings(g, {"OLDB"}, ends[1]) == ("2026-10-19", None)             # without the calendar the exchange's own hour still stands


def test_a_member_too_young_for_a_place_is_on_its_list(ground):
    px = ground.px.assign(YOUNG=ground.px["AAA"].where(ground.px.index > DAYS[-43]), EMPTY=np.nan)
    g = NS(have={"total_market": NS(prices=px[["AAA"]]), "smaller_companies": NS(prices=px)}, of=ground.of, px=px, all=ground.all)
    k, n, on = stock.too_young(g, "YOUNG")
    assert (k, n) == ("small", 42) and pd.Timestamp(on) > DAYS[-1] and stock.too_young(g, "EMPTY") == ["small", 0, None] and stock.too_young(g, "AAA") is None and stock.too_young(g, "SIDE") is None
    w, r = said(lists=[], on=False, young=["small", 42, "2027-01-29"])
    every = " ".join(str(w[x]) for x in ("rule", "norules", "h5", "s5", "notranked"))
    assert r is None and "one of the smaller companies, but has 42 closes; a place needs 63, on 29 January 2027" in w["s5"] and "none of" not in every and w["madehead"] == "Not ranked yet."
    assert "has 1 close;" in said(lists=[], on=False, young=["n1000", 1, None])[0]["s5"] and "no price of it yet" in said(lists=[], on=False, young=["tm", 0, None])[0]["s5"]


def test_the_page_draws_a_share_without_an_ordinary_day_or_a_profit_a_share():
    """28 stock pages did not draw at all: fewer than 60 sessions and one result told, or no quarter with a profit a share."""
    js = (ROOT / "static/newlook/pages/stock/page.js").read_text(encoding="utf-8")
    assert "mv.length?+mv[mv.length>>1].toFixed(1):null" in js and "o==null?'':rc(" in js and "if(!N){$('#c-quarters')" in js
