"""The corrections of 2 January 2027 and the limits they passed (S426, F109): the numbers measured that day pass, one worse
fails; breadth that could not be counted ends the run red; the steps that read the release wait until it gives the new file."""
from __future__ import annotations

from pathlib import Path

import yaml

from scripts import audit_limits as al
from scripts import build_breadth_history as bbh

ROOT = Path(__file__).resolve().parents[1]


def _limit(*path):
    return next(x for x in al.LONG_LIMITS if x.path == path)


def test_what_was_measured_on_the_corrected_file_passes_and_one_worse_does_not():
    counts = {("big_moves", "up fake"): 2, ("big_moves", "up disputed"): 1, ("breaks_by", "eod2", "ours"): 7,
              ("breaks_by", "marketlens", "ours"): 16, ("breaks_by", "source_b", "ours"): 152,
              ("breaks_by", "yahoo", "ours"): 175, ("breaks_unexplained", "tejhq"): 27}
    for path, n in counts.items():
        assert _limit(*path).bound == n, path
    for ref, share in {"yahoo": 0.8882, "eod2": 0.8659, "source_b": 0.9038}.items():
        low = _limit(f"{ref}_levels", "days_within_2pct").bound
        assert share - al.SHARE_TOLERANCE - 1e-9 <= low < share, ref


def test_the_two_steps_screener_keeps_are_named():
    assert {"SIYSIL 2026-08-21", "TRIVENI 2026-07-23"} <= al.SCREENER_LIVE_STEPS


def test_breadth_that_was_not_counted_ends_red(monkeypatch, capsys):
    monkeypatch.setattr(bbh.nse_long, "load", lambda **_k: None)
    assert bbh.main() == 1
    assert "::error::" in capsys.readouterr().out


def test_the_release_is_waited_for_before_it_is_read():
    steps = yaml.safe_load((ROOT / ".github/workflows/nse_long_prices.yml").read_text())["jobs"]["build"]["steps"]
    runs = [str(s.get("run", "")) for s in steps]
    upload = next(i for i, r in enumerate(runs) if "gh release upload data-latest $FILES" in r)
    waits = next(i for i, s in enumerate(steps) if "Wait until the release gives" in str(s.get("name", "")))
    readers = [i for i, r in enumerate(runs) if "build_daily_history.py" in r or "build_breadth_history.py" in r]
    assert upload < waits < min(readers)
    # It waits for the size of the file just made, and a release that never gives it stops nothing.
    assert 'stat -c %s "data_cache/nse_long/$name"' in runs[waits] and "seq 1 20" in runs[waits]
    assert "name=nse_long_close.parquet" in runs[waits] and "name=nse_history_close.parquet" in runs[waits]      # the one the site reads (S402)
    assert steps[waits]["continue-on-error"] is True
