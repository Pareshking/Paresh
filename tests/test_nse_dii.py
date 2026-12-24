"""NSE's category-wise DII figures (scripts/collect_nse_dii.py, S153, 21 Nov 2026)."""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("collect_nse_dii", ROOT / "scripts" / "collect_nse_dii.py")
cd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cd)


def _history(labels):
    rows = [["title"] + [None] * 13, [None] * 14, [None] * 14]
    for _i, lab in enumerate(labels):
        # bank b/s, DFI b/s, insurance b/s, MF b/s, NPS b/s, total b/s, net
        rows.append([lab, 10, 20, 1, 1, 30, 10, 100, 50, 5, 0, 146, 81, 65])
    return pd.DataFrame(rows)


def test_month_names_short_or_long_and_no_gap():
    h = cd.parse_history(_history(["July'24", "Aug'24", "September '24"]))
    assert list(h["period"]) == ["2024-07", "2024-08", "2024-09"]
    assert h["net"].iloc[0] == 65 and h["bim_net"].iloc[0] == (10 - 20) + (30 - 10) + (100 - 50)
    with pytest.raises(cd.Refused, match="not read"):
        cd.parse_history(_history(["July'24", "September'24"]))


def test_daily_rows_must_agree_with_the_month():
    h = cd.parse_history(_history(["October'26"]))
    days = pd.DataFrame({"period": ["2026-10-01", "2026-10-02"], "buy": [80.0, 60.0], "sell": [50.0, 30.0]})   # net 60 = bim_net
    out = cd.build(h, days, {"2026-10": 2})
    assert set(out["kind"]) == {"month", "day"}
    with pytest.raises(cd.Refused, match="2026-10"):
        cd.build(h, days.assign(sell=[50.0, 40.0]), {"2026-10": 2})
    cd.build(h, days.iloc[:1], {"2026-10": 2})          # a month not complete is not checked


def test_the_dashboard_reads_finished_months_whole_and_the_live_month_from_days(monkeypatch, tmp_path):
    import src.ui.views.dashboard_home_view as h
    from src.ui.views.dashboard_home_view import _dii_months, _dii_now
    # No all-exchange file: from the evening of 1 Jan 2027 the committed one holds January from its first session, and
    # it was read here as the month in progress (S311, found by running the suite on a rehearsed 1 Jan).
    monkeypatch.setitem(h.FILES, "nse_flows", tmp_path / "none.csv")
    f = pd.DataFrame({"kind": ["month", "day", "day"], "period": ["2026-10", "2026-11-02", "2026-11-03"],
                      "buy": [0, 0, 0], "sell": [0, 0, 0], "net": [47969.0, -421.0, -3503.0], "scope": ["", "", ""]})
    m = _dii_months(f)
    assert m[pd.Period("2026-10", "M")][0] == 47969.0 and m[pd.Period("2026-10", "M")][5]
    now = _dii_now(f)
    assert now[2] == -3924.0 and now[3] == 2 and now[4] == 2 and now[1] == pd.Timestamp("2026-11-03")


def test_a_month_collected_from_its_first_session_on_all_exchanges_replaces_nse(monkeypatch, tmp_path):
    import src.ui.views.dashboard_home_view as h
    days = pd.bdate_range("2026-12-01", "2026-12-04")
    f = tmp_path / "flows.csv"
    pd.DataFrame({"date": days.strftime("%Y-%m-%d"), "category": "DII", "buy": 0, "sell": 0, "net": [-1.0, -2.0, 3.0, -4.0],
                  "fetched_at": ""}).to_csv(f, index=False)
    monkeypatch.setitem(h.FILES, "nse_flows", f)
    m = h._all_exchange_months()
    v = m[pd.Period("2026-12", "M")]
    assert v[0] == -4.0 and v[3] == 4 and v[6] == "all exchanges" and not v[5]
    # November started on 6 Nov in the file, so it is not taken
    pd.DataFrame({"date": ["2026-11-06"], "category": "DII", "buy": 0, "sell": 0, "net": [-1.0], "fetched_at": ""}).to_csv(f, index=False)
    assert h._all_exchange_months() == {}


# S264 C11-003: NSE's announced weekend sessions are asked for and counted (Muhurat, Sunday 8 Nov 2026).
NOV_WEEKDAYS = [d.strftime("%Y-%m-%d") for d in pd.bdate_range("2026-11-01", "2026-11-30")
                if d.strftime("%Y-%m-%d") not in ("2026-11-10", "2026-11-24")]   # NSE's two November holidays


def _collect(monkeypatch, tmp_path, held: dict[str, float], published: dict[str, float]):
    """main() on 2 Dec 2026 with `held` day rows (period -> net) in the file and NSE answering `published`.
    The Historical sheet's November: banks + insurance + mutual funds net 60. Returns (exit code, file, asked)."""
    from datetime import date, datetime
    out = tmp_path / "nse_dii.csv"
    pd.DataFrame({"kind": "day", "period": list(held), "buy": list(held.values()), "sell": 0.0,
                  "net": list(held.values()), "scope": ""}).to_csv(out, index=False)
    monkeypatch.setattr(cd, "OUT", out)
    asked = []

    def get(d: date):
        asked.append(d)
        return d.isoformat().encode() if d.isoformat() in published else None

    class Now(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2026, 12, 2, 12, 0, tzinfo=tz)

    monkeypatch.setattr(cd, "_get", get)
    monkeypatch.setattr(cd, "datetime", Now)
    monkeypatch.setattr(cd.time, "sleep", lambda s: None)
    monkeypatch.setattr(cd.pd, "read_excel", lambda raw, **k: {"Daily": raw.getvalue().decode(),
                                                               "Historical": _history(["November'26"])})
    monkeypatch.setattr(cd, "parse_daily", lambda sheet: (pd.Timestamp(sheet), published[sheet], 0.0))
    code = cd.main()
    return code, pd.read_csv(out, dtype={"period": str}), asked


def test_the_muhurat_session_is_asked_for_and_the_month_then_checks(monkeypatch, tmp_path):
    from datetime import date
    # 19 weekday sessions held at net 3 (57); the Muhurat day's 3 makes the month's 60.
    code, f, asked = _collect(monkeypatch, tmp_path, {d: 3.0 for d in NOV_WEEKDAYS}, {"2026-11-08": 3.0})
    assert date(2026, 11, 8) in asked
    assert code == 0 and "2026-11-08" in set(f["period"])
    assert (f["kind"] == "month").sum() == 1


def test_november_2026_has_20_sessions_so_a_disagreeing_month_is_refused(monkeypatch, tmp_path):
    # All 20 held, summing to 87 against the month's 60: the check must run, and refuse.
    held = {**{d: 3.0 for d in NOV_WEEKDAYS}, "2026-11-08": 30.0}
    code, f, _ = _collect(monkeypatch, tmp_path, held, {"2026-12-01": 1.0})
    assert code == 1 and len(f) == 20 and "2026-12-01" not in set(f["period"])
