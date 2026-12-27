"""The Nifty 500's members on every date from 1 Aug 1998 to the end of 2009 (S331).

    python nse_index_rebuild/pre2010/build.py            # check, print the counts by year
    python nse_index_rebuild/pre2010/build.py 2003-06-30 # the members that day, with the tickers NSE used
    python nse_index_rebuild/pre2010/build.py --read-workbook  # write changes.csv from the workbook again (needs xlrd)

Source: NSE's own table of every inclusion and exclusion (reference/IndexInclExcl.xls), kept here as changes.csv. Its Nifty 500 sheet opens with the
founding list of 1 Aug 1998, so the walk goes forward from a real start, not backwards from today's list. names.csv maps each
company name to the tickers it traded under in NSE's daily files; an empty one never traded while it was a member.

Research only: nothing live reads this. data/membership_history.json still starts on 1 Jan 2010.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORKBOOK = HERE.parent / "reference" / "IndexInclExcl.xls"
CHANGES = HERE / "changes.csv"
NAMES = HERE / "names.csv"
HISTORY = HERE.parents[1] / "data" / "membership_history.json"
START, END = "1998-08-01", "2010-01-01"
SIZE = 500
# The workbook's date against the notice of the day, where the notice is plain: "excluded w.e.f. July 21, 2006", the first
# day Rama Newsprint was suspended (IISL press release of 20 July 2006).
BY_NOTICE = {("2006-08-02", "Shree Rama Newsprint Ltd."): "2006-07-21", ("2006-08-02", "B L Kashyap & Sons Ltd."): "2006-07-21"}
# A whole day of the sheet, where the notice is as plain: 3 Sep 2000 was a Sunday. IISL's release of 20 July 2000 says "The above
# changes will come into effect on September 1, 2000", as this workbook's own Nifty 50 and Next 50 sheets do (F99).
DAY_BY_NOTICE = {"2000-09-03": "2000-09-01"}


def _clean(name: object) -> str:
    return str(name).replace("\xa0", " ").strip()


def workbook_events(path: Path = WORKBOOK) -> list[tuple[str, str, str]]:
    """(date, IN or OUT, company) before 2010, in date order. The sheet writes its dates day first."""
    import pandas as pd

    sheet = pd.read_excel(path, engine="xlrd", sheet_name="Nifty 500", header=0)
    out = []
    for _, date, name, what in sheet.itertuples(index=False):
        day = dt.datetime.strptime(str(date).strip(), "%d-%m-%Y").date().isoformat() if isinstance(date, str) \
            else pd.Timestamp(date).date().isoformat()
        day = BY_NOTICE.get((day, _clean(name)), DAY_BY_NOTICE.get(day, day))
        if day < END:
            out.append((day, "IN" if str(what).strip().startswith("Inclusion") else "OUT", _clean(name)))
    return sorted(out, key=lambda e: e[0])


def events(path: Path = CHANGES) -> list[tuple[str, str, str]]:
    with open(path, encoding="utf-8", newline="") as f:
        return [(r["date"], r["action"], r["company"]) for r in csv.DictReader(f)]


def timeline(rows: list[tuple[str, str, str]]) -> dict[str, frozenset[str]]:
    """{date a list took effect: its members}. Raises on any row that does not fit the list before it."""
    lists: dict[str, frozenset[str]] = {}
    members: set[str] = set()
    for day in sorted({r[0] for r in rows}):
        ins = [n for d, k, n in rows if d == day and k == "IN"]
        outs = [n for d, k, n in rows if d == day and k == "OUT"]
        # The founding day lists 501 names and takes one out again; every later day removes first.
        for kind, names in ((("IN", ins), ("OUT", outs)) if day == START else (("OUT", outs), ("IN", ins))):
            for n in names:
                if (n in members) == (kind == "IN"):
                    raise ValueError(f"{day}: {kind} {n} does not fit the list before it")
                (members.add if kind == "IN" else members.remove)(n)
        if len(members) != SIZE:
            raise ValueError(f"{day}: {len(members)} members, not {SIZE}")
        lists[day] = frozenset(members)
    return lists


def names(path: Path = NAMES) -> dict[str, dict[str, str]]:
    with open(path, encoding="utf-8", newline="") as f:
        return {r["name"]: r for r in csv.DictReader(f)}


def members_on(day: str, lists: dict[str, frozenset[str]]) -> frozenset[str] | None:
    """The members on a date; None before the index began or from 2010, which the live history answers for."""
    before = [d for d in lists if d <= day]
    return lists[max(before)] if before and day < END else None


def join_2010(lists: dict[str, frozenset[str]], table: dict[str, dict[str, str]]) -> tuple[set[str], set[str]]:
    """(our 1 Jan 2010 tickers the walk does not reach, tickers it reaches that are not in ours): both empty."""
    base = set(json.loads(HISTORY.read_text(encoding="utf-8"))["indices"]["nifty_500"]["baseline"]["symbols"])
    got = {table[n]["ticker_in_2010_list"] for n in lists[max(lists)]}
    return base - got, got - base


def main(argv: list[str]) -> int:
    if argv == ["--read-workbook"]:
        with open(CHANGES, "w", encoding="utf-8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([("date", "action", "company"), *workbook_events()])
        return 0
    rows, table = events(), names()
    lists = timeline(rows)
    if argv:
        for n in sorted(members_on(argv[0], lists) or ()):
            print(f"{table[n]['nse_tickers'] or '(never traded)'}\t{n}")
        return 0
    missing, extra = join_2010(lists, table)
    for year in range(1998, 2010):
        days = [d for d in lists if d[:4] == str(year)]
        print(year, len(days), "change dates,", sum(1 for d, k, _ in rows if d in days and k == "IN" and d != START), "swaps")
    print(f"{len(lists)} lists, all of {SIZE}; joins the 2010 list: {'yes' if not missing | extra else (missing, extra)}")
    return int(bool(missing | extra))


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
