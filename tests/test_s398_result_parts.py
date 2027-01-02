"""S398: the parts of a quarter's profit as filed (src/loaders/result_parts.py)."""
import pandas as pd

from src.loaders import result_parts as rp

Q2, Q1 = "2026-09-30", "2026-06-30"


def _lines(file, quarter, start, symbol="AAA", group=True, **value):
    names = {ours: names[0] for ours, names in rp.LINES.items()}
    return [dict(symbol=symbol, quarter=quarter, group=group, sent="2026-10-30 19:00:00", file=f"INTEGRATED_FILING_INDAS_{file}_WEB.xml", line=names[k], start=start, end=quarter, part="", value=str(v * 1e7))
            for k, v in value.items()]


def _ours(**r):
    return pd.DataFrame([{"symbol": "AAA", "quarter_end": pd.Timestamp(Q2), "basis": "consolidated", "sales_label": "Sales", "sales": 850., "pbt": 100., "net_profit": 75., **r}])


WHOLE = dict(sales=900, other=12, once=-8, assoc=0, regul=0, gone=0, pbt=100, tax=25, net=75, owners=70)


def test_the_quarter_is_taken_and_not_the_half_year_beside_it():
    rows = _lines(1, Q2, "2026-04-01", **{k: 2 * v for k, v in WHOLE.items()}) + _lines(1, Q2, "2026-07-01", **WHOLE)
    p = rp.parts(pd.DataFrame(rows)).iloc[0]
    assert (p["sales"], p["once"], p["net"], p["owners"], p["filed"]) == (900, -8, 75, 70, "2026-10-30 19:00")


def test_of_a_quarter_filed_twice_the_later_counts_and_the_groups_before_the_companys_own():
    def at(sent, file, **more):
        return [{**r, "sent": sent} for r in _lines(file, Q2, "2026-07-01", **{**WHOLE, **more})]
    first, later = at("2026-10-30 19:00:00", 7, net=75), at("2026-11-02 10:00:00", 3, net=76)
    assert rp.parts(pd.DataFrame(later + first))["net"].tolist() == [76]
    own = [{**r, "group": False} for r in at("2026-11-09 10:00:00", 9, net=40)]
    assert rp.parts(pd.DataFrame(first + own))["net"].tolist() == [75]


def test_a_later_version_that_tells_the_quarter_nowhere_leaves_the_figures_of_the_one_before():
    """CG Power sent March 2025 again with the dates of April to September 2024."""
    row = lambda filed, **r: {**dict.fromkeys(rp.COLUMNS), "symbol": "AAA", "quarter_end": pd.Timestamp(Q2), "group": True, "filed": filed, **r}  # noqa: E731
    first, empty, full = row("2026-10-30 19:00", sales=9., net=2., pbt=3., once=1.), row("2026-11-02 10:00"), row("2026-11-05 10:00", sales=9., net=4., pbt=5.)
    got = rp.latest(pd.DataFrame([empty, first])).iloc[0]
    assert (got["filed"], got["net"], got["once"]) == ("2026-11-02 10:00", 2, 1)
    got = rp.latest(pd.DataFrame([empty, full, first])).iloc[0]
    assert (got["filed"], got["net"]) == ("2026-11-05 10:00", 4) and pd.isna(got["once"])
    got = rp.latest(pd.DataFrame([first | {"group": False}, empty])).iloc[0]           # the company's own figures are not the group's
    assert got["group"] and pd.isna(got["net"])


def test_an_insurers_filing_leaves_an_empty_row_that_is_not_read(tmp_path):
    lines = pd.DataFrame(_lines(1, Q2, "2026-07-01", **WHOLE) + _lines(2, Q2, "2026-07-01", symbol="LIFE", other=3))
    p = rp.parts(lines)
    assert p["symbol"].tolist() == ["AAA", "LIFE"] and p.loc[1, rp.PARTS].isna().all()
    p.to_csv(tmp_path / "x.csv", index=False)
    assert rp.read(tmp_path / "x.csv")["symbol"].tolist() == ["AAA"] and rp.read(tmp_path / "none.csv") is None


