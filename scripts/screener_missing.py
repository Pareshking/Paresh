"""The yearly and quarterly accounts of every company we have none of: who they are, the read of their pages, and how far it is (S420).

User, 1 January 2027: "first with Screener", and "All websites we have permission ... let's focus on launch": nothing is asked for before the
launch. Started by hand only (.github/workflows/screener_missing.yml); its first choice there is the dry run.

    python -I scripts/screener_missing.py list [--csv FILE]                      # who is missing, and why each is on the list
    python -I scripts/screener_missing.py done                                   # how far it is: the lists, and the Nifty 500 of each June
    python -I scripts/screener_missing.py ask   --cache DIR --dry-run            # what a run would ask for; asks for nothing
    python -I scripts/screener_missing.py ask   --cache DIR --pages 1200 --from-r2
    python -I scripts/screener_missing.py build --cache DIR --quarters Q.parquet --companies C.parquet --from-r2
    python -I scripts/screener_missing.py check --cache DIR                      # the checks alone, on any pages kept (screener_pages_keep.py unpack)

The list has three parts, in this order, each company once, under the code it had last (``follow``):
    a   in the Nifty 500 on a day since the end of June 2015, no longer listed on NSE: most Junes first, for a test from 2015 lacks them most
    b   listed on NSE today; those of the Nifty 500 since 2015 first, then those of any other index
    c   in an index we hold the lists of since 1997, no longer listed, the last to go first
A fourth, ``d``, is read only when it is asked for (``--parts abcd``): traded on NSE between 2011 and 2021 and in none of our indices.

The read itself is the weekly job's (screener_earnings.fetch): one page at a time, 1.5 seconds of pause or more, and the first refusal (HTTP
403 or 429, a login page, a page that asks for a person) ends it without a second try. The refusal is written where the read of every company
(screener_companies.py) has it too, one site, one stop: no such read goes on until a person says so (``--go-on``). The pages are kept on R2 as
they came (``PAGES``, screener_pages_keep.py); what is kept is never asked for again, and a mended reader builds from them without the site.

Writes: both stores of accounts on R2, in the form they have (``fundamentals/screener_companies``, ``fundamentals/screener_quarters``), and
data/reference/screener_missing.csv: a line for each company asked for, with the years and quarters it brought or why it has none. The pages'
two copies of the accounts do not grow: their rules count the companies in the file (screener_earnings.not_for_the_pages says which and why). A
company that comes onto a list of the site is in them from the next Saturday on, with all its years, and nothing has to be changed for it.
"""
from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date
from urllib.parse import unquote

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from scripts import screener_companies as companies  # noqa: E402
from scripts import screener_earnings as weekly  # noqa: E402
from scripts import screener_pages_keep as keep  # noqa: E402
from src.engine.index_universe import all_ever_members, index_history  # noqa: E402
from src.engine.membership import load_history, members_on  # noqa: E402
from src.loaders import nse_identity  # noqa: E402
from src.loaders import screener_company as company  # noqa: E402
from src.loaders.screener_quarters import _DATE_KEY, _ROW, _text, read_manifest  # noqa: E402

PAGES = "fundamentals/screener_missing_pages"           # R2: the raw pages of this read, all of them in each revision
OUT = weekly.MISSING_CSV
COLUMNS = ["code", "company", "part", "asked", "years_from", "years_to", "years", "quarters", "why_not", "note"]
REBUILD = os.path.join(ROOT, "nse_index_rebuild")
REFERENCE = os.path.join(ROOT, "data", "reference")
JUNES = [y for y in range(2015, date.today().year + 1) if date(y, 6, 30) <= date.today()]
ENOUGH = 495                        # of the 500, each June (user, 1 January 2027)
PAGE_SECONDS = 1.0                  # what a page takes beside the pause, measured on 31 December 2026 (screener_companies.py)
NO_ANSWER = "no answer"             # how the line of a company begins that is asked for again
# The same company under another code, which no list of changes has: the same name in NSE's own lists, the one gone before the other came. Two of
# them (MCDOWELL, TVSELEC) were merged into an empty company that took their name. The last four are a second kind of share, which has the
# accounts of the first; the page of one of them was read on 31 December 2026 and has none.
SAME = {"BINANIZINC": "BILVYAPAR", "DIGJAM": "DIGJAMLMTD", "ELGIRUBBER": "ELGIRUBCO", "FUTUREVENT": "FCONSUMER", "HTMT": "NDLVENTURE", "IPRINGS": "IPRINGLTD",
        "LLOYDMETAL": "LLOYDSME", "MCDOWELL": "UNITDSPR", "SPSL": "AJMERA", "SRIADIKARI": "AQYLON", "STDIND": "SIL", "STERLITIND": "STER", "SUMMIT": "SUMMITSEC", "TVSELEC": "TVSELECT",
        "FELDVR": "FEL", "GATECHDVR": "GATECH", "JISLDVREQS": "JISLJALEQS", "TATAMTRDVR": "TMPV"}


