"""Earnings growth for the broad indices, our calculation from companies' reported results (S171).

Owner, 25 Nov 2026: "We will use Screener data only"; weekly, on Saturday; past members from
data/membership_history.json. Each company's "Quarterly Results" table on its Screener.in page
(src/loaders/screener_quarters.py) is added up over each index's members at each quarter end.

Everything the published files depend on is here or in src/: the fetch (``fetch``, below); the basis
each company is read on and the quarter labels (``company_data``, ``stale``, ``quarter_label`` in
src/loaders/screener_quarters.py); the Tata Motors symbols and quarters (src/engine/earnings_review.py).
Nothing is imported from scripts/screener_earnings_measure.py, the research script; it imports from
here instead (S264 C07-026: it used to lend this script its fetch and basis rule, so a change made
for research changed the published files).

    python -I scripts/screener_earnings.py fetch --cache DIR     # the pages due (--all: every one), >= 1.5 s apart
    python -I scripts/screener_earnings.py build --cache DIR     # the two files below, and the NSE check

Pages are read for every member of INDICES on the 13 quarter ends before today and every stock the site lists
(~1,250, NSE's lists only); a weekly fetch reads only the pages that have something new (pages_to_read).

Keeps (owner, 25 Nov 2026: "storing in R2 so we can have own history getting build up, use correct R2 format to save
a space"): every quarter ever read, in R2 dataset fundamentals/screener_quarters (parquet, zstd), one immutable
revision a week; each run starts from it, so the history outlives the 13 quarters a page shows.

Writes (readers: the Indices page's Earnings section and the Stock page's results table, src/engine/earnings_review.py):
- data/reference/screener_quarters.csv: the pages' copy, one row per company and quarter (Rs crore)
  for the last 13 quarters. A quarter on this week's page replaces the stored one (Screener restates).
- data/reference/screener_earnings.csv: per quarter, index and measure, the growth from a year
  earlier, with members, companies used and coverage.

Measures (as the research script measured them against NSE on 25 Nov):
aggregate growth = sum(x_q) / sum(x_{q-4}) - 1 over members with both quarters on the same basis;
median growth = the median member's growth, leaving out a zero or negative base. x is sales
(Screener's "Revenue" for banks and lenders), net profit as reported ("pat"), or net profit
without other income ("pat_xoi": for companies whose first row is "Sales", net profit minus other
income after tax at the quarter's Tax %, 25% when it is missing or outside 0-60%; banks and
lenders as reported, their other income being fees and treasury). Tata Motors (TATAMOTORS, TMPV,
TMCV) is left out of every quarter whose own or year-earlier quarter is Q2 or Q3 FY26: Q2 and Q3 FY26
as NSE's issues do (owner, 25 Nov 2026), and Q2 FY27, whose base holds the demerger (1 Oct 2025;
TMPV's Sep 2025 net profit is Rs 76,248 crore, 16 points of the Nifty 500's growth alone). Q3 FY27
is in unless its Dec 2025 base shows a one-off, checked when its results arrive (owner, 25 Nov 2026:
"Q2 out, Q3 on data"; TODO S171).

A quarter is complete when at least COMPLETE_SHARE of the Nifty 500's members have both
quarters; the page shows complete quarters only (decided by rule 25 Nov 2026, owner to confirm).

The NSE check (a report, not a gate; owner, 25 Nov: "won't match NSE exactly: ignore it"): each
quarter where our Nifty 50 or Nifty 500 aggregate is more than 5 points from NSE's published
figure (data/reference/nse_earnings_review.csv) is printed with its top five contributors, so a
parsing fault or a one-off is seen in the run log.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import statistics
import sys
import time
from datetime import date, timedelta
from urllib.parse import quote

import pandas as pd
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from scripts.nse_classification import BASE, Blocked, _get, load_ids, pick_hit, search_text  # noqa: E402
from src.engine import earnings_review as _rules  # noqa: E402
from src.engine.index_universe import index_history  # noqa: E402
from src.engine.membership import members_on  # noqa: E402
from src.loaders.screener_company import parse_company, stopped  # noqa: E402
from src.loaders.screener_quarters import (  # noqa: E402
    company_data,
    parse_quarters,
    quarter_label,
    read_manifest,
    stale,
    year_before,
)

QUARTERS_CSV = os.path.join(ROOT, "data", "reference", "screener_quarters.csv")
EARNINGS_CSV = os.path.join(ROOT, "data", "reference", "screener_earnings.csv")
# The file's rules, defined once in src/engine/earnings_review.py, where the Indices page reads them too (S264 C08-054).
COMPLETE_SHARE = _rules.COMPLETE_SHARE
PARTIAL_SHARE = _rules.PARTIAL_SHARE      # the quarter still coming in shows "so far" from one in ten Nifty 500 companies
GROSS_PTS = 5.0
GATED = ("Nifty 50", "Nifty 500")       # the NSE check prints these two indices' aggregates when GROSS_PTS apart
NSE_CSV = os.path.join(ROOT, "data", "reference", "nse_earnings_review.csv")
# The indices added up, each from its point-in-time members; the labels are the Indices page's (earnings_review.OUR_INDICES).
INDICES = {
    "nifty_50": "Nifty 50",
    "nifty_next_50": "Nifty Next 50",
    "nifty_midcap_150": "Nifty Midcap 150",
    "nifty_smallcap_250": "Nifty Smallcap 250",
    "nifty_microcap_250": "Nifty Microcap 250",
    "nifty_500": "Nifty 500",
    # The 750 the site ranks (owner, 25 Nov 2026: "No Nifty 750 ... in earnings"; S230). Point-in-time members.
    "nifty_total_market": "Nifty Total Market",
}
LIST_FILES = [os.path.join(ROOT, "data", "indices", f) for f in sorted(os.listdir(os.path.join(ROOT, "data", "indices")))]
FIELDS = ("sales", "pat", "pat_xoi")
# Without financials (owner, 25 Nov 2026, S231; decided by benchmark, owner to confirm): NSE's own Corporate Earnings
# Review reports figures "ex-Financials". A financial is a stock in NSE's macro sector "Financial Services" (banks,
# NBFCs, insurers, capital markets) by the classification file, past members included; a member it does not name
# stays in, and is counted in `unclassified`.
SCOPES = ("all", "ex_financials")
FINANCIALS = "Financial Services"


def financials() -> set[str]:
    from src.loaders.nse_classification import levels_map
    return {s for s, m in (levels_map().get("NSE_Macro") or {}).items() if m == FINANCIALS}
QUARTER_COLS = ["symbol", "quarter_end", "basis", "sales_label", "sales", "operating_profit", "pbt", "net_profit",
                "other_income", "tax_pct", "eps", "fetched"]


def quarter_ends(today: date, years: int = 3) -> list[str]:
    """The 4 * years + 1 quarter ends up to the last one before today, oldest first.

    The loop starts a year further back than `years`: from January to March this year has no quarter end before
    today yet, so starting at today.year - years gave only 12 (S264 X00-012)."""
    out = []
    for y in range(today.year - years - 1, today.year + 1):
        for m, d in ((3, 31), (6, 30), (9, 30), (12, 31)):
            if date(y, m, d) < today:
                out.append(f"{y}-{m:02d}-{d:02d}")
    return out[-(4 * years + 1):]


EX_TATA = _rules.EX_TATA


# Left out of every index sum, with the owner's reason; the company's own Stock page still shows what it reported.
LEFT_OUT = {
    "RAJESHEXPO": "owner, 25 Nov 2026: \"It's fraud company, leave it\"; its reported revenue (Rs 2.9 lakh crore in the "
                  "Sep 2026 quarter, above Reliance's) is ~31% of the Microcap 250's and alone adds 27-40 pts to its growth",
}


# The Nifty 1000: only today's list is stored, so it is added up for the newest quarters only, where today's members
# are the right ones (owner, 25 Nov 2026: "Latest quarter only"; S230). On the 750, where both exist, today's members
# against the members it had then moved Q2 FY25's profit growth by 1.1 pts and Q2 FY27's by none.
LATEST_ONLY = {"Nifty 1000": os.path.join(ROOT, "data", "indices", "ind_nifty1000_list.csv")}


def today_list(path: str) -> set[str]:
    try:
        syms = pd.read_csv(path)["Symbol"].astype(str).str.strip().str.upper()
    except (OSError, KeyError, ValueError):
        return set()
    return {s for s in syms if s and s != "NAN" and not s.startswith("DUMMY")}


def members(key: str, qe: str) -> set[str]:
    if key in LATEST_ONLY:
        out = today_list(LATEST_ONLY[key]) - set(LEFT_OUT)
    else:
        out = (members_on(index_history(key), qe, canonical=True) or set()) - set(LEFT_OUT)
    return out - _rules.TATA if quarter_label(qe) in EX_TATA else out


def index_members(keys, quarters: list[str]) -> list[str]:
    """Every member of the indices `keys` on any of `quarters`: the pages the index sums need."""
    syms: set[str] = set()
    for key in keys:
        for qe in quarters:
            syms |= members_on(index_history(key), qe, canonical=True) or set()
    return sorted(syms)


def list_names() -> dict[str, str]:
    """Symbol -> company name from NSE's index lists in data/indices/, for Screener's name search."""
    out: dict[str, str] = {}
    for path in LIST_FILES:
        if path.endswith(".csv"):
            with open(path, encoding="utf-8") as fh:
                for row in csv.DictReader(fh):
                    if row.get("Symbol") and row.get("Company Name"):
                        out.setdefault(row["Symbol"].strip(), row["Company Name"].strip())
    return out


def nse_figures() -> dict[tuple[str, str, str], float]:
    """(quarter, index, measure) -> NSE's published growth, from NSE_CSV, for the NSE check."""
    with open(NSE_CSV, encoding="utf-8") as fh:
        return {(r["quarter"], r["index"], r["measure"]): float(r["value_pct"])
                for r in csv.DictReader(fh) if r["value_pct"] not in ("", None)}


