#!/usr/bin/env python3
"""The guards of the monthly run that makes the Backtest page's file, data/backtest_page.json (S457; .github/workflows/backtest_page.yml).

    python scripts/backtest_page_month.py due [--again]                       has a month closed that the file lacks?
    python scripts/backtest_page_month.py inputs --last 2027-01-29            is everything the count reads there, to that day?
    python scripts/backtest_page_month.py check NEW.json --last 2027-01-29 [--accept "why"]      may NEW take the file's place?

The count itself is made by hand or by the job with the two scripts named in scripts/build_backtest_page_figures.py; nothing here counts a figure.
`inputs` and `check` read the prices from the folder BACKTEST_PAGE_FILES names. A refusal ends with 1 and a sentence; the file on main then stays.

What `check` holds a new file to:
  - it is whole: every part of the old one is there, no list is shorter, nothing that had a figure is empty, and the page's own reader reads it;
  - it ends on the last session of the month asked for, with every month since the old one added and none left out;
  - its own figures agree: the years from its months, and the index's new months with data/benchmarks.csv;
  - the months before stand as they were. They may differ beyond rounding only where a price was corrected: the file says with which prices it was
    counted (`about.inputs`, one short record a share, one a year), so the next run can name the shares whose prices are others now and the first year
    this touches. A figure before that year, a change of more than YEAR_MOST or ALL_MOST, or one that comes with other lists, sectors or index closes
    is refused: a person looks, and runs the job again with a reason (`--accept`). Nothing else can be accepted.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
FILE = ROOT / "data" / "backtest_page.json"
HOLD = "nse_long_hold.json"
EARLY = ("The prices before 2010", "The traded value before 2010")        # two files no job writes: they only have to be there
RULES = (("the rule", 1), ("the rule until December 2026", 2), ("the Nifty 500", 3))           # their place in a row of `months`
SAME_MONTH, SAME_YEAR, SAME_BUY = 0.005, 0.01, 0.2        # points: the page shows one decimal; a purchase is a twentieth of the whole
YEAR_MOST, ALL_MOST = 5.0, 0.3             # a correction of 2 January 2027 moved one year by 1.7 points and all years together by 0.07 a year
MONTH_MOST = 40.0                          # no month of the rule or the index since 1999 came near it
GROWS = ("w", "years", "months", "me", "ixme", "near", "starts", "lists", "ord")
ABOUT = ("names", "codes", "buys")                    # a corrected price can take a purchase away: never more than one in fifty
STAYS = ("nine", "places", "sell", "chg", "sets", "costs", "locked", "sizes")            # as many rows as before
WEEKS = ("line", "tax", "depth", "lead", "leadb")     # several lines, each with a point a week
UNIT = 1e4
SAID = "{:%-d %B %Y}"


class No(Exception):
    """Why the run stops, as sentences."""


def say(day) -> str:
    return SAID.format(pd.Timestamp(day))


def many(names: list[str], most: int = 8) -> str:
    return ", ".join(names[:most]) + (f" and {len(names) - most} more" if len(names) > most else "")


# ── is a month closed ─────────────────────────────────────────────────────────

def closed(now=None) -> pd.Timestamp:
    """The last session of the newest month that is over: its closes have settled."""
    from src.core.market_time import ist_now, session_is_downloadable
    from src.loaders.nse_calendar import sessions
    now = now or ist_now()
    for back in range(3):
        month = pd.Period(now.date(), "M") - back
        days = sessions(month.start_time, month.end_time)
        if days and session_is_downloadable(days[-1].date(), now=now):
            return days[-1]
    raise No("No month's last session could be found in NSE's calendar.")


def due(have: str, now=None, again: bool = False) -> tuple[bool, pd.Timestamp, str]:
    """(is there anything to count, the last session to count to, in words)."""
    last = closed(now)
    if pd.Timestamp(have) < last:
        return True, last, f"The file ends on {say(have)} and {last:%B %Y} is over: its last session was {say(last)}."
    if again:
        return True, pd.Timestamp(have), f"The file ends on {say(have)}, and that month is counted again because it was asked for."
    return False, last, f"The file ends on {say(have)}, the last session of the newest month that is over. There is nothing to do."


# ── are the inputs there ──────────────────────────────────────────────────────

def _last(frame: pd.DataFrame | pd.Series) -> pd.Timestamp:
    return pd.Timestamp(pd.DatetimeIndex(frame.dropna(how="all").index if isinstance(frame, pd.DataFrame) else frame.dropna().index).max())


def ends() -> list[tuple[str, Any]]:
    """(what the count reads, how to ask for its last day); each asked on its own, so that one that cannot be read is named."""
    from src.engine.owntest import files
    from src.loaders import benchmark_store, index_total_return, nse_indices, nse_long, own_test_tables
    folder = Path(os.environ.get("BACKTEST_PAGE_FILES") or "-")
    frame = lambda name: pd.read_parquet(folder / name)
    level = lambda name: lambda: _last(nse_indices.series(nse_indices.read_compact(), name))
    fetched = lambda: pd.Timestamp(json.loads((ROOT / "data" / "indices_sync_meta.json").read_text(encoding="utf-8"))["timestamp"]).tz_localize(None).normalize()
    return [("NSE’s long price file", lambda: _last(frame(nse_long.CLOSE_FILE))), ("The traded value beside it", lambda: _last(frame(nse_long.VALUE_FILE))),
            ("The table of days at a price limit", lambda: own_test_tables.Tables.read(folder / own_test_tables.FILE).through),
            ("The closes of the Nifty 500", lambda: _last(benchmark_store.read()["nifty500"])), ("The closes of the Nifty 50", lambda: _last(benchmark_store.read()["nifty50"])),
            ("The closes of the Nifty Total Market", level("nifty_total_market")), ("The closes of the Nifty 200 Momentum 30", level("nifty200_momentum_30")),
            ("The Nifty 500 with dividends", lambda: _last(index_total_return.read()["nifty_500"])), ("The lists of members, by the day they were last asked for", fetched),
            (EARLY[0], lambda: _last(frame(files.EARLY))), (EARLY[1], lambda: _last(frame(files.EARLY_VALUE)))]


def inputs(last: pd.Timestamp) -> list[str]:
    """What each input ends on, or No with every one that is late, unreadable or thin."""
    from src.loaders import nse_long
    folder, wrong, told = Path(os.environ.get("BACKTEST_PAGE_FILES") or "-"), [], []
    if (folder / HOLD).exists():
        wrong.append("NSE’s long price file is held back since its own Saturday checks found a fault in it (nse_long_hold.json on the release).")
    for name, ask in ends():
        early = name in EARLY
        try:
            end = ask()
            if pd.isna(end):
                raise ValueError("it holds no day")
        except Exception as bad:  # noqa: BLE001  whatever is wrong with a file, it is named and the rest are looked at too
            wrong.append(f"{name}: could not be read ({type(bad).__name__}).")
            continue
        told.append(f"{name}: to {say(end)}.")
        if end < (pd.Timestamp("2009-12-31") if early else last):
            wrong.append(f"{name}: the last day is {say(end)}, before {'the end of 2009' if early else f'the month’s last session, {say(last)}'}.")
    if not wrong:
        close = pd.read_parquet(folder / nse_long.CLOSE_FILE)
        close.index = pd.DatetimeIndex(close.index)
        priced = close[:last].notna().sum(axis=1)
        usual, got = float(priced.iloc[-21:-1].median()), int(priced.loc[last]) if last in priced.index else 0
        if got < 0.9 * usual:
            wrong.append(f"NSE’s long price file has a close for {got:,} shares on {say(last)}, where {usual:,.0f} are usual.")
        told.append(f"On {say(last)} {got:,} shares have a close; {usual:,.0f} are usual.")
    if wrong:
        raise No(" ".join(wrong))
    return told


# ── with what a file was counted ──────────────────────────────────────────────

def program() -> str:
    """The code that counts, in twelve letters."""
    own = sorted((ROOT / "src" / "engine" / "owntest").glob("*.py")) + [ROOT / "scripts" / n for n in ("build_backtest_page_figures.py", "run_backtest_page_studies.py")]
    return hashlib.sha256(b"".join(p.name.encode() + p.read_bytes() for p in own)).hexdigest()[:12]


def _line(x: np.ndarray) -> list[int]:
    """Three numbers that stay when every price before a split is divided, and move when one close is another: how many closes, the whole rise, and all
    closes together against the last one, in logs."""
    x = np.log(x[np.isfinite(x) & (x > 0)])
    return [len(x), round(UNIT * (x[-1] - x[0])), round(UNIT * float((x - x[-1]).sum()))] if len(x) else [0, 0, 0]


def counted_with(p, last) -> dict:
    """What the count to `last` read, small: for each share that was ever on the list by then its closes (`_line`), its days at a price limit, its months
    on the list and its sector; for each year all those shares' moves; the index's closes; the code."""
    from src.engine.owntest import files
    from src.engine.owntest import settings as st
    last = pd.Timestamp(last)
    n = int(p.dates.searchsorted(last, side="right"))
    at, _, days = p.days(st.make({}).rules, last)
    months = p.members(at, days).sum(axis=0)
    who = np.flatnonzero(months)
    lock = np.zeros((n, len(p.cols)), bool) if p.lock is None else p.lock[:n] != 0
    sector = p.sector_map(last)
    names = sorted({sector.get(p.cols[j], "Other") for j in who})
    shares = {str(p.cols[j]): [*_line(p.px[:n, j]), int(lock[:, j].sum()), int(months[j]), names.index(sector.get(p.cols[j], "Other"))] for j in who}
    with np.errstate(divide="ignore", invalid="ignore"):
        move = np.nan_to_num(np.diff(np.log(p.ff[:n][:, who]), axis=0, prepend=np.nan))
    by = p.dates[:n].year
    years = {str(y): [round(float(np.abs(move[by == y]).sum()), 4), round(float(move[by == y].sum()), 4), int(lock[by == y][:, who].sum())] for y in np.unique(by)}
    index = {k: _line(x[:last].to_numpy("float64")) for k in ("nifty_500", "nifty_50", "nifty_total_market") if (x := files.level(k)) is not None}
    return {"to": f"{last:%Y-%m-%d}", "shares": shares, "sectors": names, "years": years, "index": index, "program": program()}


def other_inputs(old: dict, now: dict) -> dict:
    """What is not as it was, both counted to the same day: {prices, limits, lists, sectors, index: names; since: the first year whose prices or limits
    differ; renamed: shares under a new code; program: bool}."""
    a, b = old["shares"], dict(now["shares"])
    near = lambda x, y: x[0] == y[0] and abs(x[1] - y[1]) <= 3 and abs(x[2] - y[2]) <= 30
    out: dict[str, Any] = {"renamed": {}}
    for code in sorted(set(a) - set(b)):
        new = next((c for c in sorted(set(b) - set(a)) if c not in out["renamed"].values() and near(a[code], b[c]) and a[code][4] == b[c][4]), None)
        if new:
            out["renamed"][code] = new
            b[code] = b.pop(new)
    both = sorted(set(a) & set(b))
    out["prices"] = [c for c in both if not near(a[c], b[c])]
    out["limits"] = [c for c in both if a[c][3] != b[c][3]]
    out["lists"] = sorted(set(a) ^ set(b)) + [c for c in both if a[c][4] != b[c][4]]
    out["sectors"] = [c for c in both if old["sectors"][a[c][5]] != now["sectors"][b[c][5]]]
    out["index"] = sorted(k for k in {*old["index"], *now["index"]} if k not in old["index"] or k not in now["index"] or not near(old["index"][k], now["index"][k]))
    years = sorted({*old["years"], *now["years"]})
    moved = [y for y in years if y not in old["years"] or y not in now["years"] or any(abs(q - r) > 0.001 for q, r in zip(old["years"][y], now["years"][y], strict=True))]
    out["since"] = int(moved[0]) if moved else None
    out["program"] = old.get("program") != now["program"]
    return out


# ── may the new file take the place ───────────────────────────────────────────

def _lost(a: Any, b: Any, path: str = "") -> list[str]:
    """Where the old file has a figure and the new one has nothing. `whole`, the day a fall was made good, may go: another fall can be the deepest."""
    if isinstance(a, dict):
        if not isinstance(b, dict):
            return [path]
        return [x for k, v in a.items() if k not in ("seconds", "about", "whole") for x in _lost(v, b.get(k), f"{path}.{k}".strip("."))]
    return [path] if a is not None and b is None else []


def whole(old: dict, new: dict) -> None:
    gone = _lost(old, new)
    if gone:
        raise No(f"The new file is not whole: {many(gone)} had a figure and {'has' if len(gone) == 1 else 'have'} none now.")
    short = [k for k in GROWS if len(new[k]) < len(old[k])] + [k for k in ABOUT if len(new[k]) < 0.98 * len(old[k])] + [k for k in STAYS if len(new[k]) != len(old[k])]
    if short:
        raise No("The new file is shorter than the one it would replace: " + ", ".join(f"{k} has {len(new[k]):,} rows, before {len(old[k]):,}" for k in short) + ".")
    runs = {k: v["tries"] for k, v in new["luck"].items()}
    if runs != {k: v["tries"] for k, v in old["luck"].items()}:
        raise No(f"The random picks are not as many as before: {runs}.")
    if {len(new[k]) for k in ("me", "ixme", "lists")} != {len(new["months"]) + 1} or any(len(x) != len(new["w"]) for k in WEEKS for x in new[k]):
        raise No("The new file’s lines are not equally long: a part of it is cut off.")


def to_the_month(old: dict, new: dict, last: pd.Timestamp) -> None:
    from src.engine.rebalance_calendar import closes_month
    end = pd.Timestamp(new["F"]["last"])
    if end != last or pd.Timestamp(new["w"][-1]) != last or pd.Timestamp(new["about"]["prices_to"]) != last:
        raise No(f"The new file ends on {say(end)}; the month asked for ends on {say(last)}.")
    if not closes_month(end):
        raise No(f"The new file ends on {say(end)}, in the middle of a month.")
    if end < pd.Timestamp(old["F"]["last"]):
        raise No(f"The new file ends on {say(end)}, before the one it would replace ({say(old['F']['last'])}).")
    want = [str(m) for m in pd.period_range(old["months"][0][0], last, freq="M")]
    if [m[0] for m in new["months"]] != want:
        raise No(f"The new file’s months are not every month from {want[0]} to {want[-1]}.")
    begin, three = next((r[0] for r in new["lists"] if r[0].startswith(want[-37])), None), new["F"]["taxed3"]["w"]
    if [three[0], three[-1]] != [begin, f"{last:%Y-%m-%d}"]:
        raise No(f"The last three years after tax run from {say(three[0])} to {say(three[-1])}. The page draws them only from the month’s last session, {say(begin)}, to the file’s last day.")


def agrees(new: dict, old: dict) -> None:
    """The file against itself and against the index's own closes."""
    from src.engine.owntest import files
    wrong, rows = [], new["months"]
    for name, k in RULES:
        v = [m[k] for m in rows]
        far = [m[0] for m in rows if m[k] is None or not math.isfinite(m[k]) or abs(m[k]) > MONTH_MOST]
        if far:
            wrong.append(f"{name} has no believable figure in {many(far)}")
            continue
        for y in new["years"]:
            whole_year = 100 * (math.prod(1 + x / 100 for x, m in zip(v, rows, strict=True) if m[0][:4] == str(y[0])) - 1)
            if abs(whole_year - y[k + 1]) > SAME_YEAR:
                wrong.append(f"{name} has {y[k + 1]:.2f}% for {y[0]}, and its months make {whole_year:.2f}%")
    level = files.level("nifty_500")
    ends_ = level.groupby(level.index.to_period("M")).last()
    for m in rows[len(old["months"]) if len(rows) > len(old["months"]) else -1:]:
        q = pd.Period(m[0], "M")
        own = 100 * (ends_[q] / ends_[q - 1] - 1)
        if abs(own - m[3]) > SAME_YEAR:
            wrong.append(f"the Nifty 500 has {m[3]:.2f}% for {m[0]}, and its closes say {own:.2f}%")
    if wrong:
        raise No("The new file does not agree with itself or with the index: " + many(wrong, 4) + ".")


