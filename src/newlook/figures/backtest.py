"""The Backtest page's figures: data/backtest_page.json, made by scripts/build_backtest_page_figures.py, and no result counted here: only
the shares' names are put as the other pages write them, and the shares whose sector differs there are counted (S415).

The file hangs on no price app.py loads, so the page stands before those are read (`kept`). What the site cannot count yet is None in the
file and stands under NOT_HELD; the page says "not here yet" in its place. The purchases, the month-end lists and the companies' names are
half of the file: they travel as files of their own, which a browser keeps."""
from __future__ import annotations

import csv
import json
import os
from pathlib import Path
from typing import Any

import pandas as pd

from src.core.logger import logger
from src.newlook.lib import names, pieces, version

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
LISTED = ("reference/nse/equity_l.csv", "indices/ind_niftytotalmarket_list.csv", "reference/nse_classification.csv")      # the names and sectors of the other pages
OTHERS = ("codes", "sizes", "on_past_prices", "seconds", "left_out", *APART.values())      # for other pages


def _where() -> Path:
    """The file; BACKTEST_PAGE_FILES names a folder that holds another one (as for the engine's own files: src/engine/owntest/files.py)."""
    other = Path(os.environ.get("BACKTEST_PAGE_FILES") or "-") / FILE
    return other if other.is_file() else version.held(FILE)


def _named(whole: dict) -> dict:
    """The file with each share that is listed today named as the other pages name it. One that is gone keeps the name it had when the rules last held it."""
    now: dict[str, str] = {}
    for name, code, title in zip(LISTED, ("SYMBOL", "Symbol"), ("NAME OF COMPANY", "Company Name")):
        try:
            with version.held(name).open(encoding="utf-8-sig", newline="") as f:
                now |= {r[code].strip(): r[title].strip() for r in csv.DictReader(f, skipinitialspace=True)}
        except (OSError, KeyError, AttributeError) as bad:
            logger.warning("Backtest: %s not read, its names stay as the test has them (%s).", name, type(bad).__name__)
    told = [names.full(c, now[c]) if c in now else n for c, n in zip(whole["codes"], whole["names"], strict=True)]
    new = dict(zip(whole["names"], told))
    return {**whole, "names": told, "case": [[c[0], new.get(c[1], c[1]), *c[2:]] for c in whole["case"]]}


def sectors_elsewhere(whole: dict) -> dict | None:
    """The test puts a share that is in none of today's lists by another source than the other pages, and its limit for a sector was tested with that:
    {how many shares stand in another sector there, of how many that both know, the one bought last}. None when no sector differs."""
    from src.loaders.nse_classification import fetch_sector_map
    there, last = fetch_sector_map(), {}
    for b in sorted(whole["buys"], key=lambda b: b[1]):
        last[b[0]] = (b[12], b[1])
    both = {i: (names.sector(s), names.sector(there[whole["codes"][i]]), day) for i, (s, day) in last.items() if whole["codes"][i] in there}
    other = {i: v for i, v in both.items() if v[0] != v[1]}
    if not other:
        return None
    one = max(other, key=lambda i: (other[i][2], -i))
    return {"n": len(other), "of": len(both), "one": [whole["names"][one], *other[one][:2]]}


def older_rules_on_the_750(last: str) -> dict | None:
    """What Portfolio tells of the rules until December on the shares of the Nifty Total Market (counted on Sundays: scripts/build_rule_past.py,
    "record_rule"): their last whole year worked out before the record, and how many of 100 lists drawn by chance they beat. None while the site lacks it."""
    from src.newlook.lib import past_prices
    told = past_prices.counted("record_rule", pd.Timestamp(last)) or {}
    if not told.get("years") or told.get("all_months") is None:
        return None
    return {"n": 750, "year": [int(told["years"][-1][0]), told["years"][-1][1]], "luck": [round(told["all_months"]), told["months"][0][0]]}


def make(whole: dict, opens: bool = False) -> dict:
    """What the page's script reads, out of the whole file. `opens`: the file of opening prices can be read, so a test may deal at the next day's open."""
    from src.engine.rebalance_calendar import closes_month
    whole = _named(whole)
    about, last = whole["about"], whole["F"]["last"]
    d = {k: v for k, v in whole.items() if k not in OTHERS}
    d["about"] = {"made": about["made"][:10]}
    d["opens"] = opens
    # a month, and with December a year, is whole when its last session is in the prices
    d["whole"] = bool(closes_month(last))
    d["sec_other"] = sectors_elsewhere(whole)
    # the fall the Guide and the Dashboard tell since October 2021 is another list's: named beside this page's own
    d["guide"] = (whole.get("on_past_prices") or {}).get("fall", {}).get("pct")
    if d["R"]["old"].get("wider") is None:
        d["R"] = {**d["R"], "old": {**d["R"]["old"], "wider": older_rules_on_the_750(last)}}
    return {"as_of": last, "DATA": d, "_with": {k: pieces.table(f"backtest_{v}", whole[v]) for k, v in APART.items()}}


_LAST: dict[str, tuple] = {}


def figures(_site: Any = None) -> dict:
    from src.engine.owntest import files
    from src.newlook.lib import past_prices
    path, opens = _where(), files.opens_there()
    at = (opens, version.stamp(path), version.stamp(version.held(past_prices.WEEKLY.name)), *(version.stamp(version.held(n)) for n in LISTED))
    if _LAST.get("page", (None,))[0] != at or not pieces.there(_LAST["page"][1]):
        _LAST["page"] = (at, make(json.loads(path.read_text(encoding="utf-8")), opens))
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
