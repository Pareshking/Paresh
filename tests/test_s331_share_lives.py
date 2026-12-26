"""S331: each share's whole life before 2010 (endings.csv, gaps.csv, lives.csv)."""
import csv
import sys
from datetime import date
from pathlib import Path

import pandas as pd

PRE = Path(__file__).resolve().parents[1] / "nse_index_rebuild" / "pre2010"
sys.path.insert(0, str(PRE))
import build_prices  # noqa: E402
import lives  # noqa: E402


def rows(name):
    with open(PRE / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_every_ending_says_how_and_on_what_proof():
    ends = rows("endings.csv")
    assert len({r["company"] for r in ends}) == len(ends)
    for r in ends:
        assert r["how"] in {"withdrawn by NSE", "merged", "restructured", "suspended", "delisted", "wound up", "open"}, r
        assert (r["how"] == "open") == (r["proof"] == "none"), r
        assert r["proof"] == "none" or r["source"], r
        assert "holder_got" not in r or not (r["how"] == "open" and r["holder_got"]), r
        date.fromisoformat(r["last_trade"])


def test_demergers_are_not_called_mergers():
    how = {r["company"]: r["how"] for r in rows("endings.csv")}
    assert {how[c] for c in ("L&T", "NIIT", "WOCKHARDT", "STERLITE", "INDORAMSYN", "VARDHMNSPG", "NAHARSPG", "NAHAREXP")} == {"restructured"}
    assert {how[c] for c in ("ICICI", "SMITHKLPHA", "RPL")} == {"merged"}


def test_every_gap_has_a_reason_or_says_it_has_none():
    for r in rows("gaps.csv"):
        assert int(r["days"]) > 30 and r["why"], r
        if r["why"] in {"withdrawn by NSE", "suspended"}:
            assert date.fromisoformat(r["stop_notice"]) <= date.fromisoformat(r["back"]), r


def test_the_lives_file_covers_every_member_and_every_ending():
    life, key = {r["company"]: r for r in rows("lives.csv")}, build_prices.chains()
    names = rows("names.csv")
    assert all(r["nse_tickers"] for r in names), "a member with no ticker"
    assert {key[r["nse_tickers"].split()[0]] for r in names} == set(life)
    assert not [c for c, r in life.items() if "no price" in r["problems"] or "no row" in r["problems"]]
    assert {r["company"] for r in rows("endings.csv")} == {c for c, r in life.items() if r["how_it_ended"] != "trading at the end of 2009"}


def test_a_life_reports_what_is_open():
    names = {"A Ltd.": {"nse_tickers": "AAA"}, "B Ltd.": {"nse_tickers": "BBB"}}
    lists = {"2000-01-03": frozenset(names), "2000-06-01": frozenset({"A Ltd."})}
    days = pd.bdate_range("2000-01-03", "2009-12-31")
    prices = pd.concat([pd.DataFrame({"company": "AAA", "symbol": "AAA", "date": days}),
                        pd.DataFrame({"company": "BBB", "symbol": "BBB", "date": days[:20]})])
    empty = pd.DataFrame(columns=["company", "why"])
    out = lives.lives(prices, names, lists, pd.DataFrame(columns=["ticker", "note"]), pd.DataFrame(columns=["company", "how", "proof", "continues_as"]),
                      empty, {"AAA": "AAA", "BBB": "BBB"}).set_index("company")
    assert out.loc["AAA", "problems"] == ""
    assert out.loc["AAA", "in_index"] == "2000-01-03/"
    assert out.loc["BBB", "problems"] == "125 days in the index with no trade; ended with no row in endings.csv"


def test_every_ending_since_2010_has_a_reason():
    with open(PRE.parent / "endings_2010.csv", encoding="utf-8", newline="") as f:
        ends = list(csv.DictReader(f))
    assert len({r["company"] for r in ends}) == len(ends) == 178
    assert not [r["company"] for r in ends if r["how"] == "open"]
    assert all(r["source"] or r["proof"] == "price file" for r in ends)


def test_the_live_faults_each_name_their_source():
    with open(PRE.parent / "live_price_corrections.csv", encoding="utf-8", newline="") as f:
        faults = list(csv.DictReader(f))
    assert len(faults) == 53
    assert all(0 < float(r["factor"]) < 1 and r["source"] for r in faults)


def test_a_renamed_company_is_one_share():
    key = build_prices.chains()
    assert key["DCLPOLY"] == key["CIPL"]
    life = {r["company"]: r for r in rows("lives.csv")}["CIPL"]
    assert (life["first_trade"], life["last_trade"], life["problems"]) == ("1997-08-01", "2006-10-04", "")