def moved(old: dict, new: dict) -> dict:
    """The closed months that are others now: {months: [(month, whose, points)], years: [(year, whose, before, now)], all: [(whose, before, now)],
    buys: how many of the purchases finished by then are not in the new file with the same days and result, of: how many there were}."""
    now = {m[0]: m for m in new["months"]}
    months = [(m[0], name, now[m[0]][k] - m[k]) for m in old["months"] for name, k in RULES if m[0] in now and abs(now[m[0]][k] - m[k]) > SAME_MONTH]
    n, years_now = {y[0]: y[1] for y in old["years"]}, {y[0]: y for y in new["years"]}
    years = [(y[0], name, y[k + 1], years_now[y[0]][k + 1]) for y in old["years"] for name, k in RULES
             if years_now[y[0]][1] == n[y[0]] and abs(years_now[y[0]][k + 1] - y[k + 1]) > SAME_YEAR]
    to = old["months"][-1][0]
    rate = lambda d, k: (lambda v: 100 * (math.prod(1 + x / 100 for x in v) ** (12 / len(v)) - 1))([m[k] for m in d["months"] if m[0] <= to])
    finished = [b for b in old["buys"] if b[2] and b[2] <= old["F"]["last"]]
    there: dict[tuple, list[float]] = {}
    for b in new["buys"]:                       # by its days and not its code: a code can change
        there.setdefault((b[1], b[2]), []).append(b[3])
    others = sum(not any(abs(b[3] - v) <= SAME_BUY for v in there.get((b[1], b[2]), [])) for b in finished)
    return {"months": months, "years": years, "all": [(name, rate(old, k), rate(new, k)) for name, k in RULES], "buys": others, "of": len(finished)}


