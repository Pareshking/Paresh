"""Refresh point-in-time membership history from synchronized NSE CSVs.

An index whose list breaks NSE's own size or sum rules (src/engine/index_rules.py; S295, owner 24 Dec 2026) is not
recorded that night. How many names a list changes does not matter. For that index the script
- says so in the log and records the other indices; it exits 0, and says it once more as one `::warning::`
  line with each index's counts, the line the green-run alert (scripts/alert_green_scan.py) puts on its issue. That
  alert reads `::error::` lines of a green run too (S430), so the log's own lines are none: one matter, one issue;
- puts back the list the last commit holds, so today's ranking reads the same list as the history;
- writes the change it held back under the history's `held_back` key, for the person who accepts it; the key is
  outside the freeze's hash (nse_index_rebuild/freeze_history.frozen_view).

A person records a held-back change once it is checked against NSE's notice, by adding it to
data/reference/membership_accepted.json, under "accepted":
    {"index": "nifty_500", "added": [...], "removed": [...], "notice": "<NSE notice URL>",
     "quote": "<the notice's words>", "accepted_by": "<who, date>"}
`added` and `removed` are copied from the history's `held_back` entry. The next night whose change is exactly that
one records it although it breaks a rule."""
from __future__ import annotations
import json
import os
import subprocess
from datetime import date, timedelta
from pathlib import Path
import pandas as pd
from src.core.config import INDICES_LOCAL, RECORDED_INDICES_LOCAL
from src.core.tickers import is_tradeable_symbol
# The module's own symbol cleaning and India's date, not a second copy of each (S264 C01-021).
from src.core.membership_history import _clean as clean, india_today, load_history, save_history
from src.engine import index_notices, index_rules, nifty1000_backfill
from src.loaders import notice_lists
from src.loaders.nse_identity import symbol_changes

ROOT = Path(__file__).resolve().parents[1]
ACCEPTED_FILE = ROOT / "data" / "reference" / "membership_accepted.json"
# Indices whose list is NSE's file with NSE's due notices applied (S309 L0, src/engine/index_notices.py): NSE's Nifty
# 1000 file still listed HINDWAREAP on 23 Dec 2026, twelve days after its own notice took it out. The Nifty Total Market
# since S330: its file changes overnight, before or after the run that ranks a signal night. Its parts (the Nifty 50, Next
# 50, Midcap 150, Smallcap 250 and Microcap 250) are recorded as NSE serves them, and the sum rule compares them with their
# own due notices applied (index_notices.part_lists). The Nifty 500 follows its notices too since S446: it is a system of
# its own, and its book needs one list whether NSE changes its file before our run or after it.
NOTICES = {"nifty_1000": index_notices.NIFTY_1000_LEDGER,
           index_notices.TOTAL_MARKET: index_notices.TOTAL_MARKET_LEDGER,
           index_notices.NIFTY_500: index_notices.TOTAL_MARKET_LEDGER}
# Of those, the ones whose late change is dated by its notice. The Total Market's two timelines (S310 F18) are dated by the
# night each is written, and a notice date in one of them alone would set them apart.
DATED_BY_NOTICE = ("nifty_1000",)
TOTAL_MARKET_FILE = notice_lists.TOTAL_MARKET_FILE
EQUITY_LIST = notice_lists.EQUITY_LIST
CLASSIFICATION = notice_lists.CLASSIFICATION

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


def list_row(symbol, columns):
    """A row of an NSE list file for a stock a notice adds and NSE's file lacks (notice_lists.list_row), from the Total
    Market file, tonight's other lists, NSE's equity list and the classification file."""
    lists = (TOTAL_MARKET_FILE, *(p for p in RECORDED.values() if p != TOTAL_MARKET_FILE))
    return notice_lists.list_row(symbol, columns, lists, EQUITY_LIST, CLASSIFICATION)


def with_notices(key, path, observed, ledger):
    """Write NSE's list at `path` back with the index's due notices applied (src/engine/index_notices.py), so the
    history, tonight's ranking and every reader of the file follow NSE's notices; NSE's own rows are kept as served.
    Returns {symbol: the notice that moved it} for each name the notices changed against NSE's file."""
    raw = Path(path).read_bytes().decode("utf-8-sig")       # as served: NSE ends its lines with \r\n
    text, changed, gone = notice_lists.with_notices(
        raw, index_notices.due(index_notices.load_for(key, ledger), observed), list_row)
    if not changed:
        return {}
    tmp = Path(str(path) + ".tmp")
    tmp.write_bytes(text.encode("utf-8"))
    os.replace(tmp, path)
    for s, n in changed.items():
        print(f"[MEMBERSHIP] {key}: NSE's list {'still holds' if s in gone else 'does not hold'} {s}; "
              f"{n['notice']} {'excludes' if s in gone else 'includes'} it from {n['effective']}, so the list and "
              "the history follow the notice")
    late = sorted({n["notice"] for n in changed.values()
                   if date.fromisoformat(n["effective"]) + timedelta(days=index_notices.GRACE_DAYS)
                   < date.fromisoformat(observed)})
    if late and ledger == NOTICES.get(index_notices.TOTAL_MARKET):
        print(f"::warning::{key}: NSE's file still does not carry {', '.join(late)}, more than "
              f"{index_notices.GRACE_DAYS} days after it took effect. The list follows the notice; read it again, and "
              "NSE's later notices for these companies.")
    return changed


