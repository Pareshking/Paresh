#!/usr/bin/env python3
"""Every NSE Indices notice since 1 Oct 2026, read for what it says about the Nifty Total Market, the 750 (S330).

    python scripts/total_market_notices.py            # fetch new notices, update the ledger, check the history
    python scripts/total_market_notices.py --check    # check the ledger against the history only

Writes data/reference/nse/total_market_notices.json, the twin of the Nifty 1000's ledger (scripts/nifty1000_notices.py,
whose listing, download and date rules this uses). Read by src/engine/index_notices.py: the nightly history step puts
each due notice into the list it ranks and records, so the 750 of a day is the same whether NSE has changed its file yet
or not. Run each morning (nse_reference_sync.yml), and each evening before the lists are used (daily_sync.yml): on 12 Oct
2026 NSE gave one day's notice (ind_prs12102026.pdf, effective the 13th).

What is read, as NSE writes it (134 notices of 1 Sep 2025 to 31 Dec 2026):

- **A replacement** has a table "Nifty Total Market" of who leaves and who joins.
- **The Total Market is the Nifty 500 plus the Microcap 250**, so the same notice's tables for those two give the change a
  second time: net of a stock that only moves between them (15 Sep 2025: PEL leaves the 500, RELINFRA moves up from the
  Microcap 250 for it, KITEX joins the Microcap 250; the Total Market's own table says PEL out, KITEX in). Where the two
  disagree the notice is not used ("hold") and a person reads it. Where only the parts have tables the change is theirs.
- **A company named on its own** ("Exclusion of X from Nifty Indices", a list of index names below): who leaves is in the
  sentence "has decided to exclude X (CODE) from various indices ... effective from". One notice can name two companies.
- **A demerger's placeholder** (DUMMYHEG) is no stock: our lists drop it. The day NSE lists the company its file takes the
  real code without a further notice, so that entry still follows NSE's file. It has no year of prices then, and is not
  ranked.

`parts` keeps what the notice does to each index in the sum (the sum rule compares the lists with it applied). "hold" is
why a notice is not used: no day found, a table that did not read, the parts that disagree, a company without a code.
"in_nse_file" is the day both of NSE's hosts first carried it (scripts/check_index_anchor.py).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import nifty1000_notices as nn  # noqa: E402
import parse_index_notices as pin  # noqa: E402

from src.core.tickers import is_tradeable_symbol  # noqa: E402
from src.engine import index_notices  # noqa: E402

LEDGER = index_notices.TOTAL_MARKET_LEDGER
HISTORY = ROOT / "data" / "membership_history.json"
NAME = "Nifty Total Market"
SINCE = date(2026, 10, 1)       # the day after the frozen history (freeze_history.FROZEN_THROUGH)
PARSER = 1
# The indices in NSE's sums (index_rules.SUMS), by the name its notices use.
PARTS = {"nifty_50": "Nifty 50", "nifty_next_50": "Nifty Next 50", "nifty_midcap_150": "Nifty Midcap 150",
         "nifty_smallcap_250": "Nifty Smallcap 250", "nifty_500": "Nifty 500", "nifty_microcap_250": "Nifty Microcap 250"}
SUM = ("nifty_500", "nifty_microcap_250")
BOXES = ("included", "excluded")
RECENT_DAYS = 14                # how long a recorded change with no notice behind it is said each morning
_DECIDED = re.compile(r"decided to (exclude|include) (.+?) (?:from|in) (?:the )?(?:various|following|Nifty)", re.I)
_TITLE = re.compile(r"(?:Exclusion|Inclusion)s? of (.+?) (?:from|in) (?:various )?Nifty", re.I)
_CODE = re.compile(r"\(([A-Z0-9][A-Z0-9&\-]{1,19})\)")
_COMPANY = re.compile(r"\b(?:Ltd|Limited|Trust|REIT)\b\.?", re.I)


def net(tables: dict[str, dict[str, list[str]]], keys) -> dict[str, set[str]]:
    """What the tables of `keys` change together: a stock that leaves one of them for another has not moved."""
    came = {s for k in keys for s in tables.get(k, {}).get("included", [])}
    went = {s for k in keys for s in tables.get(k, {}).get("excluded", [])}
    return {"included": came - went, "excluded": went - came}


def companies(text: str) -> tuple[str, list[str], str]:
    """(the box, the codes, why not) of a notice that names its companies in a sentence, not in a table."""
    flat = " ".join(text.split())
    said = _DECIDED.search(flat)
    if not said:
        return "", [], "no sentence that decides to exclude or include"
    box = "excluded" if said.group(1).lower() == "exclude" else "included"
    who = said.group(2).strip()
    if who.lower() in ("the company", "the companies", "the same"):
        title = _TITLE.search(flat)
        who = re.sub(r"\s*\(formerly.*?\)", "", title.group(1)).strip() if title else ""
        names = [n.strip() for n in re.split(r",| and (?=[A-Z])", who) if _COMPANY.search(n)] or [who]
        codes = []
        for n in names:
            hit = re.search(re.escape(n) + r"\s*(?:\(formerly[^()]*\)\s*)?\(([A-Z0-9][A-Z0-9&\-]{1,19})\)", flat) if n else None
            codes += [hit.group(1)] if hit else []
        want = len(names)
    else:
        codes = _CODE.findall(who) or ([who] if re.fullmatch(r"[A-Z0-9][A-Z0-9&\-]{1,19}", who) else [])
        want = len(_COMPANY.findall(re.sub(r"\(formerly.*?\)", "", who))) or 1
    codes = list(dict.fromkeys(codes))
    return box, codes, "" if codes and len(codes) == want else f"{want} company name(s), {len(codes)} code(s): {who[:120]}"


def read(text: str, title: str = "") -> dict:
    """What a notice's text says about the Nifty Total Market and the indices it is made of."""
    eff = nn.effective(text, title)
    out = {"effective": eff.isoformat() if eff else None, "mentions": False, "included": [], "excluded": []}

    def finish(hold=""):
        why = hold or ("no effective day found" if out["mentions"] and not out["effective"] else "")
        return {**out, "hold": why} if why else out

    try:
        own = pin.sections(text, NAME)
        tables = {k: t for k, name in PARTS.items() if (t := pin.sections(text, name))}
    except pin.NoticeParseError as exc:
        out["mentions"] = True
        return finish(f"a table did not read: {exc}")
    listed = {k for k, name in {**PARTS, index_notices.TOTAL_MARKET: NAME}.items()
              if re.search(rf"^\s*\d{{1,3}}\s+{re.escape(name)}\s*$", text, re.M)}
    if own or tables:
        moved = net(tables, SUM)
        out["parts"] = {k: {b: sorted(t.get(b, [])) for b in BOXES} for k, t in tables.items()}
        told = {b: set(own.get(b, [])) for b in BOXES}
        out.update(mentions=bool(own or moved["included"] or moved["excluded"]), kind="table" if own else "its parts",
                   **{b: sorted(s for s in (told if own else moved)[b] if is_tradeable_symbol(s)) for b in BOXES})
        if own and told != moved:
            return finish("its Nifty Total Market table and its Nifty 500 and Microcap 250 tables do not agree: "
                          f"{ {b: sorted(told[b] ^ moved[b]) for b in BOXES if told[b] != moved[b]} }")
        return finish()
    if listed:
        placeholders = sorted(set(re.findall(r"\bDUMMY[A-Z0-9]+", text)))
        box, codes, why = companies(text)
        if not box and placeholders and re.search(r"shall be included[^.]{0,40}at zero price", " ".join(text.split()), re.I):
            out["placeholders"] = placeholders      # a demerger's announcement: no stock yet
            return out
        codes = sorted(c for c in codes if is_tradeable_symbol(c))
        out["parts"] = {k: {b: codes if b == box else [] for b in BOXES} for k in PARTS if k in listed}
        if index_notices.TOTAL_MARKET in listed or listed & set(SUM):
            out.update(mentions=True, kind="index list", **({box: codes} if box else {}))
        return finish(why)
    return out


