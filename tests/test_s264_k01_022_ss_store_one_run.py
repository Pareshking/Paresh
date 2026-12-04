"""S264 K01-022: the vote never reads one run's SS manifest with another run's parts.

ss_sync replaces the release's ss_* assets one at a time (`gh release upload --clobber`) while screener_sync's
vote may be downloading them. A missing asset already skips the vote with a warning; a mixed store (the new
manifest, an old part) was read as SS's voice. `ss_prices.store_mismatch` compares each part with the manifest's
`bytes_by_year`, and the vote is skipped, with a warning, when they differ.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from src.loaders import ss_prices as ss


def _store(tmp_path, years=(2025, 2026)):
    rows = [{"symbol": "AAA", "date": pd.Timestamp(f"{y}-06-02").date(), "open": 100, "high": 110, "low": 90,
             "close": 105, "volume": 1000} for y in years]
    frame = pd.DataFrame(rows)
    frame = frame.astype({c: "int64" for c in ("open", "high", "low", "close", "volume")})
    sizes = ss.write_store(frame, tmp_path)
    (tmp_path / "manifest.json").write_text(json.dumps({"bytes_by_year": {str(k): v for k, v in sizes.items()}}))
    return frame


def test_one_runs_store_passes(tmp_path):
    _store(tmp_path)
    assert ss.store_mismatch(tmp_path) == ""


def test_a_part_from_another_run_is_caught(tmp_path):
    frame = _store(tmp_path)
    m = (tmp_path / "manifest.json").read_text()
    more = pd.concat([frame, frame.assign(symbol="BBB")])
    ss.write_store(more, tmp_path)                       # the parts of a later run, the manifest of this one
    (tmp_path / "manifest.json").write_text(m)
    assert "differ from the manifest" in ss.store_mismatch(tmp_path)


def test_a_year_missing_or_extra_is_caught(tmp_path):
    _store(tmp_path)
    (tmp_path / "prices_2025.parquet").unlink()
    assert "2025" in ss.store_mismatch(tmp_path)


def test_no_manifest_is_a_mismatch_and_one_without_sizes_passes(tmp_path):
    assert ss.store_mismatch(tmp_path) == "no manifest.json"
    (tmp_path / "manifest.json").write_text("{}")
    assert ss.store_mismatch(tmp_path) == ""


def test_the_vote_checks_before_it_reads_ss():
    path = Path(__file__).resolve().parents[1] / "scripts" / "check_screener_outvotes.py"
    src = path.read_text(encoding="utf-8")
    assert src.index("store_mismatch(args.ss)") < src.index("rr.load_ss(args.ss")
