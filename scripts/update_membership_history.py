"""Refresh point-in-time membership history from synchronized NSE CSVs.

An index whose update would remove, or add, more of it than its bound (MAX_REMOVED_SHARE) is not recorded that night
(S264 C07-037; additions S295). For that index the script
- prints a `::error::` line and records the other indices; it exits 0;
- puts back the list the last commit holds, so today's ranking reads the same list as the history;
- writes the change it held back to data/membership_refused.json, which the notice at the top of every page reads.

A person records a held-back change once it is checked against NSE's notice, by adding it to
data/reference/membership_accepted.json, under "accepted":
    {"index": "nifty_500", "added": [...], "removed": [...], "notice": "<NSE notice URL>",
     "quote": "<the notice's words>", "accepted_by": "<who, date>"}
`added` and `removed` are copied from data/membership_refused.json. The next night whose change is exactly that one
records it over the bound."""
from __future__ import annotations
import json
import math
import os
import subprocess
from pathlib import Path
import pandas as pd
from src.core import membership_history as _mh
from src.core.config import INDICES_LOCAL, RECORDED_INDICES_LOCAL
from src.core.tickers import is_tradeable_symbol
# The module's own symbol cleaning and India's date, not a second copy of each (S264 C01-021).
from src.core.membership_history import _clean as clean, india_today, load_history, save_history
from src.engine import nifty1000_backfill

ROOT = Path(__file__).resolve().parents[1]
ACCEPTED_FILE = ROOT / "data" / "reference" / "membership_accepted.json"

# The ranked lists and the recorded-only ones (Nifty 1000, S175): both are point in time from here.
RECORDED = {**INDICES_LOCAL, **RECORDED_INDICES_LOCAL}
INDEX_KEYS = {name: name.lower().replace(" ", "_") for name in RECORDED}
# Indices whose record starts before the first list we hold (owner, 21 Nov 2026: Nifty 1000 from 1 Nov).
BACKFILL = {"nifty_1000": nifty1000_backfill.reconstruct}

# Indices of a fixed size, checked every night (S196: the Nifty 1000's reconstruction held 1,002 names for ten days
# and nothing said so). NSE can hold more for a few days in a demerger (a DUMMY placeholder, then the listed
# company until it is excluded), so a different count is a warning naming the names, not a failure; the notices
# check (scripts/nifty1000_notices.py) says whether an NSE notice names each one.
SIZES = {"nifty_1000": 1000}

# The most of an index one night's update may remove (S264 C07-037). Every list download is refused below 90% of
# the file it replaces, but a list that is the wrong one, or whose symbols changed form, can be full length and still
# share few names with the record; recorded as it is, it becomes a mass exit today and a mass entry tomorrow.
# Measured on data/membership_history.json (4 Dec 2026), the most NSE has removed from each index on one date, all
# on review or launch dates named in NSE's notices:
#   nifty_50             4 of 51  (7.8%)  29 Sep 2017 (ind_prs28082017.pdf)
#   nifty_next_50       16 of 50 (32.0%)   1 Apr 2016 (ind_prs22022016_2.pdf); at most 7 (14%) on any date since
#   nifty_midcap_150    18 of 150 (12.0%) 30 Sep 2021 and 30 Sep 2024
#   nifty_smallcap_250  39 of 250 (15.6%) 31 Mar 2022 (40, 16.0%, over any 10 days)
#   nifty_microcap_250  70 of 250 (28.0%) 28 Mar 2024 (ind_prs19032024.pdf)
#   nifty_total_market  59 of 750  (7.9%) 30 Mar 2026 (ind_prs23022026.pdf)
#   nifty_500           75 of 500 (15.0%)  1 Apr 2016, the March 2016 review (recorded nightly from 8 Dec 2026, S290)
# Each bound is twice that share, rounded up to a whole 5%, and never under 20%: a few missed nights can fold a
# review and an amalgamation exclusion into one update, and a review's size varies (the Microcap 250's last five:
# 55 to 70), so the margin is wide; a list that is mostly not the record's is still refused. The Nifty 1000 has no
# history yet (first list 22 Nov 2026): it takes the floor, as the Total Market's churn at its 750th name is about
# what the 1000's is at its 1000th (an estimate, not measured). An index not named here takes the floor too.
# The Nifty 500 is the one bound set tighter than that rule (owner, 8 Dec 2026: "We should have 10% limit"): 50 of
# 500. Every review since 2016 fits (largest 33 of 500, 28 Mar 2024); a review the size of 1 Apr 2016's (75) is
# held back until a person accepts it, with a notice at the top of every page meanwhile (S295).
# The same share bounds the names one night adds (S295): a wider list served under an index's name (the Total
# Market's 750 as the Nifty 500) holds every member, removes none and would be recorded as a mass entry. Every
# change on file adds about as many as it removes (largest, the Nifty 500 on 1 Apr 2016: +76 / -75).
MAX_REMOVED_SHARE = {
    "nifty_50": 0.20,
    "nifty_next_50": 0.65,
    "nifty_midcap_150": 0.25,
    "nifty_smallcap_250": 0.35,
    "nifty_microcap_250": 0.60,
    "nifty_total_market": 0.20,
    "nifty_500": 0.10,
}
DEFAULT_MAX_REMOVED_SHARE = 0.20


