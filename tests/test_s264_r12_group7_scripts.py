"""S264 round 12, group 7: bugs, silent failures and edge cases in scripts/ (and one in src/engine/after_tax.py).

One test (or a few) per finding, each failing on the code before the fix. Nothing here reaches the network: every
fetcher is given a stub, and R2 is never constructed for real.
"""
from __future__ import annotations

import importlib.util
import io
import json
import os
import subprocess
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import requests

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
RESEARCH = SCRIPTS / "research"
for _p in (str(ROOT), str(SCRIPTS), str(RESEARCH)):
    if _p not in sys.path:
        sys.path.insert(0, _p)


def _load(name: str, path: Path):
    """A script as a module of its own name, registered so dataclasses inside it resolve."""
    spec = importlib.util.spec_from_file_location(f"s264g7_{name}", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


class _Resp:
    def __init__(self, status=200, content=b"", text=None):
        self.status_code, self.content = status, content
        self.text = text if text is not None else content.decode("utf-8", errors="replace")

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}")

    def json(self):
        return json.loads(self.content)


# ── C10-009 app_pack: a listed file missing from the checkout is not "matched" ────────────────────────────────────

def test_c10_009_a_pack_short_of_a_listed_file_is_refused_before_publishing(tmp_path, capsys):
    from src.loaders import app_pack as ap
    writer = _load("app_pack_writer", SCRIPTS / "app_pack.py")
    first = ap.FILES[0]
    (tmp_path / first).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / first).write_bytes((ROOT / first).read_bytes())

    class Store:
        body = None

        def resolve_current(self, dataset):
            if self.body is None:
                raise FileNotFoundError(dataset)
            return "ref"

        def read_bytes(self, ref):
            return self.body

    store, published = Store(), []

    def publish(path, **kw):
        published.append(kw)
        store.body = Path(path).read_bytes()

    out = writer.run(store, publish, root=tmp_path, today="2026-12-03")
    assert out == [rel for rel in ap.FILES if rel != first] and out
    assert published == []
    assert "nothing is published" in capsys.readouterr().out


# ── sync_nse_reference: X00-006 repeated rows once, C07-034 a truncated corporate-actions reply ───────────────────

def test_x00_006_a_row_nse_repeats_is_listed_once():
    from scripts import sync_nse_reference as s
    r = {"symbol": "AAA", "oldName": "A", "newName": "B", "date": "01-Dec-2026"}
    other = {**r, "symbol": "BBB"}
    assert s.diff_new([], [r, dict(r), other, dict(r)], ("symbol", "date")) == [r, other]


def _ca(symbol, ex="01-Dec-2026"):
    return {"symbol": symbol, "exDate": ex, "subject": "Dividend"}


def test_c07_034_a_reply_that_drops_the_windows_actions_is_refused():
    from scripts import sync_nse_reference as s
    today = datetime(2026, 12, 3)
    old = [_ca(f"S{i}") for i in range(30)] + [_ca("GONE", "01-Jan-2026")]   # the last is outside the window
    with pytest.raises(s.SyncError, match="lacks 25 of the 30"):
        s.guard_window(old[:5], old, today)
    s.guard_window(old[:25], old, today)            # five lost of thirty is under the floor of ten
    s.guard_window([], [], today)                   # nothing held: nothing to lose


def test_c07_034_the_window_is_india_dated():
    # S264 C01-020: India's clock is market_time's (Asia/Kolkata), not the UTC clock plus a typed 5:30.
    from scripts import sync_nse_reference as s
    from src.core import market_time
    assert s.ist_now is market_time.ist_now
    gap = s.ist_now().replace(tzinfo=None) - datetime.now(UTC).replace(tzinfo=None)
    assert abs(gap - timedelta(hours=5, minutes=30)) < timedelta(seconds=5)


# ── C11-014 extend_membership_from_notices: a rebuilt ledger keeps the hand-typed aliases ─────────────────────────

def test_c11_014_a_rebuilt_ledger_keeps_the_aliases_typed_into_the_file(tmp_path, monkeypatch):
    import extend_membership_from_notices as emn
    on_file = json.loads((ROOT / "data" / "membership_notices.json").read_text(encoding="utf-8"))
    assert "ICICIPRULI" in on_file["symbol_aliases"]
    out = tmp_path / "ledger.json"
    out.write_text(json.dumps(on_file), encoding="utf-8")
    (tmp_path / "pdfs").mkdir()
    monkeypatch.setattr(sys, "argv", ["x", "ledger", "--pdf-dir", str(tmp_path / "pdfs"), "--out", str(out)])
    assert emn.main() == 0
    rebuilt = json.loads(out.read_text(encoding="utf-8"))
    assert rebuilt["symbol_aliases"]["ICICIPRULI"] == on_file["symbol_aliases"]["ICICIPRULI"]
    assert set(on_file["known_unexplained"]) <= set(rebuilt["known_unexplained"])


# ── C10-005 _streamlit_nav: one try per section, and a page's own link text ───────────────────────────────────────

