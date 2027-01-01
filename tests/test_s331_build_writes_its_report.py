"""The nightly long-file build runs to its last line: nse_long_report.json is written and read back (S331).

On this branch the report holds the large dividends and the demergers with their dates, and json.dumps does not know
a date: the build stopped after its closes and nothing was published. No test ran main(), so none saw it. Here it runs
whole, on two made-up shares, with a stand-in for R2.
"""
import json
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts import build_nse_long_prices as long
from src.loaders import nse_history as nh

DAYS = pd.bdate_range("2026-06-01", periods=40)


def _prices() -> pd.DataFrame:
    """PAYS goes ex a Rs 20 dividend on a close near 100, PARTS loses a fifth on its demerger, both on the 21st session."""
    rows = []
    for s in ("PAYS", "PARTS"):
        last = 100.0
        for i, d in enumerate(DAYS):
            close = (80.0 if i >= 20 else 100.0) + i % 3
            rows.append({"date": d, "mkt": "N", "series": "EQ", "symbol": s, "close": close, "prev_close": last, "open": close,
                         "high": close, "low": close, "volume": 1000.0, "value": close * 1000.0})
            last = close
    return pd.DataFrame(rows)


def _actions() -> pd.DataFrame:
    rows = [{"symbol": "PAYS", "purpose": "DIVIDEND - RS 20 PER SHARE", "kind": "dividend"},
            {"symbol": "PARTS", "purpose": "DEMERGER", "kind": "demerger"}]
    return pd.DataFrame(rows).assign(date=DAYS[20], series="EQ", ex_date=DAYS[20], price_factor=np.nan)


@pytest.fixture
def r2(monkeypatch):
    """R2 with the sessions above, the two actions on their day, and no yearly list."""
    from src.storage import r2 as store
    from src.storage import reader
    held = {nh.R2_PRICES: _prices(), nh.R2_ACTIONS: _actions(), nh.R2_ACTIONS_HISTORY: None}
    monkeypatch.setattr(store, "R2Config", SimpleNamespace(from_env=lambda: None))
    monkeypatch.setattr(store, "R2Archive", lambda config: None)
    monkeypatch.setattr(reader, "R2DatasetReader", lambda archive: SimpleNamespace(
        resolve_current=lambda dataset, as_of: (dataset, pd.Timestamp(as_of)),
        read_parquet=lambda ref: held[ref[0]].loc[lambda f: f["date"] == ref[1]].copy()))
    monkeypatch.setattr(nh, "r2_days", lambda archive, dataset=nh.R2_PRICES: set() if held[dataset] is None else set(held[dataset]["date"].dt.date))
    monkeypatch.setattr(long, "wanted_symbols", lambda notes, renames: (["PARTS", "PAYS"], {"PARTS", "PAYS"}))


def test_the_build_writes_its_report_with_the_days_of_its_dividends_and_demergers(r2, tmp_path):
    from src.loaders.nse_long import report_to_parquet

    assert long.main(["--since", "2026-06-01", "--until", "2026-07-31", "--out", str(tmp_path), "--workers", "2"]) == 0
    report = json.loads((tmp_path / long.REPORT_FILE).read_text(encoding="utf-8"))
    day = str(DAYS[20].date())
    assert [row[:2] for row in report["payouts"]] == [["PAYS", day]]
    assert [row[:2] for row in report["demergers"]] == [["PARTS", day]]
    assert report["last_session"] == str(DAYS[-1].date())
    assert len(pd.read_parquet(report_to_parquet(tmp_path / long.REPORT_FILE, tmp_path / "report.parquet"))) == 1   # as the R2 step reads it


def test_only_a_date_is_turned_into_text():
    assert json.dumps({"d": pd.Timestamp("2026-07-31 15:30")}, default=long.date_as_text) == '{"d": "2026-07-31"}'
    with pytest.raises(TypeError, match="nse_long_report.json"):
        json.dumps({"n": np.float32(1.5)}, default=long.date_as_text)
