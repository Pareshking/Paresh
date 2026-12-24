#!/usr/bin/env python3
"""Daily copy of NSE's reference feeds: ticker changes, name changes, listed equities, corporate actions.

    python scripts/sync_nse_reference.py            # fetch, write, report
    python scripts/sync_nse_reference.py --dry-run  # fetch and report, write nothing

Writes data/reference/nse/ (latest copy of each feed + MANIFEST.json with fetch time, rows and SHA-256) and
data/reference/nse/CHANGES.json (what is new since the previous run, and which of it touches a name in the
membership record). It never edits membership_history.json: a rename or a demerger is a decision, not a diff.
It refuses to replace a feed with an empty or shrunken one and exits non-zero, so a blocked or broken fetch is
loud instead of silently overwriting good data. See nse_index_rebuild/FEEDS.md.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import sys
import time
from datetime import datetime, timedelta, UTC
from pathlib import Path

import requests
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # src/ (nse_web), however the script is started
from src.core import nse_web  # noqa: E402
from src.core.http_headers import NSE as NSE_HEADERS  # noqa: E402
# Now in India: the corporate-actions window is NSE's dates, not UTC's (S264 C07-034; C01-020: the IST clock is
# market_time's, not a +5:30 typed here).
from src.core.market_time import ist_now  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "reference" / "nse"
ARCHIVE = "https://nsearchives.nseindia.com/content/equities/"
FEEDS = {
    "symbolchange.csv": ARCHIVE + "symbolchange.csv",
    "namechange.csv": ARCHIVE + "namechange.csv",
    "equity_l.csv": ARCHIVE + "EQUITY_L.csv",
}
# On www.nseindia.in first, the old .com second (src/core/nse_web.py, 18 Nov 2026).
CA_PATH = "/api/corporates-corporateActions"
CA_URLS = ("https://www.nseindia.in" + CA_PATH, "https://www.nseindia.com" + CA_PATH)
CA_URL = CA_URLS[0]
CA_DAYS = 45
UA = NSE_HEADERS
# A feed that loses more than this share of its rows is a broken download, not a real change.
SHRINK_LIMIT = 0.10


class SyncError(RuntimeError):
    pass


def _get(url: str, params: dict | None = None, tries: int = 5, session=requests) -> bytes:
    last = None
    for attempt in range(1, tries + 1):
        try:
            r = nse_web.archive_get(url, session.get, nse_web.not_a_page, params=params, headers=UA, timeout=60)
            if r.status_code == 200 and r.content:
                return r.content
            last = f"HTTP {r.status_code}, {len(r.content)} bytes"
        except requests.RequestException as exc:
            last = repr(exc)
        time.sleep(attempt * 3)
    raise SyncError(f"{url}: {last}")


# symbolchange.csv has no header row; its columns are fixed by NSE.
HEADERLESS = {"symbolchange.csv": ["company", "old_symbol", "new_symbol", "date"]}


def parse_csv(raw: bytes, fieldnames: list[str] | None = None) -> list[dict]:
    text = raw.decode("utf-8", errors="replace").lstrip("\ufeff")
    rows = [{(k or "").strip(): (v or "").strip() for k, v in row.items() if k is not None}
            for row in csv.DictReader(io.StringIO(text), fieldnames=fieldnames)]
    # A headerless feed that has grown a heading row (symbolchange.csv, 1 Dec 2026) is read as data rows only.
    return [r for r in rows if not (fieldnames and r.get("old_symbol", "").upper() == "OLD SYMBOL")]


def guard(name: str, new_rows: int, old_rows: int | None) -> None:
    """Refuse an empty feed, or one that shrank by more than SHRINK_LIMIT."""
    if new_rows == 0:
        raise SyncError(f"{name}: no rows")
    if old_rows and new_rows < old_rows * (1 - SHRINK_LIMIT):
        raise SyncError(f"{name}: {new_rows} rows against {old_rows} before; refusing to overwrite")


# Ex-dates announced ahead are read too, so Actions can say what falls before the next fill
# (owner, 21 Nov 2026: "Results or corporate actions due before the fill").
CA_DAYS_AHEAD = 21


def fetch_corporate_actions(today: datetime, days: int = CA_DAYS, fetch=_get, ahead: int = CA_DAYS_AHEAD) -> list[dict]:
    params = {"index": "equities", "from_date": (today - timedelta(days=days)).strftime("%d-%m-%Y"),
              "to_date": (today + timedelta(days=ahead)).strftime("%d-%m-%Y")}
    raw, last = None, None
    for url in CA_URLS:
        try:
            raw = fetch(url, params)
            break
        except SyncError as exc:
            last = exc
    if raw is None:
        raise last
    rows = json.loads(raw)
    if not isinstance(rows, list):
        raise SyncError("corporate actions: unexpected response shape")
    return rows


def _key(row: dict, fields: tuple[str, ...]) -> tuple:
    return tuple(row.get(f, "") for f in fields)


def diff_new(old: list[dict], new: list[dict], fields: tuple[str, ...]) -> list[dict]:
    """The rows of `new` whose key `old` lacks, each once. NSE's namechange.csv repeats rows as published (251 of
    its 2,348 were exact repeats on 2 Dec 2026, S264 X00-006); the file is kept as NSE serves it, so its SHA-256 is
    NSE's, and the change list names a repeated row once."""
    seen, out, once = {_key(r, fields) for r in old}, [], set()
    for r in new:
        whole = tuple(sorted(r.items()))
        if _key(r, fields) not in seen and whole not in once:
            once.add(whole)
            out.append(r)
    return out