class _Links:
    def __init__(self, items, fail_click=False):
        self._items, self.fail_click = list(items), fail_click

    def count(self):
        return len(self._items)

    def nth(self, i):
        return _Links(self._items[i:i + 1], self.fail_click and i == 0)

    @property
    def first(self):
        return self.nth(0)

    def is_visible(self):
        return bool(self._items) and self._items[0][1]

    def inner_text(self, timeout=None):
        return self._items[0][0]

    def get_attribute(self, name):
        return None

    def click(self, timeout=None):
        if self.fail_click:
            raise TimeoutError("section would not open")

    def filter(self, has_text=None):
        return _Links([x for x in self._items if has_text in x[0]])


class _Desktop:
    """A desktop bar (no menu button on screen) whose first section will not open."""

    def locator(self, sel):
        if sel in ('[data-testid="stPopoverButton"]', '[data-testid="stPopover"] button'):
            return _Links([("menu", False)])
        if sel == '[data-testid="stPageLink"]':
            return _Links([("Sector  Indices", True), ("Screener", True)])
        if sel == '[data-testid="stTopNavSection"]':
            return _Links([("More", True), ("Help", True)], fail_click=True)
        if sel == '[data-testid="stTopNavDropdownLink"]':
            return _Links([("Guide", True)])
        return _Links([])

    def get_by_role(self, role, name=None, exact=None):
        return _Links([])


def test_c10_005_a_section_that_will_not_open_does_not_hide_the_next_and_names_match_whole(monkeypatch):
    import _streamlit_nav as nav
    monkeypatch.setattr(nav.time, "sleep", lambda s: None)
    # "Indices" is only part of "Sector Indices"; "Guide" is in the second section, after one that failed.
    assert nav.missing_pages(_Desktop(), ["Indices", "Screener", "Guide", "Sector Indices"]) == ["Indices"]


# ── C10-007 alert_green_scan: a failed or hung gh call is not "not held" ──────────────────────────────────────────

def test_c10_007_a_failed_hold_lookup_keeps_the_issue_open(monkeypatch):
    ags = _load("alert_green_scan", SCRIPTS / "alert_green_scan.py")
    monkeypatch.setattr(ags.subprocess, "run",
                        lambda *a, **k: subprocess.CompletedProcess(a[0], 1, "", "HTTP 401: Bad credentials"))
    assert ags._held("o/r", "NSE long price file (backtests from 2010)") is True


def test_c10_007_a_hung_gh_call_times_out(monkeypatch):
    ags = _load("alert_green_scan_t", SCRIPTS / "alert_green_scan.py")

    def run(cmd, **kw):
        if not kw.get("timeout"):
            raise AssertionError("gh was called with no time limit")
        raise subprocess.TimeoutExpired(cmd, kw["timeout"])

    monkeypatch.setattr(ags.subprocess, "run", run)
    with pytest.raises(RuntimeError, match="timed out"):
        ags._gh("api", "repos/o/r/actions/runs", sleep=lambda s: None)


# ── C10-025 build_classification_history: the newest snapshot that will not read fails the build ─────────────────

def test_c10_025_an_unreadable_newest_snapshot_fails_the_build(tmp_path, monkeypatch):
    bch = _load("build_classification_history", SCRIPTS / "build_classification_history.py")
    good = "Symbol,TV_Sector,TV_Industry\nRELIANCE,Energy,Oil\nTCS,Technology,Software\n"

    def git(*args):
        if args[0] == "log":
            return "aaaaaaaa1 2026-01-01\nbbbbbbbb2 2026-02-01\n"
        return good if args[1].startswith("aaaaaaaa1") else "Symbol,Sector\nRELIANCE,Energy\n"

    monkeypatch.setattr(bch, "_git", git)
    with pytest.raises(RuntimeError, match="newest classification snapshot"):
        bch.build(tmp_path / "history.parquet")
    assert not (tmp_path / "history.parquet").exists()


# ── C10-031 build_momentum_health: the book's columns survive a failed rebuild; each system is guarded ───────────

def test_c10_031_the_book_columns_are_kept_when_portfolio_months_fails(tmp_path, capsys):
    bmh = _load("build_momentum_health", SCRIPTS / "build_momentum_health.py")
    prev = tmp_path / "momentum_health.csv"
    pd.DataFrame({"month": ["2026-09", "2026-10"], "spread": [1.0, 2.0], "portfolio": [0.5, 0.6],
                  "nifty500": [0.1, 0.2]}).to_csv(prev, index=False)
    sp = pd.DataFrame({"month": ["2026-09", "2026-10", "2026-11"], "spread": [1.0, 2.0, 3.0]})
    kept = bmh.keep_previous_portfolio(sp, prev)
    assert list(kept["portfolio"].iloc[:2]) == [0.5, 0.6] and pd.isna(kept["portfolio"].iloc[2])
    assert list(kept["nifty500"].iloc[:2]) == [0.1, 0.2]
    assert "kept from" in capsys.readouterr().out