def plain_words(text: str, title: str) -> bool:
    """Whether a notice that read as silent still talks of a change to the Total Market, for a person to read."""
    flat = " ".join(text.split())
    return bool(re.search(r"Nifty Total Market(?! Momentum)", flat)) and "launches" not in title.lower() and bool(
        re.search(r"exclu|inclu|replac|defer|postpon|prepon", flat, re.I))


def _entry(item: dict, pdf: bytes) -> dict:
    return {**item, "sha256": hashlib.sha256(pdf).hexdigest(), **read(nn._text(pdf), item.get("title", ""))}


FETCH_FAULTS = (requests.RequestException, RuntimeError, subprocess.CalledProcessError)


def update(ledger: dict, session=requests) -> tuple[list[dict], list[str]]:
    """Add every notice issued since SINCE that the ledger lacks: (the ones added, the ones that could not be read, each
    with why; they are asked for again on the next run). A ledger read by an older PARSER is read again whole first, its
    "in_nse_file" marks kept."""
    if ledger.get("parser", 0) < PARSER:
        for n in ledger["notices"]:
            keep = {k: n[k] for k in ("issued", "notice", "title", "url")}
            pdf, mark = nn._get(n["url"], session), n.get("in_nse_file")
            if hashlib.sha256(pdf).hexdigest() != n["sha256"]:
                print(f"::warning::{n['notice']} has changed since it was first read; recorded as it now reads")
            n.clear()
            n.update(_entry(keep, pdf), **({"in_nse_file": mark} if mark else {}))
        ledger["parser"] = PARSER
    have = {n["notice"] for n in ledger["notices"]}
    html = nn._get(nn.LISTING, session).decode("utf-8", errors="replace")
    if not nn._ITEM.findall(html):
        raise RuntimeError(f"{nn.LISTING}: no notice could be read from the page ({len(html):,} characters); "
                           "its markup may have changed")
    added, failed = [], []
    for item in nn.listing(html, SINCE):
        if item["notice"] in have:
            continue
        item = {**item, "url": nn.PDF.format(item["notice"])}
        try:
            pdf = nn._get(item["url"], session)
            entry = _entry(item, pdf)
        except FETCH_FAULTS as exc:
            failed.append(f"{item['notice']} ({item['title']}): {exc}")
            continue
        if not entry["mentions"] and not entry.get("placeholders") and plain_words(nn._text(pdf), item["title"]):
            print(f"::warning::{item['notice']} ({item['title']}) speaks of the Nifty Total Market but has no table or "
                  "sentence this reader knows. Read it: nothing of it is used.")
        ledger["notices"].append(entry)
        added.append(entry)
    ledger["notices"].sort(key=lambda n: (n["issued"], n["notice"]))
    return added, failed