# ── who is missing ────────────────────────────────────────────────────────────

@dataclass
class Missing:
    code: str
    part: str                                               # "a", "b", "c" or "d"
    why: str
    names: list[str] = field(default_factory=list)          # every name we know it by, the last one first
    tries: list[str] = field(default_factory=list)          # the addresses to try, in order, before a search by name


def _table(*path: str) -> pd.DataFrame:
    return pd.read_csv(os.path.join(*path), dtype=str, keep_default_na=False, encoding="latin1" if path[-1] == "namechange.csv" else "utf-8", skipinitialspace=True)


def with_accounts(csv: str = companies.PAGES_CSV) -> dict[str, list[str]]:
    """The ends of the years of results each company has, oldest first."""
    t = pd.read_csv(csv, usecols=["symbol", "part", "period_end", "months"])
    t = t[(t["part"] == "accounts") & t["months"].notna()]
    return t.sort_values("period_end").groupby("symbol")["period_end"].apply(list).to_dict()


def listed() -> dict[str, str]:
    """NSE's list of today: code -> name."""
    t = _table(REFERENCE, "nse", "equity_l.csv")
    return dict(zip(t["SYMBOL"].str.strip(), t["NAME OF COMPANY"].str.strip()))


def endings() -> pd.DataFrame:
    """How the shares that are gone went: code, how, continues_as, last_trade."""
    both = [_table(REBUILD, "pre2010", "endings.csv"), _table(REBUILD, "endings_2010.csv")]
    return pd.concat(both, ignore_index=True)[["company", "last_trade", "how", "continues_as"]].drop_duplicates("company", keep="last").set_index("company")


class Codes:
    """Every code of a company brought to the one it had last. A change of code, a new share after a reconstruction and the same security by its
    ISIN are one company; a merger is not: the company that went had accounts of its own, and a test of those years needs them."""

    def __init__(self, stop: set[str]):
        self.stop = stop            # at a code listed today, or one we have accounts of, there is nothing more to follow
        same, gone = nse_identity.resolve(), endings()
        gone = gone[(gone["continues_as"] != "") & (gone["how"] != "merged")]
        with open(os.path.join(ROOT, "data", "nse_prices", "notes.json"), encoding="utf-8") as fh:
            own = json.load(fh)["renames"]
        old, early = _table(REBUILD, "shares", "old_tickers.csv"), {}
        for r in _table(REBUILD, "pre2010", "names.csv").itertuples():
            codes = r.nse_tickers.split()
            early.update({c: r.ticker_in_2010_list or codes[-1] for c in codes if c != (r.ticker_in_2010_list or codes[-1])})
        self.steps = [dict(zip(same["old"], same["new"])), {o: n["new_symbol"] for o, n in own.items()},
                      {o: n["new_symbol"] for o, n in (load_history().get("aliases") or {}).items()}, gone["continues_as"].to_dict(), dict(zip(old["old"], old["today"])), early, SAME]

    def follow(self, code: str) -> str:
        code = SAME.get(code, code)
        seen = [code]
        while code not in self.stop and (to := next((m[code] for m in self.steps if m.get(code) and m[code] not in seen), None)):
            code = to
            seen.append(code)
        return code


