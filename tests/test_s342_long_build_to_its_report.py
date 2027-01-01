"""S342: the nightly build of the long price file run through main(), from NSE's rows to the report the publish steps read.

Every other test calls a part of it. On 1 January 2027 a part added dates to the report and the night would have stopped at json.dumps, after every test
was green, and with it the prices of breadth and the Backtest (found by the second session, issue #914). R2 is made up here; nothing is fetched."""
import json

import numpy as np
import pandas as pd
import pytest

from scripts import build_nse_long_prices as long
from src.loaders.nse_bundle import classify_purpose
from src.loaders.nse_long import report_to_parquet
from src.storage import r2, reader

DAYS = pd.bdate_range("2026-01-05", "2026-12-31")
AT = DAYS[150]
CUT = {"INFY": (.2, "Face Value Split From Rs 10/- To Rs 2/-"), "ITC": (.6, "Demerger"), "TCS": (.75, "Special Dividend - Rs 250 Per Share"), "WIPRO": (None, None)}


def _rows() -> pd.DataFrame:
    rng, out = np.random.default_rng(3), []
    for s, (cut, _) in CUT.items():
        close = 1000 * np.cumprod(1 + rng.normal(0, .008, len(DAYS)))
        if cut:
            close = np.where(DAYS < AT, close, close * cut)
        close = close.round(2)
        out.append(pd.DataFrame({"date": DAYS, "mkt": "N", "series": "EQ", "symbol": s, "close": close, "prev_close": np.r_[close[0], close[:-1]], "open": close,
                                 "high": close * 1.01, "low": close * .99, "volume": 1e5, "value": close * 1e5}))
    return pd.concat(out, ignore_index=True)


@pytest.fixture
def night(monkeypatch, tmp_path):
    """The build's own main() on a pack that holds every session, as on an ordinary night."""
    class Shelf:
        def __init__(self, *_): pass

        from_env = classmethod(lambda cls: cls())

    for where, name in ((r2, "R2Archive"), (r2, "R2Config"), (reader, "R2DatasetReader")):
        monkeypatch.setattr(where, name, Shelf)
    acts = pd.DataFrame([{"symbol": s, "series": "EQ", "ex_date": AT, "purpose": p, "face_value": 10.0, **classify_purpose(p)} for s, (c, p) in CUT.items() if c])
    monkeypatch.setattr(long.nh, "r2_days", lambda *a, **k: {d.date() for d in DAYS})
    monkeypatch.setattr(long, "read_bc_rows", lambda *a, **k: acts)
    monkeypatch.setattr(long, "read_actions", lambda *a, **k: acts.copy())
    _rows().to_parquet(tmp_path / "pack.parquet")
    return tmp_path


def test_the_build_writes_its_report_and_the_publish_step_can_read_it(night):
    out = night / "out"
    assert long.main(["--until", "2026-12-31", "--out", str(out), "--pack", str(night / "pack.parquet")]) == 0
    close = pd.read_parquet(out / long.CLOSE_FILE)
    for s in CUT:                                                        # all three kinds were taken out, so the report has something to say of each
        assert abs(close[s].pct_change()).max() < .05, s
    report = json.loads((out / long.REPORT_FILE).read_text(encoding="utf-8"))
    assert report["last_session"] == "2026-12-31" and "error" not in report["ohlcv"]
    report_to_parquet(out / long.REPORT_FILE, out / "report.parquet")
    assert len(pd.read_parquet(out / "report.parquet")) == 1


def test_a_day_in_the_report_does_not_stop_the_night(night, monkeypatch):
    """What the ranking's part of S342 adds: lists of (share, Timestamp)."""
    made = long.build
    monkeypatch.setattr(long, "build", lambda *a, **k: (lambda c, v, r: (c, v, {**r, "payouts": [("TCS", AT, .75)], "since": AT}))(*made(*a, **k)))
    assert long.main(["--until", "2026-12-31", "--out", str(night / "out"), "--pack", str(night / "pack.parquet")]) == 0
    assert str(AT.date()) in (night / "out" / long.REPORT_FILE).read_text(encoding="utf-8")
