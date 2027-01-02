"""S426 (2 Jan 2027): what the record called corrected and the live files did not show."""
from __future__ import annotations

import inspect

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
