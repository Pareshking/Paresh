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


def _prices():
    idx = pd.DatetimeIndex(list(pd.bdate_range("2026-01-01", periods=5)), name="date")  # no freq, as NSE's closes
    middle = pd.DataFrame({"AAA": [1.0, 2.0, 3.0, 4.0, 5.0], "BBB": [2.0, 2.5, 3.0, 3.5, 4.0]},
                          index=idx).astype("float32").rename_axis(columns="symbol")
    bench = pd.Series([100.0, 101.0, 99.5, 102.25, 103.0], index=idx, name="^CRSLDX")
    return middle, bench


def test_capture_pins_the_middle_closes_and_the_benchmark(tmp_path, monkeypatch):
    # S264 C10-010: compute read NSE's closes (R2's or the release's current revision) and the benchmark live.
    middle, bench = _prices()
    monkeypatch.setattr("src.loaders.nse_prices.middle_close", lambda syms: middle[[s for s in syms if s in middle]])
    monkeypatch.setattr("src.loaders.price_loader.fetch_benchmark_history", lambda period="2y": bench)
    files = ab.capture_prices(tmp_path, ["AAA", "BBB"])
    assert files["middle_close.parquet"]["shape"] == [5, 2] and files["benchmark.parquet"]["rows"] == 5

    def live(*_a, **_k):
        raise AssertionError("a pinned capture must not read the live closes or benchmark")

    monkeypatch.setattr("src.loaders.nse_prices.middle_close", live)
    monkeypatch.setattr("src.loaders.price_loader.fetch_benchmark_history", live)
    pd.testing.assert_frame_equal(ab.pinned_middle_close(tmp_path, ["AAA", "BBB"]), middle, check_exact=True)
    pd.testing.assert_frame_equal(ab.pinned_middle_close(tmp_path, ["BBB", "ZZZ"]), middle[["BBB"]])
    pd.testing.assert_series_equal(ab.pinned_benchmark(tmp_path), bench, check_exact=True)
    # The nightly's ranking reads nse_prices.middle_close by name: inside the block it gets the pinned frame.
    from src.loaders import nse_prices
    with ab.serving_middle_close(middle):
        pd.testing.assert_frame_equal(nse_prices.middle_close(["AAA", "BBB"]), middle)
    assert nse_prices.middle_close is live


def test_no_middle_closes_at_capture_stays_none(tmp_path, monkeypatch):
    _, bench = _prices()
    monkeypatch.setattr("src.loaders.nse_prices.middle_close", lambda syms: None)
    monkeypatch.setattr("src.loaders.price_loader.fetch_benchmark_history", lambda period="2y": bench)
    ab.capture_prices(tmp_path, ["AAA"])
    assert ab.pinned_middle_close(tmp_path, ["AAA"]) is None


def test_an_older_capture_reads_todays_prices_and_says_so(tmp_path, monkeypatch, capsys):
    middle, bench = _prices()
    monkeypatch.setattr("src.loaders.nse_prices.middle_close", lambda syms: middle)
    monkeypatch.setattr("src.loaders.price_loader.fetch_benchmark_history", lambda period="2y": bench)
    assert ab.pinned_middle_close(tmp_path, ["AAA"]) is middle
    assert ab.pinned_benchmark(tmp_path) is bench
    out = capsys.readouterr().out
    assert "middle_close.parquet is not in this capture" in out and "benchmark.parquet is not in this capture" in out
