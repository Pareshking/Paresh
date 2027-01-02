"""S389: the fear index, bonds, overnight money and gold by day: the writer and the reader."""
import json
from types import SimpleNamespace as NS

import pandas as pd
import pytest

from scripts import build_other_prices as job
from src.loaders import other_prices as op

pytestmark = pytest.mark.usefixtures("warnings_heard")           # tests/conftest.py

T = pd.Timestamp


def store(days, **over):
    rows = [(d, k, v) for d in days for k, v in ({"india_vix": 13.39, "nifty_4_8_yr_g_sec_index": 3343.21, "nifty_1d_rate_index": 2644.68, "nifty_50": 25078.65} | over).items() if v]
    return pd.DataFrame(rows, columns=["date", "key", "close"]).assign(date=lambda d: pd.to_datetime(d["date"]))


def empty():
    return pd.DataFrame(columns=list(op.KEYS), index=pd.DatetimeIndex([], name="date"), dtype="float64")


def test_the_evenings_figures_are_added_and_old_ones_stay(capsys):
    none = lambda start, first: pd.Series(dtype="float64")  # noqa: E731
    a = job.readings(store(["2026-12-29", "2026-12-30"]), empty(), none)
    assert a.loc["2026-12-30"].tolist() == [13.39, 3343.21, 2644.68] and len(a) == 2
    b = job.readings(pd.concat([store(["2026-12-30"], india_vix=14.0), store(["2026-12-31"], nifty_1d_rate_index=None)]), a, none)
    assert b["vix"].tolist() == [13.39, 13.39, 13.39] and pd.isna(b.loc["2026-12-31", "cash"])
    assert "the held one stays" in capsys.readouterr().out
    # the figure that was missing comes a day later
    c = job.readings(store(["2026-12-31"]), b, none)
    assert c.loc["2026-12-31", "cash"] == 2644.68
    with pytest.raises(ValueError, match="no fear index"):
        job.readings(store(["2026-12-31"], india_vix=None), c, none)


def answers(refuse_after=99, rows=1):
    asked = []

    def get(path):
        asked.append(path)
        if len(asked) > refuse_after:
            return NS(status_code=403, content=b"")
        day = pd.to_datetime(path.split("from=")[1][:10], format="%d-%m-%Y")
        return NS(status_code=200, content=json.dumps({"data": [{"EOD_TIMESTAMP": f"{day + pd.Timedelta(days=i):%d-%b-%Y}", "EOD_CLOSE_INDEX_VAL": 20.0} for i in range(rows)]}).encode())
    return get, asked


def test_the_years_before_are_asked_for_once_and_a_refusal_is_taken_up_the_next_night():
    first = T("2011-03-01")
    get, asked = answers(refuse_after=2)
    fear = lambda start, end: job.fear_before(start, end, get, 0)  # noqa: E731
    a = job.readings(store([f"{first:%Y-%m-%d}"]), empty(), fear)
    assert len(asked) == 3 and a["vix"].notna().sum() == 3
    get, asked = answers()
    b = job.readings(store([f"{first:%Y-%m-%d}"]), a, lambda start, end: job.fear_before(start, end, get, 0))
    assert "from=26-09-2010" in asked[0] or a.index[1] < T("2010-10-01")
    assert b.index[0] == T("2010-07-01") and len(b) > len(a)
    full, _ = answers(rows=70)
    assert job.fear_before(T("2010-07-01"), first, full, 0).empty           # a full page may hide days: not taken


def pack(tmp_path, closes, start="2019-01-01", symbol="GOLDBEES"):
    p = tmp_path / "pack.parquet"
    pd.DataFrame({"date": pd.bdate_range(start, periods=len(closes)), "symbol": symbol, "series": "EQ", "close": closes, "volume": 1.0}).to_parquet(p, index=False)
    return p


def test_gold_in_todays_units(tmp_path):
    p = pack(tmp_path, [3000.0] * 150 + [3360.0] + [33.55] * 100)
    g = job.gold(p, job._held(tmp_path / "no.csv", ["close"]))
    assert g["close"].iloc[0] == 30 and g["close"].iloc[150] == 33.6 and g["close"].iloc[-1] == 33.55
    with pytest.raises(ValueError, match="neither a split"):
        job.gold(pack(tmp_path, [3000.0] * 150 + [1000.0] * 100), g.iloc[:0])
    with pytest.raises(ValueError, match="only 3 days"):
        job.gold(pack(tmp_path, [1.0] * 3), g.iloc[:0])
    # it splits after the file was written: what was written is turned into the new units too
    held = job.gold(pack(tmp_path, [100.0] * 250), g.iloc[:0])
    after = job.gold(pack(tmp_path, [100.0] * 250 + [10.0] * 3), held)
    assert after["close"].tolist() == [10.0] * 253


def test_a_run_a_missing_and_a_damaged_file(tmp_path, monkeypatch, caplog):
    monkeypatch.setattr(job, "fear_before", None)
    monkeypatch.setattr(job.readings, "__defaults__", (lambda s, f: pd.Series(dtype="float64"),))
    store(["2026-12-24", "2026-12-28"]).to_parquet(tmp_path / "s.parquet", index=False)             # the 25th was a holiday: no line of it
    p = pack(tmp_path, [100.0] * 250)
    assert job.main(["--store", str(tmp_path / "s.parquet"), "--pack", str(p), "--out", str(tmp_path)]) == 0
    r, g = tmp_path / "fear_bonds_cash.csv", tmp_path / "gold.csv"
    before = r.read_bytes(), g.read_bytes()
    job.main(["--store", str(tmp_path / "s.parquet"), "--pack", str(p), "--out", str(tmp_path)])
    assert (r.read_bytes(), g.read_bytes()) == before
    assert op.series("vix", path=r).to_dict() == {T("2026-12-24"): 13.39, T("2026-12-28"): 13.39} and len(op.series("vix", "2026-12-25", r)) == 1
    assert len(op.series("gold", path=g)) == 250
    assert op.series("vix", path=tmp_path / "no.csv").empty and not caplog.records
    r.write_text("date,something\n2026-12-24,1\n")
    assert op.series("vix", path=r).empty and "could not be read" in caplog.text
    r.write_text("date,vix,bonds,cash\n2026-12-24,,1,1\nno day,5,1,1\n2026-12-28,0,1,1\n")
    assert op.series("vix", path=r).empty
