"""S465, the SUE trial: the score on figures made by hand, and that nothing is used before it was known (scripts/research/sue_trial.py)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research"))
import sue_trial as st  # noqa: E402

ENDS, SEP = st.ENDS, pd.Timestamp("2026-09-30")


def wide(**rows):
    return pd.DataFrame(rows, index=ENDS).T.astype(float)


def company(eps, shares=10.0, **more):
    """One company's 13 quarters as `table` gives them, its profit the eps times the shares."""
    eps, n = np.array(eps, float), np.broadcast_to(np.array(shares, float), 13)
    return pd.DataFrame({"symbol": "A", "quarter_end": ENDS, "basis": "standalone", "eps": eps, "net_profit": more.get("net", eps * n), "shares": n, "paid": n,
                         "f_net": more.get("filed", np.nan), "f_owners": np.nan, "f_assoc": np.nan, "f_group": more.get("group", "False"), "fetched": pd.Timestamp("2026-11-25")})


# the changes of the nine last quarters are 1, 3, 1, 3, 1, 3, 1, 3 and 5: the eight before have a mean of 2 and a spread of 1
BASE = [10, 10, 10, 10, 11, 13, 11, 13, 12, 16, 12, 16, 17]


def test_the_change_over_the_spread_of_the_eight_before():
    d = st.score(wide(A=BASE), SEP).loc["A"]
    assert (d["change"], d["n"], d["spread"], d["sue"]) == (5, 8, 1, 5)


def test_the_other_reading_has_the_scored_change_in_its_spread():
    d = st.score(wide(A=BASE), SEP, with_itself=True).loc["A"]
    assert d["n"] == 8 and d["spread"] == pytest.approx(np.std([3, 1, 3, 1, 3, 1, 3, 5]))


def test_five_changes_are_too_few_and_six_are_enough():
    for quarter, n in (("2025-12-31", 5), ("2026-03-31", 6)):
        d = st.score(wide(A=BASE), quarter).loc["A"]
        assert d["n"] == n and np.isfinite(d["sue"]) == (n == 6)


def test_a_missing_quarter_is_not_filled():
    a, b = list(BASE), list(BASE)
    a[8], b[5] = np.nan, np.nan                # the quarter a year before the scored one; one in between: two changes less, of 9 and of 5
    d = st.score(wide(A=a, B=b), SEP)
    assert np.isnan(d.loc["A", "sue"])
    assert d.loc["B", "n"] == 6 and np.isfinite(d.loc["B", "sue"])
    with pytest.raises(ValueError, match="a quarter is missing"):
        st.score(wide(A=BASE).drop(columns=ENDS[3]), SEP)


