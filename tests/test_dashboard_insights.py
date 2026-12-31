"""src/engine/dashboard_insights.py: the Dashboard's inferences (S149)."""
import numpy as np
import pandas as pd
import pytest

from src.engine import dashboard_insights as di


def _line(start, end, a, b):
    idx = pd.bdate_range(start, end)
    return pd.Series(np.linspace(a, b, len(idx)), index=idx)


def test_window_return_reads_the_session_on_or_before_each_date():
    s = pd.Series([100.0, 110.0, 121.0], index=pd.to_datetime(["2026-10-30", "2026-11-18", "2026-11-19"]))
    assert di.window_return(s, pd.Timestamp("2026-10-31"), pd.Timestamp("2026-11-19"), as_percent=True) == pytest.approx(21.0)
    assert di.window_return(s, pd.Timestamp("2026-01-01"), pd.Timestamp("2026-11-19"), as_percent=True) is None


def test_book_month_counts_months_ahead_and_compounds_the_year():
    market = pd.concat([_line("2025-12-01", "2025-12-31", 100, 100),
                        pd.Series([100.0, 110.0, 99.0, 108.9], index=pd.to_datetime(
                            ["2026-01-30", "2026-02-27", "2026-03-31", "2026-04-17"]))])
    ledger = {"2026-01": {"strategy": 0.12}, "2026-02": {"strategy": -0.05}, "2026-03": {"strategy": -0.12}}
    mom = {"M": pd.Series([100.0, 105.0], index=pd.to_datetime(["2026-03-31", "2026-04-17"]))}
    r = di.book_month(ledger, 5.0, market, mom, pd.Timestamp("2026-04-17"))
    # Market: Jan 0%, Feb +10%, Mar −10%, Apr so far +10%. Book: +12 (ahead), −5, −12, +5 (behind).
    assert r.months == 4 and r.months_ahead == 1 and r.behind_months == ["Feb", "Mar", "Apr"]
    assert r.book_ytd == pytest.approx((1.12 * 0.95 * 0.88 * 1.05 - 1) * 100)
    assert r.market_mtd == pytest.approx(10.0)
    assert r.momentum_mtd["M"] == pytest.approx(5.0) and r.level_with_momentum == 1 and r.ahead_of_momentum == 0


def test_month_end_trail_reads_the_month_ends_before_each_date():
    s = pd.Series([44.2, 42.2, 19.6, 16.6], index=pd.to_datetime(["2026-07-31", "2026-08-31", "2026-09-30", "2026-10-30"]))
    assert di.month_end_trail(s, pd.Timestamp("2026-11-19")) == [44.2, 19.6, 16.6]


def test_flows_summary_finds_records_streaks_and_the_months_before():
    idx = pd.bdate_range("2025-01-01", "2026-11-19")
    net = pd.Series(-100.0, index=idx)
    net[idx >= "2026-11-01"] = 5000.0
    f = di.flows_summary(pd.DataFrame({"date": idx, "equity_net": net.values}))
    assert f.month_rank == 1 and f.streak == (idx >= "2026-11-01").sum()
    assert f.before_selling_months == 11 and f.before < 0
    assert f.last20_is_record and len(f.monthly) == 12


def test_flow_evidence_finds_a_planted_effect_and_reports_both_halves():
    months = pd.period_range("2016-01", "2025-12", freq="M")
    rng = np.random.default_rng(1)
    fpi = rng.normal(0, 10000, len(months))
    heavy = fpi >= np.quantile(fpi, 0.75)
    lead_next = np.where(heavy, 2.0, 0.0) + rng.normal(0, 0.1, len(months))
    lead = np.r_[0.0, lead_next[:-1]]                  # lead[t+1] follows fpi[t]
    days = pd.DatetimeIndex([p.to_timestamp(how="end").normalize() for p in months])
    nsdl = pd.DataFrame({"date": list(days) + [pd.Timestamp("2026-01-15")], "equity_net": list(fpi) + [1.0]})
    spreads = pd.DataFrame({"month": [str(p) for p in months], "top": lead, "nifty500": 0.0})
    bench = pd.DataFrame({"nifty500": np.linspace(100, 200, len(days)), "nifty50": np.linspace(100, 190, len(days))}, index=days)
    ev = di.flow_evidence(nsdl, spreads, bench)
    assert ev.after_heavy == pytest.approx(2.0, abs=0.1) and ev.after_rest == pytest.approx(0.0, abs=0.1)
    assert len(ev.halves) == 2 and all(h > r for _, h, r in ev.halves)