def test_c10_031_a_young_system_is_held_to_the_guards_bar_the_24_months(tmp_path, monkeypatch):
    bmh = _load("build_momentum_health_p", SCRIPTS / "build_momentum_health.py")
    from src.engine import system_momentum as sm
    month = pd.Timestamp.today().to_period("M") - 1

    def frame(n):
        return pd.DataFrame({"month": [str(month - 1), str(month)], "date": ["2026-01-30", "2026-02-27"],
                             "top": [0.02, 0.01], "bottom": [0.0, 0.0], "spread": [0.02, 0.01], "n": [n, n],
                             "qualified": [0.5, 0.5], "ew": [0.01, 0.01]})

    monkeypatch.setattr(sm, "SYSTEMS", ("young", "thin"))
    monkeypatch.setattr(sm, "build", lambda system, close: frame(400 if system == "young" else 40))
    monkeypatch.setattr(sm, "path", lambda system: tmp_path / f"{system}.csv")
    assert bmh.build_systems(pd.DataFrame({"A": [1.0]})) == {"young": 2, "thin": 2}
    assert (tmp_path / "young.csv").exists()          # two months: young, not refused for it
    assert not (tmp_path / "thin.csv").exists()       # 40 stocks scored: held back


# ── C10-035 build_tejhq_actions: a split naming a bonus with no ratio; the current year's 404 ─────────────────────

def _tejhq_row(**kw):
    row = {"type": "split", "face_value_from": 10.0, "face_value_to": 5.0, "ratio_num": np.nan,
           "ratio_den": np.nan, "raw_subject": "Fv Spl-Rs10tors5/Bon-2:1"}
    row.update(kw)
    return pd.Series(row)


def test_c10_035_a_split_naming_a_bonus_with_no_ratio_is_not_the_split_alone():
    bta = _load("build_tejhq_actions", SCRIPTS / "build_tejhq_actions.py")
    assert np.isnan(bta.factor(_tejhq_row()))
    assert bta.factor(_tejhq_row(ratio_num=2.0, ratio_den=1.0)) == pytest.approx(0.5 * 1 / 3)
    assert bta.factor(_tejhq_row(raw_subject="Fv Spl-Rs10tors5")) == pytest.approx(0.5)


def test_c10_035_the_current_years_file_not_yet_published_is_skipped(tmp_path, monkeypatch):
    bta = _load("build_tejhq_actions_m", SCRIPTS / "build_tejhq_actions.py")
    this_year = pd.Timestamp.today().year
    frame = pd.DataFrame({"exchange": ["NSE"], "type": ["split"], "ex_date": ["2015-05-06"], "symbol": ["AAA"],
                          "isin": ["INE000000000"], "face_value_from": [10.0], "face_value_to": [5.0],
                          "ratio_num": [np.nan], "ratio_den": [np.nan], "raw_subject": ["Fv Spl"]})
    buf = io.BytesIO()
    frame.to_parquet(buf)

    def get(url, timeout=None):
        return _Resp(404) if str(this_year) in url else _Resp(200, buf.getvalue())

    monkeypatch.setattr(bta.requests, "get", get)
    monkeypatch.setattr(bta, "ROOT", tmp_path)
    monkeypatch.setattr(bta, "OUT", tmp_path / "actions.csv")
    bta.main([])
    assert (tmp_path / "actions.csv").exists()


# ── C10-038 canonical_parity_check: the code paths' warnings are kept, not switched off ───────────────────────────

def test_c10_038_warnings_logged_under_the_gate_are_kept():
    code = ("import logging, sys; sys.path.insert(0, sys.argv[1]);"
            "from scripts import canonical_parity_check as c;"
            "logging.getLogger('src.loaders.benchmark_store').warning('no usable dates; treating it as empty');"
            "print(c.LOGGED.lines)")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("AWS_", "R2_"))}
    done = subprocess.run([sys.executable, "-c", code, str(ROOT)], capture_output=True, text=True, cwd=ROOT,
                          env=env, timeout=300)
    assert done.returncode == 0, done.stderr[-2000:]
    assert "no usable dates" in done.stdout


# ── C10-043 check_long_publish: the value file and the actions pack are held too ──────────────────────────────────

def _long(folder, sessions, value_sessions=None, actions_rows=None):
    from scripts import check_long_publish as clp
    folder.mkdir()
    idx = pd.bdate_range("2008-01-01", periods=sessions, name="date")
    pd.DataFrame(1.0, index=idx, columns=["S0", "S1"]).to_parquet(folder / clp.CLOSE)
    pd.DataFrame({"date": list(idx), "close": 1.0}).to_parquet(folder / clp.PACK)
    if value_sessions:
        pd.DataFrame(1.0, index=idx[:value_sessions], columns=["S0", "S1"]).to_parquet(folder / clp.VALUE)
    if actions_rows:
        pd.DataFrame({"symbol": ["A"] * actions_rows}).to_parquet(folder / clp.ACTIONS)
    return folder


def test_c10_043_a_smaller_value_file_or_actions_pack_is_refused(tmp_path):
    from scripts import check_long_publish as clp
    old = _long(tmp_path / "old", 100, value_sessions=100, actions_rows=50)
    assert clp.problems(_long(tmp_path / "same", 101, value_sessions=101, actions_rows=50), old) == []
    found = clp.problems(_long(tmp_path / "thin", 101, value_sessions=60, actions_rows=40), old)
    assert any("value file" in p for p in found) and any("actions pack" in p for p in found)
    assert any("no nse_long_value" in p for p in clp.problems(_long(tmp_path / "none", 101), old))


# ── C10-045 check_screener_outvotes: a store with no closes is refused ────────────────────────────────────────────

