"""Nano Cap and Combined precompute: one universe, one frame, one file name per system."""

import pandas as pd

from src.loaders import extra_universe_loader as xl
from src.loaders import ranking_store


def _list(symbols, tag):
    return pd.DataFrame({"Symbol": symbols, "Indices": tag})


def test_combined_drops_nano_rows_already_in_the_750_and_splits_by_tag():
    base = _list(["ABB", "TCS"], "NIFTY 500")
    extra = _list(["TCS", "HEG"], xl.xu.SHORT_FORM)
    combined = xl.system_universe("combined", base, extra)
    assert combined["Symbol"].tolist() == ["ABB", "TCS", "HEG"]
    assert xl.split_symbols("combined", combined) == (["ABB", "TCS"], ["HEG"])
    assert xl.split_symbols("nano", extra) == ([], ["TCS", "HEG"])
    assert xl.system_universe("750", base, extra) is base


def test_each_system_has_its_own_published_file_and_dataset():
    assert ranking_store.asset_name("750") == "rankings.parquet"
    assert ranking_store.dataset_name("750") == "snapshots/rankings"
    assert ranking_store.asset_name("nano") == "rankings_nano.parquet"
    assert ranking_store.dataset_name("combined") == "snapshots/rankings_combined"
