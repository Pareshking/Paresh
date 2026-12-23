"""The nightly catch-up acts only when the published prices are behind (owner, 24 Nov 2026)."""
import importlib.util
from datetime import date, datetime, timedelta, UTC
from pathlib import Path

import numpy as np
import pandas as pd

_spec = importlib.util.spec_from_file_location("screener_catchup", Path(__file__).resolve().parents[1] / "scripts/screener_catchup.py")
sc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sc)

TZ = UTC  # the times below are only compared with each other (S264 T03-025: this was named IST)


def test_holiday_is_not_a_due_session():
    # 24 Nov 2026 is Guru Nanak Jayanti on NSE's list: at 05:07 IST on the 25th the due session is the 23rd.
    from src.core.market_time import INDIA_TZ
    assert sc.target_session(datetime(2026, 11, 25, 5, 7, tzinfo=INDIA_TZ)) == date(2026, 11, 23)
    # Before the 22:30 IST settle the same day's session is not due yet.
    assert sc.target_session(datetime(2026, 11, 23, 21, 0, tzinfo=INDIA_TZ)) == date(2026, 11, 20)


def test_decisions():
    t = date(2026, 11, 23)
    pub = datetime(2026, 11, 23, 23, 0, tzinfo=TZ)
    assert sc.decide(t, date(2026, 11, 20), pub, None)[0] == "screener"
    assert sc.decide(t, None, None, None)[0] == "screener"
    assert sc.decide(None, t, pub, pub)[0] == "screener"
    assert sc.decide(t, t, pub, datetime(2026, 11, 23, 10, 0, tzinfo=TZ))[0] == "daily"
    assert sc.decide(t, t, pub, datetime(2026, 11, 23, 23, 30, tzinfo=TZ))[0] == "none"


def test_store_last_session_reads_the_index(tmp_path):
    idx = pd.date_range("2026-11-16", "2026-11-20", freq="B")
    cols = pd.MultiIndex.from_product([["A", "B"], ["Close", "Volume"]])
    p = tmp_path / "s.parquet"
    pd.DataFrame(np.ones((5, 4)), index=idx, columns=cols).to_parquet(p)
    assert sc.store_last_session(str(p)) == date(2026, 11, 20)
    assert sc.store_last_session(str(tmp_path / "missing.parquet")) is None



def test_a_weekday_holiday_in_a_year_the_list_does_not_reach_costs_one_screener_run(monkeypatch):
    # S248 review: NSE's committed list ends with 2026. Tue 26 Jan 2027 (Republic Day) then reads as a session.
    # The list is made not to reach 2027 here, as S264 T01-026 did in test_data_catchup: once NSE's 2027 list is
    # committed, target_session skips the 26th and this test went red (S309, U15-03).
    from src.core.market_time import INDIA_TZ
    from src.loaders import nse_calendar
    monkeypatch.setattr(nse_calendar, "covers", lambda year: year <= 2026)
    t = sc.target_session(datetime(2027, 1, 27, 5, 7, tzinfo=INDIA_TZ), weekdays_if_unknown=True)
    assert t == date(2027, 1, 26)
    pub = datetime(2027, 1, 25, 18, 0, tzinfo=UTC)
    # 05:07 IST: the last green sync started before the 26th settled (17:00 UTC): the store is behind, run it once.
    before = datetime(2027, 1, 25, 23, 50, tzinfo=UTC)
    assert sc.decide(t, date(2027, 1, 25), pub, pub, screener_success=before, assumed=True)[0] == "screener"
    # 07:07 IST: that run ended green and the store still ends the 25th (no session): not a second run.
    after = datetime(2027, 1, 26, 23, 37, tzinfo=UTC)
    assert sc.decide(t, date(2027, 1, 25), pub, pub, screener_success=after, assumed=True)[0] == "none"
    # A year NSE's list covers is unchanged: a store behind a real session is always run.
    assert sc.decide(t, date(2027, 1, 25), pub, pub, screener_success=after, assumed=False)[0] == "screener"


def test_a_night_github_runs_on_time_still_gets_its_close():
    # S252: the Screener sync is scheduled 18:37 IST. Started on time, it keeps 1 Dec's bar back (not final before
    # 22:30); the 23:07 IST slot finds the store a session short and starts it once, the close now final.
    from src.core.market_time import INDIA_TZ
    at_2307 = datetime(2026, 12, 1, 23, 7, tzinfo=INDIA_TZ)
    t = sc.target_session(at_2307)
    assert t == date(2026, 12, 1)
    ran_1837 = datetime(2026, 12, 1, 13, 7, tzinfo=UTC)
    assert sc.decide(t, date(2026, 11, 30), ran_1837, ran_1837, screener_success=ran_1837)[0] == "screener"
    # The usual night: GitHub starts it about 03:00 IST, after the settle; at the slot's ~05:30 start, nothing to do.
    ran_0300 = datetime(2026, 12, 1, 21, 30, tzinfo=UTC)
    done = datetime(2026, 12, 1, 22, 15, tzinfo=UTC)
    t2 = sc.target_session(datetime(2026, 12, 2, 5, 30, tzinfo=INDIA_TZ))
    assert sc.decide(t2, date(2026, 12, 1), done, done + timedelta(minutes=3), screener_success=ran_0300)[0] == "none"