def test_what_other_income_was_comes_from_the_cash_flow_since_april():
    flow = [{**_lines(1, Q2, "2026-04-01", sales=0)[0], "line": n, "value": str(v * 1e7)} for n, v in
            {"AdjustmentsForInterestIncome": 15, "AdjustmentsForDividendIncome": -1, "AdjustmentsForFairValueGainsLosses": -575}.items()]
    p = rp.parts(pd.DataFrame(_lines(1, Q2, "2026-07-01", **WHOLE) + flow)).iloc[0]
    assert p[rp.SINCE_APRIL].tolist() == [15, 1, 575] and p["sales"] == 900         # a gain in price is taken off the cash flow: written with a minus


def test_a_breakdown_is_no_total():
    rows = pd.DataFrame(_lines(1, Q2, "2026-07-01", **WHOLE))
    odd = rows.iloc[[0]].assign(part="SomeSegmentMember", value=str(5e7))
    assert rp.parts(pd.concat([odd, rows], ignore_index=True)).at[0, "sales"] == 900


def test_a_wrong_first_day_leaves_the_first_column():
    rows = _lines(1, Q2, "2026-04-01", **WHOLE) + _lines(1, Q2, "2026-04-01", **{k: 3 * v for k, v in WHOLE.items()})
    assert rp.parts(pd.DataFrame(rows)).at[0, "net"] == 75


def test_one_long_column_alone_says_that_nobody_knows_and_never_replaces_the_quarter():
    """J&K Bank, September 2026: sent with the quarter at 15:11 and again at 15:13 with April to September alone. Its page would have shown the half year."""
    half = {k: 2 * v for k, v in WHOLE.items()}
    first = _lines(1, Q2, "2026-07-01", **WHOLE) + _lines(1, Q2, "2026-04-01", **half)
    later = [{**r, "sent": "2026-10-30 19:02:00"} for r in _lines(2, Q2, "2026-04-01", **half)]
    got = rp.parts(pd.DataFrame(first + later)).iloc[0]
    assert (got["net"], got["sales"], got["filed"]) == (75, 900, "2026-10-30 19:02") and pd.isna(got["days"])
    alone = rp.parts(pd.DataFrame(later)).iloc[0]
    assert (alone["net"], alone["days"]) == (150, 182)
    # the job's way: a row kept since before, without the column, then the later version; and the quarter sent after it
    kept = rp.parts(pd.DataFrame(first)).drop(columns="days")
    got = rp.latest(pd.concat([kept, rp.parts(pd.DataFrame(later))], ignore_index=True)).iloc[0]
    assert (got["net"], got["filed"]) == (75, "2026-10-30 19:02") and pd.isna(got["days"])
    last = [{**r, "sent": "2026-12-07 10:00:00"} for r in _lines(3, Q2, "2026-07-01", **{**WHOLE, "net": 76})]
    got = rp.parts(pd.DataFrame(later + last)).iloc[0]
    assert (got["net"], got["sales"]) == (76, 900) and pd.isna(got["days"])


def test_a_quarter_with_its_cash_flow_since_april_is_still_the_quarter():
    flow = [{**_lines(1, Q2, "2026-04-01", sales=0)[0], "line": "AdjustmentsForInterestIncome", "value": str(15e7)}]
    assert pd.isna(rp.parts(pd.DataFrame(_lines(1, Q2, "2026-07-01", **WHOLE) + flow)).at[0, "days"])


def test_a_filing_is_used_only_for_the_same_quarter():
    filed = rp.parts(pd.DataFrame(_lines(1, Q2, "2026-07-01", **WHOLE)))
    assert len(rp.agree(_ours(), filed)) == 1
    assert len(rp.agree(_ours(net_profit=90.), filed)) == 0                     # another profit: restated, or another company's
    assert len(rp.agree(_ours(pbt=140.), filed)) == 0
    assert len(rp.agree(_ours(basis="standalone"), filed)) == 0                 # ours of the company alone, the filing of its group
    assert len(rp.agree(_ours(basis="standalone", sales=900.), filed)) == 1     # its subsidiaries are at rest: the same figures
    assert len(rp.agree(_ours(pbt=None), filed)) == 1


