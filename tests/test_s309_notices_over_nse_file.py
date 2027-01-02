"""S309 L0: the Nifty 1000 as NSE's notices make it, over NSE's own file.

NSE's Nifty 1000 file (niftyindices.com) still listed HINDWAREAP on 23 Dec 2026, twelve days after its 3 Dec notice
took it out for MPIMANIPAL, and the notice of 11 Dec (INDIAGLYCO out, MILKYMIST in from 31 Dec) was recorded as
silent because it letters its sections ("g) Nifty 1000"). The list, the history, the Ultra Nano list and the anchor
check now follow the notices; these tests hold each piece.
"""
import hashlib
import importlib.util
import json
import pathlib
from datetime import date

import pytest

from scripts import check_index_anchor as cia
from scripts import nifty1000_notices as nn
from scripts import parse_index_notices as pin
from src.core import membership_history as mh
from src.engine import index_notices as ix
from src.engine.nifty1000_backfill import members_at

ROOT = pathlib.Path(__file__).resolve().parents[1]

# From ind_prs11122026.pdf (pdftotext -layout), its first replacement sections and the two the site reads.
DEC_11 = """PRESS RELEASE
Mumbai, December 11, 2026
B. Replacements in indices:

These changes shall become effective from December 31, 2026 (close of December 30, 2026).

1) Replacement on account of screening of demerged companies for its continued eligibility:

a) Nifty 500

The following company is being excluded:

  Sr. No.                  Company Name                                             Symbol
     1        HEG Advanced Materials Ltd.                                       HEGAM

The following company is being included:

  Sr. No.                    Company Name                                           Symbol
     1        Dhoot Transmission Ltd.                                           DHOOTTRANS

f) Nifty Total Market

The following companies are being excluded:

  Sr. No.                   Company Name                            Symbol
     1      HEG Advanced Materials Ltd.                        HEGAM
     2      India Glycols Ltd.                                 INDIAGLYCO

The following companies are being included:

  Sr. No.                  Company Name                            Symbol
     1      Dhoot Transmission Ltd.                            DHOOTTRANS
     2      Milky Mist Dairy Food Ltd.                         MILKYMIST


g) Nifty 1000

The following company is being excluded:

  Sr. No.                   Company Name                            Symbol
     1      India Glycols Ltd.                                 INDIAGLYCO

The following company is being included:

  Sr. No.                  Company Name                            Symbol
     1      Milky Mist Dairy Food Ltd.                         MILKYMIST


The above replacement is also applicable for Nifty1000 Equal Weight index.

h) Nifty Sugar & Ethanol

The following company is being excluded:
  Sr. No.                   Company Name                         Symbol
     1      India Glycols Ltd.                              INDIAGLYCO

The following company is being included:

  Sr. No.                  Company Name                          Symbol
     1      Radico Khaitan Ltd.                             RADICO
"""

DEC_3 = {"issued": "2026-12-03", "notice": "ind_prs03122026_1.pdf", "effective": "2026-12-11", "mentions": True,
         "included": ["MPIMANIPAL"], "excluded": ["HINDWAREAP"]}
DEC_11_ENTRY = {"issued": "2026-12-11", "notice": "ind_prs11122026.pdf", "effective": "2026-12-31", "mentions": True,
                "included": ["MILKYMIST"], "excluded": ["INDIAGLYCO"]}


def _ledger(tmp_path, notices):
    path = tmp_path / "nifty1000_notices.json"
    path.write_text(json.dumps({"index": "Nifty 1000", "parser": nn.PARSER, "notices": notices}))
    return path


# --- the parser -------------------------------------------------------------------------------------------------

def test_a_lettered_section_is_read_and_ends_at_the_next_letter():
    assert pin.sections(DEC_11, "Nifty 1000") == {"excluded": ["INDIAGLYCO"], "included": ["MILKYMIST"]}
    assert pin.sections(DEC_11, "Nifty Total Market") == {"excluded": ["HEGAM", "INDIAGLYCO"],
                                                           "included": ["DHOOTTRANS", "MILKYMIST"]}
    assert pin.sections(DEC_11, "Nifty 500") == {"excluded": ["HEGAM"], "included": ["DHOOTTRANS"]}


def test_the_ledger_reads_the_11_dec_notice_as_naming_the_nifty_1000():
    r = nn.read(DEC_11)
    assert (r["effective"], r["mentions"], r["included"], r["excluded"]) == (
        "2026-12-31", True, ["MILKYMIST"], ["INDIAGLYCO"])


