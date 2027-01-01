"""NSE's own size and sum rules for the index lists (S295, owner 24 Dec 2026).

A night's list is held back only when it breaks one of these, not for how many names it changes ("changes in
quantitative terms can't be defined", owner, 9 Dec 2026):

- **Size.** Each index holds NSE's fixed number of names (SIZES), and for a while up to EXTRA more: a company
  demerged out of a member is listed beside it until NSE excludes it, and a second share class (TATAMTRDVR, in the
  Nifty 500 until Aug 2024) counts as a name of its own. NSE's DUMMY placeholders are not counted (the caller's
  cleaning drops them). No list on file has ever held fewer than its size, and none more than 2 over.
- **Sum.** Nifty 50 + Next 50 + Midcap 150 + Smallcap 250 = Nifty 500; Nifty 500 + Microcap 250 = Total Market; no
  stock is in two parts. The two sides may differ only by as many names as the side holding them is over its size
  (on 27 Nov 2026 the demerged HEGRAPHITE was in the Smallcap 250 and the Total Market before the Nifty 500), and a
  company under its old symbol on one side and NSE's new one on the other is one company. Each list is compared as
  NSE's due notices make it (`after`, S330): the Total Market follows its notices while its parts' files are recorded as
  served, and on a review's night NSE may have changed some of the six files and not the others.
- **The Nifty 1000 holds the Total Market**, but for as many names as the Total Market is over 750. It has no parts,
  so only the Nifty 1000 is judged by this. Both follow NSE's notices, each its own ledger, so three gaps are not a
  wrong list: a name a due notice took out of the Nifty 1000 while the Total Market still holds it (INDIAGLYCO, 31 Dec 2026), a name that joined the Total Market only tonight, and a name the recorded Nifty 1000
  never held (NSE's notice of 11 Dec 2026 puts DHOOTTRANS in the Total Market from 31 Dec, and not in the Nifty 1000). So the
  Nifty 1000 is held back only for dropping a member of the Total Market that it held.

Which list is held back: one of the wrong size; then, where a sum does not add up, every list in that sum that
changed tonight (the sum alone cannot say which of them is wrong). A held list is judged from then on as the record
holds it. What these rules cannot see: the Nifty 50's and the Next 50's files served as each other (same parts,
same sum).

Pure: scripts/update_membership_history.py does the I/O.
"""
from __future__ import annotations

from collections.abc import Callable

SIZES = {"nifty_50": 50, "nifty_next_50": 50, "nifty_midcap_150": 150, "nifty_smallcap_250": 250,
         "nifty_microcap_250": 250, "nifty_500": 500, "nifty_total_market": 750, "nifty_1000": 1000}
EXTRA = 2   # the most any recorded list has held over its size (Total Market and Microcap 250, 4 Nov 2026)
SUMS = (("nifty_500", ("nifty_50", "nifty_next_50", "nifty_midcap_150", "nifty_smallcap_250")),
        ("nifty_total_market", ("nifty_500", "nifty_microcap_250")))
HOLDS = ("nifty_1000", "nifty_total_market")


def _latest(symbol: str, renames: dict[str, str]) -> str:
    seen = {symbol}
    while renames.get(symbol) and renames[symbol] not in seen:
        symbol = renames[symbol]
        seen.add(symbol)
    return symbol


def _apart(left: set[str], right: set[str], renames: dict[str, str]) -> tuple[list[str], list[str]]:
    """The names only in `left` and only in `right`, a renamed company cancelled from both."""
    only_left, only_right = left - right, right - left
    new_left = {_latest(s, renames) for s in only_left}
    new_right = {_latest(s, renames) for s in only_right}
    return (sorted(s for s in only_left if _latest(s, renames) not in new_right),
            sorted(s for s in only_right if _latest(s, renames) not in new_left))


def _some(names: list[str]) -> str:
    return ", ".join(names[:5]) + (f" and {len(names) - 5} more" if len(names) > 5 else "")


def _size_problem(key: str, n: int) -> str | None:
    size = SIZES.get(key)
    if size is None or size <= n <= size + EXTRA:
        return None
    return f"{n} names, not {size} (to {size + EXTRA} in a demerger)"


def _sum_problem(whole: str, parts: tuple[str, ...], lists: dict[str, set[str]],
                 renames: dict[str, str]) -> str | None:
    union = set().union(*(lists[p] for p in parts))
    twice = sum(len(lists[p]) for p in parts) - len(union)
    parts_only, whole_only = _apart(union, lists[whole], renames)
    spare_parts = sum(max(0, len(lists[p]) - SIZES[p]) for p in parts)
    spare_whole = max(0, len(lists[whole]) - SIZES[whole])
    if not twice and len(parts_only) <= spare_parts and len(whole_only) <= spare_whole:
        return None
    say = []
    if parts_only:
        say.append(f"{len(parts_only)} in the parts only ({_some(parts_only)})")
    if whole_only:
        say.append(f"{len(whole_only)} in {whole} only ({_some(whole_only)})")
    if twice:
        say.append(f"{twice} in two parts")
    return f"{' + '.join(parts)} is not {whole}: {', '.join(say)}"


def judge(current: dict[str, set[str]], previous: dict[str, set[str]], *, accepted: set[str] | frozenset = frozenset(),
          renames: dict[str, str] | None = None, left: set[str] | frozenset = frozenset(),
          after: Callable[[str, set[str]], set[str]] | None = None) -> dict[str, str]:
    """{index key: why} for the lists to hold back. `current` is tonight's lists, `previous` the members the record
    holds (an index with no list tonight is judged from the record, one with no record is not held); `accepted`
    the indices whose change a person has accepted with NSE's notice, which is never held; `left` the names whose
    latest due notice takes them out of the Nifty 1000; `after` (key, list) -> the list with NSE's due notices applied,
    which the sums compare (index_notices.part_lists)."""
    renames = renames or {}
    held: dict[str, str] = {}

    def may_hold(key):
        return (key in current and key in previous and key not in accepted and key not in held
                and current[key] != previous[key])

    for key, names in current.items():
        why = _size_problem(key, len(names))
        # Only a change can be held back: an unchanged list of an odd size is what a person accepted before.
        if why and may_hold(key):
            held[key] = why
    while True:
        lists = {**previous, **{k: v for k, v in current.items() if k not in held}}
        before = len(held)
        for whole, parts in SUMS:
            keys = (whole, *parts)
            if not all(k in lists for k in keys):
                continue
            why = _sum_problem(whole, parts, {k: after(k, lists[k]) for k in keys} if after else lists, renames)
            if why:
                held.update({k: why for k in keys if may_hold(k)})
        outer, inner = HOLDS
        if outer in lists and inner in lists and may_hold(outer):
            joined = lists[inner] - previous.get(inner, lists[inner])
            # A gap NSE's own lists hold (DHOOTTRANS from 31 Dec 2026). A company the 1000 held under its old symbol is not one.
            never, _ = _apart(lists[inner], previous[outer], renames)
            lacking, _ = _apart(lists[inner] - left - joined - set(never), lists[outer], renames)
            if len(lacking) > max(0, len(lists[inner]) - SIZES[inner]):
                held[outer] = f"{outer} lacks {len(lacking)} of {inner} ({_some(lacking)})"
        if len(held) == before:
            return held
