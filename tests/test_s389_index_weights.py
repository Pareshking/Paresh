"""S389: the weights inside an index at a month's end, and the part of each company its founders hold."""
from __future__ import annotations

from types import SimpleNamespace

import pandas as pd
import pytest

from scripts import collect_founders_part as cf
from scripts import collect_index_weights as cw
from src.loaders import founders, share_counts
from src.loaders import index_weights as iw

pytestmark = pytest.mark.usefixtures("warnings_heard")           # tests/conftest.py

T = pd.Timestamp
SHEET = """
                                                                                      December 31, 2026
 Launch Date                      April 22, 1996                      Price Return              12.88     -3.14
Sector Representation
                                  Sector                                            Weight(%)           Beta (NIFTY 50)                1.00
 Financial Services                                                                     39.40           Correlation (NIFTY 50)         1.00
 Oil, Gas & Consumable Fuels                                                            28.53
 Information Technology                                                                 17.76           Fundamentals
 Capital Goods                                                                          14.31           P/E          P/B         Dividend Yield
                                                                                                        20.65        3.10        1.30
                                                                                                        Top constituents by weightage
                                                                                                        Company's Name              Weight(%)
                                                                                                        HDFC Bank Ltd.              11.20
                                                                                                        ICICI Bank Ltd.              8.90
""" + "".join(f"{'':104}Company {c} Ltd.{'':12}{8 - i:.2f}\n" for i, c in enumerate("ABCDEFGH")) + "## Based on Price Return Index.\n Financial Services    50.00\n"


@pytest.fixture
def pdf(monkeypatch):
    monkeypatch.setattr(cw, "text_of", lambda body: body.decode())


def answer(text, status=200):
    return lambda url, **_: SimpleNamespace(status_code=status, content=text.encode())


def test_a_sheet_is_read_once_a_month(pdf, tmp_path, capsys):
    out = tmp_path / "w.csv"
    assert cw.main(["--out", str(out)], get=answer(SHEET), today="2027-01-02") == 0
    w = iw.latest("nifty_50", path=out)
    assert w["on"] == T("2026-12-31") and w["finance"] == 39.4 and len(w["sectors"]) == 4 and w["ten"] == pytest.approx(20.1 + 36)
    asked = []
    assert cw.main(["--out", str(out)], get=lambda *a, **k: asked.append(a), today="2027-01-30") == 0 and not asked
    # in February the sheet of January is due; while the old one still stands there, nothing is added twice
    before = out.read_text()
    assert cw.main(["--out", str(out)], get=answer(SHEET), today="2027-02-02") == 0 and out.read_text() == before
    cw.main(["--out", str(out)], get=answer(SHEET.replace("December 31, 2026", "January 29, 2027").replace("39.40", "39.90")), today="2027-02-03")
    assert iw.latest("nifty_500", path=out)["finance"] == 39.9 and iw.latest("nifty_500", "2027-01-15", out)["finance"] == 39.4
    assert iw.latest("nifty_500", "2026-12-30", out) == {} and iw.latest("nifty_auto", path=out) == {}


@pytest.mark.parametrize("text", [SHEET.replace("39.40", "12.40"), SHEET.replace("HDFC Bank Ltd.              11.20", ""), SHEET.replace("December 31, 2026", ""), ""])
def test_a_sheet_that_does_not_add_up_is_not_taken(pdf, tmp_path, text, capsys):
    out = tmp_path / "w.csv"
    assert cw.main(["--out", str(out)], get=answer(text), today="2027-01-02") == 1 and not out.exists() and "::warning::" in capsys.readouterr().out


def test_a_refusal_or_a_page_in_place_of_the_sheet(tmp_path, capsys):
    out = tmp_path / "w.csv"
    assert cw.main(["--out", str(out)], get=answer("", 403), today="2027-01-02") == 1 and not out.exists()
    assert cw.main(["--out", str(out)], get=answer("<html>"), today="2027-01-02") == 1 and not out.exists()


def test_no_file_and_a_damaged_file_of_weights(tmp_path, caplog):
    assert iw.latest("nifty_50", path=tmp_path / "no.csv") == {} and not caplog.records
    (tmp_path / "bad.csv").write_text("date,index\nxx,nifty_50\n")
    assert iw.latest("nifty_50", path=tmp_path / "bad.csv") == {} and "could not be read" in caplog.text


# ── the founders' part ────────────────────────────────────────────────────────