def names_known() -> dict[str, list[str]]:
    """Every name of each code in the files of the repository, for the search and to know a page by; NSE's last name first."""
    out: dict[str, list[str]] = defaultdict(list)

    def add(codes, names) -> None:
        for c, n in zip(codes, names):
            n = " ".join(str(n).split())
            if n and n not in out[str(c).strip()]:
                out[str(c).strip()].append(n)
    changed = _table(REFERENCE, "nse", "namechange.csv").iloc[:, :4].set_axis(["code", "old", "new", "day"], axis=1)
    changed = changed.assign(day=pd.to_datetime(changed["day"], format="%d-%b-%Y", errors="coerce")).sort_values("day", ascending=False, kind="stable")
    add(changed["code"], changed["new"])
    for path, code, name in ((("historical_industries.csv",), "NSE_SYMBOL", "COMPANY_NAME"), (("nse", "symbolchange.csv"), "NEW SYMBOL", "NAME OF THE COMPANY"),
                             (("nse", "symbolchange.csv"), "OLD SYMBOL", "NAME OF THE COMPANY")):
        t = pd.read_csv(os.path.join(REFERENCE, *path), dtype=str, keep_default_na=False, encoding="latin1").rename(columns=str.strip)
        add(t[code], t[name])
    for path, code, name in ((("events_raw.csv",), "symbol", "company"), (("reference", "inclexcl_crosscheck.csv"), "symbol", "nse_name")):
        t = _table(REBUILD, *path)
        add(t[code], t[name])
    early = _table(REBUILD, "pre2010", "names.csv")
    add(*zip(*((c, n) for cs, n in zip(early["nse_tickers"], early["name"]) for c in cs.split())))
    add(changed["code"], changed["old"])
    return out


def addresses() -> dict[str, list[str]]:
    """Code -> where else the site has or may have the page: the address once seen (historical_industries.csv), then the company's code on BSE."""
    out: dict[str, list[str]] = defaultdict(list)
    seen = _table(REFERENCE, "historical_industries.csv")
    for code, page in zip(seen["NSE_SYMBOL"], seen["SOURCE_URL"].str.extract(r"screener\.in/company/((?:id/)?[^/]+)/")[0]):
        if isinstance(page, str):
            out[code].append(page)
    bse = _table(REBUILD, "archive", "bse_codes.csv")
    for r in bse.assign(rows=pd.to_numeric(bse["rows"])).sort_values("rows", ascending=False).itertuples():
        out[r.company].append(r.code)
    return out


def _spells(history: dict, since: str) -> set[str]:
    """Every code an index had on a day since `since`."""
    days = [since, *(c["date"] for c in history["changes"] if c["date"] > since)]
    return set().union(*(members_on(history, d) or set() for d in days))


def wanted(parts: str = "abc", have: set[str] | None = None) -> list[Missing]:
    """The list, in the order of the read."""
    now, have = listed(), set(with_accounts()) if have is None else have
    codes, gone, five = Codes(set(now) | have), endings(), index_history("nifty_500")
    junes = Counter(k for y in JUNES for k in {codes.follow(s) for s in members_on(five, f"{y}-06-30")})
    of_500 = {codes.follow(s) for s in _spells(five, f"{JUNES[0]}-06-30")}
    lives = _table(REBUILD, "pre2010", "lives.csv")
    all_codes = all_ever_members() | set(lives["company"])
    index = {codes.follow(s) for s in all_codes}
    before: dict[str, list[str]] = defaultdict(list)        # a company's other codes: its names stand under those too
    isin = nse_identity.isin_history()
    isin = isin[isin["isin"].str.match(r"IN[E9].{4}01") & ~isin["symbol"].str.contains("DVR")]        # shares; no fund, right or second kind of share
    for s in sorted(all_codes | set(isin["symbol"])):
        before[codes.follow(s)].append(s)
    last = {**dict(zip(lives["company"], lives["last_trade"])), **{s: str(d)[:10] for s, d in isin.groupby("symbol")["last"].max().items()}, **gone["last_trade"].to_dict()}
    last_of = {k: max((last[s] for s in [k, *before[k]] if last.get(s)), default="") for k in before}
    names, known, ends = names_known(), addresses(), {"2009-12-31", str(isin["last"].max())[:10]}      # the last days of two of the files: no end of trading

    def one(part: str, k: str, why: str) -> Missing:
        own = [k, *(s for s in before[k] if s != k)]
        called = list(dict.fromkeys([*([now[k]] if k in now else []), *(n for s in own for n in names.get(s, []))]))
        also = [] if k in now else [a for s in own for a in known.get(s, []) if a not in now and a not in have]        # the page of a company we have or ask for anyway is not its own
        tries = list(dict.fromkeys([*(a for a in also if not a.isdigit()), k, *(a for a in also if a.isdigit())]))[:3]
        return Missing(k, part, why, called, tries)

    def left(k: str) -> str:
        how = next((gone["how"][s] for s in [k, *before[k]] if s in gone.index), "not on NSE's list today")
        return how + (f", {'still traded' if last_of[k] in ends else 'last traded'} {last_of[k]}" if last_of[k] else "")

    def in_500(k: str) -> str:
        return f"in the Nifty 500 on {junes[k]} of {len(JUNES)} Junes since {JUNES[0]}" if junes[k] else f"in the Nifty 500 between two Junes since {JUNES[0]}"
    out, lacking = [], (of_500 | index | set(before)) - have - set(now)
    if "a" in parts:
        out += [one("a", k, f"{in_500(k)}; {left(k)}") for k in sorted(lacking & of_500, key=lambda k: (-junes[k], k))]
    if "b" in parts:
        out += [one("b", k, "listed on NSE" + (f"; {in_500(k)}" if k in of_500 else "; once in an index" if k in index else ""))
                for k in sorted(set(now) - have - set(SAME), key=lambda k: (k not in of_500, -junes[k], k not in index, k))]
    for part, group, why in (("c", index, "once in an index"), ("d", set(before) - index, "traded on NSE after 2010, in no index we hold")):
        if part in parts:
            out += [one(part, k, f"{why}; {left(k)}") for k in sorted(sorted((lacking & group) - of_500), key=lambda k: last_of[k], reverse=True)]
    return out


