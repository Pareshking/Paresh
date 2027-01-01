"""S331: the price file of August 1997 to 2009 and the actions taken out of it."""
import csv
import importlib.util
import re
from pathlib import Path

import pandas as pd
import pytest

PRE = Path(__file__).resolve().parents[1] / "nse_index_rebuild" / "pre2010"


@pytest.fixture(scope="module")
def bp():
    spec = importlib.util.spec_from_file_location("s331_build_prices", PRE / "build_prices.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _rows(name):
    with open(PRE / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _prices(rows):
    d = pd.DataFrame(rows, columns=["date", "symbol", "series", "close", "volume"])
    return d.assign(date=pd.to_datetime(d["date"]))


def test_every_action_has_a_known_company_a_size_and_a_source(bp):
    key, seen = bp.chains(), set()
    for a in _rows("actions.csv"):
        assert a["ticker"] in key and a["action"] and a["source"], a
        # above 1 only when a holder was left with fewer shares
        assert 0 < float(a["factor"]) < 1 or any(
            w in a["action"] for w in ("consolidation", "half of each holding", "capital reduced")), a
        assert a["note"] in ("", "price of the day", "inferred"), a
        # from 2000 every size has a source; only the ex-date of an April 2000 interim dividend may be inferred (F85)
        assert a["note"] != "inferred" or a["date"] < "2000" or ("interim dividend" in a["action"] and a["date"] < "2000-06"), a
        event = (a["date"], key[a["ticker"]])
        assert event not in seen, a  # one row a company and day: two would multiply
        seen.add(event)


def test_every_fall_called_an_action_is_taken_out(bp):
    key = bp.chains()
    held = {(a["date"], key[a["ticker"]]): float(a["factor"]) for a in _rows("actions.csv")}
    for r in _rows("falls_to_explain.csv"):
        event = (r["date"], key[r["ticker"]])
        if r["status"] == "action":
            assert held[event] == pytest.approx(float(r["factor"] or r["move"]), abs=0.001), r
        elif r["status"] != "open":
            assert event not in held, r


def test_the_line_that_traded_is_used_not_eq_first(bp):
    d = _prices([("2001-09-24", "SHRENUJ", "EQ", 23.75, 1), ("2001-09-24", "SHRENUJ", "BE", 17.15, 900)])
    assert bp.busiest_line(d, {"SHRENUJ": "SHRENUJ"})["close"].tolist() == [17.15]


def test_from_july_to_december_2001_the_be_line_is_the_share(bp):
    """Two lines while SEBI moved shares to rolling settlement: BE first in those months only (S342)."""
    d = _prices([(day, "SAELTD", s, c, v) for day in ("2001-06-29", "2001-07-02", "2001-12-28", "2001-12-31") for s, c, v in (("BE", 6.0, 10), ("EQ", 5.0, 900))])
    assert bp.busiest_line(d, {"SAELTD": "SAELTD"})["close"].tolist() == [5.0, 6.0, 6.0, 5.0]


def test_a_new_ticker_continues_the_series_and_a_long_gap_is_marked(bp):
    d = _prices([("2002-01-01", "OLD", "EQ", 100.0, 5), ("2002-01-02", "NEW", "EQ", 50.0, 5), ("2003-01-02", "NEW", "EQ", 60.0, 5)])
    p = bp.busiest_line(d, {"OLD": "NEW", "NEW": "NEW"})
    assert p["gap_days"].tolist()[1:] == [1, 365]
    actions = pd.DataFrame({"date": pd.to_datetime(["2002-01-02"]), "ticker": ["NEW"], "factor": [0.5]})
    assert bp.adjust(p, actions, {"NEW": "NEW"})["adj_close"].tolist() == [50.0, 50.0, 60.0]


def test_satyam_and_era_infra_are_right(bp):
    """The fraud stays a fall; the 2008 split does not (F78: the live long file still shows it as one)."""
    days = {(a["date"], a["ticker"]): float(a["factor"]) for a in _rows("actions.csv")}
    assert days[("2008-09-17", "ERAINFRA")] == 0.2
    assert not any(t == "SATYAMCOMP" and d >= "2008" for d, t in days)


def test_every_member_has_an_industry_and_says_where_it_is_from():
    rows = _rows("industry.csv")
    assert {r["name"] for r in _rows("names.csv")} - {r["name"] for r in rows if r["industry"]} == {"TCI Industries Ltd."}
    for r in rows:
        assert r["basis"] in ("notice", "later class", "by hand") and bool(r["from"]) == (r["basis"] == "notice"), r


def test_an_industry_holds_from_its_date_and_the_first_one_before_it(bp):
    p = _prices([(d, "EIC", "EQ", 1.0, 1) for d in ("2004-01-01", "2005-04-12", "2006-01-02")]).assign(company="EIC")
    labels = pd.DataFrame([("Eicher", "2003-01-01", "Automobiles", "Auto"), ("Eicher", "2005-04-12", "Finance", "Financial")],
                          columns=["name", "from", "industry", "sector"])
    got = bp.add_industry(p, labels, pd.DataFrame({"name": ["Eicher"], "nse_tickers": ["EIC"]}), {"EIC": "EIC"})
    assert got["industry"].tolist() == ["Automobiles", "Finance", "Finance"]


def test_actions_found_against_bse_and_the_action_tables_are_in(bp):
    """F82, F92: an action while NSE did not deal in the share carries its own ex-date, on which BSE's price fell by the factor (bse_days.py)."""
    held = {(a["date"], a["ticker"]): float(a["factor"]) for a in _rows("actions.csv")}
    back = {("2003-12-10", "PGHH"): 2 / 3, ("2003-05-29", "GUJNRECOKE"): 2 / 3, ("2004-04-20", "GUJNRECOKE"): 2 / 3, ("2004-02-16", "BEPL"): 0.1,
            ("2004-09-23", "SUBROS"): 0.5, ("2005-03-30", "ANSALINFRA"): 2 / 3, ("2005-10-28", "ASSAMCO"): 0.1, ("2005-09-09", "BBL"): 0.1,
            ("2004-09-22", "PUNJABCHEM"): 0.5}
    # (last close, new shares, held, price): the ex-rights price over the last close
    rights = {("1999-05-26", "ACC"): (179.4, 1, 4, 55), ("2004-03-18", "CHOLAINV"): (75.2, 1, 2, 55), ("2006-10-19", "TATACOFFEE"): (339.6, 1, 2, 250),
              ("2007-10-30", "ITDCEM"): (841, 1, 1, 425), ("2008-09-10", "TATAINVEST"): (495.6, 2, 5, 325)}
    for k, f in back.items():
        assert held[k] == pytest.approx(f, abs=1e-4), k
    for k, (last, new, old, price) in rights.items():
        assert held[k] == pytest.approx((old * last + new * price) / (old + new) / last, abs=3e-4), k


def test_actions_found_in_the_economic_times_tables_are_in(bp):
    """F83: a rights issue is priced at (held x last close + new x price) / all shares, over the last close."""
    held = {(a["date"], a["ticker"]): float(a["factor"]) for a in _rows("actions.csv")}
    rights = {("1997-11-05", "BAUSCHLOMB"): (66.55, 4, 7, 40), ("1999-01-13", "BANKRAJAS"): (36.5, 5, 2, 15),
              ("1999-02-10", "KELVINATOR"): (32.95, 1, 1, 12), ("1999-10-13", "SPICFINE"): (143.85, 1, 2, 45)}
    for k, (last, new, old, price) in rights.items():
        assert held[k] == pytest.approx((old * last + new * price) / (old + new) / last, abs=3e-4), k
    other = {("1999-03-03", "NIIT"): 2 / 3, ("1999-11-17", "ABB"): 392.45 / 463.6,
             ("2002-10-11", "PENTACOMMU"): 10 / 12, ("2009-07-31", "ADLABSFILM"): 343.65 / (343.65 + 137.7)}
    for k, f in other.items():
        assert held[k] == pytest.approx(f, abs=1e-4), k


def test_a_payout_of_a_tenth_of_the_price_is_taken_out(bp):
    """S342: ex-date close / (that close + payout), the one formula of every year; the payout is a tenth of the close before (F83)."""
    held = {(a["date"], a["ticker"]): float(a["factor"]) for a in _rows("actions.csv")}
    paid_on = {("2001-05-23", "IDBI"): (27.95, 24.95, 4.5), ("2001-09-05", "VSNL"): (273.9, 212.4, 50),
               ("2004-05-17", "KRONECOMM"): (115.85, 75.05, 26), ("2003-05-23", "ATLASCOPCO"): (318.75, 261.45, 34),
               ("2001-07-09", "GODREJINDS"): (17.95, 14.9, 3), ("1998-06-17", "MAX"): (212.8, 116.45, 100)}
    for k, (last, close, paid) in paid_on.items():
        assert paid / last >= 0.1 and held[k] == pytest.approx(close / (close + paid), abs=1e-4), k
    # 9.84%, 9.99% and 9.97% of the close before: under the line
    assert not {("2000-04-12", "TNPETRO"), ("2000-04-13", "COROMNFERT"), ("2001-08-28", "KIRLOSOIL")} & set(held)


def test_a_share_of_a_listed_company_handed_out_is_worth_its_close(bp):
    """EID Parry gave one Coromandel share (182.00 that day) for three: ex-date close / (that close + a third of 182)."""
    held = {(a["date"], a["ticker"]): float(a["factor"]) for a in _rows("actions.csv")}
    assert held[("2003-12-26", "EIDPARRY")] == pytest.approx(239.55 / (239.55 + 182 / 3), abs=1e-4)


def test_before_july_2001_an_ex_date_is_a_settlement_start(bp):
    """F84: NSE's settlement ran from Wednesday; 1,233 of the 1,264 ex-dates before Jul 2001 in its own list are Wednesdays."""
    rows = [a for a in _rows("actions.csv") if "1997-08" <= a["date"] < "2001-06-29" and "locked at the daily limit" not in a["action"]
            and "first NSE session" not in a["source"]]       # BSE's own ex-date, of a year NSE did not deal in the share
    # a thin share may first trade days after its ex-date, which the action then names; Thursday: the Wednesday was a holiday
    named = {id(a): re.search(r"dividend .*ex (\d{4}-\d\d-\d\d)", a["action"]) for a in rows}
    other = [a for a in rows if pd.Timestamp(named[id(a)][1] if named[id(a)] else a["date"]).day_name() not in ("Wednesday", "Thursday")]
    assert len(rows) > 150 and len(other) <= 9, [(a["date"], a["ticker"]) for a in other]
    assert not [a for a in other if "dividend" in a["action"]]      # a payout often shows no fall of its own size, so it must keep the rule


def test_the_actions_in_nses_own_list_are_in_on_its_dates(bp):
    """F84: NSE's list of 1995-2007 (corporates-corporateActions; before 2005 only the last entry of each company)."""
    key = bp.chains()
    held = {}
    for a in _rows("actions.csv"):
        held.setdefault(key[a["ticker"]], []).append(a["date"])
    listed = [r for r in _rows("nse_actions_1995_2007.csv") if "1997-08" <= r["ex_date"] < "2008" and r["symbol"] in key
              and re.search(r"bonus|fv ?sp|split", r["subject"], re.I)]
    assert len(listed) > 60
    late = [r for r in listed if not any(abs((pd.Timestamp(d) - pd.Timestamp(r["ex_date"])).days) <= 6 for d in held.get(key[r["symbol"]], []))]
    assert late == []


def test_a_misprinted_close_is_left_out_and_a_real_spike_kept(bp):
    """F85: Alpine Industries closed at 0.10 on 100 shares between 5.00 and 2.75; Lok Housing tripled on 71,100 shares and came back."""
    def frame(closes, volumes):
        n = len(closes)
        return pd.DataFrame({"company": "X", "date": pd.date_range("1998-06-15", periods=n), "close": closes, "volume": volumes})
    typo = frame([5.2, 4.6, 4.5, 5.1, 5.0, 0.1, 2.75, 3.05, 4, 3, 3.5], [100] * 11)
    assert bp.stray_prints(typo).to_list() == [False] * 5 + [True] + [False] * 5
    assert not bp.stray_prints(typo.assign(volume=71100)).any()
    split = frame([100.0] * 6 + [10.0] * 6, [100] * 12)
    assert not bp.stray_prints(split).any()
    assert not bp.stray_prints(frame([5.0] * 6 + [0.1], [100] * 7)).any()  # the last close has nothing after it