def test_size_table_reads_size_against_market_and_momentum_against_its_size():
    end = pd.Timestamp("2026-11-19")
    mk = _line("2026-01-01", end, 100, 110)
    # Large is the Nifty 100 (owner, 21 Nov 2026); its momentum index is read against the Nifty 200 it picks from.
    closes = {"nifty100": _line("2026-01-01", end, 100, 108), "nifty200": _line("2026-01-01", end, 100, 112),
              "nifty200_mom30": _line("2026-01-01", end, 100, 105),
              "midcap150": mk, "midcap150_mom50": mk, "smallcap250": mk, "smallcap250_mq100": mk, "microcap250": mk}
    rows = dict((s, (v, p)) for s, v, p in di.size_table(closes, mk, end))
    six = end - pd.DateOffset(months=6)
    assert rows["Large"][0][2] == pytest.approx(di.window_return(closes["nifty100"], six, end, as_percent=True) - di.window_return(mk, six, end, as_percent=True))
    assert rows["Large"][1][2] == pytest.approx(di.window_return(closes["nifty200_mom30"], six, end, as_percent=True)
                                                - di.window_return(closes["nifty200"], six, end, as_percent=True)) and rows["Large"][1][2] < 0
    assert rows["Micro"][1] == [None, None, None]


@pytest.mark.parametrize("trail,word", [
    ([None, 83, 52], "Climbing, not fast enough"), ([5, None, None], "Fell out of the filters"),
    ([7, None, 45], "Faded from #7"), ([21, 3, 38], "Sliding fast"), ([13, 44, 7], "Rising fast"),
    ([57, 15, 28], "Slipping"), ([15, 28, 27], "Steady")])
def test_rank_words_match_the_trails_seen_on_19_nov(trail, word):
    assert di.rank_trail_word(trail, 40)[0] == word


def test_leadership_turnover_names_who_came_in_and_who_left():
    ranks = pd.DataFrame({"3m": [50, 3, 70, 5], "1m": [60, 2, 45, 10], "now": [5, 80, 30, 12]},
                         index=["UP", "GONE", "UP2", "STAY"])
    t = di.leadership_turnover(ranks, top=40)
    assert t.new == 2
    assert [c[0] for c in t.climbers] == ["UP", "UP2"]
    assert t.fallers == [("GONE", 2, 80)]


def test_typical_stock_against_the_market():
    idx = pd.bdate_range("2025-01-01", "2026-01-30")
    px = pd.DataFrame({"A": np.linspace(100, 200, len(idx)), "B": np.linspace(100, 90, len(idx)),
                       "C": np.linspace(100, 95, len(idx))}, index=idx)
    market = pd.Series(np.linspace(100, 110, len(idx)), index=idx)
    t = di.typical_stock(px, market, idx[-1], windows=(12,))
    assert round(t["beat_share"][0]) == 33                    # only A beat the market
    assert t["median"][0] < 0 < t["market"][0]


def test_fpi_share_of_market_value():
    f = di.Flows(pd.Timestamp("2026-11-19"), 1000.0, 1, 10, None, 0.0, False, 0, -2000.0, 6, [], [None] * 3)
    assert di.fpi_share_of_value(f, 100000.0) == (1.0, -2.0)
    assert di.fpi_share_of_value(f, None) is None


def test_s264_c04_038_a_month_level_to_a_tenth_is_neither_ahead_nor_behind():
    from src.ui.views.dashboard_home_view import months_detail
    idx = pd.to_datetime(["2025-12-31", "2026-01-30", "2026-02-27", "2026-03-31"])
    market = pd.Series([100.0, 110.0, 99.0, 99.0], index=idx)        # Jan +10.0%, Feb -10.0%, Mar 0.0%
    ledger = {"2026-01": {"strategy": 0.10004}, "2026-02": {"strategy": -0.12}, "2026-03": {"strategy": 0.02}}
    r = di.book_month(ledger, None, market, {}, pd.Timestamp("2026-03-31"))
    assert (r.months, r.months_ahead, r.behind_months, r.level_months) == (3, 1, ["Feb"], ["Jan"])
    assert months_detail(r) == "Behind in Feb; level in Jan"
    r.behind_months = []
    assert months_detail(r) == "Level in Jan"
    r.level_months = []
    assert months_detail(r) == "Ahead every month"


