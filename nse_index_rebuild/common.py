"""Helpers the rebuild's scripts share, so a copy cannot drift (S264 C14-029). Imported as a sibling, as reverse2 is."""
import csv

# The rebuild's index names -> the keys of data/membership_history.json.
KEY = {"NIFTY_50": "nifty_50", "NIFTY_NEXT_50": "nifty_next_50", "NIFTY_MIDCAP_150": "nifty_midcap_150",
       "NIFTY_SMALLCAP_250": "nifty_smallcap_250", "NIFTY_MICROCAP_250": "nifty_microcap_250",
       "NIFTY_TOTAL_MARKET": "nifty_total_market", "NIFTY_500": "nifty_500"}


def aliases(path="rules/aliases.csv"):
    """The symbol changes, one row each: old_symbol, new_symbol, first_new_date."""
    with open(path) as f:
        return list(csv.DictReader(f))


def alias_map(path="rules/aliases.csv"):
    """old_symbol -> its alias row (the later row wins if an old symbol is listed twice)."""
    return {r["old_symbol"]: r for r in aliases(path)}


def kept_old(ix, al):
    """The old tickers in `al` that one index of data/membership_history.json names (baseline or any change):
    the file records these under their old name, so resolve() stops at them and the junction still matches."""
    named = set(ix["baseline"]["symbols"])
    for c in ix["changes"]:
        named |= set(c["added"]) | set(c["removed"])
    return {o for o in al if o in named}


def resolve(sym, al, keep_old=()):
    """Today's ticker for `sym`: follow old -> new through `al` (an alias_map) until the ticker has no newer
    name, comes round again, or is in `keep_old`. export_pit follows every alias (keep_old empty); the
    history's checks stop at kept_old() (S264 C14-029: three copies of this loop before)."""
    seen = set()
    while sym in al and sym not in seen and sym not in keep_old:
        seen.add(sym)
        sym = al[sym]["new_symbol"]
    return sym


def canon(sym, date, al):
    """The symbol a stock traded under on `date`, following every alias in `al` both ways."""
    ch = True
    while ch:
        ch = False
        for a in al:
            if sym == a["new_symbol"] and date < a["first_new_date"]:
                sym = a["old_symbol"]
                ch = True
            elif sym == a["old_symbol"] and date >= a["first_new_date"]:
                sym = a["new_symbol"]
                ch = True
    return sym
