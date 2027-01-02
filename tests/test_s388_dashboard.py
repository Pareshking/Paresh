"""S388: the new Dashboard: its calendar, the version of what it reads, and what it says at which hour. The day and the hour are moved here;
no state has code of its own. (The counts are in test_s388_lib.py; the whole page on the site's own data is in scripts/headless_smoke.py.)"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pandas as pd
import pytest

from src.newlook.figures import dashboard

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "static" / "newlook" / "pages" / "dashboard"
NODE = shutil.which("node")
T = pd.Timestamp


# ── the figures' own parts ────────────────────────────────────────────────────

def test_the_calendar_is_the_sites_own():
    got = dashboard.calendar(T("2026-12-24"))
    assert got["dates"][:2] == [["2026-12-30", "2026-12-31"], ["2027-01-28", "2027-01-29"]]
    assert "2027-01-26" in dict(got["shut"]) and not any(T(d).weekday() > 4 for d, _ in got["shut"])
    assert dashboard.calendar(T("2026-12-30"))["dates"][0] == ["2026-12-30", "2026-12-31"]      # the evening of the check: its list is not bought yet
    assert dashboard.calendar(T("2026-12-31"))["dates"][0] == ["2027-01-28", "2027-01-29"]


def test_new_prices_a_new_file_or_new_code_make_the_figures_anew(monkeypatch, tmp_path):
    from src.core import disk_memo
    from src.loaders import screener_cache, shared_prices
    f = tmp_path / "prices.parquet"
    f.write_text("a")
    now = {"store": "r1", "code": "c1"}
    monkeypatch.setattr(screener_cache, "configured", lambda: (None, now["store"]))
    monkeypatch.setattr(shared_prices, "watched_files", lambda: {"prices": f})
    monkeypatch.setattr(disk_memo, "code_fingerprint", lambda *a: now["code"])
    seen = [dashboard.KEPT.version(), dashboard.KEPT.version()]
    assert seen[0] == seen[1]
    for change in (lambda: now.update(store="r2"), lambda: f.write_text("ab"), lambda: now.update(code="c2")):
        change()
        seen.append(dashboard.KEPT.version())
    assert len(set(seen)) == 4


def test_every_file_the_figures_are_kept_by_is_there():
    first_night = {"fear_bonds_cash.csv", "price_limits.json", "at_limit.csv", "share_changes.csv", "rule_on_past_prices.json", "backtest_page.json"}        # S389: written by the first night or
    # the first Sunday after the merge; the page says so until then
    first_night.add("track_record_500.json")            # S446: comes with the first freeze of the Nifty 500, in February; until then its months are counted from its curve
    assert [f for f in dashboard.FILES if not (ROOT / "data" / f).exists() and f not in first_night] == []


def listed(symbols: str, start: str, rng) -> NS:
    d = pd.bdate_range("2026-10-01", periods=50)
    eq = pd.Series(100 * np.cumprod(1 + rng), index=d)
    return NS(as_of=d[-1], book=pd.DataFrame({"Symbol": list(symbols)}), deep=pd.DataFrame({"A": 1.0}, index=d), series=NS(equity=eq),
              ledger={"months": {"2026-09": {"origin": "rebuilt"}, start[:7]: {"origin": "recorded"}}})


def test_two_lists_side_by_side():
    r = np.random.default_rng(2).normal(0, .01, 50)
    a, b = listed("ABCD", "2026-11-01", r), listed("BCDE", "2026-11-01", r * 1.1)
    assert dashboard.twins({"total_market": a, "nifty_1000": b}) == {"shared": 3, "link": 1.0, "since": "2026-10-30", "made": [0.9, 1.0]}
    assert dashboard.twins({"total_market": a}) is None


def test_the_three_sectors_shown_are_three():
    d = pd.date_range("2025-12-31", periods=4, freq="ME")
    count = pd.DataFrame([[20, 10, 5, 4], [3, 24, 6, 5], [1, 2, 9, 14], [4, 4, 4, 13]], columns=d, index=["Financial Services", "Capital Goods", "Healthcare", "Power"])
    got = dashboard.lead(list(d), count)
    assert [s["name"] for s in got["sectors"]] == ["Finance", "Capital goods", "Healthcare"] and got["leads_now"] == "Healthcare" and got["of"] == 36
    same = count.copy()
    same.loc["Financial Services"] = [20, 10, 5, 30]        # the one that led a year ago leads again: the next one is shown
    assert [s["name"] for s in dashboard.lead(list(d), same)["sectors"]] == ["Finance", "Capital goods", "Healthcare"]
    assert dashboard.lead(list(d), same)["leads_now"] == "Finance"
    assert dashboard.lead(list(d), count.iloc[:0]) is None


def test_the_months_before_the_record_stand_apart():
    """Told in the Guide since S453; the Dashboard tells the time since October 2026 alone."""
    d = pd.bdate_range("2025-12-31", "2026-10-30")
    y = NS(series=NS(equity=pd.Series(1.0, index=d)), ledger={
        "months": {"2026-01": {"strategy": .1, "benchmark": .0}, "2026-02": {"strategy": .1, "benchmark": -.1}, "2026-03": {"origin": "recorded", "strategy": .5, "benchmark": .5}},
        "rebuilds": [{"previous_values": {"2026-01": .05}}]})
    got = dashboard.rebuilt(y, pd.Series(np.linspace(100, 90, len(d)), index=d))
    assert (got["from"], got["to"], got["list_pct"], got["nifty_500_pct"]) == ("2026-01", "2026-02", 21.0, -10.0)
    assert got["first_said"] == {"to": "2026-01", "pct": 5, "now": 10}
    assert dashboard.rebuilt(NS(series=y.series, ledger={"months": {}}), pd.Series(dtype=float)) is None


# ── the page: which day it is, and what is said then ─────────────────────────

SCRIPT = (PAGE / "page.js").read_text(encoding="utf-8")
THEME = (PAGE.parents[1] / "theme.js").read_text(encoding="utf-8")


def clock(cases: list[tuple[str, str]], busy: bool = False) -> list:
    """The page's own look() for (the day of the prices, the hour of the reader, Indian time)."""
    if NODE is None:
        pytest.skip("node is not installed")
    words = THEME[:THEME.index("/* ---------- chart frame")]          # dates and numbers: the theme's, as in the frame
    head = words + "{" + SCRIPT[:SCRIPT.index("/* the words about a fall come from")]
    cal = {d: dashboard.calendar(T(d)) for d in {c[0] for c in cases}}
    body = """
const document = {}, matchMedia = () => ({matches: false}), out = [];
for (const [asOf, now] of CASES) {
  const D = {as_of: asOf, calendar: CAL[asOf], index: null, lists: {}};
  const at = Date.parse(now + ':00+05:30');
  const run = new Function('FIGURES', 'matchMedia', 'Date', 'LISTS', 'document', HEAD + "\\nreturn look('a')}");
  class Clock extends Date {constructor(...a) {super(...(a.length ? a : [at]))} static now() {return at}}
  const v = run({data: D, _busy: BUSY}, matchMedia, Clock, {a: {use: {}, line: [], month: {name: 'x'}, none: true}}, document);
  out.push([v.phase, v.late, v.wait, v.days[0]]);
}
console.log(JSON.stringify(out))"""
    js = "".join(f"const {k} = {json.dumps(v)};" for k, v in {"CASES": cases, "CAL": cal, "BUSY": busy, "HEAD": head}.items())
    done = subprocess.run([NODE, "-e", js + body], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-800:]
    return json.loads(done.stdout.strip().splitlines()[-1])