def test_foreign_money_is_counted_by_trading_day_not_reporting_day():
    """S351 row 5: NSDL dates a row by the custodian's report, the session after the trades."""
    sessions = pd.DatetimeIndex(["2026-11-27", "2026-11-30", "2026-12-01", "2026-12-02"])
    nsdl = pd.DataFrame({"date": ["2026-11-30", "2026-12-01", "2026-12-02", "2026-12-04"],
                         "equity_net": [1.0, 2.0, 3.0, 4.0]})
    got = di.by_trading_day(nsdl, sessions)
    # 30 Nov's trades were reported on 1 Dec: November's. A report past the prices' end (4 Dec) belongs to the
    # reporting day before it, not to the last priced session before that.
    assert [f"{d:%Y-%m-%d}" for d in got["date"]] == ["2026-11-27", "2026-11-30", "2026-12-01", "2026-12-02"]
    assert di.flows_summary(got, pd.Timestamp("2026-12-02")).mtd == 7.0
    assert list(nsdl["date"])[0] == "2026-11-30"                       # the file's frame is left as read


def test_the_typical_stock_counts_the_members_of_a_year_ago(monkeypatch):
    """S351 row 4: a share that joined since is out, one that left since is in."""
    from src.engine import systems
    from src.loaders import former_members
    from src.ui.views import dashboard_home_view as dv
    idx = pd.bdate_range("2025-10-01", "2026-12-31")
    line = lambda end: pd.Series([100 + (end - 100) * i / (len(idx) - 1) for i in range(len(idx))], index=idx)  # noqa: E731
    today = pd.DataFrame({"STAYED": line(100.0), "JOINED": line(300.0)})
    left = pd.DataFrame({"LEFT": line(50.0)})
    history = {"baseline": {"date": "2021-10-29", "symbols": ["STAYED", "LEFT"]},
               "changes": [{"date": "2026-06-01", "added": ["JOINED"], "removed": ["LEFT"]}]}
    monkeypatch.setattr(systems, "membership_for", lambda system: history)
    monkeypatch.setattr(former_members, "load", lambda *a, **k: left)
    rank = pd.DataFrame({"Symbol": ["STAYED", "JOINED"]})
    got = dv.typical_of_a_year_ago("750", rank, today, line(100.0), idx[-1])
    assert got["ago"] and got["median"][-1] < 0                        # STAYED flat, LEFT down
    monkeypatch.setattr(systems, "membership_for", lambda system: None)
    now = dv.typical_of_a_year_ago("nano", rank, today, line(100.0), idx[-1])
    assert "ago" not in now and now["median"][-1] > 0                  # no record a year back: today's ranked


def test_the_sectors_first_row_counts_the_members_of_a_year_ago(monkeypatch):
    """S351 row 11."""
    from types import SimpleNamespace
    from src.engine import systems
    from src.ui.views import sector_view as sv
    idx = pd.bdate_range("2025-10-01", "2026-12-31")
    line = lambda end: pd.Series([100 + (end - 100) * i / (len(idx) - 1) for i in range(len(idx))], index=idx)  # noqa: E731
    monkeypatch.setattr(systems, "prices_of_a_year_ago", lambda *a: pd.DataFrame({"LEFT": line(100.0)}))
    ld = SimpleNamespace(when=idx[-1], gap={"12": 6.2})
    sv._gap_a_year_ago(ld, "750", None, line(100.0))
    assert ld.gap["12_ago"] and ld.gap["12"] == pytest.approx(0.0, abs=1e-9)
    monkeypatch.setattr(systems, "prices_of_a_year_ago", lambda *a: None)     # no list a year back: as it was
    ld = SimpleNamespace(when=idx[-1], gap={"12": 6.2})
    sv._gap_a_year_ago(ld, "nano", None, line(100.0))
    assert ld.gap == {"12": 6.2}
