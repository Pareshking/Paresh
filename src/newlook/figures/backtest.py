"""The Backtest page's figures: data/backtest_page.json, made by scripts/build_backtest_page_figures.py, and nothing counted here.

The file hangs on no price app.py loads, so the page stands before those are read (`kept`). What the site cannot count yet is None in the
file and stands under NOT_HELD; the page says "not here yet" in its place. The purchases, the month-end lists and the companies' names are
half of the file: they travel as files of their own, which a browser keeps."""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import pandas as pd

from src.newlook.lib import pieces, version

FILE = "backtest_page.json"
# What the page needs and the file does not hold: what it is, its size, who would write it.
NOT_HELD = {
    "J.div": "the rules with dividends, since 2010 and since 2003: every dividend of every share the lists ever named (NSE's daily packs miss most of 2011 to "
             "2018); about 1 MB; the job that writes the long price file",
    "F.fund": "an index fund on the Nifty 500 after its fee: one line of daily values since September 2019, 40 KB; no job keeps a fund's value",
    "J.vote.t5": "how far luck alone lifts the best of the 2,003 sets of rules of 24 December: those sets run in this engine, some hours once; one line in "
                 "data/backtest_page.json",
}
APART = {"BUYS": "buys", "LISTS": "lists", "NAMES": "names", "OWN": "own"}        # in files of their own
OTHERS = ("codes", "sizes", "on_past_prices", "seconds", "left_out", *APART.values())      # for other pages


def _where() -> Path:
    """The file; BACKTEST_PAGE_FILES names a folder that holds another one (as for the engine's own files: src/engine/owntest/files.py)."""
    other = Path(os.environ.get("BACKTEST_PAGE_FILES") or "-") / FILE
    return other if other.is_file() else version.held(FILE)


def older_rules_on_the_750(last: str) -> dict | None:
    """What Portfolio tells of the rules until December on the shares of the Nifty Total Market (counted on Sundays: scripts/build_rule_past.py,
    "record_rule"): their last whole year worked out before the record, and how many of 100 lists drawn by chance they beat. None while the site lacks it."""
    from src.newlook.lib import past_prices
    told = past_prices.counted("record_rule", pd.Timestamp(last)) or {}
    if not told.get("years") or told.get("all_months") is None:
        return None
    return {"n": 750, "year": [int(told["years"][-1][0]), told["years"][-1][1]], "luck": [round(told["all_months"]), told["months"][0][0]]}


def make(whole: dict) -> dict:
    """What the page's script reads, out of the whole file."""
    from src.engine.rebalance_calendar import closes_month
    about, last = whole["about"], whole["F"]["last"]
    d = {k: v for k, v in whole.items() if k not in OTHERS}
    d["about"] = {"made": about["made"][:10]}
    # a month, and with December a year, is whole when its last session is in the prices
    d["whole"] = bool(closes_month(last))
    # the fall the Guide and the Dashboard tell since October 2021 is another list's: named beside this page's own
    d["guide"] = (whole.get("on_past_prices") or {}).get("fall", {}).get("pct")
    if d["R"]["old"].get("wider") is None:
        d["R"] = {**d["R"], "old": {**d["R"]["old"], "wider": older_rules_on_the_750(last)}}
    return {"as_of": last, "DATA": d, "_with": {k: pieces.table(f"backtest_{v}", whole[v]) for k, v in APART.items()}}


_LAST: dict[str, tuple] = {}


def figures(_site: Any = None) -> dict:
    from src.newlook.lib import past_prices
    path = _where()
    at = (version.stamp(path), version.stamp(version.held(past_prices.WEEKLY.name)))
    if _LAST.get("page", (None,))[0] != at or not pieces.there(_LAST["page"][1]):
        _LAST["page"] = (at, make(json.loads(path.read_text(encoding="utf-8"))))
    return _LAST["page"][1]


def last_day() -> str:
    """The day the page's figures end: a reader's own test ends there too."""
    return figures()["as_of"]


def kept() -> tuple[dict, bool]:
    """Ready at once: whatever the day's prices are, these figures are of the test's own last day."""
    return figures(), True


def beside() -> None:
    """What stands on the page beside its figures: the way to a reader's own test and back (frame.py calls this once a run)."""
    from src.newlook import own_test
    own_test.mount()