def test_what_ours_adds_to_the_profit_before_tax_is_known():
    """A business sold for 4,485 stands below the profit before tax in the filing and in it in our file (Hindustan Unilever, December 2025)."""
    v = {**WHOLE, "pbt": 2926, "gone": 4485, "assoc": -7, "net": 6603}
    filed = rp.parts(pd.DataFrame(_lines(1, Q2, "2026-07-01", **v)))
    assert rp.agree(_ours(pbt=7404., net_profit=6603.), filed)["gone"].tolist() == [4485]


def test_a_half_year_filed_as_the_quarter_is_read_less_the_quarter_before():
    first = _lines(1, Q1, "2026-04-01", **{**WHOLE, "net": 60, "pbt": 80, "once": 0})
    half = _lines(2, Q2, "2026-07-01", **{**WHOLE, "sales": 1800, "net": 135, "pbt": 180, "tax": 45, "once": -8, "other": 20})
    got = rp.agree(_ours(), rp.parts(pd.DataFrame(first + half)))
    assert got[["net", "pbt", "once", "other"]].iloc[0].tolist() == [75, 100, -8, 8]
    alone = rp.agree(_ours(), rp.parts(pd.DataFrame(half)))
    assert not len(alone)                                                         # without the first quarter nothing is said


def test_a_lender_is_asked_for_its_profit_alone():
    filed = rp.parts(pd.DataFrame(_lines(1, Q2, "2026-07-01", **{**WHOLE, "pbt": 500})))
    assert len(rp.agree(_ours(sales_label="Revenue"), filed)) == 1 and not len(rp.agree(_ours(), filed))


# ---- the rule on those lines (src/newlook/lib/profits.py) ----
def _core(**v):
    from src.newlook.lib import profits
    row = {**{k: 0. for k in rp.PARTS}, "sales": 1000., **v}
    q = _ours(other_income=99., tax_pct=25.).join(pd.DataFrame([{f"f_{k}": x for k, x in row.items()}]))
    return round(float(profits.without_other_income(q).iloc[0]), 1)


def test_other_income_goes_and_the_business_held_in_part_stays():
    assert _core(other=20, assoc=30, pbt=100, tax=25, net=105) == 90                   # 105 less 20 after its tax of a quarter
    assert _core(other=0, regul=200, pbt=800, tax=250, net=750) == 750                 # the regulator's entry is the business


def test_a_one_off_takes_its_tax_only_where_it_came_back():
    assert _core(once=-80, pbt=20, tax=5, net=15) == 75                                # a quarter of 20: the loss of 80 saved 20 of tax
    assert _core(once=-80, pbt=20, tax=25, net=-5) == 75                               # a quarter of 100: nothing came back


def test_a_business_split_off_is_not_this_quarters_profit():
    assert _core(gone=4485, once=-576, other=139, assoc=-7, pbt=2926, tax=801, net=6603) == 2586.8       # Hindustan Unilever, December 2025


def test_a_loss_without_tax_bears_none():
    assert _core(other=12, pbt=-43, tax=2, net=-45) == -57


def test_a_credit_handed_on_to_the_customers_is_one_thing():
    got = _core(other=723, assoc=1194, regul=-6813, pbt=7173, tax=-9062, net=10616)                      # NTPC, March 2026
    assert got == 6031.5


def test_a_lender_stays_as_filed_and_without_a_filing_nothing_changes():
    from src.newlook.lib import profits
    lines = pd.DataFrame([{f"f_{k}": 10. for k in rp.PARTS}])
    q = _ours(other_income=40., tax_pct=25.)
    assert profits.without_other_income(q.assign(sales_label="Revenue").join(lines)).tolist() == [75]
    assert profits.without_other_income(q).tolist() == [45] == profits.without_other_income(q.join(lines * float("nan"))).tolist()


# ---- the script (scripts/collect_result_parts.py) ----
def _filed(symbol, sent, group="Consolidated", quarter="30-SEP-2026"):
    return {"symbol": symbol, "qe_Date": quarter, "consolidated": group, "broadcast_Date": sent, "xbrl": f"https://x/{symbol}_{sent[:2]}.xml", "type": "Integrated Filing- Financials"}


def _held(**r):
    return pd.DataFrame([{**dict.fromkeys(rp.COLUMNS), "symbol": "AAA", "quarter_end": pd.Timestamp(Q2), "group": True, "filed": "2026-10-30 19:00", **r}])