# ── Fetch: each company's pages into a cache outside the repository, >= 1.5 s apart ───────────────────────────────


def _dump_json(obj: dict, path: str) -> None:
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True)


def _save(cache: str, symbol: str, kind: str, text: str) -> None:
    with open(os.path.join(cache, f"{symbol}__{kind}.html"), "w", encoding="utf-8") as fh:
        fh.write(text)


REFUSED = "refused.txt"
PERSON = re.compile(r"captcha|cf-chl|<title>\s*just a moment|unusual traffic|too many requests", re.I)
LOGIN = re.compile(r"""<input[^>]*type=["']?password|<title>\s*(?:log ?in|sign ?in|register)\b""", re.I)     # S420: a page of the site that wants a name and a password


def once(url: str, **kw) -> requests.Response:
    """requests.get for the read of every company (S359): the first refusal ends the run, without a second try. A refusal is
    HTTP 403 or 429, or a page that asks for a person or for a login in the place of the company's."""
    resp = requests.get(url, **kw)
    if resp.status_code in (403, 429):
        raise Blocked(f"HTTP {resp.status_code} on {url}, not tried again")
    if 'id="top"' not in resp.text and PERSON.search(resp.text):
        raise Blocked(f"a page that asks for a person on {url}")
    if 'id="top"' not in resp.text and (LOGIN.search(resp.text) or re.search(r"/(?:login|register)/", getattr(resp, "url", None) or "")):
        raise Blocked(f"a page that asks for a login on {url}")
    return resp


