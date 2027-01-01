#!/usr/bin/env python3
"""What kind of owner each company has, from the file it sends the exchange every quarter: data/reference/nse/owner_kinds.csv (S400)

    python scripts/build_owner_kinds.py build --lines nse_owner_files.parquet [--lines bse.parquet]     # from the filings read once
    python scripts/build_owner_kinds.py renew [--most 60]                                               # the filings since that say something new

The file names each "promoter", his part and his kind (people, the Government, a company, a trust), and for a holding company or a trust the people
who stand behind it. The rules are in docs/archive/S359_COMPANIES/rules.md, section 4; `kind_of` is all of them. No private person's name is kept.

One row a company: ticker, kind, name, part, all, day, filed, why.
  kind    government, parent, family, persons, person, trust, none (it names no promoter), unknown
  name    of a parent: the company; of a government: "India" or the state; of a family: "founding" where the company has borne its name since it listed
  through a state's holding through another company: that company
  part    what the named one holds in its own name, in % of all shares; all: what all promoters hold; day: the count is of this day; filed: sent
  why     what in the file said so, for a second reader

`renew` rides in nse_reference_sync.yml each night, beside the founders' part, and commits with it. The exchange's list of filings (one request) says
what part the promoters of each company hold; a filing is opened only where that part has changed since ours, where the company is new to us, or after
a year. At most `--most` a night, 1.5 seconds apart; the end at the third refusal in a row. Companies NSE has no filing of are asked of BSE.

Read by: src/loaders/owner_kinds.py (the stock page: who holds it).
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.loaders import owner_kinds  # noqa: E402

EQUITY = ROOT / "data" / "reference" / "nse" / "equity_l.csv"
RENAMED = ROOT / "data" / "reference" / "nse" / "namechange.csv"
DAYS, MOVED = 100, .1       # the list asked for each night goes back so far, over a whole quarter: what one night leaves the next one takes; in % of all shares
LINES = {"NameOfTheCompany", "WhetherTheListedEntityIsPublicSectorUndertaking", "NameOfTheShareholder", "ShareholdingAsAPercentageOfTotalNumberOfShares", "CategoryOfOtherIndianShareholders",
         "CategoryOfOtherForeignShareholders", "NameOfSignificantBeneficialOwners", "NameOfRegisteredOwner", "NationalityOfSignificantBeneficialOwners"}
# the promoters' tables of the file -> what stands in them
TABLES = {"IndividualsOrHUF": "person", "NonResidentIndividualsOrForeignIndividuals": "person", "CentralGovernmentOrStateGovernments": "state", "OthersIndianShareholders": "indian", "IndianFinancialInstitutionsOrBanks": "indian",
          "OtherForeignShareholders": "foreign", "ForeignPortfolioInvestor": "foreign"}
LEGAL = re.compile(r"\b(private|pvt|limited|ltd|llp|inc|incorporated|corp|plc|p|l|the|company|co|and)\b")
BUSINESS = re.compile(r"\b(limited|ltd|corporation|corpn|company|co|industries|bank|tidco|nigam)\b", re.I)
COMPANY = re.compile(r"\b(limited|ltd|pvt|private|llp|inc|plc|corporation|corp|gmbh|ag|bv|nv|sa|trust|holdings?|company|investments?|partners|fund|lp|llc|government|president)\b", re.I)
PEOPLE = re.compile(r"\b(family|huf|h u f|karta|partner(s|ship)?|firm|relatives?)\b", re.I)
# words of a person's name that say nothing of his family
COMMON = set(re.findall("[a-z]+", """kumar kumari singh kaur devi lal bhai ben shri smt shrimati mrs miss master late karta huf trust trustee trustees family private limited behalf ram rani bai
beneficiary benefit partner partners firm jointly with holding holdings through its and the prasad chandra nath rao raj dev das mohan krishna estate legal heirs minor guardian bin dua"""))
STATES = {x.lower(): x for x in ("Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jammu and Kashmir", "Jharkhand", "Karnataka",
          "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh",
          "Uttarakhand", "West Bengal", "Delhi", "Puducherry", "Ladakh")} | {"tamilnadu": "Tamil Nadu", "jammu & kashmir": "Jammu and Kashmir", "orissa": "Odisha"}


def plain(name: str) -> str:
    """A name to compare by: small letters, no marks, no legal form."""
    return " ".join(LEGAL.sub(" ", re.sub(r"[^a-z0-9 ]+", " ", str(name).lower().replace("&", " and "))).split())


def read(lines: list[tuple]) -> dict:
    """The promoters of one filing: lines are (element, start, end, member, value)."""
    table: dict[str, dict[str, str]] = {}
    for line, _, _, part, value in lines:
        table.setdefault(part, {}).setdefault(line, value)
    head, who, behind = table.get("", {}), [], []
    for part, of in table.items():
        name = (of.get("NameOfTheShareholder") or "").strip()
        where = TABLES.get(re.sub(r"_?Context\d+$", "", part))
        if name and where:
            kind = of.get("CategoryOfOtherIndianShareholders") or of.get("CategoryOfOtherForeignShareholders") or ""
            who.append({"name": " ".join(name.split()), "where": where, "kind": kind, "part": _part(of)})
        elif part.startswith("DetailsOfSBO") and of.get("NameOfSignificantBeneficialOwners"):
            behind.append({"person": of["NameOfSignificantBeneficialOwners"], "owner": of.get("NameOfRegisteredOwner", ""), "indian": of.get("NationalityOfSignificantBeneficialOwners", "") == "India"})
    return {"company": head.get("NameOfTheCompany", ""), "public_sector": head.get("WhetherTheListedEntityIsPublicSectorUndertaking") == "true", "all": _part(table.get("ShareholdingOfPromoterAndPromoterGroupMember", {})),
            "who": sorted(who, key=lambda x: -x["part"]), "behind": behind}


def _part(of: dict) -> float:
    """% of all shares; the file has a fraction."""
    try:
        return round(100 * float(of.get("ShareholdingAsAPercentageOfTotalNumberOfShares") or 0), 4)
    except ValueError:
        return 0.0


def family(people: list[tuple[str, float]], trusts: bool = False) -> tuple[str, str]:
    """("family", the word they share) where one family's name is borne by those who hold most of it, else ("persons" or "person", "").

    people: (name, what he holds). A name stands in any order ("VACHANI KAMAL"), so a word counts wherever it stands, unless it is one of COMMON; a line
    may name several ("Mukesh Ambani Nita Ambani"). trusts: a trust among the holders is called the family's own."""
    each: dict[str, list] = {}
    for n, v in people:
        one = each.setdefault(plain(n), [[w for w in re.findall(r"[a-z]{3,}", n.lower()) if w not in COMMON], 0.0])
        one[1] += v
    if not each:
        return "persons", ""
    held = sum(v for _, v in each.values())
    for w, n in Counter(w for ws, _ in each.values() for w in ws).most_common():
        if n < 2:
            break
        its = sum(v for ws, v in each.values() if w in ws)
        if its > 2 / 3 * held if held else n > len(each) / 2:
            return "family", w
    several = len(each) > 1 or any(re.search(r",| and | & ", n) for n, _ in people)
    return ("family", "") if trusts else ("persons", "") if several and not (held and max(v for _, v in each.values()) >= .9 * held) else ("person", "")


