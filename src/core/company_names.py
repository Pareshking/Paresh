"""A company's name as the exchange prints it, in ordinary letters. No page's own words stand here: those are in src/newlook/lib/names.py.

Read by: src/newlook/lib/names.py (every name on the new pages) and scripts/build_owner_kinds.py (the parent companies' names, S400), a nightly script,
which may not lean on the pages.
"""
from __future__ import annotations

import re

SMALL = {"and", "of", "the", "for", "in", "&"}


def calm(name: str) -> str:
    """A name printed all in capitals in ordinary letters; words of three letters or fewer and words without a vowel stay as they
    are, they are initials ("KRN", "TVS"), and so do initials with points ("S.A.L.")."""
    if name != name.upper() or not re.search(r"[A-Z]{5}", name):
        return name
    words = name.split()
    return " ".join(w.lower() if i and w.lower() in SMALL else w if len(w) <= 3 or "." in w[:-1] or not re.search("[AEIOUY]", w)
                    else re.sub("[a-z]", lambda m: m[0].upper(), w.lower(), count=1)      # "(INDIA)" is "(India)"
                    for i, w in enumerate(words))


def without_limited(name: str) -> str:
    """The exchange's name of a listed company, without "Ltd.", with a typographic apostrophe."""
    return calm(re.sub(r",?\s+(Ltd|Limited)\.?$", "", name.strip(), flags=re.I)).replace("'", "\u2019")
