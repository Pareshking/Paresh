"""S342: the one price file came in with new price rules; the live closes, which the ranking and the record read, did not move with it.

tests/fixtures/live_price_steps_2026.csv holds every step nse_prices.adjusted_close took out of NSE's closes of 30 September 2024 to 31 December 2026 on main
at 48aafc5f, the last state before this change: the share, the first day after the step and what the closes before it are multiplied by. On that day the whole
frames were compared as well, 559 days by 1,617 shares, and every byte was the same. When the user has said yes to the new rules (part 6 of the plan) the file
is written again with them.
"""
import json
from pathlib import Path

import pandas as pd
import pytest

from src.loaders import nse_prices as npx
from src.loaders import price_rules

HELD = Path(__file__).parent / "fixtures" / "live_price_steps_2026.csv"
LAST = "2026-12-31"
WAITING = {"GENUSPOWER", "KESORAMIND", "SHANKARA", "TRIVENI"}        # what the new rules would change, and nothing else


def _steps(raw: pd.DataFrame, symbols: list[str], notes: dict, actions: pd.DataFrame) -> dict[tuple[str, str], float]:
    close, _ = npx.adjusted_close(raw, actions, symbols, notes=notes)
    out = {}
    for s in symbols:
        q = (close[s] / raw[s]).dropna() if s in close and s in raw else pd.Series(dtype=float)
        r = q.shift() / q
        out |= {(s, str(d.date())): float(v) for d, v in r[(r - 1).abs() > 1e-6].items() if str(d.date()) <= LAST}
    return out


@pytest.fixture(scope="module")
def live():
    path = npx.closes_path()
    if path is None:
        pytest.skip("NSE's closes are not on this machine (scripts/fetch_nse_closes.py brings them)")
    raw = pd.read_parquet(path)
    raw.index = pd.DatetimeIndex(raw.index)
    return raw, json.loads((npx.DIR / "notes.json").read_text(encoding="utf-8")), pd.read_parquet(npx.DIR / "actions.parquet")


def test_every_live_close_is_cut_as_it_was_on_31_december(live):
    raw, notes, actions = live
    held = pd.read_csv(HELD)
    last = min(str(raw.index[-1].date()), LAST)
    want = {(r.symbol, r.first_day): r.factor for r in held.itertuples() if r.symbol in raw and str(raw.index[0].date()) < r.first_day <= last}
    assert len(want) > 50
    now = _steps(raw, sorted({s for s, _ in want} | WAITING & set(raw)), notes, actions)
    assert now.keys() == want.keys()
    assert {k: v for k, v in now.items() if abs(v / want[k] - 1) > 2e-6} == {}


def test_the_waiting_rules_would_change_four_shares_and_no_other(live):
    """What the user is to see first, old beside new; and proof that the test above would notice them."""
    raw, notes, actions = live
    old, _ = npx.adjusted_close(raw, actions, sorted(raw), notes=notes)
    with price_rules.newest_rules():
        new, _ = npx.adjusted_close(raw, actions, sorted(raw), notes=notes)
    moved = {s for s in old if not old[s].equals(new[s])}
    assert moved <= WAITING and (str(raw.index[0].date()) > "2024-12-31" or moved == WAITING)
