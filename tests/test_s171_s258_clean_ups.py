"""Two small clean-ups: the quarters file holds no minus on a nought (S171 (c)); the two readers of a rights issue agree (S258)."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.engine import reconcile
from src.loaders import nse_bundle

ROOT = Path(__file__).resolve().parents[1]


def _script():
    spec = importlib.util.spec_from_file_location("screener_earnings", ROOT / "scripts" / "screener_earnings.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_a_nought_is_written_without_a_minus_and_nothing_else_changes(tmp_path):
    t = pd.DataFrame({"symbol": ["A", "B", "C"], "net_profit": [-0.0, -0.4, 7.0], "tax_pct": [np.nan, -0.0, 25.0], "members": [1, 2, 3]})
    out = _script().plain_zero(t)
    pd.testing.assert_frame_equal(out, t)                                          # -0.0 equals 0.0: no figure moves
    text = out.to_csv(index=False)
    assert "-0.0" in t.to_csv(index=False) and "-0.0," not in text and "-0.0\n" not in text and "-0.4" in text


def test_both_files_of_the_weekly_build_are_written_through_it():
    src = (ROOT / "scripts" / "screener_earnings.py").read_text(encoding="utf-8")
    assert "now = plain_zero(current_rows(quarters))" in src and "plain_zero(out).to_csv(earnings_csv" in src


def test_reconcile_reads_every_rights_issue_we_hold_as_the_shared_reader_does():
    """reconcile.parse_rights stays a reader of its own for one reason: it also reads an issue price named without a premium ("@ RS 120"), which
    classify_purpose leaves empty. On the terms both can read they must say the same."""
    texts = set(pd.read_parquet(ROOT / "data" / "nse_prices" / "actions.parquet").query("kind == 'rights'")["purpose"])
    texts |= {r["subject"] for r in json.loads((ROOT / "data" / "reference" / "nse" / "corporate_actions_recent.json").read_text(encoding="utf-8")) if "RIGHT" in r["subject"].upper()}
    read = 0
    for text in sorted(texts):
        ours, shared = reconcile.parse_rights(text), nse_bundle.classify_purpose(text)
        if ours is None:
            continue
        read += 1
        assert (ours["new"], ours["held"]) == (shared["ratio_new"], shared["ratio_held"]), text
        if ours["premium"]:
            assert ours["price"] == shared["amount"], text
    assert read >= 50
