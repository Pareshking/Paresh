"""The record's run_backtest settings for the research scripts, in one place (S264 C14-003; owner, 4 Dec 2026:
"Research reads the record").

The research scripts typed the record's arguments out by hand and left out every setting added after they were
written, above all `high_rule_from`: a record month signalled before 30 Nov 2026 reads its 52-week high over the
last 252 sessions, and a script that does not pass the date reads the rolling 365 days for every month, so its
"baseline = the record's rules" was not quite the record. `record_kwargs` is
`track_record.run_backtest_kwargs(TRACK_RECORD_CONFIG)` with a script's own research settings on top, so a setting
the record gains reaches every baseline without an edit here.

What stays with each call: the prices, the benchmark, the membership, the sector map, the window. What a script
varies on purpose (a gate, another top_n, a rebalancing rule) goes in as an override and stays visible there.

The Backtest page is not the record: it passes no `high_rule_from` and reads the rolling 365 days for every month,
so a script that reproduces the page (backtest_mockup_numbers.py, and the weekly reference build through
src/engine/after_tax.run's own settings) does not use this.

The scripts import it as a sibling (`from _engine_run import record_kwargs`), as they import research_common.
"""
from __future__ import annotations

import inspect
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
import src.engine.backtester as _bt  # noqa: E402
from src.engine.track_record import TRACK_RECORD_CONFIG, run_backtest_kwargs  # noqa: E402

# The four settings of a rebalancing rule. The record's are forward-dated (the six-monthly reset from the
# 30 Nov 2026 signal), so a script that compares rules over the whole run gives every rule all four (hold_rule),
# or the record's date would cut a rule tested throughout down to its last weeks.
HOLD_RULE_KEYS = ("hold_cap", "hold_cap_from", "buy_size", "weight_reset_months")


def record_kwargs(**overrides: Any) -> dict[str, Any]:
    """The record's run_backtest settings with `overrides` on top.

    An override that is not a run_backtest argument is a typing slip that the engine would never see, so it
    raises instead of being carried silently.
    """
    unknown = _not_engine_arguments(overrides)
    if unknown:
        raise TypeError(f"not run_backtest arguments: {unknown}")
    return {**run_backtest_kwargs(TRACK_RECORD_CONFIG), **overrides}


def _not_engine_arguments(names) -> list[str]:
    """The names run_backtest has no parameter for, read from the engine at the call (a stand-in that takes
    **kwargs, as in the tests, takes every name)."""
    params = inspect.signature(inspect.unwrap(_bt.run_backtest)).parameters
    if any(p.kind is inspect.Parameter.VAR_KEYWORD for p in params.values()):
        return []
    return sorted(set(names) - set(params))


def hold_rule(**keys: Any) -> dict[str, Any]:
    """A rebalancing rule that applies for the whole run: the four HOLD_RULE_KEYS, None unless given.

    `hold_rule()` is the monthly reset (every holding back to its target at each rebalance) throughout.
    """
    unknown = sorted(set(keys) - set(HOLD_RULE_KEYS))
    if unknown:
        raise TypeError(f"not rebalancing-rule settings: {unknown}")
    return {k: keys.get(k) for k in HOLD_RULE_KEYS}