def test_numbered_headings_still_read_and_a_numbered_table_row_is_no_heading():
    text = DEC_11.replace("g) Nifty 1000", "16) Nifty 1000")
    assert pin.sections(text, "Nifty 1000")["included"] == ["MILKYMIST"]
    assert not pin._HEADING.match("     1      Nifty Next 50 Ltd.          NN50")    # a row, not a heading


# --- the ledger is read again when the parser changes -------------------------------------------------------------

class _Resp:
    def __init__(self, content):
        self.status_code, self.content = 200, content


class _Session:
    def __init__(self, pdfs):
        self.pdfs, self.asked = pdfs, []

    def get(self, url, **_kw):
        self.asked.append(url)
        return _Resp(self.pdfs[url.rsplit("/", 1)[1]])


def test_a_ledger_read_by_the_old_parser_is_read_again_from_each_url(monkeypatch, capsys):
    pdf = b"%PDF the 11 Dec notice"
    monkeypatch.setattr(nn, "_text", lambda b: DEC_11)
    entry = {"issued": "2026-12-11", "notice": "ind_prs11122026.pdf", "title": "Revision in criteria",
             "url": nn.PDF.format("ind_prs11122026.pdf"), "sha256": hashlib.sha256(pdf).hexdigest(),
             "effective": "2026-12-31", "mentions": False, "included": [], "excluded": []}
    ledger = {"notices": [dict(entry)]}
    session = _Session({"ind_prs11122026.pdf": pdf})
    assert nn.reread(ledger, session) == 1 and ledger["parser"] == nn.PARSER
    got = ledger["notices"][0]
    assert got["mentions"] and got["included"] == ["MILKYMIST"] and got["excluded"] == ["INDIAGLYCO"]
    assert [k for k in got][:5] == ["issued", "notice", "title", "url", "sha256"]
    assert "::warning::" not in capsys.readouterr().out
    assert nn.reread(ledger, session) == 0 and len(session.asked) == 1          # once per parser version


def test_a_notice_nse_replaced_since_it_was_read_is_named(monkeypatch, capsys):
    monkeypatch.setattr(nn, "_text", lambda b: DEC_11)
    ledger = {"notices": [{"issued": "2026-12-11", "notice": "n.pdf", "title": "t", "url": nn.PDF.format("n.pdf"),
                           "sha256": "0" * 64, "effective": None, "mentions": False, "included": [], "excluded": []}]}
    nn.reread(ledger, _Session({"n.pdf": b"new bytes"}))
    assert "n.pdf has changed since it was first read" in capsys.readouterr().out
    assert ledger["notices"][0]["sha256"] == hashlib.sha256(b"new bytes").hexdigest()


# --- which notices are due, and applying them ---------------------------------------------------------------------

def test_a_notice_is_due_at_the_close_before_it_takes_effect(tmp_path):
    notices = ix.load(_ledger(tmp_path, [DEC_11_ENTRY, DEC_3]))
    assert [n["notice"] for n in notices] == ["ind_prs03122026_1.pdf", "ind_prs11122026.pdf"]   # effect order
    assert [n["notice"] for n in ix.due(notices, "2026-12-23")] == ["ind_prs03122026_1.pdf"]
    assert [n["notice"] for n in ix.due(notices, "2026-12-29")] == ["ind_prs03122026_1.pdf"]
    assert len(ix.due(notices, "2026-12-30")) == 2           # "close of December 30": the January signal's close
    assert [n["notice"] for n in ix.due(notices, "2026-12-10")] == ["ind_prs03122026_1.pdf"]   # close of 10 Dec
    assert ix.due(notices, "2026-12-09") == []


def test_a_notice_due_after_a_weekend_applies_from_the_friday_close():
    friday = {"effective": "2027-01-04", "included": ["X"], "excluded": []}          # Monday 4 Jan 2027
    assert ix.due([friday], "2027-01-01") == [friday] and ix.due([friday], "2026-12-29") == []
    # 30 Dec was the signal: from it the list is the January book's, ranked on the record's list of Friday the 1st, which
    # takes in a change for the Monday that evening (S330).
    assert ix.due([friday], "2026-12-30") == [friday]


def test_applying_a_notice_nse_s_file_already_carries_changes_nothing():
    stale = {"A", "HINDWAREAP"}
    now, moved = ix.apply(stale, [DEC_3])
    assert now == {"A", "MPIMANIPAL"} and set(moved) == {"HINDWAREAP", "MPIMANIPAL"}
    assert ix.apply(now, [DEC_3]) == (now, {})


def test_a_later_notice_wins_over_an_earlier_one():
    back = {"effective": "2027-03-31", "notice": "later.pdf", "included": ["HINDWAREAP"], "excluded": ["MPIMANIPAL"]}
    now, moved = ix.apply({"HINDWAREAP"}, [DEC_3, back])
    assert now == {"HINDWAREAP"} and moved == {}


