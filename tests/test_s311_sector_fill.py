"""S311, audit U06-08: a slow NSE-sector fill on the signal night keeps its rows and never stops the ranking."""
from __future__ import annotations

import subprocess
from pathlib import Path

import pandas as pd
import pytest
import yaml

from scripts import nse_classification as nc

ROOT = Path(__file__).resolve().parents[1]
STEPS = yaml.safe_load((ROOT / ".github/workflows/daily_sync.yml").read_text(encoding="utf-8"))["jobs"]["sync"]["steps"]


def test_a_fill_that_runs_out_of_time_only_warns(tmp_path):
    names = [s["name"] for s in STEPS]
    step = STEPS[names.index("NSE sectors for list stocks without one")]
    assert names.index("Refresh the extra universe at month-end") < names.index(step["name"]) \
        < names.index("Precompute the Nano Cap and Combined rankings")
    assert "timeout-minutes" not in step        # GitHub fails the job on it, `||` or not
    (tmp_path / "python").write_text("#!/bin/sh\nexec sleep 30\n")
    (tmp_path / "python").chmod(0o755)
    assert "timeout 600 python " in step["run"]
    got = subprocess.run(["bash", "-e", "-c", step["run"].replace("timeout 600", "timeout 1")], text=True,
                         capture_output=True, env={"PATH": f"{tmp_path}:/usr/bin:/bin"})
    assert got.returncode == 0 and "::warning::NSE sector lookup failed" in got.stdout


def test_a_stopped_fill_keeps_the_rows_it_read(tmp_path, monkeypatch):
    def fetch(symbol, *args, **kwargs):
        if symbol == "S15":
            raise KeyboardInterrupt
        return {**dict.fromkeys(nc.COLUMNS, "x"), "Symbol": symbol}

    monkeypatch.setattr(nc, "fetch_one", fetch)
    out = tmp_path / "nse_classification.csv"
    with pytest.raises(KeyboardInterrupt):
        nc.run([f"S{i:02d}" for i in range(1, 44)], {}, nc.load(str(out)), pause=0, path=str(out), ids={})
    assert pd.read_csv(out)["Symbol"].tolist() == [f"S{i:02d}" for i in range(1, 11)]


def test_the_next_ultra_nano_list_is_asked_ahead_and_after_the_lists_own_stocks(tmp_path, monkeypatch):
    """43 of the 470 stocks due on January's list had no NSE sector on 24 Dec, and were to be asked for the first time
    on the signal night. They are asked from now on; a stock that joined a list tonight still goes first."""
    assert "--lists-missing --with-band --limit 60" in next(
        s["run"] for s in STEPS if s["name"] == "NSE sectors for list stocks without one")
    band = tmp_path / "band.csv"
    band.write_text("Symbol,Series,MarketCapCr,State,AsOf\nAAA,EQ,3000,eligible,2026-12-23\n"
                    "BBB,EQ,2500,eligible,2026-12-23\nCCC,EQ,900,tracked,2026-12-23\nLST,EQ,2100,eligible,2026-12-23\n")
    assert nc.band_eligible(str(band)) == {"AAA", "BBB", "LST"}
    assert nc.band_eligible(str(tmp_path / "none.csv")) == set()
    asked = []
    monkeypatch.setattr(nc, "band_eligible", lambda: {"AAA", "BBB", "LST"})
    monkeypatch.setattr(nc, "list_symbols", lambda: {"LST": "", "ZZZ": "New joiner", "OLD": ""})
    monkeypatch.setattr(nc, "load", lambda: pd.DataFrame([{"Symbol": s} for s in ("OLD", "BBB")], columns=nc.COLUMNS))
    monkeypatch.setattr(nc, "compare", lambda frame: {})
    monkeypatch.setattr(nc, "run", lambda todo, names, existing, pause: asked.append(todo) or (existing, 0, [], False))
    nc.main(["--lists-missing", "--with-band"])
    nc.main(["--lists-missing", "--with-band", "--limit", "2"])
    nc.main(["--lists-missing"])
    assert asked == [["LST", "ZZZ", "AAA"], ["LST", "ZZZ"], ["LST", "ZZZ"]]
