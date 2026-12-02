"""S264: three live faults found by the 2 Dec 2026 code audit (audit IDs K01-001, C05-046, C02-005)."""
from __future__ import annotations

import functools
import json
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_the_reference_sync_installs_what_the_shared_parser_imports():
    """K01-001: needs_a_look() calls nse_bundle.classify_purpose (S258), which imports numpy and pandas;
    the job installed only requests, so its first run after #750 would stop with ModuleNotFoundError."""
    job = yaml.safe_load((ROOT / ".github/workflows/nse_reference_sync.yml").read_text())["jobs"]["sync"]
    runs = "\n".join(str(s.get("run", "")) for s in job["steps"])
    assert "pip install -r requirements.txt" in runs
    src = (ROOT / "scripts/sync_nse_reference.py").read_text()
    assert "from src.loaders.nse_bundle import classify_purpose" in src   # the import the install serves


def _nano_file(tmp_path: Path) -> Path:
    p = tmp_path / "nanocap_membership.json"
    p.write_text(json.dumps({"months": {
        "2026-09-30": {"effective_from": "2026-10-01", "symbols": ["AAA", "BBB", "CCC"]},
        # A Friday month-end: the list built on the 30th takes effect on Sunday 1 Nov.
        "2026-10-30": {"effective_from": "2026-11-01", "symbols": ["AAA", "BBB", "DDD"]},
    }}))
    return p


def test_the_nano_momentum_tiles_read_the_records_own_timeline(tmp_path, monkeypatch):
    """C05-046: a second builder dated the October list Saturday 31 Oct, so the 30 Oct close that signals
    November read September's list. The tiles now take the record's timeline."""
    from src.engine import index_universe as iu
    from src.engine import system_momentum as sm
    from src.engine import systems
    from src.engine.extra_universe import SYSTEM_NANO

    monkeypatch.setattr(systems, "nano_history",
                        functools.partial(systems.nano_history, _nano_file(tmp_path)))
    tiles = sm.membership(SYSTEM_NANO)
    assert tiles == systems.nano_history()                      # one builder, not two
    assert iu.members_on(tiles, pd.Timestamp("2026-10-30")) == {"AAA", "BBB", "DDD"}
    assert iu.members_on(tiles, pd.Timestamp("2026-10-29")) == {"AAA", "BBB", "CCC"}
    assert not hasattr(sm, "nano_history")


def test_a_renamed_nano_stock_keeps_its_market_cap(tmp_path, monkeypatch):
    """C02-005: members() ranks SHUKRAMED under SHUKRAPHAR, the ticker its prices are filed under (S227),
    but the caps were looked up under the ranked ticker, so a model-book holding had none."""
    from src.loaders import extra_universe_loader as eul

    lst = tmp_path / "ind_nanocap_list.csv"
    pd.DataFrame({"Symbol": ["SHUKRAMED ", "JPL"], "Company Name": ["Shukra", "JP"],
                  "Industry": ["Pharma", "Power"], "MarketCapCr": [4614.6, 3000.0]}).to_csv(lst, index=False)
    nse = tmp_path / "nse_market_caps.csv"
    pd.DataFrame({"Symbol": ["SHUKRAMED"], "MarketCap": [4.6146e10]}).to_csv(nse, index=False)
    monkeypatch.setattr(eul, "price_tickers",
                        lambda listed: {"SHUKRAMED": {"new_symbol": "SHUKRAPHAR"}} if "SHUKRAMED" in listed else {})

    caps = eul.system_market_caps(["SHUKRAPHAR", "JPL"], nse_path=str(nse), list_path=str(lst))
    assert caps["SHUKRAPHAR"] == 4.6146e10                      # NSE's snapshot, under the ranked ticker
    assert caps["JPL"] == 3000.0 * 1e7                          # the list's month-end value fills the rest
    only_list = eul.list_market_caps(["SHUKRAPHAR"], str(lst))  # the list alone, stray space and all
    assert only_list["SHUKRAPHAR"] == 4614.6 * 1e7