def test_c10_045_a_store_with_no_screener_closes_is_refused(tmp_path, monkeypatch, capsys):
    cso = _load("check_screener_outvotes", SCRIPTS / "check_screener_outvotes.py")
    monkeypatch.setattr(cso.rr, "load_screener", lambda *a, **k: pd.DataFrame())
    assert cso.main(["--store", str(tmp_path / "store.parquet"), "--ss", str(tmp_path)]) == 1
    assert "::error::" in capsys.readouterr().out


# ── collect_nse_dii: C11-004 the date day first and checked; C11-005 a blank total and lost months ────────────────

def _dii():
    return _load("collect_nse_dii", SCRIPTS / "collect_nse_dii.py")


def test_c11_004_the_daily_date_is_read_day_first():
    cd = _dii()
    sheet = pd.DataFrame([[None] * 4 for _ in range(12)])
    sheet.iloc[2, 0] = "02-12-2026"
    for i, cat in enumerate(("Bank", "Insurance Companies", "Mutual Funds"), start=3):
        sheet.iloc[i, 1:4] = [cat, 10.0 * i, 5.0]
    when, buy, sell = cd.parse_daily(sheet)
    assert when == pd.Timestamp("2026-12-02") and buy == 120.0 and sell == 15.0


def _history(rows):
    out = [["title"] + [None] * 13, [None] * 14, [None] * 14]
    out += rows
    return pd.DataFrame(out)


def test_c11_005_a_blank_total_is_refused_not_read_as_zero():
    cd = _dii()
    with pytest.raises(cd.Refused, match="blank"):
        cd.parse_history(_history([["November'26", 10, 20, 1, 1, 30, 10, 100, 50, 5, 0, None, None, None]]))


def test_c11_005_months_the_sheet_no_longer_holds_are_kept_from_the_file():
    cd = _dii()
    kept = pd.DataFrame({"kind": ["month", "month", "day"], "period": ["2021-01", "2026-10", "2026-11-03"],
                         "buy": [7.0, 8.0, 1.0], "sell": [2.0, 3.0, 0.0], "net": [5.0, 5.0, 1.0], "scope": "s"})
    history = pd.DataFrame({"period": ["2026-10", "2026-11"]})
    assert cd.months_lost(history, kept) == ["2021-01"]
    assert cd.months_lost(history, pd.DataFrame(columns=["kind", "period"])) == []
    frame = pd.DataFrame({"kind": ["month", "month", "day"], "period": ["2026-10", "2026-11", "2026-11-03"],
                          "buy": [8.0, 9.0, 1.0], "sell": [3.0, 4.0, 0.0], "net": [5.0, 5.0, 1.0], "scope": "s"})
    out = cd.carry_months(frame, kept, ["2021-01"])
    assert list(out["period"]) == ["2021-01", "2026-10", "2026-11", "2026-11-03"]
    assert out.iloc[0]["buy"] == 7.0


NOV_WEEKDAYS = [d.strftime("%Y-%m-%d") for d in pd.bdate_range("2026-11-01", "2026-11-30")
                if d.strftime("%Y-%m-%d") not in ("2026-11-10", "2026-11-24")]


def test_c11_004_a_workbook_dated_another_day_is_skipped(tmp_path, monkeypatch, capsys):
    cd = _dii()
    out = tmp_path / "nse_dii.csv"
    held = {**{d: 3.0 for d in NOV_WEEKDAYS}, "2026-11-08": 3.0}     # November whole: 60, the sheet's 60
    pd.DataFrame({"kind": "day", "period": list(held), "buy": list(held.values()), "sell": 0.0,
                  "net": list(held.values()), "scope": ""}).to_csv(out, index=False)
    before = out.read_text()
    monkeypatch.setattr(cd, "OUT", out)

    class Now(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2026, 12, 2, 12, 0, tzinfo=tz)

    monkeypatch.setattr(cd, "_get", lambda d: b"x" if d == date(2026, 12, 1) else None)
    monkeypatch.setattr(cd, "datetime", Now)
    monkeypatch.setattr(cd.time, "sleep", lambda s: None)
    monkeypatch.setattr(cd.pd, "read_excel", lambda raw, **k: {"Daily": "d", "Historical": _history(
        [["November'26", 10, 20, 1, 1, 30, 10, 100, 50, 5, 0, 146, 81, 65]])})
    # 1 Dec 2026 asked; the workbook says 12 Jan 2026 (a dd-mm text read month first)
    monkeypatch.setattr(cd, "parse_daily", lambda sheet: (pd.Timestamp("2026-01-12"), 1.0, 0.0))
    # Skipped with a warning, not stored under 12 Jan and not a failed job: the FII/DII job's later steps commit
    # data/fii_dii_flows.csv.
    assert cd.main() == 0
    assert out.read_text() == before
    assert "::warning::" in capsys.readouterr().out


# ── C11-006 collect_nse_indices: a session with no file before a stored later day ─────────────────────────────────

def test_c11_006_an_expected_session_with_no_file_before_a_stored_day_is_a_gap():
    cni = _load("collect_nse_indices", SCRIPTS / "collect_nse_indices.py")
    days = [pd.Timestamp(d) for d in ("2026-11-24", "2026-11-25", "2026-11-26", "2026-11-27", "2026-11-28")]
    # 24 Nov: NSE's holiday. 25 Nov: a session with no file. 26 Nov stored. 27 Nov not stored, but nothing later is.
    stored = [False, False, True, False, False]
    assert cni.gaps_before_stored(days, stored, known_missing=set()) == [pd.Timestamp("2026-11-25")]
    assert cni.gaps_before_stored(days, stored, known_missing={pd.Timestamp("2026-11-25")}) == []
    assert cni.gaps_before_stored(days, [False] * 5, known_missing=set()) == []