def _bound(key, previous):
    """The index's bound as (share, names): the share of the members before the update, rounded up to a whole name."""
    share = MAX_REMOVED_SHARE.get(key, DEFAULT_MAX_REMOVED_SHARE)
    return share, math.ceil(share * len(previous))


def _refusal(key, previous, count, verb, share, limit):
    return (f"::error::{key}: today's list would {verb} {count} of its {len(previous)} recorded members "
            f"({count / len(previous):.1%}), more than its bound of {share:.0%} ({limit} names; MAX_REMOVED_SHARE in "
            f"scripts/update_membership_history.py). Nothing was recorded for {key} tonight; the other indices were. "
            "Compare the downloaded list in data/indices/ with NSE's notices before recording it.")


def removal_refused(key, previous, removed):
    """The `::error::` message when removing `removed` from `previous` is more than the index's bound, else None."""
    share, limit = _bound(key, previous)
    if not previous or len(removed) <= limit:
        return None
    return _refusal(key, previous, len(removed), "remove", share, limit)


def addition_refused(key, previous, added):
    """The `::error::` message when adding `added` to `previous` is more than the index's bound, else None (S295)."""
    share, limit = _bound(key, previous)
    if not previous or len(added) <= limit:
        return None
    return _refusal(key, previous, len(added), "add", share, limit)


def refused_file() -> Path:
    """data/membership_refused.json, beside the history file (a test's history in a temporary folder keeps its own)."""
    return Path(_mh.HISTORY_FILE).with_name("membership_refused.json")


def load_refused() -> dict:
    """{index key: the change held back} from data/membership_refused.json; {} when there is none or no file."""
    try:
        return json.loads(refused_file().read_text(encoding="utf-8")).get("refused", {}) or {}
    except (OSError, ValueError):
        return {}


