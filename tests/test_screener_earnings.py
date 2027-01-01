"""S171: the weekly Screener earnings build (scripts/screener_earnings.py)."""
from __future__ import annotations

import importlib.util
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]


def _script():
    spec = importlib.util.spec_from_file_location("screener_earnings", ROOT / "scripts" / "screener_earnings.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_quarter_ends_are_the_13_before_today():
    m = _script()
    q = m.quarter_ends(date(2026, 11, 28))
    assert len(q) == 13 and q[0] == "2023-09-30" and q[-1] == "2026-09-30"


def test_quarter_ends_are_13_from_january_to_march_too():
    """S264 X00-012: from 1 Jan to 31 Mar the loop found no quarter end in the current year yet, so the slice kept 12
    and the weekly build read one quarter fewer. Every day 2000-2039: 13 consecutive quarter ends, the last before
    today; outside January to March the same list as before."""
    from datetime import timedelta
    m = _script()
    ends = [f"{y}-{md}" for y in range(1995, 2041) for md in ("03-31", "06-30", "09-30", "12-31")]

    def old(today, years=3):
        out = [f"{y}-{mo:02d}-{d:02d}" for y in range(today.year - years, today.year + 1)
               for mo, d in ((3, 31), (6, 30), (9, 30), (12, 31)) if date(y, mo, d) < today]
        return out[-(4 * years + 1):]

    day = date(2000, 1, 1)
    while day < date(2040, 1, 1):
        q = m.quarter_ends(day)
        last = max(e for e in ends if e < day.isoformat())
        i = ends.index(last)
        assert q == ends[i - 12:i + 1], day
        if day.month > 3:
            assert q == old(day), day
        assert m.quarter_ends(day, years=1) == ends[i - 4:i + 1], day
        day += timedelta(days=1)
    assert len(old(date(2026, 2, 15))) == 12 and len(m.quarter_ends(date(2026, 2, 15))) == 13


def test_profit_without_other_income():
    m = _script()
    # Vodafone Idea, Mar 2026 (screener.in/company/IDEA/consolidated/, read 25 Nov 2026): 51,970 profit, 57,595 other income, tax 0%
    assert m.pat_xoi({"net_profit": 51970, "other_income": 57595, "tax_pct": 0, "sales_label": "Sales"}) == -5625
    assert m.pat_xoi({"net_profit": 100, "other_income": 40, "tax_pct": 25, "sales_label": "Sales"}) == 70
    assert m.pat_xoi({"net_profit": 100, "other_income": 40, "tax_pct": None, "sales_label": "Sales"}) == 70   # 25% when missing
    assert m.pat_xoi({"net_profit": 100, "other_income": 40, "tax_pct": 25, "sales_label": "Revenue"}) == 100  # banks as reported
    assert m.pat_xoi({"net_profit": None, "other_income": 40, "tax_pct": 25, "sales_label": "Sales"}) is None


def test_merge_keeps_old_quarters_and_takes_this_weeks_restatement():
    m = _script()
    old = pd.DataFrame([{"symbol": "A", "quarter_end": "2023-06-30", "basis": "consolidated", "sales_label": "Sales",
                         "sales": 1, "net_profit": 1, "other_income": 0, "tax_pct": 25, "fetched": "2026-11-21"},
                        {"symbol": "A", "quarter_end": "2023-09-30", "basis": "consolidated", "sales_label": "Sales",
                         "sales": 2, "net_profit": 2, "other_income": 0, "tax_pct": 25, "fetched": "2026-11-21"}])
    new = [{"symbol": "A", "quarter_end": "2023-09-30", "basis": "consolidated", "sales_label": "Sales",
            "sales": 3, "net_profit": 3, "other_income": 0, "tax_pct": 25, "fetched": "2026-11-28"}]
    out = m.current_rows(m.merge(old, new, "2026-11-28"))
    assert list(out["quarter_end"]) == ["2023-06-30", "2023-09-30"] and list(out["sales"]) == [1, 3]


def test_growth_needs_the_same_basis_both_quarters():
    m = _script()
    v = {("A", "2026-06-30"): {"basis": "consolidated", "sales": 120.0},
         ("A", "2025-06-30"): {"basis": "consolidated", "sales": 100.0},
         ("B", "2026-06-30"): {"basis": "consolidated", "sales": 50.0},
         ("B", "2025-06-30"): {"basis": "standalone", "sales": 10.0}}
    g = m.growth(v, {"A", "B"}, "2026-06-30", "sales")
    assert g["used"] == 1 and round(g["agg"], 6) == 20.0


def test_tata_motors_is_in_q3_fy27_whose_base_is_after_the_demerger():
    # Owner, 25 Nov 2026: "Q2 out, Q3 on data": Q3 FY27 is in unless its Dec 2025 base shows a one-off.
    m = _script()
    assert "Q3FY27" not in m.EX_TATA and "Q2FY27" in m.EX_TATA


def test_the_r2_store_keeps_every_quarter_and_round_trips(tmp_path):
    m = _script()
    q = pd.DataFrame([{"symbol": "A", "quarter_end": qe, "basis": "consolidated", "sales_label": "Sales", "sales": 1.0,
                       "operating_profit": 1.0, "pbt": 1.0, "net_profit": 1.0, "other_income": 0.0, "tax_pct": 25.0,
                       "eps": 1.0, "fetched": "2026-11-28"} for qe in ("2019-03-31", "2026-09-30")])
    path = tmp_path / "store.parquet"
    m.write_store(q, str(path), "2026-11-28")
    back = m.read_store(str(path), False, str(tmp_path / "none.csv"))
    assert len(back) == 2 and "as_of" not in back.columns            # 2019 kept: R2 holds the whole history
    assert pd.read_parquet(path)["as_of"].iloc[0] == pd.Timestamp("2026-11-28")


def test_the_weekly_job_publishes_the_store_to_r2():
    text = (ROOT / ".github" / "workflows" / "screener_earnings.yml").read_text(encoding="utf-8")
    assert "--from-r2" in text and "--dataset fundamentals/screener_quarters" in text and "--skip-if-published" in text


def test_a_page_is_read_only_when_it_can_have_something_new():
    m = _script()
    stored = pd.DataFrame([
        {"symbol": "HAS", "quarter_end": "2026-09-30", "fetched": "2026-11-21"},     # has the Sep quarter
        {"symbol": "WAIT", "quarter_end": "2026-06-30", "fetched": "2026-11-21"},    # results meeting 25 Nov
        {"symbol": "LATE", "quarter_end": "2026-06-30", "fetched": "2026-11-21"},    # no meeting yet, window closed
    ])
    cal = pd.DataFrame([{"symbol": "WAIT", "date": "2026-11-25", "results": 1}])
    got, why = m.pages_to_read(["HAS", "WAIT", "LATE", "NEW"], stored, cal, date(2026, 11, 28))
    assert sorted(got) == ["NEW", "WAIT"] and why["skipped"] == 2


def test_a_delisted_past_member_we_hold_nothing_for_is_not_new_every_saturday(monkeypatch, capsys):
    # S311, audit U12-03: TATAMTRDVR (its page ends at Dec 2013) was the whole due list on 19 Dec 2026.
    m = _script()
    stored = pd.DataFrame([{"symbol": "PEL", "quarter_end": "2024-06-30", "fetched": "2026-12-12"}])
    asked = ["LISTED", "PEL", "TATAMTRDVR"]
    assert m.pages_to_read(asked, stored, None, date(2026, 12, 26))[0] == ["LISTED", "TATAMTRDVR"]
    got, why = m.pages_to_read(asked, stored, None, date(2026, 12, 26), listed={"LISTED"})
    assert got == ["LISTED"] and why["delisted, nothing held"] == 1
    # A delisted member with rows on file keeps its quarterly refresh: only "new" asks for the listing.
    assert m.pages_to_read(["PEL"], stored, None, date(2027, 2, 20), listed=set())[0] == ["PEL"]
    # No page due at all is then a week that can happen: green, not "none of 0 page(s) parsed".
    monkeypatch.setattr(m, "read_manifest", lambda cache: {})
    assert m._nothing_new("cache", "2023-09-30", "2026-09-30", set()) == 0
    out = capsys.readouterr().out
    assert "No page was due this week" in out and "::" not in out


def test_once_a_quarter_after_the_filing_deadline_every_page_is_read_again():
    m = _script()
    assert m.due_quarter(date(2027, 1, 9)) == ("2026-12-31", date(2027, 2, 14))     # 45 days
    assert m.due_quarter(date(2027, 4, 10)) == ("2027-03-31", date(2027, 5, 30))    # 60 after March: annual results
    stored = pd.DataFrame([{"symbol": "HAS", "quarter_end": "2026-12-31", "fetched": "2027-02-06"}])
    assert m.pages_to_read(["HAS"], stored, None, date(2027, 2, 20))[0] == ["HAS"]   # first run after 14 Feb
    stored["fetched"] = "2027-02-20"
    assert m.pages_to_read(["HAS"], stored, None, date(2027, 2, 27))[0] == []        # then not again


def test_every_symbol_is_read_as_nse_lists_it_today():
    # The nine 404s of 25 Nov 2026: each is a company Screener has, under another ticker or as its parent's line.
    m = _script()
    listed = {"JSWDULUX", "UFBL", "ABCIND", "BAJAJ-AUTO", "BOSCH-HCIL", "AARTISURF", "BIRET", "TCS"}
    renames = {"AKZOINDIA": "JSWDULUX", "BARBEQUE": "UFBL", "ABCOTS": "ABCIND"}
    got, why = m.canonical_symbols(["AKZOINDIA", "BARBEQUE", "ABCOTS", "BAJAJ_AUTO", "BOSCH_HCIL", "AARTISURF.P1",
                                    "ATLPP.E1", "BIRET.RR", "TCS", "SMESTOCK"], renames, listed)
    assert got == ["ABCIND", "BAJAJ-AUTO", "BOSCH-HCIL", "JSWDULUX", "SMESTOCK", "TCS", "UFBL"]
    assert why["ATLPP.E1"].startswith("a partly-paid or unit line") and why["AKZOINDIA"] == "read as JSWDULUX"


def test_a_restated_quarter_takes_the_new_figures_and_keeps_the_old_reading(tmp_path):
    m = _script()
    row = {"symbol": "A", "quarter_end": "2026-06-30", "basis": "consolidated", "sales_label": "Sales", "sales": 100.0,
           "operating_profit": 20.0, "pbt": 15.0, "net_profit": 10.0, "other_income": 1.0, "tax_pct": 25.0, "eps": 1.0,
           "fetched": "2026-11-21"}
    first = m.merge(None, [row], "2026-11-21")
    same = m.merge(first, [{**row, "fetched": "2026-11-28"}], "2026-11-28")
    assert len(same) == 1                                            # unchanged: no extra row
    redone = m.merge(same, [{**row, "net_profit": 12.0, "fetched": "2027-02-13"}], "2027-02-13")
    now = m.current_rows(redone)
    assert len(now) == 1 and now["net_profit"].iloc[0] == 12.0      # the page reads the restated figure
    old = redone[redone["superseded_on"].notna()]
    assert old["net_profit"].tolist() == [10.0] and old["superseded_on"].tolist() == ["2027-02-13"]
    path = tmp_path / "s.parquet"                                    # and it survives the R2 store
    m.write_store(redone, str(path), "2027-02-13")
    back = m.read_store(str(path), False, str(tmp_path / "x.csv"))
    again = m.merge(back, [{**row, "net_profit": 12.0, "fetched": "2027-02-20"}], "2027-02-20")
    assert len(again) == 2 and m.current_rows(again)["net_profit"].iloc[0] == 12.0


def _members_fixture(monkeypatch, tmp_path):
    """members() on a two-date membership history and a today's list written to tmp (S264 T04-003): the rules, not
    the committed files. TATAMOTORS until its demerger, TMPV after; RAJESHEXPO in both."""
    m = _script()
    hist = {"2025-06-30": {"TATAMOTORS", "RAJESHEXPO", "AAA"}, "2026-06-30": {"TMPV", "TMCV", "RAJESHEXPO", "AAA"}}
    monkeypatch.setattr(m, "index_history", lambda key: hist)
    monkeypatch.setattr(m, "members_on", lambda h, qe, canonical=True: set(h[max(d for d in h if d <= qe)]))
    today = tmp_path / "ind_nifty1000_list.csv"
    today.write_text("Symbol\nAAA\nRAJESHEXPO\nDUMMY1\n nan \nBBB\n", encoding="utf-8")
    monkeypatch.setattr(m, "LATEST_ONLY", {"Nifty 1000": str(today)})
    return m


def test_members_leave_out_rajesh_exports_and_tata_in_the_demerger_quarters(monkeypatch, tmp_path):
    m = _members_fixture(monkeypatch, tmp_path)
    assert m.members("nifty_500", "2025-06-30") == {"TATAMOTORS", "AAA"}               # Q1 FY26: not an EX_TATA quarter
    assert m.members("nifty_500", "2025-09-30") == {"AAA"}                             # Q2 FY26: Tata out
    assert m.members("nifty_500", "2026-09-30") == {"AAA"}                             # Q2 FY27: the year after, out
    assert m.members("nifty_500", "2026-12-31") == {"TMPV", "TMCV", "AAA"}             # Q3 FY27: in (owner, 25 Nov)
    assert m.members("Nifty 1000", "2026-09-30") == {"AAA", "BBB"}                     # today's list, less LEFT_OUT


def test_the_quarter_coming_in_shows_from_one_in_ten_and_not_before():
    m = _script()

    def frame(used):
        rows = [{"quarter": "Q1FY27", "quarter_end": "2026-06-30", "index": "Nifty 500", "measure": "sales_agg_yoy",
                 "value_pct": 19.0, "members": 500, "size": 500, "used": 495, "complete": True},
                {"quarter": "Q2FY27", "quarter_end": "2026-09-30", "index": "Nifty 500", "measure": "sales_agg_yoy",
                 "value_pct": 24.7, "members": 500, "size": 500, "used": used, "complete": False}]
        return pd.DataFrame(rows)

    assert list(m.publishable(frame(149))["quarter"]) == ["Q1FY27", "Q2FY27"]       # 149 of 500 reported: shown
    assert list(m.publishable(frame(30))["quarter"]) == ["Q1FY27"]                  # 30: too few to say anything


def test_a_week_with_no_new_quarter_names_its_pages_and_is_not_a_failure(monkeypatch, capsys):
    # S263 B3, #719: 28 Nov read 2 pages, found nothing new and failed without naming them.
    # The universe is passed in: the script no longer checks the function's __name__ (S264 T04-002), nor reads the
    # research script's (S264 C07-026); a page that parses for a company outside it takes its own branch.
    from types import SimpleNamespace
    se = _script()
    keep = {"OLDCO", "GONE"}
    monkeypatch.setattr(se, "read_manifest", lambda cache: {"OLDCO": {"status": 200}, "GONE": {"status": 404},
                                                           "OUTSIDE": {"status": 200}})
    monkeypatch.setattr(se, "company_data", lambda cache, m, newest: (
        {"OLDCO": SimpleNamespace(rows={"2024-03-31": {}}), "OUTSIDE": SimpleNamespace(rows={"2026-09-30": {}})},
        {"GONE": "no quarters table (HTTP 404)"}))
    assert se._nothing_new("cache", "2025-06-30", "2026-09-30", keep) == 0
    out = capsys.readouterr().out
    assert "OLDCO: no quarter on or after 2025-06-30 (newest 2024-03-31)" in out
    assert "GONE: no quarters table (HTTP 404)" in out and "OUTSIDE: not in the universe" in out
    monkeypatch.setattr(se, "company_data", lambda cache, m, newest: ({}, {"GONE": "no quarters table (HTTP 404)"}))
    assert se._nothing_new("cache", "2025-06-30", "2026-09-30", keep) == 1


@pytest.mark.parametrize(("today", "first"), [
    (date(2026, 12, 26), "2023-09-30"), (date(2027, 1, 2), "2023-09-30"), (date(2027, 2, 13), "2023-09-30"), (date(2027, 2, 20), "2023-12-31"),
    (date(2027, 4, 1), "2023-12-31"), (date(2027, 6, 5), "2024-03-31")])
def test_the_pages_copy_keeps_the_quarter_of_three_years_before_the_last_one_all_have_reported(monkeypatch, tmp_path, today, first):
    """S399: on the first Saturday of January the December quarter is over and nobody has reported it. Counted back from there the file lost September 2023
    of every company, and the Sectors page all its profits."""
    se = _script()

    class Day(date):
        @classmethod
        def today(cls):
            return cls(today.year, today.month, today.day)
    monkeypatch.setattr(se, "date", Day)
    monkeypatch.setattr(se, "earnings", lambda now: (pd.DataFrame({"quarter": [], "complete": []}), []))
    row = lambda s, e, d: {"symbol": s, "quarter_end": e, "basis": "consolidated", "sales_label": "Sales", "sales": 9., "net_profit": 2., "other_income": 0., "tax_pct": 25., "operating_profit": 3.,  # noqa: E731
                           "pbt": 3., "eps": 1., "fetched": d}
    ends = [f"{y}-{d}" for y in (2023, 2024, 2025, 2026) for d in ("03-31", "06-30", "09-30", "12-31")][:-1]
    held = tmp_path / "quarters.csv"
    pd.DataFrame([row("OLD", e, "2026-11-14") for e in ends]).to_csv(held, index=False)
    asked = []
    monkeypatch.setattr(se, "page_rows", lambda cache, fetched, since, newest: asked.append(since) or [row("NEW", "2026-09-30", fetched)])
    assert se.build("cache", str(held), str(tmp_path / "earnings.csv"), universe=lambda: ["OLD", "NEW"]) == 0
    now = pd.read_csv(held)
    assert asked == [first] and now.loc[now["symbol"] == "OLD", "quarter_end"].min() == first and set(now["symbol"]) == {"OLD", "NEW"}
