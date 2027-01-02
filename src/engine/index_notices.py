"""An index's list as NSE's notices make it, over NSE's own constituent file (S309 L0).

NSE announces each change to an index in a notice and then updates the index's constituent file. For the Nifty 1000
the file has lagged: on 23 Dec 2026 niftyindices.com still served a file byte-identical to the one committed on 1 Dec,
listing HINDWAREAP and not MPIMANIPAL, which ind_prs03122026_1.pdf swapped from 11 Dec 2026 ("on account scheme of
amalgamation of Hindware Home Innovation Ltd. into Hindware Ltd."). The daily sync recorded that file as it was, so the
history, the Nifty 1000 system and the Ultra Nano list ("outside the Nifty 1000") all followed it.

The list the site reads is therefore NSE's file with every due notice applied, in the order the notices take effect.
The notices are the ledger scripts/nifty1000_notices.py keeps (data/reference/nse/nifty1000_notices.json: each one's
URL, SHA-256 and the symbols it includes and excludes). Applying a notice NSE's file already carries changes nothing,
so the step falls silent once NSE catches up.

The Nifty Total Market (the 750) follows its own ledger the same way from January 2027 (S330;
data/reference/nse/total_market_notices.json, scripts/total_market_notices.py). NSE changes that file between the
afternoon before a change takes effect and about 04:00 IST on the day, and the signal night's run falls inside.

A notice is due for the list at the close of `day` when it takes effect on or before the next NSE session: NSE's
"effective from December 31, 2026 (close of December 30, 2026)" is the list after the close of the 30th, the close
the January book is ranked on (S245), as the daily sync records the Total Market's list on the evening NSE updates it.
From a month's signal to its end the list is the next book's (`horizon`, S330): that book is ranked on the list our
record holds for the 1st (rebalance_calendar.member_day), which takes in every change recorded by the 1st's evening.
"""
from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path
from collections.abc import Callable, Iterable
from typing import Any

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
NIFTY_1000_LEDGER = ROOT / "data" / "reference" / "nse" / "nifty1000_notices.json"
TOTAL_MARKET_LEDGER = ROOT / "data" / "reference" / "nse" / "total_market_notices.json"
TOTAL_MARKET = "nifty_total_market"
NIFTY_500 = "nifty_500"
# How long after its effective day a notice still rules a list whose file NSE has already brought in line: past it NSE's
# file is the newer word. A file that never followed stays overruled, as the Nifty 1000's was for twelve days.
GRACE_DAYS = 7
# How long before a notice's issue a ticker change is still looked up, when the code it takes out is not on the list.
RENAME_LOOKBACK_DAYS = 60


def load(path: Path | str | None = None, *, parts: bool = False) -> list[dict[str, Any]]:
    """The ledger's notices that change the index, in the order they take effect ([] without a ledger). The Nifty
    1000's ledger unless `path` names another. `parts`: also those that only move a stock between the index's parts.

    A notice the reader could not vouch for ("hold") is left out: NSE's file decides, and the ledger's check says so."""
    path = NIFTY_1000_LEDGER if path is None else path
    try:
        ledger = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    said = [n for n in ledger.get("notices", [])
            if n.get("effective") and not n.get("hold")
            and ((n.get("mentions") and (n.get("included") or n.get("excluded"))) or (parts and n.get("parts")))]
    return sorted(last_word(said), key=lambda n: (n["effective"], n.get("issued", ""), n.get("notice", "")))