# ── the read ──────────────────────────────────────────────────────────────────

def pages_of(m: Missing) -> tuple[int, int]:
    """How many requests a company needs, the fewest and the most. One listed today has its page under its own code (679 of 679 of these looked up
    for nse_classification.csv), and 7 in 100 need the page of the company alone too. One that is gone has accounts that ended, so that second
    page is always looked at, and one that is not found under its codes is looked for by its name."""
    return (1, 2) if m.part == "b" else (2, len(m.tries) + (3 if m.names else 1))


def minutes_of(requests: float, pause: float) -> float:
    return requests * (pause + PAGE_SECONDS) / 60


def unpack_kept(cache: str) -> None:
    """The pages of the runs before, from R2. None there yet is the first run; any other fault stops the run, for it would ask for all again."""
    os.makedirs(cache, exist_ok=True)
    try:
        keep.unpack(keep.from_r2(os.path.join(cache, "pages.parquet"), PAGES), cache)
    except FileNotFoundError:
        print(f"R2 {PAGES}: nothing kept yet, the first run")


def answered(cache: str) -> dict:
    """The manifest of a cache without the companies that gave no answer (a fault of the line, a 5xx): those are asked for again."""
    got = read_manifest(cache) if os.path.exists(os.path.join(cache, "manifest.json")) else {}
    return {s: e for s, e in got.items() if e.get("status") in (200, 404)}


def read_out(path: str = OUT) -> pd.DataFrame:
    if not os.path.exists(path):
        return pd.DataFrame(columns=COLUMNS)
    return pd.read_csv(path, dtype={"years": "Int64", "quarters": "Int64"}, keep_default_na=False, na_values={"years": [""], "quarters": [""]})


