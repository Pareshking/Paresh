"""S400: who owns a company, every line it files with NSE, read once (scripts/collect_owner_files.py)."""
import pytest

from scripts import collect_owner_files as c
from tests.test_s398_result_files import XML


def filed(symbol, day, sent, name):
    return {"symbol": symbol, "date": day, "broadcastDate": sent, "xbrl": f"https://n/{name}.xml"}


def test_the_newest_count_is_read_and_of_two_versions_the_later():
    got = c.wanted([filed("A", "30-SEP-2026", "15-OCT-2026 15:40:12", "a"), filed("A", "24-DEC-2026", "31-DEC-2026 16:37:12", "a-bonus"), filed("B", "30-SEP-2026", "20-OCT-2026 10:00:00", "b-2"),
                    filed("B", "30-SEP-2026", "15-OCT-2026 10:00:00", "b-1"), filed("Z", "30-SEP-2026", "15-OCT-2026 10:00:00", "z"), {"symbol": "C", "date": "30-SEP-2026", "xbrl": "-"}], ["B", "C", "A"])
    assert [(r["symbol"], r["quarter"], r["url"][10:-4]) for r in got] == [("B", "2026-09-30", "b-2"), ("A", "2026-12-24", "a-bonus")]


def test_tax_numbers_are_not_kept():
    xml = XML.replace(b"</x:xbrl>", b'<in:PermanentAccountNumberOfShareholder contextRef="I">******</in:PermanentAccountNumberOfShareholder><in:PANOfRegisteredOwner contextRef="I">A</in:PANOfRegisteredOwner></x:xbrl>')
    assert [x[0] for x in c.lines(xml)] == ["OtherIncome", "Equity", "SegmentRevenue"]


@pytest.mark.parametrize("filed, kept", [("Asha Rao-ABCDE1234F and Ravi Rao- ABCDE1234G", "Asha Rao and Ravi Rao"), ("Asha Rao, PAN - ABCDE1234F, Ravi Rao,PAN-abcde1234g", "Asha Rao, Ravi Rao"),
                                         ("Asha Rao (PAN: ABCDE1234F)", "Asha Rao"), ("ABCDE1234F", None), ("Rao Holdings 2026 Limited", "Rao Holdings 2026 Limited"), ("Span 1234 Trust", "Span 1234 Trust")])
def test_a_tax_number_written_into_a_name_is_taken_out_and_the_name_stays(filed, kept):
    """Ten filings of September 2026 had one there: read as a whole they lost the name of who stands behind the company."""
    xml = XML.replace(b"</x:xbrl>", b'<in:NameOfSignificantBeneficialOwners contextRef="I">' + filed.encode() + b"</in:NameOfSignificantBeneficialOwners></x:xbrl>")
    assert [x[4] for x in c.lines(xml) if x[0].startswith("NameOf")] == ([kept] if kept else [])


def test_bse_codes_go_by_the_shares_number_and_none_by_an_empty_one():
    listed = [{"SCRIP_CD": "1", "ISIN_NUMBER": "", "scrip_id": "ODD"}, {"SCRIP_CD": "2", "ISIN_NUMBER": "INE2", "scrip_id": "TWOLTD"}, {"SCRIP_CD": "3", "ISIN_NUMBER": "INE3", "scrip_id": "THREE"}]
    assert c.bse_codes(listed, ["TWO", "THREE", "GONE"], {"TWO": "INE2"}) == {"TWO": "2", "THREE": "3"}


def test_bse_newest_count_of_a_quarter_or_of_a_day_and_the_later_version():
    def row(qtr, sent, file, again=None):
        return {"qtr": qtr, "filing_date_time": sent, "revised_date_time": again, "XbrlFile": file}
    got = c.bse_newest("A", {"Table": [row("September 2026", "2026-10-14T16:19:49.543", "a.xml"), row("23 Dec 2026", "2026-12-31T18:47:00", "b.xml"), row("23 Dec 2026", "2026-12-31T18:40:00", "c.xml", "2027-01-02T09:00:00"), row("December 2026", "2027-01-10T10:00:00", "")]})
    assert (got["quarter"], got["sent"], got["url"].rpartition("/")[2]) == ("2026-12-23", "2027-01-02 09:00:00", "c.xml") and c.bse_newest("A", {"Table": []}) is None
