"""S227: a stock NSE renamed while on Nano Cap's lists is read under one ticker.

1 Dec 2026: NSE's 30 Nov list named SHUKRAMED while its prices stayed under SHUKRAPHAR, so the
Nano ranking found no price for SHUKRAMED and the 1 Dec fill would have sold the held SHUKRAPHAR
as "left the list"; the new ticker was read under the old. Once Screener's id map carried
SHUKRAMED too (same company, S272), the owner had the rename done at once (6 Dec 2026: "let's do
it now only"): every list, the old months' included, is read under SHUKRAMED.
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


def test_same_screener_company_reads_the_old_list_name_under_the_new_ticker(tmp_path):
    ids = tmp_path / "ids.json"
    ids.write_text(json.dumps({"ids": {"OLDCO": 1, "NEWCO": 1}}))
    got = ni.price_tickers({"OLDCO", "NEWCO"}, ids_path=ids, renames=RENAMES)
    assert list(got) == ["OLDCO"] and got["OLDCO"]["new_symbol"] == "NEWCO"
    # Only the new ticker on the lists: it is read as itself, nothing to map.
    assert ni.price_tickers({"NEWCO"}, ids_path=ids, renames=RENAMES) == {}


# The two checks below read the committed Nano lists (data/, rewritten nightly), so they carry the live_data mark.
RENAMED = "S227, owner 6 Dec 2026 (\"let's do it now only\"): SHUKRAPHAR is read as SHUKRAMED in every month"


@pytest.mark.live_data
def test_the_committed_nano_lists_read_shukraphar_as_shukramed():
    h = systems.nano_history()
    assert h["aliases"].get("SHUKRAPHAR", {}).get("new_symbol") == "SHUKRAMED", RENAMED
    assert "SHUKRAMED" not in h["aliases"], RENAMED
    for day in (dt.date(2026, 10, 30), dt.date(2026, 11, 30), dt.date(2026, 12, 1)):
        m = members_on(h, day, canonical=True)
        assert "SHUKRAMED" in m and "SHUKRAPHAR" not in m, (day, RENAMED)


@pytest.mark.live_data
def test_the_screener_list_reads_shukramed():
    from src.loaders import extra_universe_loader as eul
    syms = set(eul.members()["Symbol"])
    assert "SHUKRAMED" in syms and "SHUKRAPHAR" not in syms, RENAMED