def test_the_committed_file_with_its_due_notices_holds_the_index_s_1000():
    listed = cia.parse_symbols((ROOT / "data" / "indices" / "ind_nifty1000_list.csv").read_bytes())
    for day in ("2026-12-23", "2026-12-31"):
        now = ix.members(listed, day)
        assert len(now) == 1000 and "MPIMANIPAL" in now and "HINDWAREAP" not in now


# --- the history step: the list and the history follow the notices ------------------------------------------------

def _script():
    spec = importlib.util.spec_from_file_location("umh_s309", ROOT / "scripts" / "update_membership_history.py")
    umh = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(umh)
    return umh


BASE = [f"S{i:03d}" for i in range(998)] + ["HINDWAREAP", "INDIAGLYCO"]
HEADER = "Company Name,Industry,Symbol,Series,ISIN Code\r\n"


def _row(sym):
    return f"{sym} Ltd.,Capital Goods,{sym},EQ,INE{sym}\r\n"


def _setup(tmp_path, monkeypatch, notices):
    umh = _script()
    hist = tmp_path / "membership_history.json"
    hist.write_text(json.dumps({"schema_version": 2, "indices": {
        "nifty_1000": {"baseline": {"date": "2026-10-30", "symbols": BASE}, "changes": []}}}))
    monkeypatch.setattr(mh, "HISTORY_FILE", str(hist))
    monkeypatch.setattr(umh, "ACCEPTED_FILE", tmp_path / "membership_accepted.json")
    monkeypatch.setattr(umh, "committed_list", lambda path: None)
    path = tmp_path / "ind_nifty1000_list.csv"
    monkeypatch.setattr(umh, "RECORDED", {"NIFTY 1000": str(path)})
    monkeypatch.setattr(umh, "NOTICES", {"nifty_1000": _ledger(tmp_path, notices)})
    tm = tmp_path / "tm.csv"
    tm.write_text(HEADER + "Milky Mist Dairy Food Ltd.,Fast Moving Consumer Goods,MILKYMIST,EQ,INE00IT01020\r\n")
    eq = tmp_path / "equity_l.csv"
    eq.write_text("SYMBOL,NAME OF COMPANY, SERIES, DATE OF LISTING, PAID UP VALUE, MARKET LOT, ISIN NUMBER, FACE VALUE\n"
                  "MPIMANIPAL,Manipal Payment and Identity Solutions Limited,EQ,17-SEP-2026,2,1,INE241U01028,2\n")
    cl = tmp_path / "nse_classification.csv"
    cl.write_text("Symbol,Macro,Sector,Industry,Basic_Industry,Source,Checked\n"
                  "MPIMANIPAL,Financial Services,Financial Services,Financial Technology (Fintech),x,y,2026-11-24\n")
    monkeypatch.setattr(umh, "TOTAL_MARKET_FILE", str(tm))
    monkeypatch.setattr(umh, "EQUITY_LIST", eq)
    monkeypatch.setattr(umh, "CLASSIFICATION", cl)
    path.write_bytes((HEADER + "".join(_row(s) for s in BASE)).encode())     # NSE's stale file, as served
    return umh, hist, path


def _night(umh, monkeypatch, day):
    monkeypatch.setattr(umh, "india_today", lambda: day)
    umh.main()


def test_a_late_notice_is_recorded_on_its_own_date_and_the_list_rewritten(tmp_path, monkeypatch):
    umh, hist, path = _setup(tmp_path, monkeypatch, [DEC_3, DEC_11_ENTRY])
    _night(umh, monkeypatch, "2026-12-23")
    entry = json.loads(hist.read_text())["indices"]["nifty_1000"]
    assert entry["changes"] == [{"date": "2026-12-11", "added": ["MPIMANIPAL"], "removed": ["HINDWAREAP"]}]
    raw = path.read_bytes().decode()
    assert "HINDWAREAP" not in raw and raw.count("\r\n") == 1001                 # NSE's line ends kept
    assert raw.startswith(HEADER + _row("S000"))                                  # NSE's rows as served
    assert raw.endswith("Manipal Payment and Identity Solutions Limited,Financial Services,MPIMANIPAL,EQ,"
                        "INE241U01028\r\n")
    _night(umh, monkeypatch, "2026-12-24")                                       # NSE's file still stale: no change
    path.write_bytes((HEADER + "".join(_row(s) for s in BASE)).encode())
    _night(umh, monkeypatch, "2026-12-28")
    assert json.loads(hist.read_text())["indices"]["nifty_1000"]["changes"] == entry["changes"]


