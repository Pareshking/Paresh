"""S369, 12: the raw daily price file repeats the day before on 73 holidays since May 2021. No reader of it may count such a day as a day of trading.

Until 2 January 2027 58 of the 73 passed for sessions in the closes at a price limit: 7,304 closes of days on which nobody traded, and on Market "61 of 100 were
free the next day" for 62, "4% lower a year after" for 7%."""
import json
from pathlib import Path

import pandas as pd

from scripts import build_index_funds, build_other_prices, build_price_limits
from src.loaders import price_limits as pl

T = pd.Timestamp
COLS = ["date", "symbol", "series", "prev_close", "high", "low", "close", "volume"]


def day(d: str, volume: int, *more) -> pd.DataFrame:
    """120 quiet shares and what a test adds: (symbol, series, close before, high, low, close, volume)."""
    rows = [(f"Q{i}", "EQ", 100.0, 102.0, 99.0, 101.0, volume + i) for i in range(120)] + list(more)
    return pd.DataFrame([(T(d), *r) for r in rows], columns=COLS).assign(mkt="N", value=lambda x: x["volume"] * 1e7)


LOW = ("HUBTOWN", "EQ", 150.0, 142.5, 142.5, 142.5, 9)          # one price all day, the lowest allowed
LEFT_OUT = ("LATE", "BE", 50.0, 51.0, 49.0, 50.0, 7)            # a row the exchange's file left out, added to the real day alone


def a_week(tmp_path: Path) -> Path:
    """Thursday 24 December 2026, Friday's copy of it without the added row, and Monday."""
    thursday = day("2026-12-24", 1000, LOW, LEFT_OUT)
    p = tmp_path / "pack.parquet"
    pd.concat([day("2026-12-23", 500), thursday, thursday[thursday["symbol"] != "LATE"].assign(date=T("2026-12-25")), day("2026-12-28", 2000)]).to_parquet(p, index=False)
    return p


def test_a_copy_is_one_though_a_row_was_added_to_the_real_day(tmp_path):
    p = a_week(tmp_path)
    assert [f"{d:%d}" for d in pl.sessions(pd.read_parquet(p))] == ["23", "24", "28"]
    assert [f"{d:%d}" for d in pl.copies_in(p)] == ["25"]


def test_a_quiet_share_and_a_short_day_make_no_copy():
    """A share whose close and volume stand still two days running is no holiday, nor is a day on which one of the two moved for most."""
    a = day("2026-12-24", 1000)
    close_alone = a.assign(date=T("2026-12-28"), volume=a["volume"] + 1)
    assert len(pl.sessions(pd.concat([a, close_alone]))) == 2
    assert len(pl.sessions(pd.concat([a, a.head(50).assign(date=T("2026-12-25"))]))) == 1            # fifty rows: no session, whatever they say


def test_the_job_takes_the_holidays_out_of_what_was_written_before(tmp_path, monkeypatch, capsys):
    """Both files, and the study is made again at once; a day the raw file does not hold stays, and a second run finds nothing."""
    p, asked = a_week(tmp_path), []
    row = lambda d, s="HUBTOWN": (T(d), s, "EQ", "L", 1, "c")  # noqa: E731
    history, recent = tmp_path / pl.HISTORY.name, tmp_path / pl.RECENT.name
    pd.DataFrame([row("2016-04-01", "GONE"), row("2026-12-24"), row("2026-12-25")], columns=pl.COLUMNS).to_parquet(history, index=False)
    pd.DataFrame([row("2026-12-25")], columns=pl.COLUMNS).to_csv(recent, index=False)
    monkeypatch.setattr(build_price_limits, "study", lambda *a, again=False: asked.append(again))
    run = lambda: build_price_limits.main(["--pack", str(p), "--out", str(tmp_path), "--no-fetch"])  # noqa: E731
    assert run() == 0 and "taken out: 2" in capsys.readouterr().out
    assert pd.read_parquet(history)["date"].dt.strftime("%Y-%m-%d").tolist() == ["2016-04-01", "2026-12-24"]
    assert "2026-12-25" not in recent.read_text()
    before = history.read_bytes()
    assert run() == 0 and "taken out" not in capsys.readouterr().out and history.read_bytes() == before
    assert asked == [True, False]


def test_the_study_waits_a_week_but_not_after_a_mend(tmp_path, monkeypatch):
    path = tmp_path / "study.json"
    path.write_text(json.dumps({"to": "2026-12-24"}))
    from src.engine import limit_study
    monkeypatch.setattr(limit_study, "count", lambda *a: {"one_price_days": 29_053, "one_price": 27, "moved": 62, "to": "2026-12-28"})
    build_price_limits.study(path, None, None, None, T("2026-12-28"))
    assert json.loads(path.read_text())["to"] == "2026-12-24"
    build_price_limits.study(path, None, None, None, T("2026-12-28"), again=True)
    assert json.loads(path.read_text())["moved"] == 62


def test_gold_has_no_close_of_a_holiday_not_even_an_old_one(tmp_path):
    days = [f"{d:%Y-%m-%d}" for d in pd.bdate_range("2026-01-01", "2026-12-24")]
    real = [day(d, 1000 + 200 * i, ("GOLDBEES", "EQ", 100.0, 101.0, 99.0, 100.0 + i / 100, 50 + i)) for i, d in enumerate(days)]
    p = tmp_path / "pack.parquet"
    pd.concat([*real, real[-1].assign(date=T("2026-12-25"))]).to_parquet(p, index=False)
    held = pd.DataFrame({"close": [99.0, real[-1]["close"].iloc[-1]]}, index=pd.DatetimeIndex(["2007-12-31", "2026-12-25"], name="date"))
    got = build_other_prices.gold(p, held)
    assert f"{got.index[-1]:%Y-%m-%d}" == "2026-12-24" and len(got) == len(days) + 1 and got.index[0] == T("2007-12-31")


def test_a_fund_s_usual_day_ends_with_a_session(tmp_path):
    thursday = day("2026-12-24", 1000, ("SETF", "EQ", 100.0, 101.0, 99.0, 100.0, 30))
    p = tmp_path / "pack.parquet"
    pd.concat([day("2026-12-22", 1, ("SETF", "EQ", 100.0, 101.0, 99.0, 100.0, 10)), day("2026-12-23", 500, ("SETF", "EQ", 100.0, 101.0, 99.0, 100.0, 10)), thursday,
               thursday.assign(date=T("2026-12-25"))]).to_parquet(p, index=False)
    crore, to = build_index_funds.usual_day(p, ["SETF"])
    assert crore["SETF"] == 10 and to == T("2026-12-24")          # 10, 10 and 30; with the holiday's copy of the 30 it read 20
