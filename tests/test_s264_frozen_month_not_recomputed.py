"""S264 C09-016: Portfolio's "Systems side by side" never overwrites a frozen month with a re-run.

On a month's first session the ledger is frozen with that session's data; if a price file
still ends on the month's last close, the re-run's month in progress is the month just
frozen. The audit's case: Oct +2.0%, Nov +8.4681% frozen, a re-run still in November at
+5.0% read "Since it started 7.1" where the frozen chain is +10.6.
"""
import pandas as pd
import pytest

from src.ui.views import portfolio_page as pp


@pytest.fixture
def one_system(monkeypatch):
    import src.engine.extra_universe as eu
    import src.engine.systems as sy
    import src.engine.track_record as tr
    import src.ui.views.track_record_view as trv
    ledger = {"months": {"2026-10": {"strategy": 0.02}, "2026-11": {"strategy": 0.084681}}}
    monkeypatch.setattr(eu, "SYSTEMS", ("750",))
    monkeypatch.setattr(eu, "SYSTEM_NAMES", {"750": "Nifty 750"})
    monkeypatch.setattr(sy, "inception", lambda sid: pd.Period("2026-10", "M"))
    monkeypatch.setattr(sy, "ledger_path", lambda sid: "x.json")
    monkeypatch.setattr(tr, "load_ledger", lambda path, start: ledger)
    monkeypatch.setattr(trv, "_comparison_price_frame", lambda sid, system, prices: prices)
    live = {}
    monkeypatch.setattr(trv, "_record_mtd", lambda frame, bench, sid: dict(live))
    return live


def _row(as_of):
    rows = pp._systems(pd.DataFrame({"A": [1.0]}), pd.Series([1.0]), "750", None, as_of)
    return next(r for r in rows if r[0] == "Nifty 750")


def test_a_rerun_in_the_month_just_frozen_does_not_replace_it(one_system):
    one_system.update(mtd_period="2026-11", strategy_mtd=0.05)
    since_start = _row(pd.Timestamp("2026-12-01"))[4]
    assert since_start == pytest.approx((1.02 * 1.084681 - 1) * 100, abs=1e-6)


def test_the_month_in_progress_after_the_ledger_still_counts(one_system):
    one_system.update(mtd_period="2026-12", strategy_mtd=0.01)
    row = _row(pd.Timestamp("2026-12-15"))
    assert row[2] == pytest.approx(1.0)
    assert row[4] == pytest.approx((1.02 * 1.084681 * 1.01 - 1) * 100, abs=1e-6)
