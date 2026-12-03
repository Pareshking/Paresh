"""S264 C11-001: the cold start probe printed a list of 13 fact names, 7 of which nothing has written since Yahoo
was retired (2 Oct 2026), and left out facts the app does write. It now prints every fact the app recorded."""

import pytest

pytest.importorskip("playwright")

from scripts import cold_start_probe as probe  # noqa: E402


def test_every_recorded_fact_is_printed_sorted_and_the_header_ones_are_not_repeated():
    facts = {"price_source": "screener", "universe_symbols": 751, "cold_container": True,
             "cache_at_startup": {"x": 1}, "ranking_precompute": "hit"}
    lines = probe.fact_lines(facts)
    names = [line.split(":")[0].strip() for line in lines]
    assert names == ["price_source", "ranking_precompute", "universe_symbols"]


def test_a_long_value_is_cut_and_an_empty_record_says_so():
    (line,) = probe.fact_lines({"ranking_diagnostics": {"k": "v" * 500}})
    assert line.endswith("...") and len(line.split(": ", 1)[1]) == probe.FACT_WIDTH
    assert probe.fact_lines({}) == ["  (none recorded)"]
