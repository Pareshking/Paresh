"""F93: the Ultra Nano band's stocks join the NSE closes only when asked, so a large payout can leave their prices."""
import pandas as pd

from scripts import sync_nse_prices as sync
from src.loaders import price_source as ps


def _band(tmp_path):
    path = tmp_path / "band.csv"
    path.write_text("Symbol,Series,MarketCapCr,State,AsOf\nEXPLEOSOL,EQ,1182,eligible,2026-12-24\n"
                    "SMALLONE,EQ,850,priced,2026-12-24\nFADING,EQ,700,tracked,2026-12-24\n")
    return path


def test_only_the_buyable_stocks_of_the_band_are_read(tmp_path):
    assert sync.ultra_nano_symbols(_band(tmp_path)) == {"EXPLEOSOL"}
    assert sync.ultra_nano_symbols(tmp_path / "absent.csv") == set()


def test_the_band_is_added_only_when_asked(monkeypatch):
    monkeypatch.setattr(sync, "fetch_indices_data", lambda names: pd.DataFrame({"Symbol": ["AAA"]}))
    monkeypatch.setattr(sync.former_members, "symbols_needed", lambda history, core: [])
    monkeypatch.setattr(sync, "nifty_1000_symbols", lambda: {"BBB"})
    monkeypatch.setattr(sync, "ultra_nano_symbols", lambda: {"EXPLEOSOL"})
    assert "EXPLEOSOL" not in sync.needed({}, nifty_1000=True)
    assert {"AAA", "BBB", "EXPLEOSOL"} <= set(sync.needed({}, nifty_1000=True, ultra_nano=True))


def test_a_payout_needs_the_stocks_nse_closes():
    """EXPLEOSOL, 31 Jul 2026: 906.60 to 802.85 with Rs 110 paid. -11.4% as Screener reads it, +0.7% to the holder."""
    days = pd.to_datetime(["2026-07-29", "2026-07-30", "2026-07-31", "2026-08-03"])
    raw = pd.DataFrame({"EXPLEOSOL": [925.40, 906.60, 802.85, 805.15]}, index=days)
    factor = 802.85 / (802.85 + 110)
    nse = raw.copy()
    nse.loc[nse.index < days[2], "EXPLEOSOL"] *= factor
    nse.attrs["payouts"] = [("EXPLEOSOL", days[2], factor)]
    out, report = ps.take_out_payouts(raw, nse)
    assert report["applied"] == ["EXPLEOSOL 2026-07-31"]
    assert round(100 * (out["EXPLEOSOL"].iloc[2] / out["EXPLEOSOL"].iloc[1] - 1), 1) == 0.7
    out, report = ps.take_out_payouts(raw, nse.drop(columns="EXPLEOSOL"))      # no NSE closes on file: left in
    assert out is raw and not report["applied"]