def test_on_the_close_a_notice_names_the_change_is_recorded_that_night(tmp_path, monkeypatch):
    umh, hist, path = _setup(tmp_path, monkeypatch, [DEC_3, DEC_11_ENTRY])
    _night(umh, monkeypatch, "2026-12-23")
    _night(umh, monkeypatch, "2026-12-30")
    entry = json.loads(hist.read_text())["indices"]["nifty_1000"]
    assert entry["changes"][-1] == {"date": "2026-12-30", "added": ["MILKYMIST"], "removed": ["INDIAGLYCO"]}
    assert len(members_at(entry, "2026-12-30")) == 1000
    assert "Milky Mist Dairy Food Ltd.,Fast Moving Consumer Goods,MILKYMIST" in path.read_text()   # the 750's row
    assert nn.check({"notices": [DEC_3, DEC_11_ENTRY]}, json.loads(hist.read_text()), today="2027-01-04") == []


def test_a_name_with_a_later_recorded_change_is_not_dated_back_to_an_old_notice(tmp_path, monkeypatch):
    umh = _script()
    entry = {"baseline": {"date": "2026-10-30", "symbols": ["A"]},
             "changes": [{"date": "2026-12-20", "added": [], "removed": ["X"]}]}
    days = umh.record_dated(entry, "2026-12-28", ["X"], [], [{"effective": "2026-12-11", "included": ["X"]}])
    assert days == ["2026-12-28"]
    days = umh.record_dated(entry, "2026-12-29", ["Y"], [], [{"effective": "2026-12-11", "included": ["Y"]}])
    assert days == ["2026-12-11"] and [c["date"] for c in entry["changes"]] == ["2026-12-11", "2026-12-20",
                                                                                 "2026-12-28"]


def test_the_other_indices_are_recorded_as_before(tmp_path, monkeypatch):
    umh = _script()
    assert set(umh.NOTICES) == {"nifty_1000", "nifty_total_market", "nifty_500"}         # the 750's since S330, the 500's since S446


# --- the readers that run before the night's download, and the anchor check ---------------------------------------

def test_the_ultra_nano_list_and_band_read_the_notices_due_for_their_day(tmp_path, monkeypatch):
    from scripts import build_extra_universe as bxu
    path = tmp_path / "ind_nifty1000_list.csv"
    path.write_text("Company Name,Industry,Symbol,Series,ISIN Code\n" + "".join(_row(s) for s in BASE))
    monkeypatch.setattr(bxu, "NIFTY_1000", path)
    monkeypatch.setattr(ix, "NIFTY_1000_LEDGER", _ledger(tmp_path, [DEC_3, DEC_11_ENTRY]))
    signal = bxu._nifty_1000(date(2026, 12, 30))
    assert {"MPIMANIPAL", "MILKYMIST"} <= signal and not {"HINDWAREAP", "INDIAGLYCO"} & signal
    assert "INDIAGLYCO" in bxu._nifty_1000(date(2026, 12, 23)) and "HINDWAREAP" in bxu._nifty_1000()
    band = (ROOT / "scripts" / "build_ultra_nano_band.py").read_text()
    assert "index_notices.members(_symbols(NIFTY_1000), day)" in band


def test_the_anchor_check_names_a_lag_its_notices_explain_and_warns_on_any_other():
    hist = {"indices": {"nifty_1000": {"baseline": {"date": "2026-10-30", "symbols": ["ABB", "HINDWAREAP"]},
                                       "changes": [{"date": "2026-12-11", "added": ["MPIMANIPAL"],
                                                    "removed": ["HINDWAREAP"]}]}}}
    rec = cia.compare(hist, "nifty_1000", {"niftyindices": {"ABB", "HINDWAREAP"}}, [DEC_3])
    assert rec["agrees"] is False and rec["lags_notices"] == ["ind_prs03122026_1.pdf"]
    rec = cia.compare(hist, "nifty_1000", {"niftyindices": {"ABB", "HINDWAREAP", "BEL"}}, [DEC_3])
    assert "lags_notices" not in rec                                              # BEL: no notice explains it
    assert "lags_notices" not in cia.compare(hist, "nifty_1000", {"niftyindices": {"ABB", "HINDWAREAP"}}, None)
    assert cia.compare(hist, "nifty_1000", {"niftyindices": {"ABB", "MPIMANIPAL"}}, [DEC_3])["agrees"]


@pytest.mark.parametrize("name", ["scripts/update_membership_history.py", "scripts/check_index_anchor.py"])
def test_both_scripts_follow_the_same_ledger(name):
    assert "index_notices.NIFTY_1000_LEDGER" in (ROOT / name).read_text()
