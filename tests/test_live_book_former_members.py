"""S259: every system's live book prices former members as the freeze does (former members added after
basis_frame, update_track_record.py), so its month-to-date cannot lack a name a frozen month has."""
import pandas as pd
import pytest

from src.engine import model_record as mr


@pytest.mark.parametrize("system", [mr.SYSTEM_750, mr.SYSTEM_1000, mr.SYSTEM_NANO])
def test_every_live_book_runs_on_the_freezes_frame_with_its_former_members(monkeypatch, system):
    """The 1000 and Ultra Nano ran on the app's own frame until S329: a 200D EMA there was up to 7.5 points from the freeze's,
    and it decides a sale from the January 2027 book."""
    idx = pd.bdate_range("2026-09-01", "2026-11-30")
    adj = pd.DataFrame({"AAA": 100.0}, index=idx)
    gone = pd.DataFrame({"GONE": 50.0}, index=idx)
    seen = {}
    monkeypatch.setattr(mr, "membership_for", lambda system: {"index": "nifty_500"})
    monkeypatch.setattr(mr.former_members, "load", lambda: gone)
    monkeypatch.setattr(mr.former_members, "symbols_needed", lambda history, cols: ["GONE"])
    monkeypatch.setattr(mr.nse_prices, "basis_frame", lambda other, history, months: (other[["AAA"]] * 1.01, {}))

    def fake_run(_key, prices, **_kw):
        seen["prices"] = prices
        return {}
    monkeypatch.setattr(mr, "run_backtest", fake_run)
    monkeypatch.setattr(mr, "inception", lambda system: pd.Period("2026-10", "M"))
    mr.record_run_uncached(adj, pd.Series(1.0, index=idx), system=system)
    assert "GONE" in seen["prices"].columns and (seen["prices"]["AAA"] == 101.0).all()

