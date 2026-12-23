#!/usr/bin/env python3
"""Read NSE Indices press-release text and pull out membership changes.

NSE announces every change to a Nifty index in a press release on
niftyindices.com (https://www.niftyindices.com/press-release). This module
turns the text of those notices (the output of ``pdftotext -layout``) into the
lists of symbols included in and excluded from an index, so point-in-time
membership can be rebuilt from primary documents instead of guessed.

Only parsing lives here. It reads text and never touches the network, and it
invents nothing: a table whose serial numbers do not run 1..n is an error,
because that is what a dropped row looks like. A dropped LAST row still leaves
1..n-1, so where the sentence above the table states a count ("the following
59 companies") the table must hold that many rows (S264 C11-027). Singular and
plural are not held to a count: NSE's wording is not checked against every
notice. A sentence pdftotext wraps over two lines is read joined.
"""

from __future__ import annotations

import re
from datetime import date

MONTHS = {m: i for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July", "August",
     "September", "October", "November", "December"], start=1)}

_DATE = (r"(January|February|March|April|May|June|July|August|September|"
         r"October|November|December)\s+(\d{1,2})(?:,\s*|\s+)(\d{4})")
# NSE sometimes leaves out the space after the comma ("September 02,2026" in
# ind_prs26082026_1.pdf), which the old ",?\s+" read as no date at all.
_EFFECTIVE = re.compile(
    r"(?:effective\s+from|w\.e\.f\.?|with\s+effect\s+from)\s+" + _DATE, re.I)
_ISSUED = re.compile(r"Mumbai,\s+" + _DATE, re.I)

# A table row: serial number, company name, symbol. The name can wrap onto the
# line above, so only the serial and the trailing symbol are relied on.
_ROW = re.compile(r"^\s*(\d{1,3})\s+(.*?)\s{2,}([A-Z0-9][A-Z0-9&\-]*)\s*$")
# "16) Nifty Total Market", "g) Nifty 1000", or a bare "Nifty Total Market" line.
# Index-name tables in corporate-action notices ("  1   Nifty Next 50") have no
# bracket after the number, so they are not headings. Lettered sections (S309 L0):
# ind_prs11122026.pdf heads its replacements "a) Nifty 500 ... g) Nifty 1000", and
# with digits only every section read as absent, so the notice was recorded as
# silent on the Nifty 1000; the Aug 2023, Aug 2024 and Feb 2025 reviews letter
# theirs too (the history's own rebuild, nse_index_rebuild/, read those itself).
_HEADING = re.compile(r"^\s*(?:(?:\d{1,2}|[a-z])\)\s+)?(Nifty[^.:,]{1,70}?)\s*$")
_ACTION = re.compile(
    r"following\s+(?:(\d{1,4})\s+)?compan(?:y|ies)\s+(?:is|are)\s+being\s+(excluded|included)", re.I)
# The start of that sentence with its end on the next line ("... are being" / "excluded:").
_ACTION_START = re.compile(r"following\s+(?:\d{1,4}\s+)?compan(?:y|ies)(?:\s+(?:is|are)(?:\s+being)?)?\s*$", re.I)


class NoticeParseError(ValueError):
    """A table in a notice did not parse cleanly."""


def _to_date(m: re.Match) -> date:
    return date(int(m.group(3)), MONTHS[m.group(1).title()], int(m.group(2)))


def effective_dates(text: str) -> list[date]:
    """Every effective date a notice names, in order of appearance."""
    return [_to_date(m) for m in _EFFECTIVE.finditer(text)]


def issued_on(text: str) -> date | None:
    m = _ISSUED.search(text)
    return _to_date(m) if m else None


def sections(text: str, index_name: str) -> dict[str, list[str]]:
    """{"excluded": [symbols], "included": [symbols]} under the heading
    `index_name`, or an empty dict when the notice has no such section.

    Raises NoticeParseError if a table's serial numbers are not 1..n.
    """
    want = index_name.strip().lower()
    in_section = False
    action: str | None = None
    stated: int | None = None   # the count the sentence gives, if any
    rows: list[tuple[int, str]] = []
    out: dict[str, list[str]] = {}

    def flush() -> None:
        nonlocal action, rows
        if action and rows:
            serials = [s for s, _ in rows]
            if serials != list(range(1, len(rows) + 1)):
                raise NoticeParseError(
                    f"{index_name} / {action}: serial numbers {serials[:3]}..."
                    f"{serials[-3:]} are not 1..{len(rows)}; a row was dropped or "
                    "mis-read")
            if stated is not None and len(rows) != stated:
                raise NoticeParseError(f"{index_name} / {action}: the notice says {stated} companies, the table "
                                       f"has {len(rows)} row(s); a row was dropped or mis-read")
            out.setdefault(action, []).extend(sym for _, sym in rows)
        action, rows = None, []

    lines = text.splitlines()
    i = -1
    while i + 1 < len(lines):
        i += 1
        line = lines[i]
        a = _ACTION.search(line)
        if not a and _ACTION_START.search(line) and i + 1 < len(lines):
            # Wrapped by pdftotext: the table was read as under no action at all.
            a = _ACTION.search(f"{line.rstrip()} {lines[i + 1].strip()}")
            if a:
                i += 1
        if a and in_section:
            flush()
            action = a.group(2).lower()
            stated = int(a.group(1)) if a.group(1) else None
            continue
        h = _HEADING.match(line)
        if h and not _ROW.match(line) and "following" not in line.lower():
            flush()
            in_section = h.group(1).strip().lower() == want
            continue
        if in_section and action:
            r = _ROW.match(line)
            if r:
                rows.append((int(r.group(1)), r.group(3)))
    flush()
    return out
