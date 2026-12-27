"""F93: the Ultra Nano band's stocks join the NSE closes only when asked, so a large payout can leave their prices."""
import pandas as pd

from scripts import sync_nse_prices as sync


def _band(tmp_path):
    path = tmp_path / "band.csv"
    path.write_text("Symbol,Series,MarketCapCr,State,AsOf\nEXPLEOSOL,EQ,1182,eligible,2026-12-24\n"
                    "SMALLONE,EQ,850,priced,2026-12-24\nFADING,EQ,700,tracked,2026-12-24\n")
    return path


def test_the_whole_band_is_read(tmp_path):
    assert sync.ultra_nano_symbols(_band(tmp_path)) == {"EXPLEOSOL", "SMALLONE", "FADING"}
    assert sync.ultra_nano_symbols(tmp_path / "absent.csv") == set()


def test_the_band_is_added_only_when_asked(monkeypatch):
    monkeypatch.setattr(sync, "fetch_indices_data", lambda names: pd.DataFrame({"Symbol": ["AAA"]}))
    monkeypatch.setattr(sync.former_members, "symbols_needed", lambda history, core: [])
    monkeypatch.setattr(sync, "nifty_1000_symbols", lambda: {"BBB"})
    monkeypatch.setattr(sync, "ultra_nano_symbols", lambda: {"EXPLEOSOL"})
    assert "EXPLEOSOL" not in sync.needed({}, nifty_1000=True)
    assert {"AAA", "BBB", "EXPLEOSOL"} <= set(sync.needed({}, nifty_1000=True, ultra_nano=True))