def ask(cache: str, todo: list[Missing], pages: int, minutes: float, pause: float, *, dry_run: bool = False, go_on: bool = False, from_r2: bool = False,
        today: date | None = None, state_path: str = companies.STATE, out: str = OUT, get=None) -> int:
    day, pause = today or date.today(), max(pause, 1.5)
    state = companies.read_state(state_path)
    if state.get("refused") and not go_on:
        print(f"::{'warning' if dry_run else 'error'}::The site stopped the last read on {state.get('day')} ({state['refused']}). It goes on only when a person says so (go_on); nothing asked")
        if not dry_run:
            return 1
    if from_r2:
        unpack_kept(cache)
    got, told = answered(cache), read_out(out)
    told = set(told.loc[~told["why_not"].str.startswith(NO_ANSWER), "code"])
    if lost := told - set(got):
        print(f"::{'warning' if dry_run else 'error'}::{len(lost)} companies were read before and their pages are not in {cache}: start from R2 (--from-r2), or they would be asked for again")
        if not dry_run:
            return 1
    left = [m for m in todo if m.code not in got and m.code not in told]
    few, most = (sum(n) for n in zip(*(pages_of(m) for m in left))) if left else (0, 0)
    print(f"{len(todo)} companies on the list ({', '.join(f'{p} {n}' for p, n in Counter(m.part for m in todo).items())}), {len(todo) - len(left)} read, {len(left)} left: "
          f"{few} to {most} requests, {minutes_of(few, pause):.0f} to {minutes_of(most, pause):.0f} minutes at {pause:g} s of pause; this run: {pages} requests or {minutes:g} minutes at most")
    if dry_run:
        asks = 0
        for n, m in enumerate(left, 1):
            if asks >= pages:
                print(f"... and {len(left) - n + 1} more in later runs")
                break
            asks += pages_of(m)[0]
            print(f"{n:5d} {m.part} {m.code}: " + ", else ".join(f"{weekly.BASE}/company/{a}/consolidated/" for a in m.tries) + (f", else by the name {m.names[0]}" if m.names else "") + f" ({m.why})")
        print("A dry run: nothing was asked for")
        return 0
    if not left:
        print("Every company of the list has been read")
        return 0
    os.makedirs(cache, exist_ok=True)
    weekly._dump_json(got, os.path.join(cache, "manifest.json"))
    refused = weekly.fetch(cache, pause, None, [m.code for m in left], {m.code: m.names[0] for m in left if m.names}, weekly.filed_quarter(day), get=get or weekly.once,
                           minutes=minutes, pages=pages, tries={m.code: m.tries for m in left})
    if refused or state.get("refused"):
        companies.write_state(state_path, {**state, "day": day.isoformat(), "refused": refused})
    more = len(answered(cache)) - len(got)
    print(f"{more} companies read in this run, {len(left) - more} left")
    if refused:
        print(f"::error::The site stopped the read: {refused}. No read goes on until a person says so (go_on)")
    return 0


# ── what a page must be before its figures count ──────────────────────────────

_CRORE = re.compile(r"rs\.?\s*crore", re.I)
_H1, _TITLE = (re.compile(rf"<{t}[^>]*>(.*?)</{t}>", re.S | re.I) for t in ("h1", "title"))
_NOT_A_NAME = re.compile(r"\(\s*(?:merged|amalgamated|erstwhile|old|delisted)\s*\)|[-*]\s*(?:old|erstwhile|merge[d]?|arrangement)?\s*$", re.I)
NEAR, PART = 3, .05         # a year's profit and its four quarters: within ₹3 crore and 5 in 100, as 98.5% of the 2,354 years we hold are


def _key(name: str) -> str:
    text = re.sub(r"\blimited\b|\bltd\b|\bthe\b", " ", _NOT_A_NAME.sub(" ", name).lower().replace("&", " and "))
    return re.sub(r"[^a-z0-9]", "", re.sub(r"\bcompany\b|\bco\b", "co", text))


def name_on(page: str) -> str:
    """The company's name on its page: the first heading, else the title up to "share price"."""
    for found in (_H1.search(page), _TITLE.search(page)):
        if found and (said := re.split(r"\s+share price|\s+\|", _text(found.group(1)))[0].strip()):
            return said
    return ""


def same_company(said: str, names: list[str]) -> bool:
    """A page is that of a company where its name is one of those it had: the same letters, or the same first word and nearly the same letters ("HSBC
    InvestDirect" and "HSBC Invest Direct"; "Andhra Bank" is not "Bandhan Bank", nor "Tata Steel BSL" "Tata Steel"). In doubt it is not."""
    def first(name: str) -> str:
        return _key(name.split()[0]) if name.split() else ""
    a = _key(said)
    return any(a == (b := _key(n)) or first(said) == first(n) and difflib.SequenceMatcher(None, a, b).ratio() >= .9 for n in names if a)


def faults(page: str) -> list[str]:
    """Why no figure of a page may be taken: a table in another unit than crore, its dates out of order or one of them twice."""
    out = []
    for name in ("quarters", *company.ROWS):
        section = company._section(page, name)
        if not section or "<table" not in section:
            continue
        head, table = section.split("<table", 1)
        days = _DATE_KEY.findall((_ROW.findall(table) or [""])[0])
        if not days:
            continue
        if name not in ("ratios", "shareholding") and not _CRORE.search(_text(head)):
            out.append(f"{name}: not said to be in crore")
        if days != sorted(days):
            out.append(f"{name}: dates out of order")
        if len(days) != len(set(days)):
            out.append(f"{name}: a date twice")
    return out


