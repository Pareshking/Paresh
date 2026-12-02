"""S264 C10-010: the audit baseline says it pins the inputs the ranking is built from, but `check` read the
universe live at compute time. The capture now writes inputs/universe.parquet and compute ranks that list."""

import pandas as pd

from scripts import audit_baseline as ab


def test_compute_reads_the_universe_the_capture_pinned(tmp_path, monkeypatch):
    pinned = pd.DataFrame({"Symbol": ["AAA", "BBB"], "Company Name": ["A", "B"],
                           "Industry": ["X", "Y"], "Indices": ["N50", "N50"]})
    pinned.to_parquet(tmp_path / "universe.parquet", index=False)

    def live(_names):
        raise AssertionError("a pinned capture must not read today's list")

    monkeypatch.setattr("src.loaders.indices_loader.fetch_indices_data", live)
    pd.testing.assert_frame_equal(ab.pinned_universe(tmp_path), pinned)


def test_an_older_capture_reads_todays_list_and_says_so(tmp_path, monkeypatch, capsys):
    today = pd.DataFrame({"Symbol": ["CCC"]})
    monkeypatch.setattr("src.loaders.indices_loader.fetch_indices_data", lambda _names: today)
    pd.testing.assert_frame_equal(ab.pinned_universe(tmp_path), today)
    assert "universe.parquet is not in this capture" in capsys.readouterr().out