def filing(s, day, part, filed, record=1):
    return {"symbol": s, "date": day, "pr_and_prgrp": part, "public_val": "x", "submissionDate": filed, "recordId": str(record)}


@pytest.fixture
def lists(tmp_path):
    by_hand, out = tmp_path / "hand.csv", tmp_path / "founders.csv"
    by_hand.write_text("ticker,date,promoter_pct,filed\nZEEL,2026-06-30,3.99,2026-07-20\nITC,2015-12-31,0,2016-01-20\nTCS,2026-09-30,71.77,2026-12-20\n")
    return by_hand, out


def run(lists, filings, today, status=200):
    asked = {}

    def get(call, page, params):
        asked.update(params)
        return SimpleNamespace(status_code=status, json=lambda: filings), "x"
    return cf.main(["--by-hand", str(lists[0]), "--out", str(lists[1])], get=get, today=today), asked


def test_only_a_changed_part_gets_a_row(lists):
    code, asked = run(lists, [filing("ZEEL", "18-DEC-2026", "4.28", "28-DEC-2026"), filing("TCS", "31-DEC-2026", "71.77", "05-JAN-2027"), filing("NEW", "23-DEC-2026", "76.0", "29-DEC-2026", 1),
                              filing("NEW", "23-DEC-2026", "76.79", "30-DEC-2026", 2), filing("BAD", "", None, "")], "2027-01-06")
    assert code == 0 and asked["from_date"] == "10-12-2026" and asked["to_date"] == "06-01-2027"
    assert lists[1].read_text().splitlines()[1:] == ["ZEEL,2026-12-18,4.28,2026-12-28", "NEW,2026-12-23,76.79,2026-12-30"]
    held = lists[1].read_text()
    code, asked = run(lists, [filing("ZEEL", "18-DEC-2026", "4.28", "28-DEC-2026")], "2027-01-07")
    assert code == 0 and asked["from_date"] == "20-12-2026" and lists[1].read_text() == held
    # a correction of the same day takes the place of the first filing
    run(lists, [filing("ZEEL", "18-DEC-2026", "4.31", "08-JAN-2027")], "2027-01-08")
    d = founders.rows(*lists)
    assert d[d["ticker"] == "ZEEL"]["promoter_pct"].tolist() == [3.99, 4.31]
    assert founders.on("2026-12-01", d)["ZEEL"] == 3.99 and founders.on("2026-12-31", d)["ZEEL"] == 4.31 and founders.on("2026-12-31", d)["ITC"] == 0


def test_an_answer_that_is_none_changes_nothing(lists, capsys):
    for filings, status in (({"error": 1}, 200), ([], 403), ([filing("A", "x", None, "y")] * 6, 200)):
        assert run(lists, filings, "2027-01-06", status)[0] == 1 and not lists[1].exists()
    assert run(lists, [], "2027-01-06")[0] == 0                      # a week without a filing
    lists[0].unlink()
    assert run(lists, [], "2027-01-06")[0] == 1


def test_lists_that_stopped_are_not_used(lists, tmp_path, caplog):
    d = founders.rows(*lists)
    assert len(founders.on("2027-06-30", d)) and founders.on("2027-08-30", d).empty and founders.on("2027-01-01", founders.rows(tmp_path / "a", tmp_path / "b")).empty
    lists[1].write_text("something\n")
    assert len(founders.rows(*lists)) == 3 and "could not be read" in caplog.text


def test_a_code_changed_since_carries_its_past(monkeypatch, lists):
    from src.loaders import nse_identity
    monkeypatch.setattr(nse_identity, "symbol_changes", lambda: pd.DataFrame({"old": ["AA", "TCS", "TC2"], "new": ["BB", "TC2", "TC3"], "date": [T("2020-01-01"), T("2027-01-04"), T("2027-02-04")]}))
    assert share_counts.later_codes() == {"TCS": "TC3", "TC2": "TC3"}
    assert "TC3" in set(founders.rows(*lists)["ticker"]) and "TCS" not in set(founders.rows(*lists)["ticker"])


def test_the_page_of_indices_names_the_day_or_says_not_here():
    from pathlib import Path

    from src.newlook.figures import indices
    js = (Path(__file__).resolve().parents[1] / "static/newlook/pages/indices/page.js").read_text(encoding="utf-8")
    assert "weights" not in indices.NOT_HELD and "reference/nse/index_weights.csv" in indices.FILES and 31 < indices.WEIGHTS_OLD < 70
    assert "in finance`" in js and "'not here yet','how much lies in finance and in its ten largest companies'" in js