def years_apart(years: pd.DataFrame, quarters: pd.DataFrame) -> list[str]:
    """The years whose profit is not near that of their four quarters, both on one basis. A finding to be looked at, not a fault: a company sets its
    year right after its last quarter."""
    q = {(str(d)[:10], b): v for d, b, v in zip(quarters["quarter_end"], quarters["basis"], quarters["net_profit"])}
    out = []
    for r in years[years["months"] == 12].itertuples():
        end = pd.Timestamp(r.period_end)
        four = [q.get(((end + pd.offsets.MonthEnd(-3 * k)).strftime("%Y-%m-%d"), r.basis)) for k in range(4)]
        if pd.notna(r.net_profit) and all(v is not None and v == v for v in four) and abs(r.net_profit - sum(four)) > NEAR + PART * abs(r.net_profit):
            out.append(f"profit of the year to {str(r.period_end)[:10]} {r.net_profit:g}, its four quarters {sum(four):g}")
    return out


# ── from the pages to the stores ──────────────────────────────────────────────

def _pages(cache: str, code: str) -> list[str]:
    out = []
    for kind in keep.KINDS:
        if os.path.exists(path := os.path.join(cache, f"{code}__{kind}.html")):
            with open(path, encoding="utf-8") as fh:
                out.append(fh.read())
    return out


def judge(cache: str, who: dict[str, Missing], have: set[str], today: date, on_nse: set[str] = frozenset()) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """(a line for each company asked for, the rows of its yearly tables, those of its quarters), the rows of sound pages only. A page under the code
    of a company we have (`have`), or of one on NSE's list today (`on_nse`), is never that of another."""
    newest, manifest = weekly.filed_quarter(today), read_manifest(cache)
    tables, told = companies.rows_of(cache, newest, today.isoformat())
    for (table, row), n in told["unknown"].most_common(20):
        print(f"::warning::a row this reader does not know, left out: {table} '{row}' on {n} page(s)")
    quarters = pd.DataFrame(weekly.page_rows(cache, today.isoformat(), "", newest), columns=weekly.QUARTER_COLS)
    quarters["fetched"] = quarters["symbol"].map(lambda s: manifest[s].get("read", today.isoformat()))
    years_of, quarters_of, lines, seen = dict(list(tables.groupby("symbol"))), dict(list(quarters.groupby("symbol"))), [], {}
    for code, entry in sorted(manifest.items()):
        m = who.get(code) or Missing(code, "", "")
        line = {"code": code, "company": m.names[0] if m.names else "", "part": m.part, "asked": entry.get("read"), "why_not": "", "note": ""}
        texts, status = _pages(cache, code), entry.get("status")
        ys, qs = years_of.get(code, tables.iloc[:0]), quarters_of.get(code, quarters.iloc[:0])
        ys = ys[(ys["part"] == "accounts") & ys["months"].notna()]
        page = unquote(str(entry.get("consolidated_url", "")).split("/company/")[-1].removesuffix("consolidated/").strip("/"))
        said = name_on(texts[0]) if texts else ""
        if status == 404:
            line["why_not"] = "the site has no page under " + " or ".join(m.tries or [code]) + (f", nor by the name {m.names[0]}" if m.names else "; we have no name to search by")
        elif not texts:
            line["why_not"] = f"{NO_ANSWER} (HTTP {status}): asked for again"
        elif page != code and (page in have or page in on_nse or page in manifest or page in seen):
            line["why_not"] = f"its page is that of {seen.get(page, page)}, " + ("whose accounts we have" if page in have else "read in its own line")
        elif m.part != "b" and m.names and not same_company(said, m.names):
            line["why_not"] = f"the page found is another company's, or its name could not be read: '{said}'"
        elif wrong := [f for t in texts for f in faults(t)]:
            line["why_not"] = "its page is not sound, no figure taken: " + "; ".join(dict.fromkeys(wrong))
        elif ys.empty:
            line["why_not"] = "its page has no yearly accounts"
        else:
            seen[page] = code
            apart = years_apart(ys, qs)
            line |= {"years_from": ys["period_end"].min(), "years_to": ys["period_end"].max(), "years": len(ys), "quarters": len(qs),
                     "note": "; ".join([*(["no name of ours to compare the page's with: " + said] if not m.names else []), *apart[:3], *([f"{len(apart) - 3} years more"] if len(apart) > 3 else [])])}
        lines.append(line)
    told = pd.DataFrame(lines, columns=COLUMNS).astype({"years": "Int64", "quarters": "Int64"})
    sound = set(told.loc[told["years"].notna(), "code"])
    return told, tables[tables["symbol"].isin(sound)], quarters[quarters["symbol"].isin(sound)]


