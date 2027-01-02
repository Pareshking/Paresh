"""The new pages for who reads with large letters or by ear (S464): what the audit of 2 January 2027 found hard. Each was measured in a browser first, on a phone
390 px wide with the browser's letters at 125, 150, 175 and 200%.

An em in a media query is the browser's own letter: a phone of 390 px is 24.4em wide at the usual size, 19.5em at 125% and 12.2em at 200%. The narrowest phone in
use (320 px) is 20em, so that a rule below 19.9em touches nobody whose letters have the usual size."""
from __future__ import annotations

import re

from src.newlook import pages

THEME = (pages.STATIC / "theme.css").read_text(encoding="utf-8")


def _below(css: str, em: float) -> str:
    """Every rule that holds on a screen narrower than this many letters, and only there."""
    out = []
    for m in re.finditer(r"@media \(max-width:([\d.]+)em\)\{", css):
        depth, i = 1, m.end()
        while depth:
            depth += {"{": 1, "}": -1}.get(css[i], 0)
            i += 1
        if em <= float(m[1]) <= 19.9:
            out.append(css[m.end():i - 1])
    return "\n".join(out)


# ---------- 1. the header and the names at the foot ----------
def test_close_of_stands_over_its_day_and_not_on_the_name_of_the_page():
    """At 175% it lay on the name on five pages, at 200% on eleven, by 15 to 115 px: "Dashboard" and "Close of 1 Jan" could not be read."""
    assert ".asof .slim{display:block}" in _below(THEME, 12.2)
    assert ".asof .slim" not in re.sub(r"@media \(max-width:16em\)\{[^\n]*", "", THEME.split("(S464)")[1])      # at 125% both fit in one line


def test_the_names_at_the_foot_stand_in_two_rows_with_large_letters():
    """Five names in one row ran into each other from 175% on. In two rows each keeps the height a finger needs."""
    assert ".stops{flex-wrap:wrap}.stops a{min-block-size:48px}" in _below(THEME, 19.5)
