"""S193 A6 (23 Nov 2026): the Nano Cap Dashboard's "Stocks that qualify" read the 30 Oct month-end
under "Now": its prices hold no Nifty 500 stock. The nightly breadth job writes the Nifty 500 share on
the Dashboard's three dates, and every system reads it first."""
import json
from pathlib import Path

import pandas as pd

from src.ui.views import dashboard_home_view as dh

ROOT = Path(__file__).resolve().parents[1]


def _file(tmp_path, as_of, n=3):
    days = ["2026-08-20", "2026-10-19", "2026-11-20"][:n]
    p = tmp_path / "q.json"
    p.write_text(json.dumps({"as_of": as_of, "nifty500": {d: v for d, v in zip(days, (0.46, 0.15, 0.44))}}))
    return p


def test_the_saved_reading_is_used_for_its_own_session(tmp_path):
    got = dh._qualify_saved(pd.Timestamp("2026-11-20"), _file(tmp_path, "2026-11-20"))
    assert got[pd.Timestamp("2026-11-20")] == 0.44 and len(got) == 3


def test_an_older_or_partial_file_is_not_used(tmp_path):
    assert dh._qualify_saved(pd.Timestamp("2026-11-23"), _file(tmp_path, "2026-11-20")) == {}
    assert dh._qualify_saved(pd.Timestamp("2026-11-20"), _file(tmp_path, "2026-11-20", n=2)) == {}
    assert dh._qualify_saved(pd.Timestamp("2026-11-20"), tmp_path / "missing.json") == {}


def test_the_nightly_job_writes_a_file_the_dashboard_reads(tmp_path, monkeypatch):
    """write_qualified's file is read back by the Dashboard's reader, and a short reading keeps the old
    file (S264 T03-002: this grepped the script for the call)."""
    import importlib

    bbh = importlib.import_module("scripts.build_breadth_history")
    out = tmp_path / "qualified_now.json"
    monkeypatch.setattr(bbh, "QUALIFIED", out)
    close = pd.DataFrame({"A": [1.0]}, index=pd.DatetimeIndex(["2026-11-20"]))
    days = [pd.Timestamp(d) for d in ("2026-08-20", "2026-10-19", "2026-11-20")]
    monkeypatch.setattr(bbh, "qualified", lambda c, h: dict(zip(days, (0.46, 0.15, 0.44))))
    bbh.write_qualified(close, {})
    assert dh._qualify_saved(pd.Timestamp("2026-11-20"), out) == dict(zip(days, (0.46, 0.15, 0.44)))
    monkeypatch.setattr(bbh, "qualified", lambda c, h: dict(zip(days[:2], (0.5, 0.5))))
    bbh.write_qualified(close, {})                         # two of three dates: the file is kept
    assert dh._qualify_saved(pd.Timestamp("2026-11-20"), out)[days[2]] == 0.44


def test_the_nightly_job_calls_the_writer_and_commits_its_file():
    """Read from the script's syntax tree and the workflow's parsed steps, not their text: main()
    calls write_qualified(close, ...) in its own body, and the step that commits the breadth files
    adds qualified_now.json whenever it exists (absent only before its first good run, S193 A6)."""
    import ast

    import yaml

    tree = ast.parse((ROOT / "scripts" / "build_breadth_history.py").read_text(encoding="utf-8"))
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    calls = [s.value for s in main.body if isinstance(s, ast.Expr) and isinstance(s.value, ast.Call)]
    assert any(isinstance(c.func, ast.Name) and c.func.id == "write_qualified"
               and isinstance(c.args[0], ast.Name) and c.args[0].id == "close" for c in calls)
    wf = yaml.safe_load((ROOT / ".github" / "workflows" / "nse_long_prices.yml").read_text(encoding="utf-8"))
    steps = [s for job in wf["jobs"].values() for s in job.get("steps", [])]
    builds = [i for i, s in enumerate(steps) if "build_breadth_history.py" in str(s.get("run", ""))]
    commits = [i for i, s in enumerate(steps) if "git add data/breadth_history.csv" in str(s.get("run", ""))]
    assert builds and commits and builds[0] < commits[0]
    lines = [ln.strip() for ln in steps[commits[0]]["run"].splitlines()]
    assert "if [ -f data/qualified_now.json ]; then git add data/qualified_now.json; fi" in lines