def _not_older(new: pd.DataFrame, stored: pd.DataFrame | None, day: str) -> pd.DataFrame:
    """The rows of companies the store has no later reading of: the weekly job may have read one since its page was kept."""
    if stored is None or stored.empty:
        return new
    last = pd.to_datetime(stored[day], errors="coerce").groupby(stored["symbol"].astype(str)).max().dt.strftime("%Y-%m-%d").to_dict()
    return new[new["symbol"].map(lambda s: last.get(s, "")) <= new[day]]


def say(told: pd.DataFrame) -> None:
    got = told["years"].notna()
    print(f"{len(told)} companies asked for: {int(got.sum())} with yearly accounts, {int((~got).sum())} with a line why not")
    for why, n in told.loc[~got, "why_not"].str.replace(r"(?<=under ).*|(?<=that of ).*|(?<=be read: ).*|(?<=taken: ).*", "...", regex=True).value_counts().items():
        print(f"  {n:5d} {why}")
    for r in told[got & (told["note"] != "")].head(30).itertuples():
        print(f"  {r.code}: {r.note}")


def build(cache: str, quarters: str, tables: str, from_r2: bool, who: dict[str, Missing], today: date | None = None, out: str = OUT, have: set[str] | None = None) -> int:
    day = today or date.today()
    if not os.path.exists(os.path.join(cache, "manifest.json")) or not read_manifest(cache):
        print("No page is kept; nothing written")
        return 0
    told, years, qs = judge(cache, who, set(with_accounts()) if have is None else have, day, set(listed()))
    say(told)
    pages = told[~told["why_not"].str.startswith(("the site has no page", NO_ANSWER))]
    if len(pages) >= 5 and pages["years"].isna().mean() > .5:
        print("::error::more than half of the pages gave no accounts: the page has another form than this reader knows, or the wrong names were asked for. The pages are kept; "
              "mend the reader and build again, without asking the site. Nothing written")
        return 1
    stored, kept = companies.read_store(tables, from_r2), weekly.read_store(quarters, from_r2, weekly.QUARTERS_CSV)
    if stored is None or kept is None:
        print("::error::a store of accounts was not found: what was read now would take the place of all the others. Nothing written")
        return 1
    both = company.merge(stored, _not_older(years, stored, "read"), day.isoformat())
    company.write(both, tables, day.isoformat())
    all_quarters = weekly.merge(kept, _not_older(qs, kept, "fetched").to_dict("records"), day.isoformat())
    weekly.write_store(all_quarters, quarters, day.isoformat())
    told.to_csv(out, index=False)
    print(f"wrote {tables} ({both['symbol'].nunique()} companies, {stored['symbol'].nunique()} before), {quarters} ({all_quarters['symbol'].nunique()}, {kept['symbol'].nunique()} before) and {out}")
    return 0


# ── how far it is ─────────────────────────────────────────────────────────────

