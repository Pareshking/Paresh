"""F94 (27 Dec 2026): faults found by checking every committed table the pages read."""
import json
from datetime import date

import pandas as pd
import pytest

from src.loaders.ath_loader import build_ath_snapshot


def _store(sym, close):
    frame = pd.DataFrame({(sym, "Close"): close})
    frame.columns = pd.MultiIndex.from_tuples(frame.columns)
    return frame


def test_a_high_older_than_the_store_is_the_all_time_high_on_the_stores_own_level():
    # UNIONBANK: Rs 218.85 of 20 Nov 2026 stood as its all-time high; NSE closed at 417.90 on 26 Oct 2010 (BSE 417.20).
    new = pd.bdate_range("2016-09-23", periods=80)
    old = pd.bdate_range("2010-10-01", periods=60)
    store = _store("U", pd.Series(range(100, 180), index=new, dtype=float))
    nse = pd.DataFrame({"U": pd.concat([pd.Series(400.0, index=old), 2.0 * pd.Series(range(100, 180), index=new)])})
    nse.loc[old[20], "U"] = 836.0                          # NSE's file sits at twice the store's level
    row = build_ath_snapshot(["U"], store, nse).iloc[0]
    assert row["ATH"] == pytest.approx(418.0) and row["ATHDate"] == str(old[20].date())
    # 1997 to 2009 joins the 2008 file and, through it, the store.
    first = pd.bdate_range("2009-06-01", periods=40)
    early = pd.DataFrame({"U": pd.concat([pd.Series(500.0, index=first), pd.Series(40.0, index=old[:3])])})
    early.loc[first[7], "U"] = 900.0                       # at a tenth of the 2008 file's level
    row = build_ath_snapshot(["U"], store, nse, early).iloc[0]
    assert row["ATH"] == pytest.approx(4500.0) and row["ATHDate"] == str(first[7].date())


def test_a_later_high_and_a_stock_with_no_shared_session_are_left_alone():
    new = pd.bdate_range("2016-09-23", periods=80)
    old = pd.bdate_range("2010-10-01", periods=60)
    store = _store("U", pd.Series(range(100, 180), index=new, dtype=float))
    lower = pd.DataFrame({"U": pd.concat([pd.Series(50.0, index=old), pd.Series(range(100, 180), index=new, dtype=float)])})
    assert build_ath_snapshot(["U"], store, lower).iloc[0]["ATH"] == 179.0
    apart = pd.DataFrame({"U": pd.Series(900.0, index=old)})
    assert build_ath_snapshot(["U"], store, apart).iloc[0]["ATH"] == 179.0


def test_an_index_contract_nse_adds_is_not_a_stock():
    from scripts.sync_fo_symbols import parse
    text = ("UNDERLYING ,SYMBOL ,DEC-26 ,\nNIFTY 50 ,NIFTY ,65 ,\nNIFTY FPI 150 ,NIFTYFPI ,1100 ,\n"
            "Derivatives on Individual Securities,Symbol ,DEC-26 ,\n360 ONE WAM LIMITED ,360ONE ,500 ,\n")
    assert parse(text) == ["360ONE"]


def test_a_nifty_1000_member_with_no_row_is_asked_about():
    from scripts import classify_missing as cm
    cls = pd.DataFrame({"Symbol": ["A"], "TV_Sector": ["Finance"], "TV_Industry": ["Banks"]})
    nano = pd.DataFrame({"Symbol": ["A"], "Industry": ["Finance"]})
    assert cm.targets(cls, nano, {"A", "SIKA"}) == ["SIKA"]


def test_a_split_after_the_two_year_files_last_day_is_named_and_a_coming_one_is_not():
    # BOSCHLTD, ex 23 Dec 2026; the two-year file ended on 11 Dec.
    from src.ui import stock_lines as sl
    acts = pd.DataFrame([
        {"symbol": "B", "series": "EQ", "kind": "bonus", "ex_date": pd.Timestamp("2026-12-23"), "purpose": "Bonus 3:1", "price_factor": 0.25},
        {"symbol": "B", "series": "EQ", "kind": "split", "ex_date": pd.Timestamp("2027-01-08"), "purpose": "Split", "price_factor": 0.2}])
    assert [a.kind for a in sl.nse_actions(acts, "B", pd.Timestamp("2026-12-24"))] == ["bonus"]
    assert len(sl.nse_actions(acts, "B")) == 2