def _consolidated_path(symbol: str, name: str, ids: dict[str, str], pause: float, get=requests.get, tries=()) -> tuple[str, requests.Response | None]:
    """The consolidated page, found by symbol (or by `tries`, the codes the site may have it under, in order: S420), then the id map's other
    ticker, then a name search."""
    for n, code in enumerate(tries or [symbol]):
        if n:
            time.sleep(pause)
        path = f"/company/{quote(code)}/consolidated/"
        resp = _get(BASE + path, get, pause)
        if resp is None or resp.status_code != 404:
            break
    if resp is not None and resp.status_code == 404:
        twins = sorted(s for s, i in ids.items() if ids.get(symbol) and i == ids[symbol] and s != symbol)
        found = None
        if twins:
            found = f"/company/{quote(twins[0], safe='')}/"
        elif name:
            time.sleep(pause)
            hit = _get(BASE + f"/api/company/search/?q={quote(search_text(name))}&v=3", get, pause)
            try:
                hits = hit.json() if hit is not None and hit.status_code == 200 else []
            except ValueError:
                hits = []
            found = pick_hit(hits if isinstance(hits, list) else [], ids.get(symbol), name)
        if found:
            path = found.rstrip("/").removesuffix("/consolidated") + "/consolidated/"
            time.sleep(pause)
            resp = _get(BASE + path, get, pause)
    return path, resp


def fetch(cache: str, pause: float, limit: int | None, symbols: list[str], labels: dict[str, str], newest: str,
          get=requests.get, minutes: float | None = None, pages: int | None = None, tries: dict[str, list[str]] | None = None) -> str | None:
    """Each of `symbols` not yet in the cache's manifest: its consolidated page, and its standalone page when the
    consolidated one has no table, mixes in standalone quarters or stopped before `newest` (``stale``; its accounts: ``stopped``). `labels`
    (symbol -> company name) is for the name search when the symbol finds no page. `get`: `once` for the read of every
    company; `minutes`: no page is begun after so many; `pages`: no company is begun after so many requests; `tries`: the codes a company's page
    is asked for under, where its own is not the only one (S420). Answers why the site stopped the run, None when it did not."""
    os.makedirs(cache, exist_ok=True)
    if os.path.exists(os.path.join(cache, REFUSED)):
        os.remove(os.path.join(cache, REFUSED))
    manifest_path = os.path.join(cache, "manifest.json")
    manifest = read_manifest(cache) if os.path.exists(manifest_path) else {}
    ids = load_ids()
    todo = [s for s in symbols if s not in manifest]
    if limit:
        todo = todo[:limit]
    print(f"{len(todo)} to fetch, {len(manifest)} cached", flush=True)
    began, refused, asked = time.monotonic(), None, 0

    def counted(url, **kw):
        nonlocal asked
        asked += 1
        return get(url, **kw)
    try:
        for n, sym in enumerate(todo, 1):
            if minutes is not None and time.monotonic() - began > minutes * 60:
                print(f"{minutes:g} minutes are over: {len(todo) - n + 1} company page(s) are left for the next run", flush=True)
                break
            if pages is not None and asked >= pages:
                print(f"{asked} requests were made: {len(todo) - n + 1} companies are left for the next run", flush=True)
                break
            path, resp = _consolidated_path(sym, labels.get(sym, ""), ids, pause, counted, *([tries[sym]] if tries and sym in tries else []))
            entry = {"consolidated_url": BASE + path, "status": resp.status_code if resp is not None else None, "read": date.today().isoformat()}
            parsed = None
            if resp is not None and resp.status_code == 200:
                _save(cache, sym, "consolidated", resp.text)
                entry["consolidated_url"] = resp.url
                parsed = parse_quarters(resp.text)
            if resp is not None and resp.status_code == 200 and (parsed is None or parsed.mixed() or stale(parsed, newest) or stopped(parse_company(resp.text).rows, newest)):
                time.sleep(pause)
                url = resp.url.replace("/consolidated/", "/")
                alone = _get(url, counted, pause)
                entry["standalone_url"] = url
                entry["standalone_status"] = alone.status_code if alone is not None else None
                if alone is not None and alone.status_code == 200:
                    _save(cache, sym, "standalone", alone.text)
            manifest[sym] = entry
            if n % 25 == 0:
                print(f"{n}/{len(todo)} {sym}", flush=True)
                _dump_json(manifest, manifest_path)
            time.sleep(pause)
    except Blocked as err:
        refused = str(err)
        with open(os.path.join(cache, REFUSED), "w", encoding="utf-8") as fh:   # S359: the read of every company, later in the job, does not ask again
            fh.write(refused + "\n")
        print(f"stopped: {err}", flush=True)
    _dump_json(manifest, manifest_path)
    return refused