def test_which_day_it_is_for_the_page():
    """The check is on 30 December, its list is bought on the 31st; prices are due by nine the next morning (src/core/market_time.py)."""
    got = clock([("2026-12-24", "2026-12-24T23:00"), ("2026-12-29", "2026-12-30T08:00"), ("2026-12-29", "2026-12-30T18:00"),
                 ("2026-12-30", "2026-12-30T23:00"), ("2026-12-30", "2026-12-31T10:00"), ("2026-12-30", "2026-12-31T18:00"),
                 ("2026-12-31", "2026-12-31T23:00"), ("2026-12-30", "2027-01-01T10:00"), ("2026-12-24", "2026-12-27T12:00")])
    assert [g[0] for g in got] == ["between", "between", "between", "evening", "buying", "bought", "between", "late", "between"]
    assert [g[2] for g in got] == [False, False, True, False, False, False, False, False, False]       # wait: the check is over, its prices not here
    assert [g[1] for g in got] == [0, 0, 0, 0, 0, 0, 0, 1, 0]
    assert got[0][3] == "2026-12-28" and got[8][3] == "2026-12-28"          # Christmas and the weekend are no trading days


def test_prices_that_are_being_read_are_not_called_late():
    assert clock([("2026-12-30", "2027-01-04T10:00")])[0][1] == 2 and clock([("2026-12-30", "2027-01-04T10:00")], busy=True)[0][:2] == ["bought", 0]


def test_the_list_in_an_address_has_one_spelling():
    """total, nifty1000, nifty500 and small are what every page writes; older words still open the same list."""
    if NODE is None:
        pytest.skip("node is not installed")
    lists, keys = SCRIPT[SCRIPT.index("const LISTS={"):SCRIPT.index("for(const k in LISTS)")], "const KEYS=Object.keys(LISTS);"
    names = SCRIPT[SCRIPT.index("named=q=>"):].split("\n")[0].rstrip(";")
    link = next(line for line in SCRIPT.splitlines() if line.startswith("const toList="))
    asked = ["total", "nifty1000", "nifty500", "small", "total_market", "nifty_1000", "nifty_500", "smaller_companies", "tm", "n1000", "n500", "1000", "500", "nano", "x", None]
    js = f"{lists}{keys}const {names};{link}console.log(JSON.stringify([{json.dumps(asked)}.map(q=>named(q)??''),KEYS.map(k=>toList('actions',k,'moves'))]))"
    done = subprocess.run([NODE, "-e", js], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-800:]
    found, links = json.loads(done.stdout)
    four = ["total_market", "nifty_1000", "nifty_500", "smaller_companies"]
    assert found == [*four, *four, *four[:3], *four[1:], "", ""]
    assert links == ["actions#moves", "actions?list=nifty1000&sys=1000#moves", "actions?list=nifty500&sys=500#moves", "actions?list=small&sys=nano#moves"]


def test_the_page_says_nothing_of_the_drawing():
    """The drawing's switch between states, its example marks and its figures stay in the drawing."""
    html = (PAGE / "page.html").read_text(encoding="utf-8")
    assert not re.search(r"preview|example|id=\"figures\"", html, re.I)
    assert not (PAGE / "figures.json").exists() and "FIGURES.states" not in SCRIPT
    assert not re.search(r"\b(Cupid|Shreeji|Ratnaveer|Raymond|Greaves)\b", SCRIPT + html)       # no company is named by the page itself


def test_what_is_not_held_is_named_with_its_file():
    assert not dashboard.NOT_HELD and {"fear_bonds_cash.csv", "price_limits.json", "at_limit.csv", "share_changes.csv"} <= set(dashboard.FILES)
    assert SCRIPT.count("${LATER}") > 10