def kind_of(f: dict, listed: dict[str, str], former: dict[str, set[str]] | None = None) -> dict:
    """{kind, name, through, part, why} of one filing (`read`). listed: {plain(name): name} of the companies of the exchange; former: {plain(name):
    the names a company had before}. The word founders is not in the file: see docs/archive/S359_COMPANIES/rules.md, O10."""
    out = {"kind": "unknown", "name": "", "through": "", "part": None, "why": ""}
    who, total = f["who"], f["all"]
    if total < .005:
        return out | {"kind": "none", "why": "no promoter holds a share" if who else "no promoter named"}
    behind: dict[str, list[dict]] = {}
    for b in f["behind"]:
        if not COMPANY.search(b["person"]):
            behind.setdefault(plain(b["owner"]), []).append(b)
    names = {plain(x["name"]) for x in who if x["where"] == "person"}
    people, companies, state, trusts, by_file = [], [], [], [], 0.0
    for x in who:
        n, here = plain(x["name"]), None
        some = behind.get(n) or next((v for k, v in behind.items() if k and len(k) > 8 and (k in n or n in k)), [])
        mine = [b for b in some if b["indian"] or plain(b["person"]) in names]
        if x["where"] == "state" or re.search(r"president of india|governor of|^government of|^govt", x["name"], re.I):
            here = state
        elif x["where"] == "person" or "Director" in x["kind"]:
            here = people if not COMPANY.search(x["name"]) or PEOPLE.search(x["name"]) else companies
        elif n in listed and "trust" not in n:
            here = companies
        elif mine or PEOPLE.search(x["name"]) or x["kind"] == "Partnership Firms":
            here, by_file = people, by_file + x["part"]
        elif x["kind"] == "Trusts" or re.search(r"\btrust\b", x["name"], re.I):
            here = trusts
        else:
            here = companies
        here.append(x | {"behind": sorted({" ".join(b["person"].split()) for b in mine})})
    of = {k: sum(x["part"] for x in v) for k, v in (("people", people), ("companies", companies), ("state", state), ("trusts", trusts))}
    first = companies[0] if companies else None
    if of["state"] > total / 2 or (f["public_sector"] and of["people"] < total / 10 and (state or first)):
        itself = [x for x in state if not BUSINESS.search(x["name"])]           # "Indian Oil Corporation" stands in the Government's table of Chennai Petroleum
        top = itself[0] if itself else None
        through = "" if top and of["state"] > 0 else tidy((state or companies)[0]["name"], listed, f["company"])
        return out | {"kind": "government", "name": government(top["name"]) if top else "", "through": through, "part": round(of["state"] or first["part"], 2),
                      "why": "the Government among the promoters" if of["state"] > total / 2 else "filed as a public sector company"}
    persons = [(b, x["part"] / len(x["behind"])) for x in people for b in x["behind"]] + [(x["name"], x["part"]) for x in people if not x["behind"]]
    is_listed = first is not None and plain(first["name"]) in listed
    namesake = next((x for x in companies if x["part"] >= 1 and f["company"] and _first(x["name"]) == _first(f["company"])), None)
    if namesake and first and not is_listed and _first(first["name"]) != _first(f["company"]):
        first = namesake | {"part": first["part"]}              # Kennametal Inc holds 24 of Kennametal India, its Swiss company 51: the name a reader knows
    if first and (is_listed or of["people"] <= total / 3) and first["part"] > total / 2 and (is_listed or not (x_people(people) and first["where"] == "indian")):
        return out | {"kind": "parent", "name": tidy(first["name"], listed, f["company"]), "part": first["part"], "why": "a listed company" if is_listed else f"a company {'abroad' if first['where'] == 'foreign' else 'in India'}, nobody named behind it"}
    group = [x for x in companies if first and _first(x["name"]) == _first(first["name"])]
    if first and of["people"] <= total / 3 and sum(x["part"] for x in group) > total / 2 and not (x_people(people) and first["where"] == "indian"):
        return out | {"kind": "parent", "name": tidy(first["name"], listed, f["company"]), "part": first["part"], "why": "companies of one name"}
    theirs = of["people"] + sum(x["part"] for x in companies if x["where"] == "indian" and plain(x["name"]) not in listed) * bool(x_people(people)) + of["trusts"] * bool(people)
    if persons and theirs > 2 / 3 * total:
        kind, word = family(persons, any(re.search(r"\bfamily\b.*\btrust\b", x["name"], re.I) for x in people))
        founding = kind == "family" and len(word) > 3 and word in re.sub(r"['\u2019]s\b|[.,()]", " ", f["company"].lower()).split() and all(word in w.lower() for w in (former or {}).get(plain(f["company"]), ()))
        kind = "persons" if kind == "person" and of["people"] <= total / 2 else kind         # who stands behind the companies beside him, the file does not say
        why = "people" if of["people"] - by_file > total / 2 else "people behind its companies or trusts" if of["people"] > total / 2 else "people, and companies filed with them"
        return out | {"kind": kind, "name": "founding" if founding else "", "part": round(theirs, 2), "why": why}
    if of["trusts"] > total / 2:
        return out | {"kind": "trust", "name": tidy(trusts[0]["name"], listed, f["company"]), "part": trusts[0]["part"], "why": "a trust, nobody named behind it"}
    return out | {"why": "no one kind holds most of it"}