def pat_xoi(row: dict) -> float | None:
    """Net profit without other income, after tax; banks and lenders ("Revenue") as reported."""
    np_ = row.get("net_profit")
    if np_ is None or pd.isna(np_):
        return None
    oi = row.get("other_income")
    if str(row.get("sales_label", "")).lower().startswith("revenue") or oi is None or pd.isna(oi):
        return float(np_)
    t = row.get("tax_pct")
    rate = t / 100 if t is not None and not pd.isna(t) and 0 <= t <= 60 else 0.25
    return float(np_) - float(oi) * (1 - rate)


def page_rows(cache: str, fetched: str, since: str, newest: str) -> list[dict]:
    """This week's rows on or after `since`, one basis per company (company_data, against `newest`, the newest
    quarter end read). A page whose company stopped reporting shows its last 13 quarters, years old; those are
    not kept."""
    data, _ = company_data(cache, read_manifest(cache), newest)
    out = []
    for sym, q in data.items():
        for qe, r in q.rows.items():
            if qe < since:
                continue
            out.append({"symbol": sym, "quarter_end": qe, "basis": r["basis"], "sales_label": q.sales_label,
                        "sales": r["sales"], "net_profit": r["net_profit"], "other_income": r.get("other_income"),
                        "tax_pct": r.get("tax_pct"), "operating_profit": r.get("operating_profit"),
                        "pbt": r.get("pbt"), "eps": r.get("eps"), "fetched": fetched})
    return out


FIGURES = ["sales", "operating_profit", "pbt", "net_profit", "other_income", "tax_pct", "eps"]


def _differs(a: dict, b: dict) -> bool:
    for c in FIGURES:
        x, y = a.get(c), b.get(c)
        if (pd.isna(x) != pd.isna(y)) or (not pd.isna(x) and abs(float(x) - float(y)) > 1e-9):
            return True
    return str(a.get("basis")) != str(b.get("basis"))


def merge(stored: pd.DataFrame | None, new: list[dict], today: str | None = None) -> pd.DataFrame:
    """This week's page wins for every quarter it shows (owner, 25 Nov 2026: "Screener do restatement when companies
    does, so ensure we are saving updated one"). A quarter whose figures changed keeps its earlier reading as a row
    with `superseded_on` set to the day it was replaced, so no restatement is lost; current rows have none."""
    fresh = pd.DataFrame(new, columns=QUARTER_COLS)
    cols = QUARTER_COLS + ["superseded_on"]
    if stored is None or stored.empty:
        out = fresh.assign(superseded_on=None)
        return out.sort_values(["symbol", "quarter_end"]).reset_index(drop=True)[cols]
    stored = stored.reindex(columns=cols)
    sup = pd.to_datetime(stored["superseded_on"], errors="coerce")
    stored = stored.assign(superseded_on=sup.dt.strftime("%Y-%m-%d").where(sup.notna(), None),
                           quarter_end=pd.to_datetime(stored["quarter_end"]).dt.strftime("%Y-%m-%d"))
    old_rows = stored[stored["superseded_on"].notna()]
    current = stored[stored["superseded_on"].isna()]
    by_key = {(r["symbol"], r["quarter_end"]): r for r in current.to_dict("records")}
    replaced = []
    for r in fresh.to_dict("records"):
        before = by_key.get((r["symbol"], r["quarter_end"]))
        if before is not None and _differs(before, r):
            replaced.append({**before, "superseded_on": today or r["fetched"]})
    kept = pd.concat([current, fresh.assign(superseded_on=None)], ignore_index=True)
    kept = kept.drop_duplicates(["symbol", "quarter_end"], keep="last")
    out = pd.concat([kept, old_rows, pd.DataFrame(replaced, columns=cols)], ignore_index=True)
    return out.sort_values(["symbol", "quarter_end", "superseded_on"], na_position="first").reset_index(drop=True)[cols]


def current_rows(quarters: pd.DataFrame) -> pd.DataFrame:
    """The figures as the company reports them now: superseded readings left out."""
    if "superseded_on" not in quarters.columns:
        return quarters
    return quarters[quarters["superseded_on"].isna()].drop(columns="superseded_on")


def plain_zero(table: pd.DataFrame) -> pd.DataFrame:
    """The same table with 0.0 where a cell holds -0.0: a source writes a small loss as "-0", and the file then carried
    a minus on nothing (S171 (c): 189 cells on 1 Jan 2027). No other cell changes."""
    number = table.select_dtypes("number").columns
    return table.assign(**{c: table[c] + 0.0 for c in number if table[c].dtype.kind == "f"})


def _values(quarters: pd.DataFrame) -> dict[tuple[str, str], dict]:
    out = {}
    for r in quarters.to_dict("records"):
        r["pat"] = None if pd.isna(r["net_profit"]) else float(r["net_profit"])
        r["pat_xoi"] = pat_xoi(r)
        r["sales"] = None if pd.isna(r["sales"]) else float(r["sales"])
        out[(r["symbol"], r["quarter_end"])] = r
    return out


