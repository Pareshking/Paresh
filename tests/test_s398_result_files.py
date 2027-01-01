"""S398: every line of the results companies file with NSE, kept once."""
from __future__ import annotations

import gzip
import json

import pandas as pd

from scripts import collect_result_files as c

XML = b"""<?xml version="1.0"?><x:xbrl xmlns:x="http://www.xbrl.org/2003/instance" xmlns:d="http://xbrl.org/2006/xbrldi" xmlns:in="http://sebi/in">
<x:context id="OneD"><x:entity><x:identifier scheme="s">1</x:identifier></x:entity><x:period><x:startDate>2026-07-01</x:startDate><x:endDate>2026-09-30</x:endDate></x:period></x:context>
<x:context id="I"><x:entity><x:identifier scheme="s">1</x:identifier></x:entity><x:period><x:instant>2026-09-30</x:instant></x:period></x:context>
<x:context id="Seg"><x:entity><x:identifier scheme="s">1</x:identifier></x:entity><x:period><x:startDate>2026-07-01</x:startDate><x:endDate>2026-09-30</x:endDate></x:period>
<x:scenario><d:explicitMember dimension="in:Axis">in:ReportableSegments1Member</d:explicitMember></x:scenario></x:context>
<in:OtherIncome contextRef="OneD" unitRef="INR" decimals="-5">111700000</in:OtherIncome><in:Equity contextRef="I">5</in:Equity>
<in:SegmentRevenue contextRef="Seg">7</in:SegmentRevenue><in:Nothing contextRef="OneD"/></x:xbrl>"""


def filed(symbol, group, sent, url, quarter="30-SEP-2026", kind=c.KIND):
    return {"symbol": symbol, "consolidated": group, "broadcast_Date": sent, "xbrl": f"https://n/{url}.xml", "qe_Date": quarter, "type": kind}


def test_the_groups_later_version_is_read_and_the_companys_own_where_there_is_no_group():
    got = c.wanted([filed("B", "Standalone", "30-Oct-2026 10:00:00", "b-own"), filed("B", "Consolidated", "29-Oct-2026 19:47:00", "b-group"), filed("B", "Consolidated", "2-Nov-2026 09:00:00", "b-group-2"),
                    filed("A", "Standalone", "30-Oct-2026 10:00:00", "a-own"), filed("Z", "Standalone", "30-Oct-2026 10:00:00", "z"), filed("A", "Standalone", None, "a-june", "30-JUN-2026"),
                    filed("A", "Consolidated", "30-Oct-2026 10:00:00", "gov", kind="Integrated Filing- Governance")], ["B", "A"])
    assert [(r["symbol"], r["quarter"], r["url"][10:-4]) for r in got] == [("B", "2026-09-30", "b-group-2"), ("A", "2026-06-30", "a-june"), ("A", "2026-09-30", "a-own")]


def test_every_line_keeps_its_time_and_its_part():
    assert c.lines(XML) == [("OtherIncome", "2026-07-01", "2026-09-30", "", "111700000"), ("Equity", "", "2026-09-30", "", "5"),
                            ("SegmentRevenue", "2026-07-01", "2026-09-30", "ReportableSegments1Member", "7")]


def test_two_parts_make_one_file_and_a_filing_stands_once(tmp_path):
    for part, name in (("1", "f1"), ("2", "f2"), ("2", "f1")):
        d = tmp_path / part
        d.mkdir(exist_ok=True)
        (d / f"{name}.json.gz").write_bytes(gzip.compress(json.dumps({"symbol": name, "quarter": "2026-09-30", "group": True, "sent": "", "file": name, "lines": c.lines(XML)}).encode()))
    assert c.join([tmp_path], tmp_path / "x.parquet") == 0
    d = pd.read_parquet(tmp_path / "x.parquet")
    assert list(d.columns) == c.COLUMNS and len(d) == 6 and sorted(d["symbol"].unique()) == ["f1", "f2"] and d["group"].all()
    assert c.join([tmp_path / "none"], tmp_path / "y.parquet") == 1
