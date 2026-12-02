"""S259: the 750's live book prices former members as the freeze does (former members added after
basis_frame, update_track_record.py), so its month-to-date cannot lack a name a frozen month has."""
import pandas as pd

from src.engine import model_record as mr


def test_former_members_reach_the_750_live_book(monkeypatch):
    idx = pd.bdate_range("2026-09-01", "2026-11-30")
    adj = pd.DataFrame({"AAA": 100.0}, index=idx)
    gone = pd.DataFrame({"GONE": 50.0}, index=idx)
    seen = {}
    monkeypatch.setattr(mr, "membership_for", lambda system: {"index": "nifty_500"})
    monkeypatch.setattr(mr.former_members, "load", lambda: gone)
    monkeypatch.setattr(mr.former_members, "symbols_needed", lambda history, cols: ["GONE"])
    monkeypatch.setattr(mr.nse_prices, "basis_frame", lambda other, history, months: (other[["AAA"]], {}))

    def fake_run(_key, prices, **_kw):
        seen["cols"] = list(prices.columns)
        return {}
    monkeypatch.setattr(mr, "run_backtest", fake_run)
    monkeypatch.setattr(mr, "inception", lambda system: pd.Period("2026-10", "M"))
    mr.record_run_uncached(adj, pd.Series(1.0, index=idx), system=mr.SYSTEM_750)
    assert "GONE" in seen["cols"]


def test_every_systems_live_book_is_priced_on_the_records_frame(monkeypatch):
    """S259 item 4: the freeze prices Nano Cap, Combined and the Nifty 1000 on basis_frame with no corporate-action
    log (update_track_record); their live books skipped both, so the month-to-date was a second price rule."""
    idx = pd.bdate_range("2026-09-01", "2026-11-30")
    adj = pd.DataFrame({"AAA": 100.0}, index=idx)
    framed = pd.DataFrame({"AAA": 101.0}, index=idx)
    monkeypatch.setattr(mr, "membership_for", lambda system: None)
    monkeypatch.setattr(mr.former_members, "with_former_members", lambda prices, membership: prices)
    monkeypatch.setattr(mr.nse_prices, "basis_frame", lambda other, history, months: (framed, {}))
    monkeypatch.setattr(mr, "load_events", lambda: [{"symbol": "AAA"}])
    monkeypatch.setattr(mr, "inception", lambda system: pd.Period("2026-10", "M"))
    for system in (mr.SYSTEM_1000, "nano", "combined"):
        seen = {}

        def fake_run(_key, prices, _actions=None, seen=seen, **_kw):
            seen.update(close=float(prices["AAA"].iloc[-1]), actions=_actions)
            return {}
        monkeypatch.setattr(mr, "run_backtest", fake_run)
        mr.record_run_uncached(adj, pd.Series(1.0, index=idx), system=system)
        assert seen == {"close": 101.0, "actions": []}, system
