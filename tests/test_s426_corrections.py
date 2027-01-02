"""S426 (2 Jan 2027): what the record called corrected and the live files did not show."""
from __future__ import annotations

import inspect
import json

import pandas as pd

import src.engine.pipeline  # noqa: F401  (pipeline first: it and momentum import each other)
from src.loaders import nse_prices


def test_the_action_file_keeps_the_actions_of_every_listed_stock():
    """F94 (2), written on 27 Dec and never on main: the stock page of GNRL said NSE lists no split seven weeks after one."""
    from scripts import sync_nse_prices as sp

    band = set(pd.read_csv("data/indices/ind_ultra_nano_band.csv")["Symbol"])
    nano = set(pd.read_csv("data/indices/ind_nanocap_list.csv")["Symbol"])
    assert band | nano | sp.nifty_1000_symbols() == sp.listed_symbols()
    assert "listed_symbols()" in inspect.getsource(sp.refresh_actions)


def test_three_actions_of_listed_stocks_are_on_file_once_each_with_nses_dates():
    a = pd.read_parquet(nse_prices.DIR / "actions.parquet")
    for sym, kind, day in (("GNRL", "split", "2026-11-05"), ("BNAGROCHEM", "split", "2026-11-16"), ("EVONILE", "rights", "2026-11-11")):
        mine = a[(a["symbol"] == sym) & (a["kind"] == kind)]
        assert set(pd.to_datetime(mine["ex_date"]).dt.strftime("%Y-%m-%d")) == {day}, sym


def test_the_stock_page_names_the_split(monkeypatch):
    from src.ui import stock_lines as sl
    from src.ui.views import stock_view as sv

    sv._nse_action_list_read.clear()
    acts, _ = sv._nse_action_list_read()
    assert [x.kind for x in sl.nse_actions(acts, "GNRL", pd.Timestamp("2027-01-01"))] == ["split"]


def test_a_new_correction_has_the_highs_counted_the_same_night(monkeypatch, tmp_path):
    """Genus Power's high stood at Rs 465.80 of 29 Aug 2024, before its demerger. The weekly count would have kept it for a week more, and the
    table of highs counted once (highs_to_2026.csv), which wins when it is higher, for good."""
    from scripts import build_closes_beside as job

    known = pd.read_csv(job.KNOWN, index_col="symbol")
    assert known.at["GENUSPOWER", "high"] == round(465.8 * 0.98, 2)
    day, f = pd.Timestamp("2027-01-01"), tmp_path / "highest_close.json"
    long = pd.DataFrame({"A": range(1, 21)}, index=pd.bdate_range(end=day, periods=20), dtype="float64")
    long.to_parquet(tmp_path / "long.parquet")
    table = pd.DataFrame({"high": 2.0, "day": day, "since": day, "whole": True, "sure": True, "last": 2.0}, index=[f"S{i}" for i in range(1_200)])
    counted = []
    monkeypatch.setattr(job, "read_pack", lambda *a, **k: None)
    monkeypatch.setattr(job, "lately", lambda *a: pd.DataFrame(1.0, index=range(900), columns=[day]))
    monkeypatch.setattr(job, "highest", lambda *a: counted.append(1) or table)
    run = lambda: job.main(["--pack", "x", "--long", str(tmp_path / "long.parquet"), "--early", str(tmp_path / "long.parquet"), "--out", str(tmp_path)])  # noqa: E731
    job.write_highest(table, day, f)                                    # the file held today: no word of its corrections
    assert run() == 0 and len(counted) == 1 and json.loads(f.read_text())["by"] == job.corrections()
    assert run() == 0 and len(counted) == 1                             # nothing changed: it waits for its week
    other = tmp_path / "notes.json"
    other.write_text("{}")
    monkeypatch.setattr(job, "CORRECTED", (other, *job.CORRECTED[1:]))
    assert run() == 0 and len(counted) == 2
