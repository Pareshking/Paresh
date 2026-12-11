"""NSDL's FPI daily trends page parses to equity rows per reporting date (S106)."""
import importlib.util
import sys
from datetime import date
from pathlib import Path

import pytest
import requests
import yaml

_spec = importlib.util.spec_from_file_location("nsdl", Path(__file__).resolve().parents[1] / "scripts" / "nsdl_fpi.py")
nsdl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(nsdl)


def _row(*cells):
    return "<tr>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>"


PAGE = "<table>" + "".join([
    _row("Reporting Date", "Debt/Equity", "Investment Route", "Gross Purchases", "Gross Sales", "Net", "US$", "FX"),
    # The 1 Oct 2026 block as NSDL's archive printed it (probe on PR #479).
    _row("01-Oct-2026", "Equity", "Stock Exchange", "17667.90", "27237.47", "(9569.57)", "(997.00)", "Rs.95.9832"),
    _row("Primary market &amp; others", "337.70", "0.01", "337.69", "35.18"),
    _row("Sub-total", "18005.60", "27237.48", "(9231.88)", "(961.82)"),
    _row("Debt-General Limit", "Stock Exchange", "310.70", "983.38", "(672.68)", "(70.08)"),
    _row("Primary market &amp; others", "192.55", "188.99", "3.56", "0.37"),
    _row("Sub-total", "503.25", "1172.37", "(669.12)", "(69.71)"),
    _row("05-Oct-2026", "Equity", "Stock Exchange", "12794.16", "22429.12", "(9634.96)", "(1003.72)", "Rs.95.9927"),
    _row("Primary market &amp; others", "353.61", "0.17", "353.44", "36.82"),
    _row("Sub-total", "13147.77", "22429.29", "(9281.52)", "(966.90)"),
]) + "</table>"


def test_equity_rows_per_reporting_date():
    rows = nsdl.parse_daily(PAGE, "archive 2026-10")
    assert [r["date"] for r in rows] == ["2026-10-01", "2026-10-05"]
    first = rows[0]
    assert first["exchange_net"] == -9569.57 and first["primary_net"] == 337.69
    assert first["equity_net"] == -9231.88 and first["equity_net_usd_mn"] == -961.82
    assert nsdl.problems(rows) == []


def test_bad_rows_are_refused():
    rows = nsdl.parse_daily(PAGE, "x")
    rows[0]["exchange_net"] = 1.0
    assert any("purchases - sales" in b for b in nsdl.problems(rows))
    assert nsdl.problems([]) == ["nothing parsed"]


def test_month_ends_stop_at_today():
    assert nsdl.month_ends("2026-09", date(2026, 11, 7)) == [date(2026, 9, 30), date(2026, 10, 31), date(2026, 11, 7)]


# ── The catch-up asks only the months the file may lack; NSDL is asked again, politely (10 Dec 2026) ────────────
# Run 48601598341: the night catch-up dispatched nsdl_fpi.yml with no inputs, the dispatch default was 2016-01,
# and NSDL reset all 132 months back to back where the file lacked one session of December.

ROOT = Path(__file__).resolve().parents[1]
HEADER = ",".join(nsdl.FIELDS) + "\n"


class _Today(date):
    @classmethod
    def today(cls):
        return cls(2026, 12, 10)


def _file(tmp_path, *days):
    p = tmp_path / "nsdl_fpi_daily.csv"
    p.write_text(HEADER + "".join(f"{d},1,1,0,0,0,0,latest\n" for d in days), encoding="utf-8")
    return p


def test_a_catch_up_starts_at_the_month_of_the_files_last_date(tmp_path):
    assert nsdl.catch_up_since(_file(tmp_path, "2026-11-28", "2026-12-09")) == "2026-12"
    assert nsdl.catch_up_since(_file(tmp_path, "2026-12-09", "2026-11-28")) == "2026-12"   # the latest, not the last line
    assert nsdl.catch_up_since(_file(tmp_path)) == "2016-01"                              # no dated row: the whole history
    assert nsdl.catch_up_since(tmp_path / "missing.csv") == "2016-01"


def _run(monkeypatch, argv, file, month_page, latest=lambda: "latest page"):
    """main() with NSDL replaced: the months asked for, the sleeps, what was written, and the exit code."""
    asked, slept, written = [], [], []
    monkeypatch.setattr(sys, "argv", ["nsdl_fpi.py", *argv])
    monkeypatch.setattr(nsdl, "OUT", file)
    monkeypatch.setattr(nsdl, "date", _Today)
    monkeypatch.setattr(nsdl.time, "sleep", slept.append)
    monkeypatch.setattr(nsdl, "month_page", lambda s, d: asked.append(d) or month_page(d))
    monkeypatch.setattr(nsdl, "ask", lambda s, method, url, **kw: type("R", (), {"text": latest()})())
    monkeypatch.setattr(nsdl, "parse_daily", lambda page, where: [] if page == "empty" else [
        {"date": "2026-12-10", "exchange_buy": 2.0, "exchange_sell": 1.0, "exchange_net": 1.0, "primary_net": 0.0,
         "equity_net": 1.0, "equity_net_usd_mn": 0.1, "source": where}])
    monkeypatch.setattr(nsdl, "write", lambda rows: written.append(rows) or len(rows))
    return asked, slept, written, nsdl.main()