def test_the_stock_page_reads_the_announced_list_and_old_tickers(monkeypatch, tmp_path):
    from src.engine import action_checks
    from src.loaders import nse_identity, nse_prices
    from src.ui.views import stock_view as sv

    pd.DataFrame([{"symbol": "OLD", "series": "BE", "kind": "demerger", "ex_date": pd.Timestamp("2026-07-02"),
                   "purpose": "DEMERGER", "price_factor": None}]).to_parquet(tmp_path / "actions.parquet")
    recent = tmp_path / "recent.json"
    recent.write_text(json.dumps([{"symbol": "B", "series": "EQ", "exDate": "23-Dec-2026", "subject": "Bonus 3:1"}]))
    monkeypatch.setattr(nse_prices, "DIR", tmp_path)
    monkeypatch.setattr(nse_identity, "auto_renames", lambda *a, **k: {"OLD": {"new_symbol": "NEW"}})
    listed = action_checks.announced_list(recent)
    monkeypatch.setattr(action_checks, "announced_list", lambda: listed)
    sv._nse_action_list_read.clear()
    try:
        acts, first = sv._nse_action_list_read()
    finally:
        sv._nse_action_list_read.clear()
    assert set(acts["symbol"]) == {"NEW", "B"} and first == pd.Timestamp("2026-07-02")
    assert float(acts.set_index("symbol").at["B", "price_factor"]) == 0.25


def test_the_action_file_keeps_every_listed_stocks_actions():
    import inspect

    from scripts import sync_nse_prices as sp
    band = set(pd.read_csv("data/indices/ind_ultra_nano_band.csv")["Symbol"])
    nano = set(pd.read_csv("data/indices/ind_nanocap_list.csv")["Symbol"])
    assert band | nano | sp.nifty_1000_symbols() == sp.listed_symbols()
    assert "listed_symbols()" in inspect.getsource(sp.refresh_actions)


def test_a_consolidated_table_one_quarter_behind_its_deadline_gives_way(tmp_path):
    # MTARTECH, 27 Dec 2026: consolidated to Jun 2026, standalone to Sep 2026; the deadline was 14 Nov.
    from scripts import screener_earnings as m
    from src.loaders.screener_quarters import company_data

    def page(dates):
        head = "".join(f'<th data-date-key="{d}">{d}</th>' for d in dates)
        cells = "<td>10</td>" * len(dates)
        return (f'<section id="quarters"><p>Consolidated Figures / View Standalone</p><table><tr><th></th>{head}</tr>'
                f"<tr><td>Sales +</td>{cells}</tr><tr><td>Net Profit +</td>{cells}</tr></table></section>")

    (tmp_path / "X__consolidated.html").write_text(page(["2026-03-31", "2026-06-30"]), encoding="utf-8")
    (tmp_path / "X__standalone.html").write_text(page(["2026-06-30", "2026-09-30"]), encoding="utf-8")
    assert m.filed_quarter(date(2026, 12, 27)) == "2026-09-30" and m.filed_quarter(date(2026, 11, 1)) == "2026-06-30"
    assert m.filed_quarter(date(2027, 1, 2)) == "2026-09-30"
    late = company_data(str(tmp_path), {"X": {"status": 200}}, m.filed_quarter(date(2026, 12, 27)))[0]["X"]
    assert max(late.rows) == "2026-09-30"
    # Before the deadline the consolidated results may only be on their way: the table is kept.
    early = company_data(str(tmp_path), {"X": {"status": 200}}, m.filed_quarter(date(2026, 11, 1)))[0]["X"]
    assert max(early.rows) == "2026-06-30"


def test_a_page_short_of_a_filed_quarter_is_read_again_after_four_weeks():
    from scripts import screener_earnings as m
    stored = pd.DataFrame([{"symbol": "HATSUN", "quarter_end": "2025-12-31", "fetched": "2026-11-25"},
                           {"symbol": "GONE", "quarter_end": "2024-06-30", "fetched": "2026-11-25"},
                           {"symbol": "OK", "quarter_end": "2026-09-30", "fetched": "2026-11-25"}])
    got, why = m.pages_to_read(["HATSUN", "GONE", "OK"], stored, None, date(2027, 1, 2), listed={"HATSUN", "OK"})
    assert got == ["HATSUN"] and why["late, read again"] == 1
    assert m.pages_to_read(["HATSUN"], stored, None, date(2026, 12, 19), listed={"HATSUN"})[0] == []


def test_former_members_carry_nses_own_level_names():
    # NSE Indices, Industry Classification Structure, July 2023: IN060101 and IN070204.
    h = pd.read_csv("data/reference/historical_industries.csv").set_index("NSE_SYMBOL")
    assert not h["INDUSTRY"].eq("Pharmaceuticals").any() and not h["BASIC_INDUSTRY"].eq("Pharmaceuticals & Drugs").any()
    assert h.at["RANBAXY", "INDUSTRY"] == "Pharmaceuticals & Biotechnology"
    assert h.at["ABGSHIP", "INDUSTRY"] == h.at["ALFALAVAL", "INDUSTRY"] == "Industrial Manufacturing"