def after_the_signal(key, observed, added, removed) -> str | None:
    """The warning for a change recorded between a month's signal and the day whose list that book is ranked on: its
    Actions page was shown on the list without it (S330). None outside those days."""
    day = date.fromisoformat(observed)
    for d in (day, day - timedelta(days=1)):        # the 1st is the book's day, and its own month's signal is far off
        book = index_notices.book_signal(d)
        if book and book[0].date() < day <= book[1].date():
            return (f"::warning::{key}: +{', '.join(added) or 'none'} -{', '.join(removed) or 'none'} recorded on "
                    f"{observed}, after the signal of {book[0]:%d %b %Y}. The book for {book[1]:%B %Y} is ranked on the "
                    f"list of {book[1]:%d %b}: unless this is the signal night's own run past midnight, its Actions "
                    "page was ranked without this change, and the record can differ from it by a trade. Compare the two "
                    "(docs/MEMBERSHIP_FROM_NOTICES.md, \"After a signal\").")
    return None


def same_day(event, added, removed) -> bool:
    """Fold a later run's change into the event the same day already has, as the net change of the day; False when
    nothing is left of it. A stock missing from the first run's list and back in the second's (or the other way) did
    not move: the union of the two runs held it in both `added` and `removed`, which members_on reads as out on a day
    both lists had it (S311, audit U06-05)."""
    was_in, was_out = set(event.get("added", [])), set(event.get("removed", []))
    event["added"] = sorted((was_in - set(removed)) | (set(added) - was_out))
    event["removed"] = sorted((was_out - set(added)) | (set(removed) - was_in))
    return bool(event["added"] or event["removed"])


def record_dated(entry, observed, added, removed, notices):
    """Record tonight's change of a notice-followed index, each name on the day its notice took effect when that is
    earlier than tonight and after anything the history already records for it (a change NSE's file carried late is
    dated by NSE's notice, not by the night we saw it); every other name tonight. Changes stay in date order, which
    `membership.members_on` relies on."""
    dates = index_notices.change_dates(notices)
    last = {}
    for c in entry.get("changes", []):
        for s in list(c.get("added", [])) + list(c.get("removed", [])):
            last[s] = max(last.get(s, ""), c["date"])
    floor = entry.get("baseline", {}).get("date", "")
    by_day = {}
    for how, names in (("added", added), ("removed", removed)):
        for s in names:
            day = dates.get((s, how), observed)
            if not (floor < day < observed and day > last.get(s, "")):
                day = observed
            by_day.setdefault(day, {"added": [], "removed": []})[how].append(s)
    events = entry.setdefault("changes", [])
    for day, delta in by_day.items():
        same = next((e for e in events if e.get("date") == day), None)
        if same:
            if not same_day(same, delta["added"], delta["removed"]):
                events.remove(same)
        else:
            events.append({"date": day, "added": sorted(delta["added"]), "removed": sorted(delta["removed"])})
    events.sort(key=lambda e: e["date"])
    return sorted(by_day)


def members_of(entry) -> set[str]:
    """The members an entry of the history holds now: its baseline with every change applied, in order."""
    out = set(clean(entry.get("baseline", {}).get("symbols", [])))
    for event in entry.get("changes", []):
        out.update(clean(event.get("added", [])))
        out.difference_update(clean(event.get("removed", [])))
    return out


def names_out_by_notice(observed) -> set[str]:
    """The names whose latest NSE notice due by `observed` takes them out of the Nifty 1000."""
    if index_rules.HOLDS[0] not in NOTICES:
        return set()
    due = index_notices.due(index_notices.load(NOTICES[index_rules.HOLDS[0]]), observed)
    named = {s for n in due for s in n.get("excluded", [])}
    return named - index_notices.apply(named, due)[0]


def parts_with_notices(observed):
    """(index key, its list) -> the list once the Total Market's due notices are applied to it, for the sum rule (S330).
    On a review's night NSE can have changed some of the files and not yet the others."""
    if index_notices.TOTAL_MARKET not in NOTICES:
        return None
    ledger = NOTICES[index_notices.TOTAL_MARKET]
    return index_notices.part_lists(index_notices.due(index_notices.load(ledger, parts=True), observed))


def read_lists(observed) -> dict[str, tuple[list[str], list]]:
    """{index name: (its symbols cleaned, its symbol column as served)} for each list on disk, NSE's due notices
    applied first. An empty file is an empty list, which the size rule refuses."""
    out = {}
    for index_name, path in RECORDED.items():
        if not os.path.exists(path):
            continue
        key = INDEX_KEYS[index_name]
        if key in NOTICES:
            with_notices(key, path, observed, NOTICES[key])
        try:
            frame = pd.read_csv(path)
        except pd.errors.EmptyDataError:
            out[index_name] = ([], [])
            continue
        frame.columns = [str(c).strip() for c in frame.columns]
        sym_col = next((c for c in frame.columns if c.lower() in ("symbol", "ticker")), None)
        if sym_col:
            out[index_name] = (clean(frame[sym_col].tolist()), frame[sym_col].tolist())
    return out