def growth(values: dict, syms: set[str], qe: str, field: str) -> dict:
    base_q = year_before(qe)
    pairs = []
    for s in sorted(syms):
        now, base = values.get((s, qe)), values.get((s, base_q))
        if not now or not base or now["basis"] != base["basis"]:
            continue
        if now[field] is not None and base[field] is not None:
            pairs.append((s, now[field], base[field]))
    total = sum(b for _, _, b in pairs)
    agg = (sum(n for _, n, _ in pairs) / total - 1) * 100 if pairs and total > 0 else None
    gs = [(n / b - 1) * 100 for _, n, b in pairs if b > 0]
    top = sorted(((s, n, b, (n - b) / total * 100) for s, n, b in pairs if total > 0), key=lambda r: -abs(r[3]))[:5]
    return {"agg": agg, "median": statistics.median(gs) if gs else None, "used": len(pairs), "top": top}


def earnings(quarters: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    values = _values(quarters)
    have = set(quarters["quarter_end"])
    rows, notes = [], []
    nse = nse_figures() if os.path.exists(NSE_CSV) else {}
    fin = financials()
    from src.loaders.nse_classification import levels_map
    named = set(levels_map().get("NSE_Macro") or {})
    for qe in sorted(q for q in have if year_before(q) in have):
        q = quarter_label(qe)
        n500 = members("nifty_500", qe)
        used500 = growth(values, n500, qe, "sales")["used"] if n500 else 0
        complete = bool(n500) and used500 >= COMPLETE_SHARE * len(n500)
        for key, label in [*INDICES.items(), *((k, k) for k in LATEST_ONLY)]:
            syms = members(key, qe)
            if not syms:
                continue
            size = (len(today_list(LATEST_ONLY[key])) if key in LATEST_ONLY else
                    len(members_on(index_history(key), qe, canonical=True) or ()))
            for field in FIELDS:
                for scope in SCOPES:
                    these = syms if scope == "all" else syms - fin
                    g = growth(values, these, qe, field)
                    for stat in ("agg", "median"):
                        v = g[stat]
                        rows.append({"quarter": q, "quarter_end": qe, "index": label, "measure": f"{field}_{stat}_yoy",
                                     "value_pct": None if v is None else round(v, 2), "members": len(these), "size": size,
                                     "used": g["used"], "complete": complete, "scope": scope,
                                     "unclassified": len(syms - named)})
                g = growth(values, syms, qe, field)
                theirs = nse.get((q, label, f"{'pat' if field != 'sales' else 'sales'}_agg_yoy"))
                if complete and label in GATED and theirs is not None and g["agg"] is not None \
                        and abs(g["agg"] - theirs) > GROSS_PTS:
                    notes.append(f"{q} {label} {field}: ours {g['agg']:.1f} NSE {theirs:.1f} | " +
                                 "; ".join(f"{s} {b:.0f}->{n:.0f} ({c:+.2f})" for s, n, b, c in g["top"]))
    out = pd.DataFrame(rows)
    if len(out) and out["complete"].any():          # a latest-only index: the newest complete quarter and after
        newest = out[out["complete"]]["quarter_end"].max()
        out = out[~(out["index"].isin(LATEST_ONLY) & (out["quarter_end"] < newest))].reset_index(drop=True)
    return out, notes


R2_DATASET = "fundamentals/screener_quarters"   # the full history; the repo keeps the pages' copy only
MISSING_CSV = os.path.join(ROOT, "data", "reference", "screener_missing.csv")      # S420: the companies read beyond the site's lists


def not_for_the_pages(keep: set[str], path: str | None = None) -> set[str]:
    """The companies scripts/screener_missing.py read into the stores that no list of the site has (`keep`): they stay out of the pages' two copies.
    The new pages take the newest quarter that 6 of 10 companies of the file have (src/newlook/lib/profits.py quarter_of), and nobody reads these
    companies again each quarter: with 1,100 of them in the file all pages would stand at the quarter they were read in. One that comes onto a list
    is in `keep` and so in the copies, with all it has in the store."""
    path = path or MISSING_CSV
    return set(pd.read_csv(path, usecols=["code"], dtype=str, keep_default_na=False)["code"]) - set(keep) if os.path.exists(path) else set()


def read_store(path: str | None, from_r2: bool, quarters_csv: str) -> pd.DataFrame | None:
    """Every quarter kept so far: R2's published store first (owner, 25 Nov 2026: "storing in R2 so we can have own
    history getting build up"), else a local store, else the repo's copy (the first run seeds R2 from it)."""
    if from_r2:
        try:
            from src.storage.r2 import R2Archive, R2Config
            from src.storage.reader import R2DatasetReader
            reader = R2DatasetReader(R2Archive(R2Config.from_env()))
            got = reader.read_parquet(reader.resolve_current(R2_DATASET))
            print(f"R2 {R2_DATASET}: {len(got)} rows, {got['symbol'].nunique()} companies")
            return got.drop(columns=["as_of"], errors="ignore")
        except FileNotFoundError:
            print(f"R2 {R2_DATASET}: nothing published yet; starting from the repo's copy")
    if path and os.path.exists(path):
        return pd.read_parquet(path).drop(columns=["as_of"], errors="ignore")
    return pd.read_csv(quarters_csv) if os.path.exists(quarters_csv) else None


def write_store(quarters: pd.DataFrame, path: str, as_of: str) -> None:
    """Parquet, zstd, text columns as categories: about a fifth of the CSV's size. `as_of` dates the R2 revision."""
    out = quarters.copy()
    for c in ("symbol", "basis", "sales_label", "fetched"):
        out[c] = out[c].astype("category")
    out["quarter_end"] = pd.to_datetime(out["quarter_end"])
    if "superseded_on" in out.columns:
        out["superseded_on"] = pd.to_datetime(out["superseded_on"])
    out["as_of"] = pd.Timestamp(as_of)
    out.to_parquet(path, index=False, compression="zstd")


def publishable(out: pd.DataFrame) -> pd.DataFrame:
    """Complete quarters, and the newest one after them while it comes in (owner, 25 Nov 2026: "Show partial one"),
    once one in ten Nifty 500 companies have reported it."""
    if out.empty:
        return out
    done_q = out[out["complete"]]["quarter_end"].max() if out["complete"].any() else ""
    later = out[(~out["complete"]) & (out["quarter_end"] > done_q)]
    if not len(later):
        return out[out["complete"]]
    newest = later["quarter_end"].max()
    n500 = later[(later["quarter_end"] == newest) & (later["index"] == "Nifty 500") & (later["measure"] == "sales_agg_yoy")
                 & (later["scope"] == "all" if "scope" in later else True)]
    if len(n500) and n500["used"].iloc[0] >= PARTIAL_SHARE * n500["size"].iloc[0]:
        return out[out["complete"] | (out["quarter_end"] == newest)]
    return out[out["complete"]]


def _nothing_new(cache: str, since: str, newest: str, keep: set[str]) -> int:
    """No row to write (S263 B3, #719: 28 Nov read 2 pages and failed without naming them). Each page is named
    with why it gave nothing. Pages that parsed but hold no quarter since `since`, or a company outside the
    universe (`keep`), are a quiet week (a warning, exit 0), as is a week with no page due (S311: the fetch step has
    already failed a run Screener stopped); no page that parses at all is a fault (exit 1)."""
    manifest = read_manifest(cache) or {}
    if not manifest:
        print("No page was due this week; nothing written")
        return 0
    data, basis = company_data(cache, manifest, newest)
    pages = sorted(manifest)
    for sym in pages[:50]:
        if sym not in data:
            why = basis.get(sym, "page did not parse")
        elif sym not in keep:
            why = "not in the universe"
        else:
            newest = max(data[sym].rows) if data[sym].rows else "none"
            why = f"no quarter on or after {since} (newest {newest})"
        print(f"  {sym}: {why}")
    if data:
        print(f"::warning::{len(data)} of {len(pages)} page(s) parsed, none with a new quarter; nothing written")
        return 0
    print(f"::error::none of {len(pages)} page(s) parsed; nothing written")
    return 1


def build(cache: str, quarters_csv: str = QUARTERS_CSV, earnings_csv: str = EARNINGS_CSV, store: str | None = None,
          from_r2: bool = False, *, universe) -> int:
    """`universe` gives the stocks kept: the site's own lists and the index members (widen_to_every_listed_stock)."""
    today = date.today().isoformat()
    if late := _rules.overdue_review(today):   # the weekly run is the one watch on NSE's review (S322 G6)
        print(f"::warning::NSE's Corporate Earnings Review for {_rules.quarter_label(late)} is due and not in "
              "data/reference/nse_earnings_review.csv: look at NSE's Market Reports page "
              "(scripts/nse_earnings_review.py adds an issue)")
    stored = read_store(store, from_r2, quarters_csv)
    if stored is not None:
        stored = stored.assign(quarter_end=pd.to_datetime(stored["quarter_end"]).dt.strftime("%Y-%m-%d"))
    filed = filed_quarter(date.today())
    # Thirteen quarter ends up to the last one every company has reported, not up to the last one on the calendar: on the first Saturday after a
    # quarter nobody has reported it yet, and the file would lose the quarter of three years ago that the pages still compare with.
    since = quarter_ends(date.fromisoformat(filed) + timedelta(days=1))[0]
    new = page_rows(cache, today, since, filed)
    # Keep the universe's stocks: the site's own lists and the index members (a test of the universe function's
    # __name__ that stood here was always true, S264 C12-035).
    keep = set(universe())
    new = [r for r in new if r["symbol"] in keep]
    if not new:
        return _nothing_new(cache, since, filed, keep)
    quarters = merge(stored, new, today)
    restated = quarters[quarters["superseded_on"].astype(str) == today]
    print(f"restated this run: {len(restated)} company-quarter(s)" + (" (" + ", ".join(
        f"{r.symbol} {r.quarter_end}" for r in restated.head(20).itertuples()) + ")" if len(restated) else ""))
    if store:
        write_store(quarters, store, today)
        print(f"wrote {store} ({os.path.getsize(store) / 1024:.0f} KB, every quarter kept)")
    # The pages' copy: the quarters the Stock page and the Indices build can use (13 back), not the whole history.
    now = plain_zero(current_rows(quarters))
    now = now[~now["symbol"].isin(not_for_the_pages(keep))]
    now[now["quarter_end"] >= since].to_csv(quarters_csv, index=False, quoting=csv.QUOTE_MINIMAL)
    out, notes = earnings(now)
    out = publishable(out)
    out["as_of"] = str(now["fetched"].max())
    plain_zero(out).to_csv(earnings_csv, index=False)
    print(f"wrote {quarters_csv} ({len(now)} rows, {now['symbol'].nunique()} companies) and "
          f"{earnings_csv} ({len(out)} rows)")
    done = out["quarter"].unique().tolist()
    print(f"complete quarters (>= {COMPLETE_SHARE:.0%} of the Nifty 500's members): {', '.join(done)}")
    print(f"NSE check: {len(notes)} reading(s) over {GROSS_PTS} points (a report, not a gate)")
    for n in notes:
        print("  " + n)
    return 0


# ── Which pages this week (owner, 25 Nov 2026: "keep our weekly run intelligent ... if it have latest Q results,
#    don't fetch it again and again every Saturday") ──────────────────────────────────────────────────────────────

CALENDAR_CSV = os.path.join(ROOT, "data", "results_calendar.csv")   # NSE's board meetings, nightly


def due_quarter(today: date) -> tuple[str, date]:
    """The latest quarter end before today, and its filing deadline: SEBI LODR Reg 33 gives 45 days after a quarter,
    60 after the March quarter (the year's audited results)."""
    qe = quarter_ends(today, years=1)[-1]
    end = date.fromisoformat(qe)
    return qe, end + pd.Timedelta(days=60 if end.month == 3 else 45)


def filed_quarter(today: date) -> str:
    """The newest quarter end whose filing deadline has passed: every company's results for it are due in. A consolidated
    table without it has stopped (screener_quarters.stale); before the deadline it may only be late."""
    qe, deadline = due_quarter(today)
    return qe if today > deadline else quarter_ends(today, years=1)[-2]


LATE_REREAD_DAYS = 28       # rule (5): a page still without a quarter past its deadline is read once in four weeks


# Rule (3) waits this long after the quarter ends (S310 P6, audit U12-02): no company files in its first days, and by
# then most have announced their results meeting, which rule (2) follows.
NO_CALENDAR_WAIT_DAYS = 21


def pages_to_read(candidates: list[str], stored: pd.DataFrame | None, calendar: pd.DataFrame | None,
                  today: date, listed: set[str] | None = None) -> tuple[list[str], dict[str, int]]:
    """A stock's page is read when:
    (1) we hold nothing for it, and it is in `listed` (NSE's equity list or one of the site's lists; None: any stock):
        a past member since delisted whose page has no quarter we keep would otherwise be "new" every Saturday
        (S311, audit U12-03: TATAMTRDVR, whose page ends at Dec 2013, was the whole due list on 19 Dec 2026);
    (2) it lacks the due quarter and NSE's calendar shows a results meeting since we last read it;
    (3) it lacks the due quarter, the calendar has no results meeting for it dated after the quarter end (held or
        announced), and the filing window is open, from NO_CALENDAR_WAIT_DAYS after the quarter end (S310 P6: a
        meeting announced for a later date, or one from the quarter before, read as "no calendar", so from the
        first Saturday of January almost every page was read each week);
    (4) once a quarter, the first run after the filing deadline, if we last read it before then: restated quarters
        and late filers are caught;
    (5) it lacks a quarter whose deadline has passed (filed_quarter): once in LATE_REREAD_DAYS, for a company that files late or whose
        results moved to its other table (F94; about 20 listed stocks, so HATSUN no longer waits three months for rule (4)).
    Otherwise it is skipped: it already has the due quarter, or it has no results to give yet. Given up: a company
    that files without appearing in NSE's calendar in the first three weeks is read a week or two later; (4) still
    reads every page."""
    qe, deadline = due_quarter(today)
    filed = filed_quarter(today)
    last, latest = {}, {}
    if stored is not None and len(stored):
        g = stored.groupby("symbol")
        last = g["fetched"].max().astype(str).to_dict()
        latest = g["quarter_end"].max().astype(str).str[:10].to_dict()
    meetings: dict[str, list[str]] = {}
    after_qe: set[str] = set()      # a results meeting dated after the quarter end, held or announced
    if calendar is not None and len(calendar):
        results = calendar[calendar["results"] == 1]
        held = results[results["date"] <= today.isoformat()]
        for sym, d in zip(held["symbol"], held["date"]):
            meetings.setdefault(str(sym), []).append(str(d))
        after_qe = set(results.loc[results["date"].astype(str) > qe, "symbol"].astype(str))
    window_opens = date.fromisoformat(qe) + timedelta(days=NO_CALENDAR_WAIT_DAYS)
    out, why = [], {"new": 0, "results announced": 0, "window, no calendar": 0, "quarterly refresh": 0, "late, read again": 0, "skipped": 0,
                "delisted, nothing held": 0}
    for sym in candidates:
        seen = last.get(sym)
        if seen is None:
            if listed is not None and sym not in listed:
                why["delisted, nothing held"] += 1
                continue
            reason = "new"
        elif today >= deadline and seen < deadline.isoformat():
            reason = "quarterly refresh"
        elif latest.get(sym, "") < qe and any(d >= seen for d in meetings.get(sym, [])):
            reason = "results announced"
        elif latest.get(sym, "") < qe and sym not in after_qe and window_opens <= today <= deadline:
            reason = "window, no calendar"
        elif (latest.get(sym, "") < filed and (listed is None or sym in listed)
              and today >= date.fromisoformat(seen[:10]) + timedelta(days=LATE_REREAD_DAYS)):
            reason = "late, read again"
        else:
            why["skipped"] += 1
            continue
        why[reason] += 1
        out.append(sym)
    return out, why


SERIES_SUFFIX = re.compile(r"\.[A-Z0-9]{1,3}$")     # ATLPP.E1, AARTISURF.P1, BIRET.RR: a partly-paid or unit line


def canonical_symbols(symbols, renames: dict[str, str], listed: set[str]) -> tuple[list[str], dict[str, str]]:
    """Each symbol as NSE lists it today, so every company has a page (owner, 25 Nov 2026: "check screener website with
    company names etc first"): a renamed ticker follows NSE's symbol-change file (AKZOINDIA -> JSWDULUX, BARBEQUE ->
    UFBL, ABCOTS -> ABCIND); a TradingView spelling takes NSE's (BAJAJ_AUTO -> BAJAJ-AUTO); a partly-paid or unit line
    (.P1, .E1, .RR) is the same company as its parent, whose page is read anyway. Returns the symbols and why each
    one changed or went."""
    out, why = set(), {}
    for sym in symbols:
        s = sym
        if SERIES_SUFFIX.search(s):
            why[sym] = "a partly-paid or unit line of " + SERIES_SUFFIX.sub("", s)
            continue
        if "_" in s and s.replace("_", "-") in listed:
            s = s.replace("_", "-")
        if s not in listed and renames.get(s) in listed:
            s = renames[s]
        if s != sym:
            why[sym] = f"read as {s}"
        out.add(s)
    return sorted(out), why


def site_lists() -> set[str]:
    """The stocks the site ranks and shows, from NSE's own index files (the 750, the Nifty 1000) and the Nano list
    built from NSE's: not TradingView's classification file, whose old tickers and spellings (AKZOINDIA, BAJAJ_AUTO,
    ATLPP.E1) were 315 of its 2,404 symbols (owner, 25 Nov 2026: "If you are using NSE CSV to build latest universe,
    this issue would not be there"). NSE's placeholder rows (DUMMYHEG) are not companies."""
    from scripts.nse_classification import LISTS
    out: set[str] = set()
    for path in LISTS.values():
        if os.path.exists(path):
            out |= set(pd.read_csv(path)["Symbol"].astype(str).str.strip().str.upper())
    return {s for s in out if s and s != "NAN" and not s.startswith("DUMMY")}


def widen_to_every_listed_stock(quarters: list[str]):
    """Pages for every stock the site lists, not only the index members on `quarters` (owner, 25 Nov 2026: the Stock
    page's results table, "Go ahead"): the indices still add up their own members only. Each symbol is read as NSE
    lists it today (a past member renamed since, BARBEQUE -> UFBL), and names come from NSE's equity list for the
    name search. Returns the two functions: the symbols to read and keep, and symbol -> company name."""
    from src.loaders import nse_identity as ni
    equity = pd.read_csv(ni.EQUITY_L)
    equity.columns = [c.strip() for c in equity.columns]
    nse_names = dict(zip(equity["SYMBOL"].str.strip(), equity["NAME OF COMPANY"].str.strip()))
    res = ni.resolve()
    renames = dict(zip(res["old"], res["new"]))
    shown = site_lists()

    def universe():
        syms, why = canonical_symbols(set(index_members(INDICES, quarters)) | shown, renames, set(nse_names))
        if why:
            print(f"{len(why)} symbol(s) read another way: " + "; ".join(f"{k} {v}" for k, v in sorted(why.items())))
        return syms

    return universe, lambda: {**nse_names, **list_names()}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("step", choices=["fetch", "build"])
    ap.add_argument("--cache", required=True, help="a directory outside the repository for the raw pages")
    ap.add_argument("--pause", type=float, default=1.5)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--store", help="build: the full-history parquet to read and write (published to R2)")
    ap.add_argument("--from-r2", action="store_true", help="build: start from R2's published store")
    ap.add_argument("--all", action="store_true", help="fetch: every page, not only those due (pages_to_read)")
    args = ap.parse_args(argv)
    if os.path.abspath(args.cache).startswith(ROOT + os.sep):
        ap.error("--cache must be outside the repository")
    ends = quarter_ends(date.today())
    universe, names = widen_to_every_listed_stock(ends)
    if args.step == "fetch":
        symbols = universe()
        if not args.all:
            stored = pd.read_csv(QUARTERS_CSV) if os.path.exists(QUARTERS_CSV) else None
            cal = pd.read_csv(CALENDAR_CSV) if os.path.exists(CALENDAR_CSV) else None
            chosen, why = pages_to_read(symbols, stored, cal, date.today(), listed=set(names()))
            print(f"due quarter {due_quarter(date.today())[0]}, deadline {due_quarter(date.today())[1]}: "
                  f"{len(chosen)} of {len(symbols)} pages to read; " + ", ".join(f"{k} {v}" for k, v in why.items()))
            symbols = chosen
        fetch(args.cache, max(args.pause, 1.5), args.limit, symbols, names(), filed_quarter(date.today()))
        if args.limit:
            return 0
        got = read_manifest(args.cache)
        ok = sum(1 for v in got.values() if v.get("status") == 200)
        want = len(symbols)
        print(f"{ok} of {want} pages read")
        if want == 0:
            return 0
        # Screener stopped the run (403, or a 429 that did not clear): build nothing, show red.
        return 0 if ok >= COMPLETE_SHARE * want else 1
    return build(args.cache, store=args.store, from_r2=args.from_r2, universe=universe)


if __name__ == "__main__":
    sys.exit(main())
