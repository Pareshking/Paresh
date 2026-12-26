"""NSE's main indices: what each is, when it existed, and who was in it on a date (S331).

    python nse_index_rebuild/main_indices/indices.py                              # the register and the checks
    python nse_index_rebuild/main_indices/indices.py nifty_midcap_100 2008-06-30  # that day's members

register.csv says when each index was launched, its base date, its earlier names and where its lists come from. An index's
published level can start years before its launch (the base date): NSE worked those years out afterwards, so no list of that
time exists. members() therefore refuses a date before the launch, unless the caller asks for our reconstruction by name.

changes.csv: Midcap 100, Smallcap 100 and Nifty 200 walk back from NSE's list of 26 Dec 2026 through its notices to June
2020, then through its table of changes (reference/IndexInclExcl.xls); Nifty 50 and Next 50 cover the years before 2010.

Research only: nothing live reads this.
"""
from __future__ import annotations

import csv
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HISTORY = HERE.parents[1] / "data" / "membership_history.json"
LIVE_FROM = "2010-01-01"
# Tata Motors DVR was a second line of the same company, on top of the 200.
EXTRA_LINE = {"nifty_200": (("2016-04-01", "2020-06-26"), ("2023-09-29", "2024-08-30"))}


def register() -> dict[str, dict[str, str]]:
    with open(HERE / "register.csv", encoding="utf-8", newline="") as f:
        return {r["id"]: r for r in csv.DictReader(f)}


def size(index: str, day: str) -> int:
    return int(index.rsplit("_", 1)[1]) + any(a <= day < b for a, b in EXTRA_LINE.get(index, ()))


def timelines() -> dict[str, dict[str, dict[str, str]]]:
    """{index: {date a list took effect: {company: its NSE tickers}}}. Raises on a row or a size that does not fit."""
    rows: dict[str, dict[str, list[dict[str, str]]]] = {}
    with open(HERE / "changes.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            rows.setdefault(r["index"], {}).setdefault(r["date"], []).append(r)
    out: dict[str, dict[str, dict[str, str]]] = {}
    for index, days in rows.items():
        members: dict[str, str] = {}
        for day in sorted(days):
            for r in sorted(days[day], key=lambda r: r["action"] == "IN"):  # out first
                if (r["company"] in members) == (r["action"] == "IN"):
                    raise ValueError(f"{index} {day}: {r['action']} {r['company']} does not fit the list before it")
                if r["action"] == "IN":
                    members[r["company"]] = r["nse_tickers"]
                else:
                    del members[r["company"]]
            if len(members) != size(index, day):
                raise ValueError(f"{index} {day}: {len(members)} members, not {size(index, day)}")
            out.setdefault(index, {})[day] = dict(members)
    return out


def _pre2010():
    spec = importlib.util.spec_from_file_location("s331_pre2010", HERE.parent / "pre2010" / "build.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _live(index: str, day: str) -> dict[str, str]:
    h = json.loads(HISTORY.read_text(encoding="utf-8"))["indices"][index]
    got = set(h["baseline"]["symbols"])
    for c in h["changes"]:
        if c["date"] <= day:
            got = (got - set(c["removed"])) | set(c["added"])
    return {s: s for s in got}


def members(index: str, day: str, reconstruction: bool = False) -> dict[str, str]:
    """{company: its NSE tickers} on a day. From 2010 the live indices give today's ticker as the company."""
    reg = register()[index]
    if not reg["lists_from"] or day < reg["lists_from"]:
        raise LookupError(f"no {index} list for {day}: ours start {reg['lists_from'] or 'nowhere'}")
    if reg["ended"] and day >= reg["ended"]:
        raise LookupError(f"{index} ended on {reg['ended']}")
    if day < reg["launched"] and not reconstruction:
        raise LookupError(f"{index} was launched on {reg['launched']}: on {day} it did not exist. Pass reconstruction=True for ours")
    if index == "nifty_100":
        return members("nifty_50", day) | members("nifty_next_50", day)
    if index == "nifty_midsmallcap_400":
        big = {t for v in members("nifty_100", day, True).values() for t in v.split()}
        return {n: t for n, t in members("nifty_500", day).items() if not big & set(t.split())}
    if index in ("nifty_midcap_100", "nifty_smallcap_100", "nifty_200") or (day < LIVE_FROM and index != "nifty_500"):
        lists = timelines()[index]
        return lists[max(d for d in lists if d <= day)]
    if day < LIVE_FROM:
        pre = _pre2010()
        table = pre.names()
        return {n: table[n]["nse_tickers"] for n in pre.members_on(day, pre.timeline(pre.events()))}
    return _live(index, day)


def main(argv: list[str]) -> int:
    if len(argv) == 2:
        for n, t in sorted(members(argv[0], argv[1], reconstruction=True).items()):
            print(f"{t or '(never traded)'}\t{n}")
        return 0
    lists = timelines()
    for i, r in register().items():
        held = f"lists from {r['lists_from']}" if r["lists_from"] else "no list"
        print(f"{i:24} launched {r['launched'] or '?':10} {'ended ' + r['ended'] if r['ended'] else '':16} {held}"
              + (f", {len(lists[i])} in changes.csv, every one the right size" if i in lists else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