# ── C11-009 collect_results_calendar: a cookie refresh that drops is retried, and not after the last try ──────────

def test_c11_009_a_failed_cookie_refresh_does_not_end_the_retries(monkeypatch):
    spec = importlib.util.spec_from_file_location("s264g7_crc", SCRIPTS / "collect_results_calendar.py")
    crc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(crc)
    monkeypatch.setattr(crc.time, "sleep", lambda s: None)
    calls = {"data": 0, "home": 0}

    class Session:
        nse_base = "https://nse.invalid"

        def get(self, url, params=None, timeout=None):
            if url.endswith(crc.HOME_PATH):
                calls["home"] += 1
                raise requests.ConnectionError("connection reset")
            calls["data"] += 1
            return _Resp(503, b"")

    with pytest.raises(crc.CalendarError, match="HTTP 503"):
        crc._get_json(Session(), "https://nse.invalid/api/x", {}, tries=4)
    assert calls == {"data": 4, "home": 3}


# ── C11-013 data_dictionary: a number column is not a date, and a name must hold the word ─────────────────────────

def test_c11_013_a_number_column_is_not_read_as_a_date():
    from scripts import data_dictionary as dd
    df = pd.DataFrame({"days_held": [3, 40], "trade_date": ["2026-01-02", "2026-11-30"],
                       "monthly_return": ["2026-01-01", "2026-01-01"]})
    assert dd.span_of(df, list(df.columns)) == "`trade_date` 2026-01-02 to 2026-11-30"
    assert not dd.DATE_HINT.search("monthly_return")
    assert dd.DATE_HINT.search("as_of") and dd.DATE_HINT.search("Date") and dd.DATE_HINT.search("ex_date")


# ── C11-016 fetch_nse_bhavcopy: a 200 page that is not a zip is a refusal; a stopped run fails ────────────────────

def test_c11_016_a_200_html_page_is_a_refusal_not_a_holiday():
    from scripts import fetch_nse_bhavcopy as fb

    class Session:
        def get(self, url, headers=None, timeout=None):
            return _Resp(200, b"<html>Access Denied</html>")

    with pytest.raises(PermissionError, match="not a zip"):
        fb.fetch(date(2026, 12, 1), Session())


def test_c11_016_a_run_stopped_on_refusals_fails_whatever_it_fetched(tmp_path, monkeypatch):
    from scripts import fetch_nse_bhavcopy as fb
    monkeypatch.setattr(fb.time, "sleep", lambda s: None)

    def fetch(day, session):
        if day == date(2026, 11, 30):
            return b"SYMBOL,CLOSE\n"
        raise PermissionError("HTTP 403")

    monkeypatch.setattr(fb, "fetch", fetch)
    assert fb.main(["--since", "2026-11-30", "--until", "2026-12-03", "--out", str(tmp_path), "--delay", "0"]) == 1
    assert len(list(tmp_path.glob("cm*bhav.csv"))) == 1


# ── C11-017 import_nse_history: a session that failed to publish fails the run ────────────────────────────────────

def test_c11_017_failed_sessions_fail_the_import(tmp_path, monkeypatch):
    from scripts import import_nse_history as imp
    from src.storage import r2
    monkeypatch.setattr(r2.R2Config, "from_env", staticmethod(lambda: None))
    monkeypatch.setattr(r2, "R2Archive", lambda cfg: object())
    monkeypatch.setattr(imp, "import_prices", lambda *a, **k: {"published": 3, "skipped": 0, "copies": 0,
                                                              "failed": ["2026-12-01: upload refused"], "left": 0})
    assert imp.main(["--prices", "--mirror", str(tmp_path)]) == 1


# ── C11-026 nifty1000_notices: a notice covers changes near its date, held against the list it changed ───────────

def _n1000(changes):
    return {"indices": {"nifty_1000": {"baseline": {"date": "2026-10-30", "symbols": ["A"]}, "changes": changes}}}


def test_c11_026_an_inclusion_later_undone_is_not_called_missing():
    from scripts import nifty1000_notices as nn
    hist = _n1000([{"date": "2026-11-25", "added": ["X"]}, {"date": "2026-12-20", "removed": ["X"]}])
    ledger = {"notices": [
        {"notice": "a.pdf", "mentions": True, "effective": "2026-11-25", "included": ["X"], "excluded": []},
        {"notice": "b.pdf", "mentions": True, "effective": "2026-12-20", "included": [], "excluded": ["X"]}]}
    assert nn.check(ledger, hist, today="2026-12-22") == []


def test_c11_026_a_notice_does_not_cover_every_later_change_of_its_symbol():
    from scripts import nifty1000_notices as nn
    hist = _n1000([{"date": "2026-11-25", "added": ["X"]}, {"date": "2026-12-20", "removed": ["X"]},
                   {"date": "2027-01-15", "added": ["X"]}])
    ledger = {"notices": [
        {"notice": "a.pdf", "mentions": True, "effective": "2026-11-25", "included": ["X"], "excluded": []},
        {"notice": "b.pdf", "mentions": True, "effective": "2026-12-20", "included": [], "excluded": ["X"]}]}
    assert nn.check(ledger, hist, today="2027-01-20") == [
        "2027-01-15: X added in the history, no NSE notice names it for the Nifty 1000"]