def test_only_what_is_new_is_asked_for():
    from scripts import collect_result_parts as c
    who = ["AAA", "BBB"]
    there = _filed("AAA", "30-Oct-2026 19:00:12")
    ask = lambda rows, held: [(r["symbol"], r["sent"][:10]) for r in c.unread(rows, held, who)]  # noqa: E731
    assert ask([there], _held()) == []
    assert ask([there, _filed("AAA", "02-Nov-2026 10:00:00")], _held()) == [("AAA", "2026-11-02")]
    assert ask([there], _held(group=False, filed="2026-11-09 10:00")) == [("AAA", "2026-10-30")]
    assert ask([there, _filed("BBB", "31-Oct-2026 10:00:00"), _filed("CCC", "31-Oct-2026 10:00:00")], _held()) == [("BBB", "2026-10-31")]


def test_of_two_versions_the_later_counts_also_where_the_exchange_gives_it_no_broadcast_time():
    """The exchange gives a revision no broadcast time, only the time its data was made. The one-time read of 1 January 2027 took the first version of 861
    results for it: Coal India's half-year stood in the quarter's column until December."""
    from scripts import collect_result_files as files
    from scripts import collect_result_parts as c
    first = _filed("AAA", "29-Oct-2026 18:23:00") | {"creation_Date": "29-Oct-2026 18:25:10"}
    again = first | {"broadcast_Date": None, "creation_Date": "10-Dec-2026 13:20:52", "xbrl": "https://x/AAA_again.xml", "type_Sub": "Revision"}
    for listing in ([first, again], [again, first]):
        assert [(r["url"], r["sent"]) for r in files.wanted(listing, ["AAA"])] == [("https://x/AAA_again.xml", "2026-12-10 13:20:52")]
        assert [r["sent"] for r in c.unread(listing, _held(filed="2026-10-29 18:23"), ["AAA"])] == ["2026-12-10 13:20:52"]
        assert c.unread(listing, _held(filed="2026-12-10 13:20"), ["AAA"]) == []
    # the company's own figures sent again later stay behind the group's
    assert files.wanted([first, again | {"consolidated": "Standalone"}], ["AAA"])[0]["url"] == first["xbrl"]


def test_the_night_adds_what_came_and_no_answer_changes_nothing(monkeypatch):
    import gzip
    import json

    from scripts import collect_result_parts as c
    from scripts.collect_results_calendar import CalendarError
    monkeypatch.setattr(c, "COMPANIES", c.QUARTERS)

    def refused():
        raise CalendarError("HTTP 403")
    held = _held(sales=1., net=1., pbt=1.)
    assert c.lately(held, 1, ask=refused, get=None) is None

    def get(todo, to):
        for r in todo:
            rows = [(x["line"], x["start"], x["end"], "", x["value"]) for x in _lines(1, Q2, "2026-07-01", **WHOLE)]
            (to / "one.json.gz").write_bytes(gzip.compress(json.dumps({**{k: r[k] for k in ("symbol", "quarter", "group", "sent")}, "file": "one", "lines": rows}).encode()))
    new = c.lately(held, 1, ask=lambda: [_filed("TCS", "30-Oct-2026 19:00:12")], get=get)
    assert new["symbol"].tolist() == ["AAA", "TCS"] and new.loc[1, "once"] == -8 and new.loc[0, "filed"] == "2026-10-30 19:00"
    assert c.lately(held, 1, ask=lambda: [_filed("TCS", "30-Oct-2026 19:00:12")], get=lambda todo, to: None) is None


def test_a_page_of_the_list_without_a_total_does_not_end_it(monkeypatch):
    """1 January 2027: the second page said 0 in all; the list of 31,832 filings ended at 10,000."""
    from scripts import collect_result_files as files
    from scripts import collect_results_calendar as cal
    pages = iter([{"data": [1] * 2, "totalCount": 5}, {"data": [2] * 2, "totalCount": 0}, {"data": [3], "totalCount": 5}])
    monkeypatch.setattr(files, "SIZE", 2)
    monkeypatch.setattr(files.time, "sleep", lambda s: None)
    monkeypatch.setattr(cal, "_get_json", lambda *a: next(pages))
    monkeypatch.setattr(cal, "_url", lambda s, p: p)
    assert files.listing(None) == [1, 1, 2, 2, 3]
