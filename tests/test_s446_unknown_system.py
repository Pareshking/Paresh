"""S446, point 1: a key no system has is an error. It was another system, in silence: membership_for("500") answered with
Combined's companies, and the monthly freeze's dry run wrote twelve months of them under the Nifty 500's name."""
from __future__ import annotations

import ast
from pathlib import Path

import pandas as pd
import pytest

from src.engine import extra_universe as xu
from src.engine import systems
from src.loaders import extra_universe_loader as xl

ROOT = Path(systems.__file__).resolve().parents[2]
NOBODY = ["nobody", "", "NANO", "nifty_500", None]
LIST = pd.DataFrame({"Symbol": ["A", "B"], "Company Name": ["A Ltd", "B Ltd"], "Industry": ["X", "X"], "Indices": ["N50", "N50"]})


@pytest.mark.parametrize("key", NOBODY)
def test_an_unknown_key_is_an_error_wherever_a_system_is_chosen(key):
    for ask in (systems.membership_for, xl.extra_members, xl.added_list, systems.inception, systems.ledger_path,
                lambda k: xl.system_universe(k, LIST, LIST.iloc[:0]), lambda k: xl.split_symbols(k, LIST)):
        with pytest.raises((ValueError, KeyError)):
            ask(key)


def test_every_system_is_known_and_answers_as_before():
    """The four there are: each with the list the scripts chose for it by hand until now."""
    for s in xu.SYSTEMS:
        assert xu.known(s) == s
        was = pd.DataFrame(columns=["Symbol"]) if s == xu.SYSTEM_750 else xl.nifty_1000_members() if s == xu.SYSTEM_1000 else xl.members()
        pd.testing.assert_frame_equal(xl.added_list(s), was)
        pd.testing.assert_frame_equal(xl.extra_members(s).reset_index(drop=True), was)
    base = xl.nifty_1000_members().iloc[:0]
    assert xl.system_universe(xu.SYSTEM_750, base, xl.members()).equals(xl.system_universe(xu.SYSTEM_750, base, xl.added_list(xu.SYSTEM_750)))


def test_no_script_chooses_a_list_with_an_otherwise():
    """`nifty_1000_members() if system == SYSTEM_1000 else members()` gives every other key the smaller companies."""
    for name in ("precompute_systems", "update_track_record", "nse_compare"):
        tree = ast.parse((ROOT / "scripts" / f"{name}.py").read_text(encoding="utf-8"))
        calls = {n.func.attr for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}
        assert "added_list" in calls and not calls & {"members", "nifty_1000_members"}, name