def write_refused(held: dict) -> None:
    """Write tonight's held-back changes ({} clears the file's list). Read by src/ui/site_notice.py (S295)."""
    payload = {"about": "Index lists the nightly membership update did not record, because the change was larger "
                        "than the index's bound (scripts/update_membership_history.py, S295). Each stays here until "
                        "a night records it. Read by the notice at the top of every page.",
               "refused": held}
    refused_file().write_text(json.dumps(payload, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def accepted_change(key, added, removed):
    """The entry of data/reference/membership_accepted.json that names exactly this change for `key`, else None."""
    try:
        entries = json.loads(ACCEPTED_FILE.read_text(encoding="utf-8")).get("accepted", [])
    except (OSError, ValueError):
        return None
    for entry in entries:
        if (entry.get("index") == key and sorted(clean(entry.get("added", []))) == sorted(added)
                and sorted(clean(entry.get("removed", []))) == sorted(removed) and entry.get("notice")):
            return entry
    return None


def committed_list(path):
    """The list file as the last commit holds it (`git show HEAD:<path>`), as bytes; None when git has no copy."""
    try:
        rel = Path(os.path.abspath(path)).relative_to(ROOT).as_posix()
    except ValueError:
        return None
    try:
        out = subprocess.run(["git", "-C", str(ROOT), "show", f"HEAD:{rel}"], capture_output=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout if out.returncode == 0 and out.stdout else None


def put_back(key, path) -> bool:
    """Put back the committed list for a refused index, so today's ranking reads what the history holds (S295)."""
    text = committed_list(path)
    if text is None:
        print(f"::warning::{key}: the committed list could not be put back ({path}); today's ranking reads the "
              "downloaded list, which the history did not record.")
        return False
    Path(path).write_bytes(text)
    print(f"[MEMBERSHIP] {key}: the committed list put back ({path}); the downloaded one was not recorded.")
    return True


def size_warning(key, entry, listed, observed):
    """Print a warning when the recorded list (plus NSE's DUMMY rows, which the history never stores) is not the
    index's size. Returns the message, or None."""
    from src.engine.nifty1000_backfill import members_at
    members = members_at(entry, observed)
    dummies = sorted({str(v).strip().upper() for v in listed if not is_tradeable_symbol(v) and str(v).strip()})
    n = len(members) + len(dummies)
    if n == SIZES[key]:
        return None
    msg = (f"::warning::{key} holds {n} names on {observed} ({len(members)} listed"
           f"{', ' + str(len(dummies)) + ' placeholder(s) ' + ', '.join(dummies) if dummies else ''}), not {SIZES[key]}. "
           "Each extra or missing name needs an NSE notice that names this index (data/reference/nse/nifty1000_notices.json).")
    print(msg)
    return msg


def main():
    history = load_history()
    observed = india_today()
    changes = {}
    refused = []
    held_before = load_refused()
    held = {}
    for index_name, path in RECORDED.items():
        if not os.path.exists(path):
            continue
        frame = pd.read_csv(path)
        frame.columns = [str(c).strip() for c in frame.columns]
        sym_col = next((c for c in frame.columns if c.lower() in ("symbol", "ticker")), None)
        if not sym_col:
            continue
        current = clean(frame[sym_col].tolist())
        key = INDEX_KEYS[index_name]
        entry = history["indices"].get(key)
        if entry is None and key in BACKFILL and "nifty_total_market" in history["indices"]:
            # First sight of an index the owner wants from an earlier date: rebuilt from that
            # date by its own rule, with a note that it is a reconstruction (S175).
            history["indices"][key] = BACKFILL[key](history["indices"]["nifty_total_market"], current, observed)
            changes[key] = {"added": current, "removed": []}
            continue
        if entry is None:
            history["indices"][key] = {"baseline": {"date": observed, "symbols": current}, "changes": []}
            changes[key] = {"added": [], "removed": []}
            continue
        previous = set(clean(entry.get("baseline", {}).get("symbols", [])))
        for event in entry.get("changes", []):
            previous.update(clean(event.get("added", [])))
            previous.difference_update(clean(event.get("removed", [])))
        added = sorted(set(current) - previous)
        removed = sorted(previous - set(current))
        refusal = removal_refused(key, previous, removed) or addition_refused(key, previous, added)
        accepted = accepted_change(key, added, removed) if refusal else None
        if accepted:
            print(f"[MEMBERSHIP] {key}: +{len(added)} -{len(removed)}, more than its bound, recorded as "
                  f"data/reference/membership_accepted.json accepts it ({accepted['notice']}).")
        elif refusal:
            print(refusal)
            print("::error::To record it once NSE's notice is checked, add the change from "
                  "data/membership_refused.json to data/reference/membership_accepted.json with the notice "
                  "(how: scripts/update_membership_history.py, at the top).")
            refused.append(key)
            share, limit = _bound(key, previous)
            held[key] = {"index": index_name, "members": len(previous), "limit": limit,
                         "first_refused": held_before.get(key, {}).get("first_refused", observed),
                         "last_checked": observed, "added": added, "removed": removed}
            put_back(key, path)
            continue
        if added or removed:
            events = entry.setdefault("changes", [])
            if events and events[-1].get("date") == observed:
                events[-1]["added"] = sorted(set(events[-1].get("added", [])) | set(added))
                events[-1]["removed"] = sorted(set(events[-1].get("removed", [])) | set(removed))
            else:
                events.append({"date": observed, "added": added, "removed": removed})
        changes[key] = {"added": added, "removed": removed}
        if key in SIZES:
            size_warning(key, history["indices"][key], frame[sym_col].tolist(), observed)
    save_history(history)
    write_refused(held)
    for key, delta in changes.items():
        if delta["added"] or delta["removed"]:
            print("[MEMBERSHIP]", key, "+", len(delta["added"]), "-", len(delta["removed"]))
    if refused:
        # Exit 0 on purpose: daily_sync.yml runs this inside "Run Automated Daily Market Sync" with no `|| echo`, so a
        # non-zero exit would skip the precompute, the release, R2 and the commit of the night's other data. The
        # alert that reads a green run's annotations (scripts/alert_green_scan.py, S116) reads warnings only, so the
        # refusal is said again as one: it opens the "Scheduled workflow warning" issue.
        print(f"::warning::Membership NOT recorded tonight for {', '.join(refused)}: the update would remove more "
              "or add more than the index's bound (the ::error:: line above names the count).")
    return refused

def rebuild_nifty_1000() -> int:
    """`--rebuild-nifty-1000`: rebuild the reconstructed stretch by the rule in nifty1000_backfill (S196)."""
    history = load_history()
    entry = history["indices"].get("nifty_1000")
    if entry is None:
        print("no nifty_1000 entry to rebuild")
        return 1
    new = nifty1000_backfill.rebuild(entry, history["indices"]["nifty_total_market"])
    if new == entry:
        print("nifty_1000 entry already follows the rule")
        return 0
    history["indices"]["nifty_1000"] = new
    save_history(history)
    print("[MEMBERSHIP] nifty_1000 rebuilt:", [(c["date"], c["added"], c["removed"]) for c in new["changes"]])
    return 0


if __name__ == "__main__":
    import sys
    if "--rebuild-nifty-1000" in sys.argv[1:]:
        raise SystemExit(rebuild_nifty_1000())
    main()