def last_word(notices: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """`notices` with each name on its last-issued day: NSE moved PEL's exclusion of 30 Sep 2025 forward to the 23rd by a
    second notice. A name a later notice moves the same way, issued before the earlier one took effect, leaves the
    earlier one."""
    def order(n):
        return n.get("issued", ""), n.get("notice", "")

    def left(n, later, box):
        gone = {k: {s for m in later for s in (box(m).get(k) or [])} for k in ("included", "excluded")}
        return {k: [s for s in (box(n).get(k) or []) if s not in gone[k]] for k in ("included", "excluded")}

    out = []
    for n in notices:
        later = [m for m in notices if order(m) > order(n) and m.get("issued", "") < n["effective"]]
        if later:
            n = {**n, **left(n, later, lambda m: m)}
            if n.get("parts"):
                n["parts"] = {key: left(n, later, lambda m, key=key: (m.get("parts") or {}).get(key) or {})
                              for key in n["parts"]}
        out.append(n)
    return out


def next_session(day: Any) -> date:
    """NSE's first session after `day` (src/loaders/nse_calendar.sessions: weekends and NSE's holidays skipped)."""
    from src.loaders.nse_calendar import sessions

    d = pd.Timestamp(day).date()
    after = sessions(d + timedelta(days=1), d + timedelta(days=21))
    return after[0].date() if after else d + timedelta(days=1)


def book_signal(day: Any) -> tuple[pd.Timestamp, pd.Timestamp] | None:
    """(the signal, the day whose list its book is ranked on) when `day` is a month's signal session or later in that
    month, by the rule of the January 2027 book (S245); else None."""
    from src.engine import rebalance_calendar as rc

    d = pd.Timestamp(day).normalize()
    month = d.to_period("M")
    held = rc._calendar_sessions(month)
    if not held or not rc.last_session_fill(month + 1):
        return None
    signal = rc.signal_of(month, held)
    return (signal, rc.member_day(signal)) if d >= signal else None


def horizon(day: Any) -> date:
    """The last effective day that counts for the list at the close of `day`: the next session, and from a month's
    signal on the session after the 1st, whose list the book is ranked on (S330).

    28 Jan 2027, a signal: 2 Feb. A change effective on the 2nd is in NSE's file, and so in our record, on the evening
    of the 1st, and the record ranks February's book on its list of the 1st. Left for its own evening it moved the book
    three sessions after its Actions page was shown. 27 Jan: 28 Jan, as before."""
    d = pd.Timestamp(day)
    book = book_signal(d)
    return next_session(max(d.normalize(), book[1]) if book else d)


def spent(notice: dict[str, Any], day: Any) -> bool:
    """NSE's own file has carried the notice ("in_nse_file", set by scripts/check_index_anchor.py from both hosts) and it
    took effect more than GRACE_DAYS ago: what the file says since is newer."""
    return bool(notice.get("in_nse_file")) and (
        date.fromisoformat(notice["effective"]) + timedelta(days=GRACE_DAYS) < pd.Timestamp(day).date())


def due(notices: Iterable[dict[str, Any]], day: Any) -> list[dict[str, Any]]:
    """The notices in force for the list at the close of `day`: those taking effect by its `horizon`, not yet spent."""
    last = horizon(day).isoformat()
    return [n for n in notices if n["effective"] <= last and not spent(n, day)]


def apply(symbols: Iterable[str], notices: Iterable[dict[str, Any]]) -> tuple[set[str], dict[str, dict[str, Any]]]:
    """(`symbols` with `notices` applied in order, {symbol: the notice that last moved it} for each symbol whose
    membership the notices changed against `symbols`)."""
    start = {str(s).strip().upper() for s in symbols}
    out, why = set(start), {}
    for n in notices:
        for s in n.get("excluded", []):
            out.discard(s)
            why[s] = n
        for s in n.get("included", []):
            out.add(s)
            why[s] = n
    return out, {s: why[s] for s in sorted(out ^ start)}


Changes = list[tuple[str, str, date]]       # (old code, new code, the day), NSE's list of ticker changes, oldest first


def _rows(changes: pd.DataFrame | Changes | None) -> Changes:
    if isinstance(changes, list):
        return changes
    if changes is None:
        from src.loaders.nse_identity import symbol_changes

        changes = symbol_changes()
    return [(str(r.old), str(r.new), r.date.date()) for r in changes.itertuples(index=False)]


def _later_codes(symbol: str, since: date, changes: Changes) -> list[str]:
    """The codes `symbol` has had since `since`, in order, by NSE's list of ticker changes."""
    out, seen, code, day = [], {symbol}, symbol, since
    while hit := next(((new, d) for old, new, d in changes if old == code and d >= day and new not in seen), None):
        code, day = hit
        seen.add(code)
        out.append(code)
    return out


def in_codes_of(symbols: Iterable[str], notice: dict[str, Any], changes: pd.DataFrame | Changes | None) -> dict[str, Any]:
    """`notice` with each company under the code the list `symbols` has it by: NSE can change a ticker between the notice
    and its day, and the list file can be early or late with the new one. A code no change explains stays as written."""
    held, changes = set(symbols), _rows(changes)
    issued = date.fromisoformat(notice.get("issued") or notice["effective"])
    near = issued - timedelta(days=RENAME_LOOKBACK_DAYS)

    def before(symbol):
        return [old for old, new, d in changes if new == symbol and d >= near and old != symbol]

    def out_code(s):
        for code in [s, *_later_codes(s, near, changes), *before(s)]:
            if code in held:
                return code
        return s

    def in_code(s):
        later = _later_codes(s, issued, changes)
        for code in [s, *later, *before(s)]:
            if code in held:
                return code
        return later[-1] if later else s

    return {**notice, "excluded": [out_code(s) for s in notice.get("excluded") or []],
            "included": [in_code(s) for s in notice.get("included") or []]}


def follow(symbols: Iterable[str], notices: Iterable[dict[str, Any]],
           changes: pd.DataFrame | Changes | None = None) -> tuple[set[str], dict[str, dict[str, Any]]]:
    """`apply`, each notice read in the codes the list has its companies by (`in_codes_of`)."""
    notices = list(notices)
    if not notices:
        return apply(symbols, [])
    changes = _rows(changes)
    now, read = {str(s).strip().upper() for s in symbols}, []
    for n in notices:
        n = in_codes_of(now, n, changes)
        read.append(n)
        now, _ = apply(now, [n])
    return apply(symbols, read)


def as_said_of(key: str, notices: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """`notices` as each speaks of the index `key`: its own two lists for the Total Market, its "parts" for an index that is
    a part of it; a notice that says nothing of `key` is left out."""
    boxes = [(n, n if key == TOTAL_MARKET else (n.get("parts") or {}).get(key)) for n in notices]
    return [{**n, "included": box.get("included") or [], "excluded": box.get("excluded") or []} for n, box in boxes if box]


def load_for(key: str, path: Path | str) -> list[dict[str, Any]]:
    """`load` for the index `key`: a part of the Total Market (the Nifty 500, S446) is read from the Total Market's ledger."""
    return as_said_of(key, load(path, parts=True)) if key == NIFTY_500 else load(path)


def part_lists(notices: Iterable[dict[str, Any]], changes: pd.DataFrame | None = None
               ) -> Callable[[str, set[str]], set[str]]:
    """(index key, its list) -> that list once `notices` are applied to it, from what each notice says of the indices that
    make up the Total Market ("parts"). Their own files are recorded as NSE serves them but the Nifty 500's (S446); the sum rule compares them so
    (index_rules.judge, `after`)."""
    notices = list(notices)
    changes = _rows(changes) if notices else []

    def after(key, symbols):
        mine = as_said_of(key, notices)
        return follow(symbols, mine, changes)[0] if mine else set(symbols)
    return after


def members(symbols: Iterable[str], day: Any, path: Path | str | None = None) -> set[str]:
    """NSE's list `symbols` as its due notices make it at the close of `day`."""
    return follow(symbols, due(load(path), day))[0]


def change_dates(notices: Iterable[dict[str, Any]]) -> dict[tuple[str, str], str]:
    """{(symbol, "added" or "removed"): the effective date of the latest notice that moves it that way}."""
    out: dict[tuple[str, str], str] = {}
    for n in notices:
        for how, key in (("added", "included"), ("removed", "excluded")):
            for s in n.get(key, []):
                out[(s, how)] = n["effective"]
    return out