def _first(name: str) -> str:
    return (plain(name).split() or [""])[0]


def x_people(people: list[dict]) -> bool:
    """Whether people stand among the promoters with a share of their own, or behind a holder."""
    return any(x["part"] > 0 or x["behind"] for x in people)


def government(name: str) -> str:
    """"India" for the President of India, or the state; empty where the line does not say."""
    low = " ".join(re.sub(r"[^a-z& ]", " ", name.lower()).split())
    return next((v for k, v in STATES.items() if k in low), "India" if "india" in low else "")


FORMS = {"ag": "AG", "aktiengesellschaft": "AG", "gmbh": "GmbH", "se": "SE", "plc": "PLC", "inc": "Inc", "inc.": "Inc", "incorporated": "Inc", "corp": "Corp", "corp.": "Corp", "bv": "B.V.", "nv": "N.V.", "sa": "S.A.",
         "ab": "AB", "as": "A/S", "asa": "ASA", "oyj": "Oyj", "oy": "Oy", "kg": "KG", "spa": "S.p.A.", "sas": "S.A.S.", "llc": "LLC", "lp": "L.P.", "kgaa": "KGaA", "co": "Co", "co.": "Co"}
HERE = {"private": "Private", "pvt": "Private", "limited": "Limited", "ltd": "Limited", "lt": "Limited", "pte": "Pte", "llp": "LLP"}