def check(ledger: dict, history: dict, today: str | None = None, changes=None, listings=None) -> list[str]:
    """Warnings, while there is time to act on them: a notice not used, one that names a company we cannot place, one
    due that the record does not hold, and a recent change no notice explains."""
    from src.engine.membership import members_on
    from src.loaders.nse_identity import recent_listings, symbol_changes

    entry = (history.get("indices") or {}).get(index_notices.TOTAL_MARKET)
    if not entry:
        return []
    today = today or date.today().isoformat()
    changes = symbol_changes() if changes is None else changes
    day, grace = date.fromisoformat(today), timedelta(days=nn.GRACE_DAYS)
    now = members_on(entry, day) or set()
    ever = set(entry["baseline"]["symbols"]) | {s for c in entry["changes"] for s in c.get("added", [])}
    out, told = [], {}
    for n in index_notices.last_word([{**n, "effective": n["effective"] or ""} for n in ledger["notices"]]):
        who = f"{n['notice']} (issued {n['issued']}, effective {n['effective'] or 'not found'})"
        recent = not n["effective"] or date.fromisoformat(n["effective"]) + grace >= day
        if n.get("hold"):
            if recent:
                out.append(f"{who} is NOT used for the Nifty Total Market: {n['hold']}. NSE's file decides until a "
                           "person has read it.")
            continue
        if not n["effective"] or not (n["included"] or n["excluded"]):
            continue
        eff = date.fromisoformat(n["effective"])
        for how, box in (("added", "included"), ("removed", "excluded")):
            for s in n[box]:
                told.setdefault((s, how), []).append(eff)
        if not recent:
            continue
        placed = index_notices.in_codes_of(now, n, changes)
        out += [f"{who} takes {s} out of the Nifty Total Market, and the record has never held it, nor a code NSE "
                "changed it from or to. The list will keep the company until this is settled."
                for s in placed["excluded"] if s not in now and s not in ever]
        if n.get("kind") == "its parts":
            out.append(f"{who} has no Nifty Total Market table; the change is taken from its Nifty 500 and Microcap 250 "
                       f"tables: +{', '.join(n['included']) or 'none'} -{', '.join(n['excluded']) or 'none'}. Read it once.")
        if eff <= day:
            out += [f"{who} brings in {s}; the record does not hold it" for s in placed["included"] if s not in now]
            out += [f"{who} takes out {s}; the record still holds it" for s in placed["excluded"] if s in now]
    renamed = set(changes["old"]) | set(changes["new"])
    listings = recent_listings(pd.Timestamp(day) - pd.Timedelta(days=4 * RECENT_DAYS)) if listings is None else listings
    for c in entry.get("changes", []):
        on = date.fromisoformat(c["date"])
        if on + timedelta(days=RECENT_DAYS) < day:
            continue
        for how in ("added", "removed"):
            for s in c.get(how, []):
                listed = listings.get(s)
                if any(abs(on - e) <= grace for e in told.get((s, how), [])) or s in renamed or (
                        how == "added" and listed is not None and abs(on - listed.date()) <= grace):
                    continue
                out.append(f"{c['date']}: {s} {how} in the Nifty Total Market's record by NSE's file; no notice names it")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="check the ledger on file only; fetch nothing")
    args = ap.parse_args(argv)
    ledger = (json.loads(LEDGER.read_text(encoding="utf-8")) if LEDGER.exists() else
              {"index": NAME, "source": nn.LISTING, "since": SINCE.isoformat(), "parser": PARSER, "notices": []})
    failed: list[str] = []
    if not args.check:
        try:
            added, failed = update(ledger)
        except FETCH_FAULTS as exc:
            print(f"::error::Nifty Total Market notices could not be read: {exc}. The ledger on file is used as it is.")
            return 1
        LEDGER.parent.mkdir(parents=True, exist_ok=True)
        LEDGER.write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Nifty Total Market notices: {len(added)} new, {len(ledger['notices'])} read since {SINCE}, "
              f"{sum(bool(n['included'] or n['excluded']) for n in ledger['notices'])} change the index")
        for n in added:
            if n["included"] or n["excluded"]:
                print(f"  {n['notice']}, effective {n['effective']}: +{', '.join(n['included']) or 'none'} "
                      f"-{', '.join(n['excluded']) or 'none'}")
    warnings = check(ledger, json.loads(HISTORY.read_text(encoding="utf-8")))
    for w in warnings:
        print(f"::warning::{w}")
    for f in failed:
        print(f"::error::A notice of NSE's could not be read, and a change it names is not in the list: {f}")
    if not warnings and not failed:
        print("Nifty Total Market: the record agrees with every notice read")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