def past(old: dict, new: dict, now: dict | None, accept: str = "") -> list[str]:
    """What the run says of the months before, or No."""
    m = moved(old, new)
    had = old["about"].get("inputs")
    than = other_inputs(had, now) if had and now else None
    told = []
    if than and than["renamed"]:
        told.append("Under a new code: " + ", ".join(f"{a} is {b}" for a, b in than["renamed"].items()) + ".")
    if than and (than["prices"] or than["limits"]):
        shares = sorted({*than["prices"], *than["limits"]})
        told.append(f"The closes or the days at a price limit before {say(old['F']['last'])} are others now for {len(shares)} {'share' if len(shares) == 1 else 'shares'}"
                    f"{f', from {than["since"]} on' if than['since'] else ''}: {many(shares, 12)}.")
    if not m["months"] and not m["years"]:
        if m["buys"]:
            raise No(f"The new file does not agree with itself: no month before moved, and of the {m['of']:,} purchases finished by then {m['buys']} have other days or another result.")
        told.append(f"Every month to {say(old['F']['last'])} is as it was ({len(old['months'])} months).")
        return told
    first = m["months"][0][0] if m["months"] else f"{m['years'][0][0]}-01"
    far = max(m["years"], key=lambda y: abs(y[3] - y[2]), default=None)
    what = f"{len({q[0] for q in m['months']})} of the {len(old['months'])} months before are others now, the first in {pd.Period(first, 'M'):%B %Y}"
    if far:
        what += f"; the year that moved most is {far[0]}, {far[1]}: {far[2]:.1f}% before, {far[3]:.1f}% now"
    what += ". " + " ".join(f"All those years together, {name}: {a:.2f}% a year before, {b:.2f}% now." for name, a, b in m["all"] if abs(b - a) > 0.005)
    if m["buys"]:
        what += f" Of the {m['of']:,} purchases finished by then {m['buys']} {'has' if m['buys'] == 1 else 'have'} other days or another result."
    told.append(what.strip())
    why = []
    if than is None:
        why.append("the file it would replace does not say with which prices it was counted, so no corrected price can be shown to be the reason")
    else:
        other = {"the lists of members": than["lists"], "the sectors": than["sectors"], "the index’s closes": than["index"]}
        why += [f"{k} of the past are others too ({many(v)})" for k, v in other.items() if v]
        if not (than["prices"] or than["limits"]):
            why.append("no price of a share on the list before was corrected" + ("; the program that counts is another" if than["program"] else ""))
        elif than["since"] is None or int(first[:4]) < than["since"]:
            why.append(f"the first price that is another is of {than['since']}, and the figures move before it" if than["since"] else
                       "what was corrected is too small to show in any year's prices")
    if far and abs(far[3] - far[2]) > YEAR_MOST:
        why.append(f"a year moved by more than {YEAR_MOST:g} points")
    if any(abs(b - a) > ALL_MOST for _, a, b in m["all"]):
        why.append(f"all years together moved by more than {ALL_MOST:g} points a year")
    if why and not accept.strip():
        raise No("The past moved. " + " ".join(told) + " It is refused because " + "; and ".join(why) + ". If this is right, start the job by hand with the reason.")
    told.append(f"Accepted by hand: {' '.join(accept.split())}" if why else "Corrected prices explain it" + (
        ", or the program that counts: it is another too." if than["program"] else "."))
    return told


