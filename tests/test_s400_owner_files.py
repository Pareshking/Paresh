"""S400: who owns a company, every line it files with NSE, read once (scripts/collect_owner_files.py)."""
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
