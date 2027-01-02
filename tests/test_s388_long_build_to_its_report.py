"""The nightly build of the long price file run through main(), from NSE's rows to the report the publish steps and the days at a price limit (S395) read.

Every other test calls a part of it. On 1 January 2027 a branch's night would have stopped at the report, after every test was green (S342, found by the
second session, issue #914). R2 is made up here; nothing is fetched."""
import json

import numpy as np
import pandas as pd
import pytest

from scripts import build_nse_long_prices as long
from scripts import build_own_test_tables as own_test
from scripts import build_price_history, check_long_publish
from src.loaders import nse_long, price_history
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
    assert report["last_session"] == "2026-12-31" and report["renames_landed"] == {}
    report_to_parquet(out / long.REPORT_FILE, out / "report.parquet")
    assert len(pd.read_parquet(out / "report.parquet")) == 1
    assert {own_test.RAW_PACK, own_test.FILL_CELLS, nse_long.CLOSE_FILE, nse_long.REPORT_FILE} <= {f.name for f in out.iterdir()}        # what its step takes from this folder
    # S338: the open to volume of every day, adjusted beside the close; S402: each payout and split-off by name and day, for the ranking.
    assert report["ohlcv"]["rows"] == len(CUT) * len(DAYS) and "error" not in report["ohlcv"]
    assert [(s, d[:10]) for s, d, _ in report["payouts"]] == [("TCS", str(AT.date()))]
    assert [(s, d[:10]) for s, d, *_ in report["demergers"]] == [("ITC", str(AT.date()))]


def test_the_one_price_file_is_built_from_the_night_and_passes_its_guard(night, monkeypatch):
    """What nse_long_prices.yml runs next (S402): the years before 2010 beside this build's closes, and the guard that reads both."""
    out, early = night / "out", night / "early"
    assert long.main(["--until", "2026-12-31", "--out", str(out), "--pack", str(night / "pack.parquet")]) == 0
    early.mkdir()
    monkeypatch.setattr(price_history, "SPLIT", DAYS[0])        # 1 January 2008 and 2010 of the real files: the made-up year stands for both
    monkeypatch.setattr(price_history, "OLD_TO", DAYS[20])
    # as the two files overlap in 2008 and 2009: the first sessions of the long one are in both, in the price of that day
    shared = _rows().query("symbol == 'INFY'").set_index("date")["close"].iloc[:20]
    old = pd.Series(40.0, index=pd.bdate_range("1999-01-04", periods=60))
    then = pd.DataFrame({"INFY": pd.concat([old, shared]), "GONE": old * 0 + 7}).rename_axis("date").astype("float32")
    then.to_parquet(early / price_history.EARLY_CLOSE)
    then.assign(ALL=1000.0).astype("float32").to_parquet(early / price_history.EARLY_VALUE)
    assert build_price_history.main(["--long", str(out), "--early", str(early)]) == 0
    assert check_long_publish.main(["--history", "--new", str(out), "--old", str(night / "none"), "--first-build"]) == 0
    assert check_long_publish.main(["--history", "--new", str(out), "--old", str(out)]) == 0
    got = price_history.read(out / price_history.CLOSE_FILE)
    pd.testing.assert_frame_equal(price_history.from_split(got), pd.read_parquet(out / nse_long.CLOSE_FILE), check_freq=False, check_index_type=False, check_names=False)
    before = price_history.until_2009(got)
    assert list(before) == ["INFY", "GONE"] and got[1]["ended"] == ["GONE"]
    assert before.loc["1999", "INFY"].to_numpy() == pytest.approx(40 * .2, rel=1e-4)          # the split of 2026 is taken out of 1999 too
    # A close that is not the long file's stops it: Saturday's audits would speak of another file.
    other = pd.read_parquet(out / nse_long.CLOSE_FILE)
    other.iloc[5, 0] *= 1.01
    other.to_parquet(out / nse_long.CLOSE_FILE)
    assert check_long_publish.main(["--history", "--new", str(out), "--old", str(out)]) == 1