def read_by_the_page(new: dict) -> None:
    from src.newlook.figures import backtest
    try:
        made = backtest.make(json.loads(json.dumps(new)))
    except Exception as bad:  # noqa: BLE001  any fault here would be the page's
        raise No(f"The page cannot read the new file ({type(bad).__name__}: {bad}).") from bad
    if made["as_of"] != new["F"]["last"] or not made["DATA"]["whole"]:
        raise No("The page reads another last day from the new file, or takes its last month for an unfinished one.")


def check(old: dict, new: dict, last: pd.Timestamp, now: dict | None, accept: str = "") -> list[str]:
    """What the run's summary says, or No. `now`: what the new count read to the old file's last day (`counted_with`)."""
    try:
        whole(old, new)
        to_the_month(old, new, last)
        agrees(new, old)
    except (KeyError, TypeError, IndexError, ValueError) as bad:
        raise No(f"The new file is not built as the one it would replace ({type(bad).__name__}: {bad}).") from bad
    told = past(old, new, now, accept)
    read_by_the_page(new)
    return told


def table(old: dict, new: dict) -> str:
    """Before and now, for the run's page."""
    one = lambda d: {"Last day": say(d["F"]["last"]), "Months": f"{len(d['months'])}", "Purchases": f"{len(d['buys']):,}",
                     **{f"{name[0].upper()}{name[1:]}, % a year since July 1999": f"{d['R'][k]['pairs'][0][0]:.2f}" for name, k in (("the rule", "jan"), ("the rule until December 2026", "old"))},
                     "The Nifty 500, % a year": f"{d['F']['ix']['a_year'][0]:.2f}", "Deepest fall of the rule, %": f"{-d['own']['sets'][0]['fall']:.1f}",
                     "Changes that pass, of all": f"{d['J']['ch']['pass']} of {d['J']['ch']['n']}", "Size, KB": f"{len(json.dumps(d, ensure_ascii=False, separators=(',', ':'))) / 1024:.0f}"}
    a, b = one(old), one(new)
    rows = [f"| {k} | {a[k]} | {b[k]} |" for k in a]
    more = [f"| {m[0]} | {m[1]:.1f} | {m[2]:.1f} | {m[3]:.1f} |" for m in new["months"][len(old["months"]):]]
    text = "| | Before | Now |\n|---|---|---|\n" + "\n".join(rows)
    return text + ("\n\n| New month, % | The rule | The rule until December 2026 | Nifty 500 |\n|---|---|---|---|\n" + "\n".join(more) if more else "")