# A corporate-actions reply that lacks more than this many of the previous window's rows, with ex-dates still
# inside the new window, is a truncated reply, not NSE withdrawing them (S264 C07-034). The larger of the two.
CA_LOST_ROWS = 10
CA_LOST_SHARE = 0.10


def _ex_date(row: dict):
    try:
        return datetime.strptime(str(row.get("exDate", "")), "%d-%b-%Y").date()
    except ValueError:
        return None


def guard_window(new: list[dict], old: list[dict], today: datetime, days: int = CA_DAYS,
                 ahead: int = CA_DAYS_AHEAD) -> None:
    """Refuse a reply that drops the previous window's actions which still fall inside the new window. Only an empty
    reply was refused before, so a few rows in place of the usual 230 replaced the file and the ex-dates they left
    out vanished from its readers."""
    lo, hi = (today - timedelta(days=days)).date(), (today + timedelta(days=ahead)).date()
    have = {(r.get("symbol"), r.get("exDate")) for r in new}
    due = [r for r in old if (d := _ex_date(r)) is not None and lo <= d <= hi]
    lost = [r for r in due if (r.get("symbol"), r.get("exDate")) not in have]
    if len(lost) > max(CA_LOST_ROWS, CA_LOST_SHARE * len(due)):
        eg = ", ".join(f"{r.get('symbol')} {r.get('exDate')}" for r in lost[:5])
        raise SyncError(f"corporate_actions_recent.json: the reply lacks {len(lost)} of the {len(due)} actions the last "
                        f"copy holds inside the window (for example {eg}); refusing to overwrite")


def membership_symbols(path: Path | None = None) -> set[str]:
    """Every symbol the membership record has named in the last two years of changes plus today's lists."""
    path = path or ROOT / "data" / "membership_history.json"
    try:
        hist = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return set()
    names: set[str] = set()
    for ix in (hist.get("indices") or {}).values():
        # Today's list is the baseline with every change applied. The baseline
        # alone is the 2010 list: adding it made every 2010 member "an index
        # member" for good (16 Nov 2026: EDUCOMP, out of the Nifty 500 since 27
        # Mar 2015, re-listed in NSE's BZ series and opened alert #541).
        current = set(ix.get("baseline", {}).get("symbols", []))
        changes = ix.get("changes", [])
        for c in changes:
            current |= set(c.get("added", []))
            current -= set(c.get("removed", []))
        names |= current
        for c in changes[-12:]:
            names |= set(c.get("added", [])) | set(c.get("removed", []))
    return names


PRICE_MOVING = re.compile(r"split|sub-?div|bonus|right|demerg|arrangement|consolidat|reduction of capital",
                          re.IGNORECASE)


PRICE_MOVING_KINDS = {"split", "consolidation", "bonus", "bonus_preference", "rights", "demerger", "scheme"}