def done(parts: str = "abc", out: str = OUT, csv: str = companies.PAGES_CSV) -> bool:
    """Prints the three lists and the Nifty 500 of each June; True when every company has accounts or a line why not, and each June has enough."""
    have, told = with_accounts(csv), read_out(out).set_index("code")
    brought = told[told["years"].notna()]
    todo = wanted(parts, set(have))
    print(f"Yearly accounts of {len(have)} companies in {os.path.relpath(csv, ROOT)}, {len(brought.index.difference(list(have)))} more read since (S420)\n")
    print("| Part | Companies | With accounts now | A line why not | To be read |\n|---|---:|---:|---:|---:|")
    left = 0
    for part, label in (("a", "left the Nifty 500 since 2015, gone"), ("b", "listed on NSE today"), ("c", "gone since 1997, once in an index"), ("d", "gone, in no index")):
        if part in parts:
            codes = [m.code for m in todo if m.part == part]
            got = sum(c in brought.index for c in codes)
            why = sum(c in told.index and c not in brought.index and not told.at[c, "why_not"].startswith(NO_ANSWER) for c in codes)
            left += len(codes) - got - why
            print(f"| {part}: {label} | {len(codes)} | {got} | {why} | {len(codes) - got - why} |")
    now, five = set(listed()), index_history("nifty_500")
    codes = Codes(now | set(have))
    print(f"\n| 30 June | Members | With yearly accounts | Of those, a year that ended in the 15 months before | Without: gone / listed | {ENOUGH} or more |\n|---|---:|---:|---:|---:|---|")
    enough = True
    for y in JUNES:
        june = f"{y}-06-30"
        first = (pd.Timestamp(june) - pd.DateOffset(months=15)).strftime("%Y-%m-%d")
        members = {codes.follow(s) for s in members_on(five, june)}
        got = {k for k in members if k in have or k in brought.index}
        fresh = {k for k in got if any(first < d <= june for d in have.get(k, [])) or k in brought.index and brought.at[k, "years_from"] <= june and brought.at[k, "years_to"] > first}
        lack = members - got
        enough &= len(got) >= ENOUGH
        print(f"| {y} | {len(members)} | {len(got)} | {len(fresh)} | {len(lack - now)} / {len(lack & now)} | {'yes' if len(got) >= ENOUGH else 'no'} |")
    print(f"\nDone: {'yes' if enough and not left else 'no'} ({left} companies to be read)")
    return enough and not left


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("step", choices=["list", "done", "ask", "build", "check"])
    ap.add_argument("--parts", default="abc", help="which parts of the list, such as a, ab, abcd")
    ap.add_argument("--csv", help="list: also write it here, outside the repository")
    ap.add_argument("--cache", help="a directory outside the repository with the raw pages")
    ap.add_argument("--dry-run", action="store_true", help="ask: say what would be asked for, and ask for nothing")
    ap.add_argument("--pages", type=int, default=1200, help="ask: no company is begun after so many requests")
    ap.add_argument("--minutes", type=float, default=100, help="ask: nor after so many minutes")
    ap.add_argument("--pause", type=float, default=1.5, help="ask: seconds between two requests, 1.5 or more")
    ap.add_argument("--go-on", action="store_true", help="ask: go on although the site stopped a read before")
    ap.add_argument("--from-r2", action="store_true", help="ask: start from the pages kept on R2; build: from R2's two stores")
    ap.add_argument("--quarters", help="build: the store of quarters to read and write (published to R2)")
    ap.add_argument("--companies", help="build: the store of yearly tables to read and write (published to R2)")
    ap.add_argument("--state", default=companies.STATE)
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args(argv)
    if set(a.parts) - set("abcd"):
        ap.error("--parts takes a, b, c and d")
    if a.step == "done":
        done(a.parts, a.out)
        return 0
    if a.step in ("ask", "build", "check") and (not a.cache or os.path.abspath(a.cache).startswith(ROOT + os.sep)):
        ap.error("--cache is needed, outside the repository")
    if a.step == "check":
        who, now, names = {m.code: m for m in wanted("abcd")}, listed(), names_known()       # also the pages of companies we have: the rules are tried on them
        who |= {c: Missing(c, "", "", [n for n in (now.get(c), *names.get(c, [])) if n]) for c in read_manifest(a.cache) if c not in who}
        told, _, _ = judge(a.cache, who, set(), date.today())
        say(told)
        return 0
    todo = wanted(a.parts)
    if a.step == "list":
        for part, n in Counter(m.part for m in todo).items():
            print(f"{part}: {n}")
            for m in [m for m in todo if m.part == part][:10]:
                print(f"   {m.code} ({m.names[0] if m.names else 'no name'}): {m.why}")
        if a.csv:
            pd.DataFrame([{"code": m.code, "company": m.names[0] if m.names else "", "part": m.part, "why": m.why, "addresses": " ".join(m.tries)} for m in todo]).to_csv(a.csv, index=False)
        return 0
    if a.step == "ask":
        return ask(a.cache, todo, a.pages, a.minutes, a.pause, dry_run=a.dry_run, go_on=a.go_on, from_r2=a.from_r2, state_path=a.state, out=a.out)
    if not a.quarters or not a.companies:
        ap.error("build needs --quarters and --companies")
    return build(a.cache, a.quarters, a.companies, a.from_r2, {m.code: m for m in wanted("abcd")}, out=a.out)


if __name__ == "__main__":
    sys.exit(main())