def test_a_spread_near_nought_gets_the_floor():
    steady = [100 + 2 * (k // 4) for k in range(12)] + [110]       # the same change every quarter: no spread at all
    d = st.score(wide(A=steady), SEP).loc["A"]
    assert d["spread"] == 0 and d["yard"] == pytest.approx(.05 * np.mean(steady[4:12])) and d["sue"] == pytest.approx(6 / d["yard"])
    assert np.isinf(st.score(wide(A=steady), SEP, floor=False).loc["A", "sue"])
    assert st.score(wide(A=[.01] * 12 + [.03]), SEP).loc["A", "yard"] == st.LEAST_YARD


def test_no_change_across_the_day_a_part_was_split_off():
    d = st.changes(wide(A=BASE), {"A": [pd.Timestamp("2025-04-07")]}).loc["A"]
    assert d.loc["2025-06-30":"2026-03-31"].isna().all() and d.loc["2026-06-30"] == 3 and d.loc["2025-03-31"] == 1
    assert np.isnan(st.score(wide(A=BASE), SEP, {"A": [pd.Timestamp("2025-04-07")]}).loc["A", "sue"])      # four changes of eight are left


def test_a_split_in_between_is_seen_whether_the_source_carried_it_back_or_not():
    ex = [(pd.Timestamp("2025-08-26"), 2.0)]
    carried = company(BASE, 10)                                                # `shares` are in the shares of the day of reading
    left = company([2 * x if k < 8 else x for k, x in enumerate(BASE)], 10, net=np.array(BASE) * 10.0)
    assert st.over_splits(carried, ex)[0]["says"] == "restated"
    assert st.over_splits(left, ex)[0]["says"] == "not restated"
    assert st.against_shares(carried) == ["fits"] * 13
    assert st.against_shares(left)[:8] == ["does not fit"] * 8
    assert st.moved(5, "2025-06-30", "2026-11-25", ex) == 10 and st.moved(5, "2025-09-30", "2026-11-25", ex) == 5


def test_a_split_our_lists_lack_shows_in_the_shares_alone():
    g = company(BASE, [5] * 8 + [10] * 5, net=np.array(BASE) * 10.0)
    assert st.unlisted(g) == [(pd.Timestamp("2025-07-01"), 2.0)]
    assert st.unlisted(company(BASE, [5] * 8 + [10] * 5)) == []                # twice the shares and half the profit each: new shares


def test_the_profit_against_the_filing():
    net = np.array([40, 50, 45, 60, 42, 55, 48, 66, 47, 58, 51, 70, 53.0])

    def says(k, filed, **more):
        f = np.full(13, np.nan)
        f[k] = filed
        return st.against_filing(company(net / 10, 10, filed=f, **more))[k]
    assert says(12, 53.3) == "the same"
    assert says(12, 53 + 70) == "the filing holds more than the quarter"
    assert says(12, .53) == "the filing has another unit"
    assert says(12, 49) == "a little apart"
    assert says(12, 30) == "apart"
    assert says(12, 30, group="True") == "company alone here, the filing is the group's"


def test_an_answer_told_at_half_past_three_is_the_next_sessions(monkeypatch, tmp_path):
    days = pd.bdate_range("2026-10-01", "2026-12-31")
    told = pd.DataFrame({"symbol": list("ABCD"), "quarter": SEP, "told": pd.to_datetime(["2026-10-29 15:29", "2026-10-29 15:30", "2026-10-31 11:00", "2026-10-28 09:00"])})
    (tmp_path / "nse_result_parts.csv").write_text("symbol,quarter_end,filed\nA,2026-09-30,2026-10-29 18:00\nE,2026-09-30,2026-10-29 16:00\n")
    monkeypatch.setattr(st, "REF", tmp_path)
    monkeypatch.setattr(st.results_told, "read", lambda day: told)
    monkeypatch.setattr(st.results_days, "read", lambda day: {})
    k = st.known(days).set_index("symbol")
    on = {s: str(days[r].date()) for s, r in k["r"].items()}
    assert on == {"A": "2026-10-29", "B": "2026-10-30", "C": "2026-11-02", "D": "2026-10-28", "E": "2026-10-30"}      # E: no announcement, its data file's hour
    assert k.loc["E", "by"] == "data file"


def test_no_score_before_it_was_known_and_none_that_is_too_old():
    days = pd.bdate_range("2026-04-01", "2027-03-31")
    d = pd.DataFrame({"symbol": ["A", "A", "B"], "quarter": pd.to_datetime(["2026-06-30", "2026-09-30", "2026-06-30"]), "sue": [1.0, 9.0, 2.0]})
    k = d[["symbol", "quarter"]].assign(told=pd.NaT, r=[days.get_loc("2026-08-03"), days.get_loc("2026-10-29"), days.get_loc("2026-08-03")])
    at = lambda day: st.latest(d, k, days, days.get_loc(day))["sue"].to_dict()  # noqa: E731
    assert at("2026-07-31") == {}
    assert at("2026-10-28") == {"A": 1.0, "B": 2.0}
    assert at("2026-10-29") == {"A": 9.0, "B": 2.0}
    assert at("2026-12-31") == {"A": 9.0, "B": 2.0}        # six month ends after June: the last day it counts
    assert at("2027-01-01") == {"A": 9.0}


def test_fifths_are_even_and_ties_go_by_name():
    f = st.fifth(pd.Series({"E": 5, "A": 1, "C": 1, "B": 2, "D": 9, "X": np.nan}))
    assert f.to_dict() == {"A": 1, "C": 2, "B": 3, "E": 4, "D": 5}


NAN = np.nan


def test_the_groups_of_a_month(monkeypatch):
    monkeypatch.setattr(st, "TOP", 6)
    monkeypatch.setattr(st, "BOOK", 2)
    v = np.array([5, 1, NAN, 4, 3, 2, 8, 7, 6, 9, 0.0])       # eleven members by name, the third without a score
    order = np.array([1, 2, 10, 3, 4, 0, 9])                  # those our rule may buy, best first
    b = {k: list(x) for k, x in st.books(v, order).items()}
    assert b["fifth 1"] == [1, 10] and b["fifth 5"] == [6, 9]
    assert sorted(j for k in range(1, 6) for j in b[f"fifth {k}"]) == [0, 1, 3, 4, 5, 6, 7, 8, 9, 10]      # no score, no fifth
    assert b["the list"] == list(range(11)) and b["the 90"] == [0, 1, 2, 3, 4, 10]
    assert b["lower half"] == [1, 10] and b["upper half"] == [0, 3, 4]                                     # five scores: two and three
    assert b["the 20"] == [1, 2]
    assert b["20 after the drop"] == [2, 0]                   # 1, 10, 4 and 3 stand in the lower half of the list; no score keeps its place
    assert b["20 of the upper half"] == [3, 4]


def month(r, v, order, fresh=False, counts=True):
    n = len(r)
    return {"cols": np.arange(n), "r": np.array(r, float), "v": np.array(v, float), "order": np.array(order), "fresh": fresh, "counts": counts}


def test_returns_costs_and_drift_by_hand(monkeypatch):
    monkeypatch.setattr(st, "TOP", 4)
    monkeypatch.setattr(st, "BOOK", 2)
    a = month([.10, .30, 0, 0, -.10], [1, 2, 3, 4, 5], [0, 1, 2, 3, 4], fresh=True)
    b = month([.02, .04, .06, 0, 0], [1, 2, 3, 4, 5], [1, 2, 0, 3, 4])
    gain, turn = st.run([a, b], [a["v"], b["v"]], 5)
    at = {k: i for i, k in enumerate(st.BOOKS)}
    assert gain[at["the 20"]] == pytest.approx([.20, .05])                                 # shares 0 and 1, then 1 and 2
    assert turn[at["the 20"], 0] == .5                                                     # bought from cash: half of a round trip
    grown = np.array([.55, .65, 0]) / 1.2
    assert turn[at["the 20"], 1] == pytest.approx(np.abs(np.array([0, .5, .5]) - grown).sum() / 2)
    assert gain[at["the list"]] == pytest.approx([.06, .024])
    g, paid = st.gaps(gain, turn, False), st.gaps(gain, turn, True)
    assert g[0] == pytest.approx([-.20, -.02])                                             # fifth 5 (share 4) less fifth 1 (share 0)
    assert paid[0, 0] == pytest.approx(-.20 - .003 * .5 * 2)                               # one side sold: the costs of both
    assert paid[1, 0] == pytest.approx(g[1, 0])                                            # against the list: each its own, the same here


def test_a_chance_place_and_the_order_beside_ours():
    assert "beats  500 of 1000" in st.beside(.5, np.arange(1000) / 1000)
    x = {"ours": np.array([2, 0, 1, 3]), "v": np.array([5.0, NAN, 9.0, 1.0])}
    assert st.with_ours(x) == pytest.approx(1)
