"""S389, row 9: which indices have an exchange-traded fund, from the exchange's own list, and which of them is busy."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_index_funds as job  # noqa: E402
from src.newlook.figures import indices  # noqa: E402

KEYS = pd.read_parquet(ROOT / "data" / "nse_indices_history.parquet", columns=["key"])["key"].unique()
T = pd.Timestamp


def listed(*rows) -> pd.DataFrame:
    return pd.DataFrame([dict(zip(["Symbol", "ETF Underlying", "Underlying Key"], r)) for r in rows])


def test_the_exchange_s_names_and_ours():
    said = {"Nifty 50": "nifty_50", "NIFTY 50 Equal Weight": "nifty50_equal_weight", "Nifty 200 Momentum 30": "nifty200_momentum_30", "Nifty Oil & Gas": "nifty_oil_gas",
            "Nifty IT Index": "nifty_it", "Nifty MNC ETF": "nifty_mnc", "Nifty Healthcare": "nifty_healthcare_index", "Nifty Capital Market": "nifty_capital_markets",
            "Nifty EV and New Age Automotive": "nifty_ev_new_age_automotive", "Nifty 500 Multicap 50:25:25": "nifty500_multicap_50_25_25", "Nifty Smallcap100": "nifty_smallcap_100",
            "Nifty India Infrastructure & Logistics": "nifty_india_infrastructure_logistics", "BSE Sensex": None, "MSCI India": None}
    m = job.matched(listed(*[(f"F{i}", "EQUITY", k) for i, k in enumerate(said)], ("GOLD", "COMMODITY", "Gold"), ("NEW", "EQUITY", "Nifty Of Tomorrow")), KEYS)
    assert [None if v != v else v for v in m["key"]] == [*said.values(), None] and "GOLD" not in set(m["symbol"])
    assert all(v in set(KEYS) for v in job.SAME.values())


def test_a_usual_day_and_the_file(tmp_path, monkeypatch):
    days = pd.bdate_range(end="2026-12-31", periods=30)
    rows = [(d, "N", "EQ", s, 1., v * job.CRORE) for i, d in enumerate(days) for s, v in (("BIG", 12. if i % 7 else 500.), ("SMALL", .5), ("RELIANCE", 900.))]
    rows += [(days[-1], "N", "EQ", "RARE", 1., 80 * job.CRORE)]                               # one busy day is not a usual one
    pack, asked = tmp_path / "pack.parquet", tmp_path / "list.csv"
    pd.DataFrame(rows, columns=["date", "mkt", "series", "symbol", "close", "value"]).assign(volume=lambda d: d["value"]).to_parquet(pack)
    listed(("BIG", "EQUITY", "Nifty 50"), ("SMALL", "EQUITY", "Nifty 50"), ("RARE", "EQUITY", "Nifty Bank"), ("X", "EQUITY", "Nifty Of Tomorrow")).to_csv(asked, index=False)
    out, want = tmp_path / "f.json", ["--pack", str(pack), "--list", str(asked), "--out", str(tmp_path / "f.json")]
    assert job.main(want) == 1 and not out.exists()                                           # three funds: a broken list, nothing is written
    monkeypatch.setattr(job, "LEAST", {"funds": 1, "indices": 1})
    assert job.main(want) == 0
    held = json.loads(out.read_text())
    assert held == {"to": "2026-12-31", "funds": {"nifty_50": [["BIG", 12.0], ["SMALL", .5]], "nifty_bank": [["RARE", 0.0]]}, "unknown": ["Nifty Of Tomorrow"]}
    asked.unlink()
    assert job.main(want) == 0                                                                # held for this month: the list is not asked for again
    got = indices.with_funds(["nifty_50", "nifty_bank", "nifty_it"], T("2027-01-04"), out)
    assert got == {"n": 2, "busy": 1, "to": "2026-12-31"} and indices.with_funds(["nifty_bank"], T("2027-01-04"), out)["n"] == 1
    assert indices.with_funds(["nifty_50"], T("2027-03-01"), out) is None and indices.with_funds(["nifty_50"], T("2027-01-04"), tmp_path / "none") is None


def test_without_the_file_the_page_says_that_the_funds_were_not_counted():
    page = ROOT / "static" / "newlook" / "pages" / "indices"
    html = (page / "page.html").read_text(encoding="utf-8")
    assert "was not counted today: the exchange’s list of funds has not come" in html and "about 65 indices" not in html and "if(f)$('#funds')" in (page / "page.js").read_text(encoding="utf-8")
