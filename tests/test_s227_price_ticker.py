"""S227, 1 Dec 2026: NSE's 30 Nov list names SHUKRAMED while its prices stay under SHUKRAPHAR.

Without the mapping the Nano ranking found no price for SHUKRAMED and the 1 Dec fill would have
sold the held SHUKRAPHAR as "left the list". The list is read under the ticker its prices are
filed under until the owner's January rename (S227: "Redirect now, rename in Jan").
"""
from __future__ import annotations

import datetime as dt
import json

import pytest

from src.engine import systems
from src.engine.membership import members_on
from src.loaders import nse_identity as ni

RENAMES = {"OLDCO": {"new_symbol": "NEWCO"}, "GONE": {"new_symbol": "ELSEWHERE"}}


def test_price_tickers_maps_a_renamed_list_name_to_its_filed_ticker(tmp_path):
    ids = tmp_path / "ids.json"
    ids.write_text(json.dumps({"ids": {"OLDCO": 1, "GONE": 2}}))
    got = ni.price_tickers({"NEWCO", "OTHER"}, ids_path=ids, renames=RENAMES)
    assert got == {"NEWCO": {"new_symbol": "OLDCO", "evidence": "prices filed under OLDCO (Screener id 1)",
                             "auto": True}}


def test_no_mapping_when_the_old_ticker_has_no_prices(tmp_path):
    ids = tmp_path / "ids.json"
    ids.write_text(json.dumps({"ids": {"NEWCO": 1}}))
    assert ni.price_tickers({"NEWCO"}, ids_path=ids, renames=RENAMES) == {}


# The two checks below read the committed Nano lists (data/, rewritten nightly), so they carry the live_data mark.
# They go red on purpose at the January rename (S227, owner 25 Nov 2026: "Redirect now, rename in Jan").
JAN_RENAME = "S227: read under SHUKRAPHAR, the ticker its prices are filed under, until the January rename moves its history to SHUKRAMED; at that rename this check is replaced, not loosened"


@pytest.mark.live_data
def test_the_committed_nano_lists_keep_shukraphar_ranked():
    h = systems.nano_history()
    assert h["aliases"].get("SHUKRAMED", {}).get("new_symbol") == "SHUKRAPHAR", JAN_RENAME
    for day in (dt.date(2026, 10, 30), dt.date(2026, 11, 30), dt.date(2026, 12, 1)):
        m = members_on(h, day, canonical=True)
        assert "SHUKRAPHAR" in m and "SHUKRAMED" not in m, (day, JAN_RENAME)


@pytest.mark.live_data
def test_the_screener_list_reads_shukraphar():
    from src.loaders import extra_universe_loader as eul
    syms = set(eul.members()["Symbol"])
    assert "SHUKRAPHAR" in syms and "SHUKRAMED" not in syms, JAN_RENAME
