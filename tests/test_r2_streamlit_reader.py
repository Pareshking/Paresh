import pytest

from r2.consumers.r2_streamlit import (
    configured_dataset,
    configuration_key,
    current_screener_pin,
    enabled,
)
import r2.consumers.r2_streamlit as r2_streamlit_module


def test_streamlit_reader_disabled_by_default(monkeypatch):
    monkeypatch.delenv("R2_STREAMLIT_READER_ENABLED", raising=False)
    assert enabled() is False
    with pytest.raises(RuntimeError, match="disabled"):
        current_screener_pin()


def test_streamlit_reader_flag(monkeypatch):
    monkeypatch.setenv("R2_STREAMLIT_READER_ENABLED", "true")
    assert enabled() is True


def test_streamlit_reader_uses_daily_current_dataset(monkeypatch):
    monkeypatch.setenv("R2_STREAMLIT_READER_ENABLED", "1")
    monkeypatch.delenv("R2_STREAMLIT_DATASET", raising=False)
    assert configured_dataset() == "prices/screener"
    assert configuration_key() == "r2|prices/screener|current"


def test_streamlit_reader_dataset_can_be_configured(monkeypatch):
    monkeypatch.setenv("R2_STREAMLIT_READER_ENABLED", "1")
    monkeypatch.setenv("R2_STREAMLIT_DATASET", "prices/custom")
    assert configured_dataset() == "prices/custom"
    assert configuration_key() == "r2|prices/custom|current"


def test_streamlit_reader_has_no_yahoo_deep_history():
    # Yahoo is no longer a source (owner, 2026-10-02): the app's deep history
    # is Screener's own store, so the R2 Yahoo reader is gone.
    assert not hasattr(r2_streamlit_module, "read_configured_deep_history")
    assert not hasattr(r2_streamlit_module, "DEEP_HISTORY_DATASET")
    # read_historical and r2_historical.read_membership_as_of had no caller (S264 C14-032).
    assert not hasattr(r2_streamlit_module, "read_historical")