def tidy(name: str, listed: dict[str, str], own: str = "") -> str:
    """A company's name as a page prints it: as the exchange writes it where it is listed, capitals in ordinary letters, without its legal form, unless it
    would then read like the name of the company it owns (`own`): "Unilever" of Hindustan Unilever, "Siemens AG" of Siemens."""
    from src.newlook.lib import names
    name = " ".join(listed.get(plain(name), name).split())
    name = re.sub(r"\s*\((formerly|erstwhile|previously|earlier|through)\b.*$", "", name, flags=re.I).strip(" .,")
    calm = names._calm(name)
    if calm != name:            # "COLGATE-PALMOLIVE" has two capitals
        calm = re.sub(r"(?<=[a-z]-)[a-z]", lambda m: m[0].upper(), calm)
    words = re.sub(r"\bA/S$", "AS", re.sub(r"\b([BNS])[. ]\s?([VA])$", r"\1\2", calm)).split()
    form = []
    while len(words) > 1 and (w := words[-1].strip("(),.").lower()) in FORMS | HERE:
        form.insert(0, (FORMS | HERE)[w])
        words.pop()
    words = ["Sri" if w == "SRI" else "The" if w == "THE" else w for w in words]
    bare = " ".join(words).strip(" .,-")
    return f"{bare} {' '.join(form)}" if form and plain(own).startswith(plain(bare)) else bare


# ── the file ──────────────────────────────────────────────────────────────────

def known() -> tuple[dict[str, str], dict[str, set[str]]]:
    """({plain name: name} of every company the exchange lists, {plain name: the names it had before})."""
    now = pd.read_csv(EQUITY, skipinitialspace=True, usecols=["NAME OF COMPANY"])["NAME OF COMPANY"]
    former: dict[str, set[str]] = {}
    for _, g in pd.read_csv(RENAMED, skipinitialspace=True).dropna(how="any").groupby("SYMBOL"):
        for new in set(g["NEW NAME OF THE COMPANY"]):
            former.setdefault(plain(new), set()).update(g["OLD NAME OF THE COMPANY"])
    return {plain(n): " ".join(str(n).split()) for n in now}, former


def row(symbol: str, day: str, filed: str, lines: list[tuple], listed: dict[str, str], former: dict[str, set[str]]) -> dict:
    f = read(lines)
    return {"ticker": symbol, **kind_of(f, listed, former), "all": round(f["all"], 2), "day": day, "filed": str(filed)[:10]}


def whose_state(d: pd.DataFrame, listed: dict[str, str]) -> pd.DataFrame:
    """Of a state holding through another company: which state, by that company's own row, where it has one."""
    codes = pd.read_csv(EQUITY, skipinitialspace=True, usecols=["SYMBOL", "NAME OF COMPANY"])
    code = {tidy(n, listed): s for s, n in zip(codes["SYMBOL"], codes["NAME OF COMPANY"], strict=True)}
    of = d[(d["kind"] == "government") & (d["through"] == "")].set_index("ticker")["name"].to_dict()
    need = (d["kind"] == "government") & (d["through"] != "")
    d.loc[need, "name"] = [n or of.get(code.get(t, ""), "") for n, t in zip(d.loc[need, "name"], d.loc[need, "through"], strict=True)]
    return d


def write(new: list[dict], out: Path) -> pd.DataFrame:
    """The rows there and the new ones in their place, by ticker."""
    old = owner_kinds.rows(out)
    parts = [x for x in (old, pd.DataFrame(new, columns=owner_kinds.COLUMNS)) if len(x)]
    d = pd.concat(parts, ignore_index=True).drop_duplicates("ticker", keep="last").sort_values("ticker")
    d = whose_state(d.fillna({"name": "", "through": ""}), known()[0])
    d["part"], d["all"] = d["part"].astype(float).round(2), d["all"].astype(float).round(2)
    d.to_csv(out, index=False, lineterminator="\n")
    return d