def test_c11_026_a_press_page_with_no_readable_notice_fails():
    from scripts import nifty1000_notices as nn

    class Session:
        def get(self, url, headers=None, timeout=None):
            return _Resp(200, b"<html><body>a new layout</body></html>")

    with pytest.raises(RuntimeError, match="no notice could be read"):
        nn.update({"notices": []}, Session())


# ── C11-027 parse_index_notices: a stated count is held, and a wrapped sentence is read ───────────────────────────

NOTICE_HEAD = """\
PRESS RELEASE
     2) Nifty 500

"""
TABLE = """
         Sr. No.                      Company Name                               Symbol
           1       Akums Drugs and Pharmaceuticals Ltd.                      AKUMS
           2       Mahindra & Mahindra Ltd.                                  M&M
"""


def test_c11_027_a_table_short_of_its_stated_count_is_refused():
    import parse_index_notices as pin
    text = NOTICE_HEAD + "     The following 3 companies are being excluded:\n" + TABLE
    with pytest.raises(pin.NoticeParseError, match="says 3 companies"):
        pin.sections(text, "Nifty 500")
    assert pin.sections(NOTICE_HEAD + "     The following 2 companies are being excluded:\n" + TABLE,
                        "Nifty 500") == {"excluded": ["AKUMS", "M&M"]}


def test_c11_027_a_sentence_wrapped_over_two_lines_is_read():
    import parse_index_notices as pin
    text = NOTICE_HEAD + "     The following companies are being\n     excluded:\n" + TABLE
    assert pin.sections(text, "Nifty 500") == {"excluded": ["AKUMS", "M&M"]}


# ── C11-028 nsdl_fpi: the sub-total identity; a finished month that failed stops the backfill ─────────────────────

def _fpi(**kw):
    row = {"date": "2026-11-28", "exchange_buy": 100.0, "exchange_sell": 90.0, "exchange_net": 10.0,
           "primary_net": 5.0, "equity_net": 15.0}
    row.update(kw)
    return row


def test_c11_028_exchange_plus_primary_must_make_the_sub_total():
    from scripts import nsdl_fpi
    assert nsdl_fpi.problems([_fpi()]) == []
    assert any("sub-total" in p for p in nsdl_fpi.problems([_fpi(primary_net=0.0)]))


def test_c11_028_a_finished_month_that_failed_writes_nothing(monkeypatch):
    from scripts import nsdl_fpi
    written = []
    monkeypatch.setattr(sys, "argv", ["nsdl_fpi.py", "--backfill", "2026-10"])
    monkeypatch.setattr(nsdl_fpi, "month_ends", lambda since, today: [date(2026, 10, 31), date(2026, 11, 30)])

    def month_page(s, d):
        if d.month == 10:
            raise requests.ConnectionError("reset")
        return "page"

    monkeypatch.setattr(nsdl_fpi, "month_page", month_page)
    monkeypatch.setattr(nsdl_fpi, "parse_daily", lambda page, where: [_fpi()])
    monkeypatch.setattr(nsdl_fpi, "write", lambda rows: written.append(rows) or len(rows))
    monkeypatch.setattr(nsdl_fpi.time, "sleep", lambda s: None)
    assert nsdl_fpi.main() == 1
    assert written == []


# ── C11-033 nse_earnings_review: a PDF not fetched, or a conflict, fails the run ──────────────────────────────────

def test_c11_033_failed_downloads_and_conflicts_exit_1(tmp_path, monkeypatch):
    ner = _load("nse_earnings_review", SCRIPTS / "nse_earnings_review.py")
    monkeypatch.setattr(ner, "download", lambda raw: ["2025Q1"])
    monkeypatch.setattr(sys, "argv", ["x", "--mode", "download", "--raw", str(tmp_path)])
    assert ner.main() == 1
    monkeypatch.setattr(ner, "build", lambda raw, out: ["CONFLICT 2025Q1 net profit"])
    monkeypatch.setattr(sys, "argv", ["x", "--mode", "build", "--raw", str(tmp_path), "--out", str(tmp_path / "o")])
    assert ner.main() == 1
    monkeypatch.setattr(ner, "build", lambda raw, out: [])
    assert ner.main() == 0


# ── C11-036 owner_cleanup: main is never archived; R2's per-key errors fail the step ──────────────────────────────

def test_c11_036_main_is_never_archived_and_r2_errors_are_raised():
    oc = _load("owner_cleanup", SCRIPTS / "owner_cleanup.py")
    sha = "a" * 40
    steps = oc.plan_archive([("main", sha)], {"main": sha}, set(), {})
    assert [s.action for s in steps] == ["skip"]
    oc.r2_delete_errors({"Deleted": [{"Key": "k"}]})
    with pytest.raises(RuntimeError, match="1 object"):
        oc.r2_delete_errors({"Errors": [{"Key": "k", "Code": "AccessDenied"}]})


# ── production_qa: C12-003 a nav check that never measured; C12-004 a reading the harness lost ───────────────────

