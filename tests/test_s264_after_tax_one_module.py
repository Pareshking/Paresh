"""S264 C10-018, C10-019: the Backtest page's after-tax figure reads one engine module.

The weekly reference build used to import the share-lot replay from scripts/research by
path, with the rates typed twice (constants in one script, a label string in the builder)
and the rule typed a third time. Now src/engine/after_tax.py holds them, the label is
formatted from the rates, and the rule comes from the record's config.
"""
import ast
import json
from pathlib import Path

import pandas as pd
import pytest

from src.engine import after_tax
from src.engine.track_record import TRACK_RECORD_CONFIG

ROOT = Path(__file__).resolve().parents[1]
BUILDER = ROOT / "scripts" / "build_backtest_reference.py"


def test_the_stored_label_is_the_rates_the_replay_used():
    stored = json.loads((ROOT / "data" / "backtest_reference.json").read_text())["after_tax"]["rates"]
    assert after_tax.RATES == stored
    assert (after_tax.ST_RATE, after_tax.LT_RATE, after_tax.LT_EXEMPT) == (0.208, 0.13, 125_000.0)


def test_the_replay_rule_is_the_records():
    cfg = TRACK_RECORD_CONFIG
    assert after_tax.LIVE_RULE == {"hold_cap": cfg["hold_cap"], "hold_cap_from": None,
                                   "buy_size": cfg["buy_size"],
                                   "weight_reset_months": tuple(cfg["weight_reset_months"])}


def test_the_builder_reads_no_research_script():
    tree = ast.parse(BUILDER.read_text())
    names = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    names |= {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module}
    assert not names & {"rebalance_rules_after_tax", "cost_and_index_tax"}
    assert '"research"' not in BUILDER.read_text()


def _replay(taxed=True):
    r = after_tax.Replay(pd.Timestamp("2020-01-01"), taxed=taxed, cost=0.0)
    r.live, r.cash, r.fy = True, 0.0, 2020
    return r


def test_short_term_gain_is_taxed_at_the_short_rate():
    r = _replay()
    r.gain = {"st": 100_000.0, "lt": 0.0}
    assert r._settle() == pytest.approx(0.208 * 100_000)


def test_long_term_gain_is_taxed_above_the_exemption_and_a_short_loss_offsets_it():
    r = _replay()
    r.gain = {"st": -50_000.0, "lt": 300_000.0}
    assert r._settle() == pytest.approx(0.13 * (250_000 - 125_000))
    assert r.carry == {"st": 0.0, "lt": 0.0}


def test_a_long_loss_carries_forward_and_never_offsets_short_gains():
    r = _replay()
    r.gain = {"st": 10_000.0, "lt": -40_000.0}
    assert r._settle() == pytest.approx(0.208 * 10_000)
    assert r.carry == {"st": 0.0, "lt": 40_000.0}


def test_an_index_held_over_a_year_pays_long_term_tax_once():
    bench = pd.Series([100.0, 150.0], index=pd.DatetimeIndex(["2020-01-01", "2022-01-01"]))
    v, v_tax, years = after_tax.index_after_tax(bench, "2020-01-01", "2022-01-01")
    gain = after_tax.CAPITAL * 0.5
    assert v == pytest.approx(after_tax.CAPITAL * 1.5)
    assert v_tax == pytest.approx(v - 0.13 * (gain - 125_000))
    assert years == pytest.approx(731 / 365.25)


@pytest.mark.parametrize("gap, written, warned", [(0.0, True, False), (0.3, True, True), (0.6, False, False)])
def test_the_replay_gap_warns_above_its_first_limit_and_stops_above_its_second(
        tmp_path, monkeypatch, capsys, gap, written, warned):
    import scripts.build_backtest_reference as brf
    out = tmp_path / "ref.json"
    monkeypatch.setattr(brf, "build", lambda close: {"after_tax": {"replay_gap_pts": gap}})
    monkeypatch.setattr("sys.argv", ["x", "--long", str(tmp_path / "c.parquet"), "--out", str(out)])
    pd.DataFrame({"A": [1.0]}, index=pd.DatetimeIndex(["2026-01-01"], name="date")).to_parquet(
        tmp_path / "c.parquet")
    if written:
        brf.main()
    else:
        with pytest.raises(SystemExit):
            brf.main()
    assert out.exists() is written
    assert ("::warning::" in capsys.readouterr().out) is warned