def build(files: list[Path], out: Path) -> int:
    """From the filings read once (columns as in scripts/collect_owner_files.py), one company after the other."""
    import pyarrow.parquet as pq
    listed, former = known()
    got: dict[tuple, list] = {}
    for p in files:
        for b in pq.ParquetFile(p).iter_batches(columns=["symbol", "quarter", "sent", "line", "start", "end", "part", "value"], batch_size=200_000):
            for s, q, sent, *line in zip(*(b.column(i).to_pylist() for i in range(8)), strict=True):
                if line[0] in LINES:
                    got.setdefault((s, q, sent or ""), []).append(tuple(line))
    rows = [row(s, q, sent, lines, listed, former) for (s, q, sent), lines in sorted(got.items())]
    d = write(rows, out)
    print(f"{len(rows):,} filings; {len(d):,} companies: {d['kind'].value_counts().to_dict()}")
    return 0


def due(filings: list[dict], held: pd.DataFrame, who: list[str], today: pd.Timestamp) -> list[dict]:
    """The filings to open: of companies new to us, those whose promoters' part is another one than in our row, and after a year each. Largest change first."""
    from scripts import collect_owner_files as files
    part = {(str(r.get("symbol")).strip(), str(r.get("xbrl"))): pd.to_numeric(r.get("pr_and_prgrp"), errors="coerce") for r in filings}
    have = held.set_index("ticker")[["all", "day"]].to_dict("index")
    out = []
    for r in files.wanted(filings, who):
        h, now = have.get(r["symbol"]), part.get((r["symbol"], r["url"]))
        if h is None:
            out.append((1e3, r))
        elif r["quarter"] > h["day"] and now is not None and pd.notna(now):
            moved = abs(float(now) - float(h["all"]))
            if moved >= MOVED or pd.Timestamp(h["day"]) < today - pd.DateOffset(years=1):
                out.append((moved, r))
    return [r for _, r in sorted(out, key=lambda x: -x[0])]


def renew(out: Path, most: int) -> int:
    import json
    import tempfile

    from scripts import collect_owner_files as files
    from src.core import nse_web
    from src.core.market_time import ist_today
    today = pd.Timestamp(ist_today())
    held = owner_kinds.rows(out)
    if held.empty:
        print("::warning::kinds of owners: no file to renew; `build` makes the first")
        return 1
    who = files.files.companies()
    try:
        s, base = nse_web.session_for(files.PAGE)
        r = s.get(f"{base}{files.PATH}", params={"index": "equities", "from_date": f"{today - pd.Timedelta(days=DAYS):%d-%m-%Y}", "to_date": f"{today:%d-%m-%Y}"}, timeout=90)
        filings = r.json() if r.status_code == 200 else None
    except (OSError, ValueError) as exc:
        print(f"::warning::kinds of owners: {type(exc).__name__}")
        return 1
    if not isinstance(filings, list):
        print(f"::warning::kinds of owners: no list of filings came back (HTTP {r.status_code})")
        return 1
    todo = due(filings, held, who, today)
    with tempfile.TemporaryDirectory() as folder:
        cache = Path(folder)
        files.files.fetch(s, todo[:most], cache, 3, files.lines)
        left = most - len(todo)
        # those NSE has no filing of: BSE, a few a night, when ours is of the quarter before last
        filed = {str(f.get("symbol")).strip() for f in filings}
        old = held[~held["ticker"].isin(filed) & held["ticker"].isin(who) & (pd.to_datetime(held["day"]) < today - pd.Timedelta(days=DAYS + 30))]["ticker"].tolist()
        if left > 0 and old:
            files.read_bse(cache, old[:min(left, 10)], 1.5)
        listed, former = known()
        import gzip
        new = [json.loads(gzip.decompress(p.read_bytes())) for p in sorted(cache.glob("*.json.gz"))]
    rows = [row(d["symbol"], d["quarter"], d["sent"], [tuple(x) for x in d["lines"]], listed, former) for d in new]
    before = held.set_index("ticker")
    for x in rows:
        was = before.loc[x["ticker"]] if x["ticker"] in before.index else None
        if was is not None and (was["kind"], was["name"]) != (x["kind"], x["name"]):
            print(f"{x['ticker']}: {was['kind']} {was['name']} -> {x['kind']} {x['name']}")
    print(f"kinds of owners: {len(filings):,} filings in {DAYS} days, {len(todo)} say something new, {len(rows)} read")
    if rows:
        write(rows, out)
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("what", choices=("build", "renew"))
    ap.add_argument("--lines", type=Path, action="append", default=[])
    ap.add_argument("--most", type=int, default=60)
    ap.add_argument("--out", type=Path, default=ROOT / "data" / owner_kinds.FILE)
    a = ap.parse_args(argv)
    return build(a.lines, a.out) if a.what == "build" else renew(a.out, a.most)


if __name__ == "__main__":
    raise SystemExit(main())