def test_a_catch_up_asks_only_the_months_from_the_files_last_date(monkeypatch, tmp_path):
    asked, slept, written, code = _run(monkeypatch, ["--catch-up", "--latest"], _file(tmp_path, "2026-12-09"),
                                       lambda d: "page")
    assert code == 0 and asked == [date(2026, 12, 10)]            # one month, not 132
    assert slept == [nsdl.PAUSE] and len(written) == 1           # one pause, between the month and Latest
    asked, *_ = _run(monkeypatch, ["--catch-up"], _file(tmp_path, "2026-11-30"), lambda d: "page")
    assert asked == [date(2026, 11, 30), date(2026, 12, 10)]      # the turn of a month: two


def test_the_whole_history_is_asked_only_when_asked_for(monkeypatch, tmp_path):
    asked, *_, code = _run(monkeypatch, ["--backfill", "2016-01"], _file(tmp_path, "2026-12-09"), lambda d: "page")
    assert code == 0 and len(asked) == 132 and asked[0] == date(2016, 1, 31)
    monkeypatch.setattr(sys, "argv", ["nsdl_fpi.py", "--backfill", "2016"])
    with pytest.raises(SystemExit):                                # not a month: refused before NSDL is asked
        nsdl.main()
    monkeypatch.setattr(sys, "argv", ["nsdl_fpi.py", "--backfill", "2016-01", "--catch-up"])
    with pytest.raises(SystemExit):
        nsdl.main()


def test_a_refused_finished_month_stops_the_run_before_the_rest(monkeypatch, tmp_path, capsys):
    def month_page(d):
        raise requests.ConnectionError("Connection reset by peer")

    asked, slept, written, code = _run(monkeypatch, ["--backfill", "2026-09", "--latest"], _file(tmp_path), month_page,
                                       latest=lambda: pytest.fail("Latest is not asked once nothing can be written"))
    assert code == 1 and written == [] and asked == [date(2026, 9, 30)]
    out = capsys.readouterr().out
    assert "2026-09: ConnectionError" in out and "the 3 later month(s) not asked for" in out
    assert "nothing parsed" not in out


def test_the_current_month_refused_is_a_warning_and_the_rest_is_written(monkeypatch, tmp_path, capsys):
    def month_page(d):
        if d.month == 12:
            raise requests.ConnectionError("reset")
        return "page"

    asked, slept, written, code = _run(monkeypatch, ["--catch-up", "--latest"], _file(tmp_path, "2026-11-28"),
                                       month_page)
    assert code == 0 and len(asked) == 2 and len(written) == 1
    assert "::warning::2026-12: ConnectionError" in capsys.readouterr().out


class _Session:
    """Answers each request from `script`: an exception to raise or a status code."""

    def __init__(self, *script):
        self.script, self.calls = list(script), 0

    def request(self, method, url, **kw):
        self.calls += 1
        step = self.script.pop(0)
        if isinstance(step, Exception):
            raise step
        r = requests.Response()
        r.status_code, r._content, r.url = step, b"ok", url
        return r


def test_a_reset_or_timeout_is_asked_again_after_a_pause(monkeypatch):
    slept = []
    monkeypatch.setattr(nsdl.time, "sleep", slept.append)
    s = _Session(requests.ConnectionError("reset"), requests.ReadTimeout("slow"), 200)
    assert nsdl.ask(s, "GET", nsdl.BASE + "Latest.aspx").text == "ok"
    assert s.calls == 3 and slept == list(nsdl.RETRY_WAITS)
    slept.clear()
    s = _Session(503, 429, 200)                                     # NSDL busy, or asking us to slow down
    assert nsdl.ask(s, "GET", nsdl.BASE + "Latest.aspx").status_code == 200 and slept == list(nsdl.RETRY_WAITS)


def test_after_the_last_try_the_error_is_raised_and_a_404_is_not_retried(monkeypatch):
    slept = []
    monkeypatch.setattr(nsdl.time, "sleep", slept.append)
    s = _Session(*[requests.ConnectionError("reset")] * 3)
    with pytest.raises(requests.ConnectionError):
        nsdl.ask(s, "GET", nsdl.BASE + "Archive.aspx")
    assert s.calls == 3 and slept == list(nsdl.RETRY_WAITS)
    s = _Session(404)
    assert nsdl.ask(s, "GET", nsdl.BASE + "Archive.aspx").status_code == 404 and s.calls == 1


def test_a_dispatch_with_no_inputs_is_a_catch_up_not_the_whole_history():
    """What the night catch-up (scripts/data_catchup.py) starts: nsdl_fpi.yml with no inputs."""
    from src.core import datasets as ds

    path = ROOT / ".github" / "workflows" / "nsdl_fpi.yml"
    wf = yaml.safe_load(path.read_text(encoding="utf-8"))
    on = wf.get(True) or wf.get("on")
    assert on["workflow_dispatch"]["inputs"]["since"]["default"] == ""
    assert "since" not in dict(ds.WRITERS["nsdl_fpi.yml"].inputs)
    step = next(s for s in wf["jobs"]["fetch"]["steps"] if "--catch-up" in s.get("run", ""))
    assert "github.event.inputs.since }}" in step["env"]["IN_SINCE"] and "2016" not in step["env"]["IN_SINCE"]
    assert '--backfill "$IN_SINCE"' in step["run"] and '[ -n "$IN_SINCE" ]' in step["run"]