def needs_a_look(feed: str, row: dict) -> bool:
    """Is this change to an index member worth a warning (an alert issue)?"""
    if feed != "corporate_actions":
        return True                       # symbol, name or listing changes: always
    text = str(row.get("subject", ""))
    # S258: the shared parser too, so its short forms alert ("FVSPLT FRM RS 10 TO RS 2", "CNSLDATN", "Rht 1:5"):
    # the regex alone missed 60 of 349 price-moving rows in actions.parquet.
    from src.loaders.nse_bundle import classify_purpose
    return bool(PRICE_MOVING.search(text)) or classify_purpose(text)["kind"] in PRICE_MOVING_KINDS


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    OUT.mkdir(parents=True, exist_ok=True)
    manifest_path = OUT / "MANIFEST.json"
    old_manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {"files": {}}
    now = datetime.now(UTC)
    manifest = {"fetched_at_utc": now.isoformat(timespec="seconds"), "files": {}}
    changes: dict = {"fetched_at_utc": manifest["fetched_at_utc"], "new": {}, "touching_members": {}}
    members = membership_symbols()
    pending: dict[str, bytes] = {}
    try:
        for name, url in FEEDS.items():
            raw = _get(url)
            rows = parse_csv(raw, HEADERLESS.get(name))
            guard(name, len(rows), old_manifest["files"].get(name, {}).get("rows"))
            old_path = OUT / name
            old_rows = parse_csv(old_path.read_bytes(), HEADERLESS.get(name)) if old_path.exists() else []
            fields = {"symbolchange.csv": ("old_symbol", "new_symbol", "date"),
                      "namechange.csv": ("NCH_SYMBOL", "NCH_NEW_NAME", "NCH_DT"), "equity_l.csv": ("SYMBOL",)}[name]
            new = diff_new(old_rows, rows, fields) if old_rows else []
            changes["new"][name] = new
            hits = [r for r in new if any(v.strip().upper() in members for v in r.values())]
            if hits:
                changes["touching_members"][name] = hits
            manifest["files"][name] = {"url": url, "rows": len(rows), "sha256": hashlib.sha256(raw).hexdigest()}
            pending[name] = raw
        today = ist_now()
        ca = fetch_corporate_actions(today)
        guard("corporate_actions_recent.json", len(ca), None)
        old_ca_path = OUT / "corporate_actions_recent.json"
        old_ca = json.loads(old_ca_path.read_text()) if old_ca_path.exists() else []
        guard_window(ca, old_ca, today)
        ca_fields = ("symbol", "exDate", "subject")
        new_ca = diff_new(old_ca, ca, ca_fields) if old_ca else []
        changes["new"]["corporate_actions"] = new_ca
        hits = [r for r in new_ca if r.get("symbol", "").upper() in members]
        if hits:
            changes["touching_members"]["corporate_actions"] = hits
        ca_bytes = (json.dumps(ca, indent=1, sort_keys=True) + "\n").encode()
        manifest["files"]["corporate_actions_recent.json"] = {
            "url": CA_URL, "window_days": CA_DAYS, "days_ahead": CA_DAYS_AHEAD, "rows": len(ca), "sha256": hashlib.sha256(ca_bytes).hexdigest()}
        pending["corporate_actions_recent.json"] = ca_bytes
    except SyncError as exc:
        print(f"::error::NSE reference sync failed, nothing was written: {exc}")
        return 1
    for name, n in ((k, len(v)) for k, v in changes["new"].items()):
        print(f"{name}: {n} new row(s)")
    for name, rows in changes["touching_members"].items():
        for r in rows:
            line = f"{name} touches an index member: {json.dumps(r)[:200]}"
            # A warning only where a person should look: an action that moves the
            # price (the long file's factors must catch it), or a change of symbol or
            # name. An ordinary dividend is in the change file and the log, not an
            # alert: 9-10 a day in results season opened an alert issue daily (#515).
            print(f"::warning::{line}" if needs_a_look(name, r) else line)
    if args.dry_run:
        return 0
    for name, raw in pending.items():
        (OUT / name).write_bytes(raw)
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    (OUT / "CHANGES.json").write_text(json.dumps(changes, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
