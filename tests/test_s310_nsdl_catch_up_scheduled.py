"""S310 F30 (audit 23 Dec 2026, U12-01): a reporting date whose Latest window is missed is filled by the next run.

The weekday schedule ran `nsdl_fpi.py --latest` only, and NSDL's Archive (every date) was read only on a dispatch
or a pull request. Once a later Latest run succeeded, the file ended on the newer date, read as current, and the
missed date stayed out for good (the reviewer's run: drop 21 Dec, write 22 Dec; December's FPI month-to-date fell
from 33,013 to 22,587 Cr). The schedule now runs `--catch-up --latest`: the Archive from the month of the file's
last date, then Latest.
"""

from __future__ import annotations

import importlib.util
import sys
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("nsdl_s310", ROOT / "scripts" / "nsdl_fpi.py")
nsdl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(nsdl)


class _Today(date):
    @classmethod
    def today(cls):
        return cls(2026, 12, 22)


def _row(day: str, net: float, source: str) -> dict:
    return {"date": day, "exchange_buy": net + 1.0, "exchange_sell": 1.0, "exchange_net": net, "primary_net": 0.0,
            "equity_net": net, "equity_net_usd_mn": net / 90, "source": source}


def test_the_schedule_reads_the_archive_before_latest():
    wf = yaml.safe_load((ROOT / ".github" / "workflows" / "nsdl_fpi.yml").read_text(encoding="utf-8"))
    step = next(s for s in wf["jobs"]["fetch"]["steps"] if s.get("if") == "github.event_name == 'schedule'")
    assert step["run"] == "python scripts/nsdl_fpi.py --catch-up --latest"


def test_a_date_missed_by_latest_is_filled_from_the_archive(monkeypatch, tmp_path):
    """The file ends 18 Dec; 21 Dec's Latest window was missed; tonight Latest shows 22 Dec."""
    out = tmp_path / "nsdl_fpi_daily.csv"
    header = ",".join(nsdl.FIELDS) + "\n"
    out.write_text(header + "2026-12-17,2,1,1,0,1,0.01,latest\n2026-12-18,3,1,2,0,2,0.02,latest\n", encoding="utf-8")
    archive = [_row("2026-12-17", 1.0, "archive 2026-12"), _row("2026-12-18", 2.0, "archive 2026-12"),
               _row("2026-12-21", 10426.67, "archive 2026-12"), _row("2026-12-22", -8096.97, "archive 2026-12")]
    latest = [_row("2026-12-22", -8096.97, "latest")]
    asked = []
    monkeypatch.setattr(sys, "argv", ["nsdl_fpi.py", "--catch-up", "--latest"])
    monkeypatch.setattr(nsdl, "OUT", out)
    monkeypatch.setattr(nsdl, "date", _Today)
    monkeypatch.setattr(nsdl.time, "sleep", lambda _s: None)
    monkeypatch.setattr(nsdl, "month_page", lambda s, d: asked.append(d) or "archive")
    monkeypatch.setattr(nsdl, "ask", lambda s, method, url, **kw: type("R", (), {"text": "latest"})())
    monkeypatch.setattr(nsdl, "parse_daily", lambda page, where: archive if page == "archive" else latest)
    assert nsdl.main() == 0
    assert asked == [date(2026, 12, 22)]                       # December only: the month of the file's last date
    days = [line.split(",")[0] for line in out.read_text(encoding="utf-8").splitlines()[1:]]
    assert days == ["2026-12-17", "2026-12-18", "2026-12-21", "2026-12-22"]
    assert ",10426.67," in out.read_text(encoding="utf-8")