# ── the three commands ────────────────────────────────────────────────────────

def _write(name: str, text: str) -> None:
    if os.environ.get(name):
        with open(os.environ[name], "a", encoding="utf-8") as f:
            f.write(text + "\n")


def _read(path: Path) -> dict:
    try:
        got = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as bad:
        raise No(f"{path.name} could not be read: it is missing or cut off ({type(bad).__name__}).") from bad
    if not isinstance(got, dict):
        raise No(f"{path.name} is not the page’s file.")
    return got


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="what", required=True)
    a_ = sub.add_parser("due")
    a_.add_argument("--again", action="store_true")
    b_ = sub.add_parser("inputs")
    c_ = sub.add_parser("check")
    c_.add_argument("new")
    c_.add_argument("--accept", default="")
    for q in (b_, c_):
        q.add_argument("--last", required=True)
    for q in (a_, c_):
        q.add_argument("--old", default=str(FILE))
    a = ap.parse_args(argv)
    try:
        if a.what == "due":
            yes, last, words = due(_read(Path(a.old))["F"]["last"], again=a.again)
            _write("GITHUB_OUTPUT", f"due={'yes' if yes else 'no'}\nlast={last:%Y-%m-%d}\nmonth={last:%Y-%m}")
        elif a.what == "inputs":
            words = "\n".join(inputs(pd.Timestamp(a.last)))
        else:
            from src.engine.owntest import files
            old, new = _read(Path(a.old)), _read(Path(a.new))
            words = "\n".join(check(old, new, pd.Timestamp(a.last), counted_with(files.panel(), old["F"]["last"]), a.accept))
            _write("GITHUB_STEP_SUMMARY", table(old, new) + "\n")
            if "others now" in words:
                print(f"::warning::{' '.join(words.split())}")
    except No as no:
        print(f"::error::{no} The page keeps the file it has.")
        _write("GITHUB_STEP_SUMMARY", f"**Refused.** {no} The page keeps the file it has.")
        return 1
    print(words)
    _write("GITHUB_STEP_SUMMARY", "\n".join(f"- {x}" for x in words.splitlines()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