def test_c12_003_a_nav_style_check_that_never_measured_fails():
    import production_qa as qa
    assert qa.judge_nav_styling({}) == []
    assert qa.judge_nav_styling({"css_applied": True}) == []
    got = qa.judge_nav_styling({"error": "the menu did not open", "nav_row_present": True})
    assert len(got) == 1 and got[0]["kind"] == "APPLICATION"
    assert qa.judge_nav_styling({"error": "TimeoutError", "nav_row_present": False})[0]["kind"] == "QA"


def test_c12_004_a_page_the_harness_never_saw_is_the_harnesss_failure(tmp_path):
    import production_qa as qa
    names = list(qa.PAGE_BUDGETS_S)
    previous = {"run_id": "1", "seconds": {n: None for n in names}, "missing": {}}
    why = {n: qa.RUN_NEVER_SEEN for n in names}
    failures, rows = qa.judge_page_times({}, previous, why=why)
    assert failures and all(f["kind"] == "QA" for f in failures)
    assert rows[names[0]]["missing"] == qa.RUN_NEVER_SEEN
    failures, _ = qa.judge_page_times({}, previous)
    assert all(f["kind"] == "APPLICATION" for f in failures)
    record = qa.write_page_times({}, tmp_path / "t.json", why=why)
    assert record["missing"][names[0]] == qa.RUN_NEVER_SEEN


# ── C12-012 r2_inventory: a storage guard that could not run says so ──────────────────────────────────────────────

def test_c12_012_an_unknown_storage_status_is_a_warning():
    from scripts import r2_inventory
    got = r2_inventory.limit_annotation({"status": "UNKNOWN", "reason": "list_objects failed"})
    assert got.startswith("::warning::") and "list_objects failed" in got
    assert r2_inventory.limit_annotation({"status": "OK", "bytes": 1, "share": 0.0}) == ""


# ── C12-014 publish_nse_closes.sh: an unreadable date stops the script ────────────────────────────────────────────

def test_c12_014_an_unreadable_as_of_date_stops_the_publish(tmp_path):
    stubs, work, log = tmp_path / "bin", tmp_path / "work", tmp_path / "calls.log"
    stubs.mkdir()
    (work / "data" / "nse_prices").mkdir(parents=True)
    (work / "data" / "nse_prices" / "closes.parquet").write_bytes(b"not a parquet")
    for name, body in (("python", 'echo "python $*" >> "$CALLS"; [ "$1" = "-c" ] && exit 1; exit 0'),
                       ("gh", 'echo "gh $*" >> "$CALLS"; exit 0')):
        (stubs / name).write_text(f"#!/usr/bin/env bash\n{body}\n")
        (stubs / name).chmod(0o755)
    env = {**{k: v for k, v in os.environ.items() if not k.startswith(("AWS_", "R2_"))},
           "PATH": f"{stubs}{os.pathsep}{os.environ['PATH']}", "CALLS": str(log), "GITHUB_REPOSITORY": "o/r"}
    done = subprocess.run(["bash", str(SCRIPTS / "publish_nse_closes.sh")], cwd=work, env=env,
                          capture_output=True, text=True, timeout=60)
    calls = log.read_text()
    assert done.returncode != 0
    assert "r2_publish.py" in calls and "r2_audit.py" not in calls


# ── C12-021 r2_retention: a payload no manifest names is planned for deletion ─────────────────────────────────────

def test_c12_021_an_orphan_payload_on_a_dropped_date_is_planned():
    from scripts import r2_retention as rr
    root, prefix = "archive/nse/closes_2y", "archive/manifests/nse/closes_2y/"
    a, b = "a" * 64, "b" * 64

    def key(day, sha):
        return f"{root}/{day}/revisions/{sha}/closes.parquet"

    sizes = {key(d, a): 10 for d in ("2026-10-01", "2026-10-02", "2026-11-30", "2026-12-02")}
    sizes[key("2026-10-01", b)] = 10
    named = {key("2026-11-30", a)}
    manifests = {f"{prefix}2026-10-01/revisions/{b}.json"}       # still there, naming another key
    got = rr.orphan_payloads(root, prefix, sizes, {"2026-10-01", "2026-11-30", "2026-12-02"},
                             {"2026-11-30", "2026-12-02"}, named, manifests)
    # 1 and 2 Oct are dropped (2 Oct has no manifest left at all); 30 Nov is kept; 2 Dec is the newest.
    assert got == [key("2026-10-01", a), key("2026-10-02", a)]
    assert rr.orphan_payloads(root, prefix, sizes, set(), set(), set(), set()) == []


# ── src/engine/after_tax.py: C14-009 the fill hooks check the call order; C14-010 the holding rule and the years ─

def test_c14_009_a_step_not_given_the_drifted_book_stops_the_replay():
    from src.engine import after_tax as at
    prices = pd.DataFrame({"A": [1.0, 2.0, 3.0]}, index=pd.date_range("2026-01-01", periods=3))
    fills = []
    drift, step = at.fill_hooks(lambda pw, p, f, t: pd.Series({"A": 1.0}),
                                lambda w, pw, cols, cost: (w, 0.0, 0.0),
                                lambda d, px, w: fills.append((d, float(px["A"]))))
    standing = drift(pd.Series(dtype=float), prices, None, 2)
    step(pd.Series({"A": 1.0}), standing, prices.columns, 30)
    assert fills == [(pd.Timestamp("2026-01-03"), 3.0)]
    with pytest.raises(RuntimeError, match="call order"):
        step(pd.Series({"A": 1.0}), standing, prices.columns, 30)      # no drift since the last step


