#!/usr/bin/env python3
"""Union two copies of data/corporate_actions_log.json after a rebase conflict.

    python scripts/merge_actions_log.py <theirs.json> <ours.json> <out.json>

The log is append-only (scripts/check_corporate_actions.py): every event, keyed
"<date>:<symbol>", stays once seen. daily_sync and screener_sync both append to
it, and their conflict path used to keep one run's whole copy (`git checkout
--theirs -- data/`), so the other job's new events were lost with no error
(audit, 8 Nov 2026). This keeps every event from both copies; for an event in
both, the earliest `first_seen` wins and the rest of the newer copy's fields;
`last_checked` is the later of the two.

A verdict is the exception: where the first copy (main, as both workflows pass
it) holds a verdict, its `verdict` and `verdict_note` win. Verdicts are given by
hand on main; a sync run only ever adds one to an event that has none
(check_corporate_actions.py:123-136). Without this, a run that checked out main
before a verdict changed and pushed after would put the old one back
(16 Nov 2026, after S132 rewrote nine notes and changed ALOKINDS's verdict).
Main's fields win absent included: a note main does not hold is dropped.

Where main holds no verdict, the run's stands only if it is one a run gives
(its note starts RUN_VERDICT_NOTE); any other is a hand verdict a person has
since cleared on main, and main's absence wins (S264 C11-025). Telling a
cleared run-given verdict from a new one would need the copy the run started
from, which the workflows do not pass.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


VERDICT_FIELDS = ("verdict", "verdict_note")
# How every verdict a sync run gives begins: check_corporate_actions.confirm_restated writes "Screener restated
# the history (checked <date>): a corporate action." Every other verdict is given by hand on main.
RUN_VERDICT_NOTE = "Screener restated the history"


def mains_verdict(main_ev: dict, run_ev: dict) -> dict | None:
    """Main's verdict fields when they win over the run's copy, or None when the run's stand."""
    run_gave = str(run_ev.get("verdict_note") or "").startswith(RUN_VERDICT_NOTE)
    if main_ev.get("verdict") or (run_ev.get("verdict") and not run_gave):
        return {k: main_ev[k] for k in VERDICT_FIELDS if k in main_ev}
    return None


def _load(path: str) -> dict:
    p = Path(path)
    if not p.exists() or not p.read_text(encoding="utf-8").strip():
        return {"events": {}}
    return json.loads(p.read_text(encoding="utf-8"))


def merge(a: dict, b: dict) -> dict:
    out = {**a, **b}
    events = dict(a.get("events") or {})
    for key, ev in (b.get("events") or {}).items():
        if key in events:
            first = min(filter(None, [events[key].get("first_seen"), ev.get("first_seen")]), default=None)
            human = mains_verdict(events[key], ev)
            merged = {**events[key], **ev, **(human or {})}
            if human is not None:
                for k in set(VERDICT_FIELDS) - set(human):
                    merged.pop(k, None)  # main holds none: the run's copy does not bring it back
            events[key] = merged
            if first:
                events[key]["first_seen"] = first
        else:
            events[key] = ev
    out["events"] = dict(sorted(events.items()))
    checked = [x for x in (a.get("last_checked"), b.get("last_checked")) if x]
    if checked:
        out["last_checked"] = max(checked)
    return out


def main(argv: list[str]) -> int:
    if len(argv) != 4:
        print(__doc__)
        return 2
    merged = merge(_load(argv[1]), _load(argv[2]))
    Path(argv[3]).write_text(json.dumps(merged, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"merged corporate-actions log: {len(merged['events'])} events")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
