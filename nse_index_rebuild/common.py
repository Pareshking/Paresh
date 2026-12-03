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