def main():
    history = load_history()
    observed = india_today()
    changes = {}
    refused = []
    held_before = history.get("held_back") or {}
    held = {}
    # Every list is read before any is recorded: the sum rules read them together.
    tonight = read_lists(observed)
    previous_by = {key: members_of(entry) for key, entry in history["indices"].items()}
    current_by = {INDEX_KEYS[name]: set(current) for name, (current, _listed) in tonight.items()}
    accepted = {}
    for key, names in current_by.items():
        if key in previous_by:
            entry = accepted_change(key, sorted(names - previous_by[key]), sorted(previous_by[key] - names))
            if entry:
                accepted[key] = entry
    renames = dict(zip(*(symbol_changes()[c] for c in ("old", "new"))))
    left = names_out_by_notice(observed)
    after = parts_with_notices(observed)
    held_now = index_rules.judge(current_by, previous_by, renames=renames, left=left, after=after)
    needed = [k for k in held_now if k in accepted]
    if needed:
        held_now = index_rules.judge(current_by, previous_by, renames=renames, accepted=set(accepted), left=left,
                                     after=after)
    for index_name, (current, listed) in tonight.items():
        path, key = RECORDED[index_name], INDEX_KEYS[index_name]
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
        previous = members_of(entry)
        added = sorted(set(current) - previous)
        removed = sorted(previous - set(current))
        if key in needed:
            print(f"[MEMBERSHIP] {key}: +{len(added)} -{len(removed)} breaks NSE's rules, recorded as "
                  f"data/reference/membership_accepted.json accepts it ({accepted[key]['notice']}).")
        elif key in held_now:
            print(f"NOT RECORDED {key}: today's list breaks NSE's rules: {held_now[key]}. Nothing was recorded for {key} "
                  "tonight. Compare the downloaded list in data/indices/ with NSE's notices before recording it.")
            print("To record it once NSE's notice is checked, add the change from the history's "
                  "held_back entry to data/reference/membership_accepted.json with the notice "
                  "(how: scripts/update_membership_history.py, at the top).")
            refused.append(key)
            held[key] = {"index": index_name, "members": len(previous), "why": held_now[key],
                         "first_refused": held_before.get(key, {}).get("first_refused", observed),
                         "last_checked": observed, "added": added, "removed": removed}
            put_back(key, path)
            continue
        late = after_the_signal(key, observed, added, removed) if (added or removed) and key in NOTICES else None
        if late:
            print(late)
        if (added or removed) and key in NOTICES and key in DATED_BY_NOTICE:
            due = index_notices.due(index_notices.load(NOTICES[key]), observed)
            days = record_dated(entry, observed, added, removed, due)
            if days != [observed]:
                print(f"[MEMBERSHIP] {key}: recorded on {', '.join(days)} (each name on its NSE notice's date)")
        elif added or removed:
            events = entry.setdefault("changes", [])
            if events and events[-1].get("date") == observed:
                if not same_day(events[-1], added, removed):
                    events.pop()
            else:
                events.append({"date": observed, "added": added, "removed": removed})
        changes[key] = {"added": added, "removed": removed}
        if key in SIZES:
            size_warning(key, history["indices"][key], listed, observed)
    # Tonight's held-back changes, {} once every index records: for the person who accepts one, and for the notice at the
    # top of every page once S296 is built.
    history["held_back"] = held
    save_history(history)
    for key, delta in changes.items():
        if delta["added"] or delta["removed"]:
            print("[MEMBERSHIP]", key, "+", len(delta["added"]), "-", len(delta["removed"]))
    if refused:
        # No failure on purpose: scripts/sync_data.py calls main() before its precompute (S310 F19; daily_sync.yml's
        # "Run Automated Daily Market Sync"), so one would skip the precompute, the release, R2 and the commit of the
        # night's other data. The alert that reads a green run's annotations (scripts/alert_green_scan.py, S116) reads
        # warnings only, so the refusal is said again as one: it opens the "Scheduled workflow warning" issue. That
        # issue lists the warnings alone, so this line carries the counts itself (S293 (b), S289 item 53).
        print(held_warning(held))
    return refused


def held_warning(held: dict) -> str:
    """The one `::warning::` line for tonight's refused indices, with each one's counts, rule and first night."""
    parts = [f"{k} +{len(h['added'])} -{len(h['removed'])} of {h['members']} ({h['why']}; held back since "
             f"{h['first_refused']})" for k, h in held.items()]
    return (f"::warning::Membership NOT recorded tonight for {'; '.join(parts)}: NSE's size or sum rules are not met. "
            "Check NSE's notice, then accept it in data/reference/membership_accepted.json "
            "(scripts/update_membership_history.py, at the top).")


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