def test_c14_010_twelve_months_to_the_day_over_a_29_february_is_short_term():
    from src.engine import after_tax as at
    assert not at.long_term(pd.Timestamp("2024-03-31"), pd.Timestamp("2023-03-31"))
    assert at.long_term(pd.Timestamp("2024-04-01"), pd.Timestamp("2023-03-31"))
    r = at.Replay(pd.Timestamp("2000-01-01"), taxed=True, cost=0.0)
    r.rebalance(pd.Timestamp("2023-03-31"), pd.Series({"A": 100.0}), pd.Series({"A": 1.0}))
    r.rebalance(pd.Timestamp("2024-03-31"), pd.Series({"A": 110.0, "B": 100.0}), pd.Series({"B": 1.0}))
    assert r.gain["st"] > 0 and r.gain["lt"] == 0


def test_c14_010_a_run_ending_in_a_new_financial_year_settles_each_year_with_its_exemption():
    from src.engine import after_tax as at
    r = at.Replay(pd.Timestamp("2000-01-01"), taxed=True, cost=0.0)
    r.rebalance(pd.Timestamp("2023-01-02"), pd.Series({"A": 100.0, "C": 100.0}), pd.Series({"A": 0.5, "C": 0.5}))
    r.rebalance(pd.Timestamp("2025-03-03"), pd.Series({"A": 120.0, "C": 120.0}), pd.Series({"C": 0.5}))
    out = r.finish(pd.Timestamp("2025-05-30"), pd.Series({"C": 140.0}))
    # FY 2024-25 realised Rs 10 lakh on A; FY 2025-26 liquidates Rs 20 lakh on C; each year has its Rs 1.25 lakh.
    tax = at.LT_RATE * (1e6 - at.LT_EXEMPT) + at.LT_RATE * (2e6 - at.LT_EXEMPT)
    assert out["value"] == pytest.approx(1.3e7)
    assert out["after_liquidation"] == pytest.approx(1.3e7 - tax)


# ── scripts/research: C14-009 the spy is put in per run; C14-011 a part year; C14-018 turnover; C14-019 Screener ─

def test_c14_009_importing_fixed_buys_leaves_the_engine_alone(monkeypatch):
    import src.engine.backtester as bt
    original = bt._fixed_buys
    monkeypatch.setattr(bt, "_fixed_buys", original)          # restored after the test, whatever the import does
    _load("fixed_buys", RESEARCH / "fixed_buys.py")
    assert bt._fixed_buys is original


def test_c14_011_a_part_year_is_a_total_not_a_rate():
    cit = _load("cost_and_index_tax", RESEARCH / "cost_and_index_tax.py")
    value, unit = cit.rate(100.0, 110.0, 0.5)
    assert value == pytest.approx(10.0) and "not annualised" in unit
    value, unit = cit.rate(100.0, 121.0, 2.0)
    assert value == pytest.approx(10.0) and unit == "%/yr"
    assert cit.BENCH == "Nifty 500"


@pytest.mark.parametrize("script", ["let_winners_run.py", "score_skip_engine.py"])
def test_c14_018_turnover_is_read_from_the_backtests_stats(script):
    mod = _load(script[:-3], RESEARCH / script)
    assert mod.turnover({"stats": {"avg_turnover": 12.5}}) == 12.5
    assert mod.turnover({"stats": {}}) is None and mod.turnover({}) is None


def test_c14_019_the_first_screener_block_stops_the_fetch(tmp_path, monkeypatch):
    import time

    from src.loaders import screener_loader as sl
    calls = []

    def fetch_series(cid, s, days=None):
        calls.append(cid)
        raise sl.ScreenerBlocked("HTTP 429")

    monkeypatch.setattr(time, "sleep", lambda s: None)
    monkeypatch.setattr(sl, "fetch_series", fetch_series)
    monkeypatch.setattr(sl, "resolve_id", lambda symbol, s: "1272600")
    monkeypatch.setattr(sys, "argv", ["x", str(tmp_path)])
    mod = _load("fetch_sector_index_closes", RESEARCH / "fetch_sector_index_closes.py")
    assert calls == []                                   # nothing runs at import
    assert mod.main(str(tmp_path)) == 1
    assert len(calls) == 1


# ── C07-024 the chart bundle's notice sits beside it ──────────────────────────────────────────────────────────────

def test_c07_024_the_chart_bundles_notice_matches_its_header():
    header = (ROOT / "static" / "lightweight-charts.standalone.production.js").read_text(encoding="utf-8")[:400]
    notice = (ROOT / "static" / "lightweight-charts.NOTICE.txt").read_text(encoding="utf-8")
    name = next(line.strip(" *") for line in header.splitlines() if "Lightweight Charts" in line)
    holder = next(line.strip(" *") for line in header.splitlines() if "Copyright" in line)
    assert name in notice and holder in notice
    assert "Apache License, Version 2.0" in notice and "https://www.tradingview.com/" in notice
