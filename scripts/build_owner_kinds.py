#!/usr/bin/env python3
"""What kind of owner each company has, from the file it sends the exchange every quarter: data/reference/nse/owner_kinds.csv (S400)

    python scripts/build_owner_kinds.py build --lines nse_owner_files.parquet [--lines bse.parquet]     # from the filings read once
    python scripts/build_owner_kinds.py renew [--most 60]                                               # the filings since that say something new

The file names each "promoter", his part and his kind (people, the Government, a company, a trust), and for a holding company or a trust the people
who stand behind it. The rules are in docs/archive/S359_COMPANIES/rules.md, section 4; `kind_of` is all of them. No private person's name is kept.

One row a company: ticker, kind, name, part, all, day, filed, why.
  kind    government, parent, owner (a company with less than half), family, persons, person, trust, together (two to five side by
          side), small (nobody holds a tenth), none (it names no promoter), unknown
  name    of a parent: the company; of a government: "India" or the state; of a family or people: nothing, no private person is named; of those side by side: each, with "; " between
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

from src.core import company_names  # noqa: E402
from src.loaders import owner_kinds  # noqa: E402

EQUITY = ROOT / "data" / "reference" / "nse" / "equity_l.csv"
BSE_MOST = 10
DAYS, MOVED = 100, .1       # the list asked for each night goes back so far, over a whole quarter: what one night leaves the next one takes; in % of all shares
SMALL = 10                  # under a tenth nobody has a large part: the exchange lets a promoter who holds no more stop being one (SEBI's listing rules, 31A)
LINES = {"NameOfTheCompany", "WhetherTheListedEntityIsPublicSectorUndertaking", "NameOfTheShareholder", "ShareholdingAsAPercentageOfTotalNumberOfShares", "CategoryOfOtherIndianShareholders",
         "CategoryOfOtherForeignShareholders", "NameOfSignificantBeneficialOwners", "NameOfRegisteredOwner", "NationalityOfSignificantBeneficialOwners"}
# the promoters' tables of the file -> what stands in them
TABLES = {"IndividualsOrHUF": "person", "NonResidentIndividualsOrForeignIndividuals": "person", "CentralGovernmentOrStateGovernments": "state", "OthersIndianShareholders": "indian", "IndianFinancialInstitutionsOrBanks": "indian",
          "ForeignInstitutions": "foreign", "OtherForeignShareholders": "foreign", "ForeignPortfolioInvestor": "foreign"}
LEGAL = re.compile(r"\b(private|pvt|limited|ltd|llp|inc|incorporated|corp|plc|p|l|the|company|co|and)\b")
BUSINESS = re.compile(r"\b(limited|ltd|corporation|corpn|company|co|industries|bank|tidco|nigam)\b", re.I)
COMPANY = re.compile(r"\b(limited|ltd|pvt|private|llp|inc|plc|corporation|corp|gmbh|ag|bv|nv|sa|trust|holdings?|company|investments?|partners|fund|lp|llc|government|president)\b", re.I)
PEOPLE = re.compile(r"\b(family|huf|h u f|karta|partner(s|ship)?|firm|relatives?)\b", re.I)
# words of a person's name that say nothing of his family
COMMON = set(re.findall("[a-z]+", """kumar kumari singh kaur devi lal bhai ben shri smt shrimati mrs miss master late karta huf trust trustee trustees family private limited behalf ram rani bai
beneficiary benefit partner partners firm jointly with holding holdings through its and the prasad chandra nath rao raj dev das mohan krishna shree sree lakshmi laxmi ganesh balaji durga siva shiva rama sai hari estate legal heirs minor guardian bin dua"""))
STATES = {x.lower(): x for x in ("Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jammu and Kashmir", "Jharkhand", "Karnataka",
          "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh",
          "Uttarakhand", "West Bengal", "Delhi", "Puducherry", "Ladakh")} | {"tamilnadu": "Tamil Nadu", "jammu & kashmir": "Jammu and Kashmir", "orissa": "Odisha"}


def plain(name: str) -> str:
    """A name to compare by: small letters, no marks, no legal form, not what it was called before."""
    name = re.sub(r"\((formerly|erstwhile|previously|earlier)\b.*$", "", str(name).lower())
    return " ".join(LEGAL.sub(" ", re.sub(r"[^a-z0-9 ]+", " ", name.replace("&", " and "))).split())


def read(lines: list[tuple]) -> dict:
    """The promoters of one filing: lines are (element, start, end, member, value)."""
    table: dict[str, dict[str, str]] = {}
    for line, _, _, part, value in lines:
        table.setdefault(part, {}).setdefault(line, value)
    hundred = 1 if _part(table.get("ShareholdingPatternMember", {})) > 150 else 100          # all shares are 1, in a few files 100
    head, who, behind, other = table.get("", {}), [], [], 0.0
    for part, of in table.items():
        name = (of.get("NameOfTheShareholder") or "").strip()
        where = TABLES.get(re.sub(r"_?Context\d+$", "", part))
        if name and where:
            kind = of.get("CategoryOfOtherIndianShareholders") or of.get("CategoryOfOtherForeignShareholders") or ""
            who.append({"name": " ".join(name.split()), "where": where, "kind": kind, "part": _part(of, hundred)})
        elif name:
            other = max(other, _part(of, hundred))
        elif part.startswith("DetailsOfSBO") and of.get("NameOfSignificantBeneficialOwners"):
            behind.append({"person": of["NameOfSignificantBeneficialOwners"], "owner": of.get("NameOfRegisteredOwner", ""), "indian": of.get("NationalityOfSignificantBeneficialOwners", "") == "India"})
    return {"company": head.get("NameOfTheCompany", ""), "public_sector": head.get("WhetherTheListedEntityIsPublicSectorUndertaking") == "true", "all": _part(table.get("ShareholdingOfPromoterAndPromoterGroupMember", {}), hundred),
            "who": sorted(who, key=lambda x: -x["part"]), "behind": behind, "other": other}


def _part(of: dict, hundred: int = 100) -> float:
    """% of all shares."""
    try:
        return round(hundred * float(of.get("ShareholdingAsAPercentageOfTotalNumberOfShares") or 0), 4)
    except ValueError:
        return 0.0


def family(people: list[tuple[str, float]], trusts: bool = False) -> str:
    """family, person or persons.

    people: (name, what he holds). A family is one name borne by those who hold two thirds of it, or a trust called the family's own (`trusts`). A name
    stands in any order ("VACHANI KAMAL"), so a word counts wherever it stands, unless it is one of COMMON; a line may name several ("Mukesh Ambani
    Nita Ambani"). Relatives are filed with a promoter even where they hold nothing, so one person is one whose name nobody beside him bears."""
    each: dict[str, list] = {}
    for n, v in sorted(people, key=lambda x: -len(x[0])):
        words = [w for w in re.findall(r"[a-z]{3,}", n.lower()) if w not in COMMON]
        name = re.sub(r"\b(mr|mrs|ms|miss|smt|shri|sri|dr|late|master|mast)\b ?", "", plain(n))
        same = next((k for k, (ws, _) in each.items() if len(set(words)) > 1 and set(words) <= set(ws)), name)          # one person, written twice
        each.setdefault(same, [words, 0.0])[1] += v
    held = sum(v for _, v in each.values())
    shared = {w: sum(v for ws, v in each.values() if w in ws) for w, n in Counter(w for ws, _ in each.values() for w in ws).items() if n > 1}
    several = len(each) > 1 or any(re.search(r",| and | & ", n) for n, _ in people)
    top = max((v for _, v in each.values()), default=0.0)
    if trusts or any(v > 2 / 3 * held if held else True for v in shared.values()):
        return "family"
    return "person" if not several or (held and top >= .95 * held) else "persons"


def kind_of(f: dict, listed: dict[str, str]) -> dict:
    """{kind, name, through, part, why} of one filing (`read`). listed: {plain(name): name} of the companies of the exchange. Who founded a company
    is not in the file, and its name does not say it: see docs/archive/S359_COMPANIES/rules.md, O11."""
    out = {"kind": "unknown", "name": "", "through": "", "part": None, "why": ""}
    who, total, own = f["who"], f["all"], f["company"]
    if total < .005:
        return out | {"kind": "none", "why": "no promoter holds a share" if who else "no promoter named"}
    if max(total, f["other"]) < SMALL:
        return out | {"kind": "small", "part": round(total, 2), "why": f"its promoters hold less than a tenth, and so does each other holder it names (the largest {f['other']:.1f})"}
    people, companies, state, trusts = _sorted(f, listed)
    of = {k: sum(x["part"] for x in v) for k, v in (("people", people), ("companies", companies), ("state", state), ("trusts", trusts))}
    # the Government: by its own line, or behind a company where the file says it is a public sector company
    if of["state"] > 2 / 3 * total or (f["public_sector"] and of["people"] < total / 10 and (state or companies)):
        itself = [x for x in state if not BUSINESS.search(x["name"])]           # "Indian Oil Corporation" stands in the Government's table of Chennai Petroleum
        behind = [x for x in [*state, *companies] if x not in itself and x["part"] > 0]
        direct = sum(x["part"] for x in itself)
        return out | {"kind": "government", "name": next((n for x in itself if (n := government(x["name"]))), ""), "through": tidy(behind[0]["name"], listed, own) if behind and not direct else "",
                      "part": round(direct or behind[0]["part"], 2), "why": "the Government among the promoters" if of["state"] > 2 / 3 * total else "filed as a public sector company"}
    first = companies[0] if companies else None
    shared = any(x["part"] >= total / 5 for x in state)                         # a State beside a company: none of them is the one owner
    stand = any(x["part"] > 0 or x["behind"] for x in people)                   # people stand beside the companies, with shares of their own or behind a holder
    if first:
        is_listed = plain(first["name"]) in listed
        same = sum(x["part"] for x in companies if _first(x["name"]) == _first(first["name"]))
        theirs = any(_first(first["name"]) in n.lower().split() for x in people for n in (x["behind"] or [x["name"]] * (x["where"] == "person")))          # Godrej Seeds and Godrej Industries, beside people named Godrej
        if not shared and max(first["part"], 0 if theirs or of["people"] > total / 20 else same) > total / 2 and (is_listed or (of["people"] <= total / 3 and not theirs)):
            named = next((x for x in companies if x["part"] >= 1 and x["where"] == "foreign" and _first(x["name"]) == _first(own)), None)
            if not is_listed and _first(own) not in plain(first["name"]).split() and named:
                first = named                       # Kennametal Inc holds 24 of Kennametal India, its Swiss company 51: the name a reader knows
            return out | {"kind": "parent" if same >= 50 else "owner", "name": tidy(first["name"], listed, own), "part": round(same, 2),
                          "why": "a listed company" if is_listed else f"a company {'abroad' if first['where'] == 'foreign' else 'in India'}, nobody named behind it"}
    theirs, beside, kind = 0.0, [], ""
    if people:
        persons = [(b, x["part"] / len(x["behind"])) for x in people for b in x["behind"]] + [(x["name"], x["part"]) for x in people if not x["behind"]]
        kind = family(persons, sum(x["part"] for x in people if re.search(r"\bfamily\b.*\btrust\b", " ".join([x["name"], *x["behind"]]), re.I)) > of["people"] / 2)
        words = {w for n, _ in persons for w in re.findall(r"[a-z]{4,}", n.lower())} - COMMON
        # companies filed beside people are theirs where they are not listed, or bear their name; of one abroad nothing says so
        beside = [x for x in companies if (x["where"] == "indian" and plain(x["name"]) not in listed) or _first(x["name"]) in words] if stand else []
        theirs = of["people"] + sum(x["part"] for x in beside) + of["trusts"]
        other = max((x["part"] for x in [*companies, *state] if x not in beside), default=0.0)
        if theirs > .6 * total or (theirs >= total / 2 and other <= theirs / 3):
            kind = "persons" if kind == "person" and of["people"] <= total / 2 else kind         # who stands behind the companies beside him, the file does not say
            return out | {"kind": kind, "part": round(theirs, 2), "why": "people, or people behind its companies and trusts" if of["people"] > total / 2 else "people, and companies filed with them"}
    if of["trusts"] > total / 2:
        return out | {"kind": "trust", "name": tidy(trusts[0]["name"], listed, own), "part": trusts[0]["part"], "why": "a trust, nobody named behind it"}
    two = _together(KINDLY.get(kind, ""), theirs, [x for x in companies if x not in beside], state, listed, own, total)
    return out | (two or {"why": "no one kind holds most of it"})


KINDLY = {"family": "a family", "person": "one person", "persons": "several persons"}


def _together(who: str, theirs: float, companies: list[dict], state: list[dict], listed: dict[str, str], own: str, total: float) -> dict | None:
    """Two owners side by side who hold nine tenths of what all promoters hold, a fifth of it at least each: a family and a company, a State and a company,
    two companies; or three to five companies and no people. Companies of one first word are one owner, and so is a State with what is filed as its own."""
    each: dict[str, list] = {who: [who, theirs]} if theirs else {}
    for x in [*state, *companies]:
        of = government(x["name"]) if x in state else ""
        each.setdefault(of or _first(x["name"]), [f"the Government of {of}" if of else tidy(x["name"], listed, own), 0.0])[1] += x["part"]
    if who and any(_first(x["name"]) == _first(own) for x in companies):
        return None                                         # a company of the company's own name abroad, beside people: theirs or not, the file does not say
    large = sorted((v for v in each.values() if v[1] >= total / 5), key=lambda v: (-round(v[1], 1), v[0]))
    if len(large) < 2 or sum(v for _, v in large) < .9 * total or (len(large) > 2 and who in (n for n, _ in large)):
        return None
    return {"kind": "together", "name": "; ".join(n for n, _ in large), "part": round(sum(v for _, v in large), 2), "why": "owners side by side, each with a fifth of it or more"}


def _sorted(f: dict, listed: dict[str, str]) -> tuple[list[dict], ...]:
    """The promoters as (people, companies, state, trusts), the largest first. A company or a trust the file names people behind stands with the people,
    `behind` has their names: of a company of India anybody, of one abroad people from India or who are promoters too; else he heads a parent company abroad. A listed company stands as itself."""
    behind: dict[str, list[dict]] = {}
    for b in f["behind"]:
        if not COMPANY.search(b["person"]) or PEOPLE.search(b["person"]):
            behind.setdefault(_key(b["owner"]), []).append(b)
    names = {plain(x["name"]) for x in f["who"] if x["where"] == "person"}
    people, companies, state, trusts = [], [], [], []
    for x in f["who"]:
        n, key = plain(x["name"]), _key(x["name"])
        some = behind.get(key) or next((v for k, v in behind.items() if min(len(k), len(key)) > 7 and (k in key or key in k)), [])
        mine = sorted({" ".join(b["person"].split()) for b in some if b["indian"] or x["where"] == "indian" or any(p in plain(b["person"]) for p in names)})
        if x["where"] == "state" or re.search(r"president of india|governor of|^government of|^govt", x["name"], re.I):
            here = state
        elif x["where"] == "person" or "Director" in x["kind"]:
            trust = re.search(r"\btrust\b", x["name"], re.I)          # a trust among the persons, its trustees in its name (Ajmera), is theirs who stand behind it
            here = people if not COMPANY.search(x["name"]) or PEOPLE.search(x["name"]) or (trust and mine) else trusts if trust else companies
        elif n in listed and "trust" not in n:
            here, mine = companies, []
        elif mine or PEOPLE.search(x["name"]) or (x["kind"] == "Partnership Firms" and not re.search(r"\bllp\b", x["name"], re.I)):
            here = people
        else:
            here = trusts if x["kind"] == "Trusts" or re.search(r"\btrust\b", x["name"], re.I) else companies
        here.append(x | {"behind": mine})
    return people, companies, state, trusts


def _key(name: str) -> str:
    """As `plain`, for two spellings of one holder: "Vama Sundari Investments (Delhi)" and "Vamasundari Investment (Delhi)"."""
    return "".join(w.removesuffix("s") for w in plain(name).split())


def _first(name: str) -> str:
    return (plain(name).split() or [""])[0]


def government(name: str) -> str:
    """"India" for the President of India, or the state; empty where the line does not say."""
    low = " ".join(re.sub(r"[^a-z& ]", " ", name.lower()).split())
    return next((v for k, v in STATES.items() if k in low), "India" if "india" in low else "")


FORMS = {"ag": "AG", "aktiengesellschaft": "AG", "gmbh": "GmbH", "se": "SE", "plc": "PLC", "inc": "Inc", "inc.": "Inc", "incorporated": "Inc", "corp": "Corp", "corp.": "Corp", "bv": "B.V.", "nv": "N.V.", "sa": "S.A.",
         "ab": "AB", "as": "A/S", "asa": "ASA", "oyj": "Oyj", "oy": "Oy", "kg": "KG", "spa": "S.p.A.", "sas": "S.A.S.", "llc": "LLC", "lp": "L.P.", "kgaa": "KGaA", "co": "Co", "co.": "Co"}
HERE = {"private": "Private", "pvt": "Private", "limited": "Limited", "ltd": "Limited", "lt": "Limited", "limite": "Limited", "pte": "Pte", "llp": "LLP"}


def tidy(name: str, listed: dict[str, str], own: str = "") -> str:
    """A company's name as a page prints it: the exchange's own where it is listed, else capitals in ordinary letters, without its legal form, unless it
    would then be the name of the company it owns (`own`): "Unilever" of Hindustan Unilever, "Siemens AG" of Siemens, "Kennametal Inc" of Kennametal India."""
    if plain(name) in listed:
        return listed[plain(name)]
    name = re.sub(r"\s*\((formerly|ea?rstwhile|previously|earlier|through)\b.*$", "", " ".join(name.split()), flags=re.I)
    name = re.sub(r"(?<=\w)[\s,(-]+\b(represented by|(by |through |acting )*(its )?trustees?)\b.*$", "", name, flags=re.I).strip(" .,")       # who they are is nobody's business here
    name = re.sub(r"\.(?=[A-Z]{3})", ". ", name)              # "PTE.LTD", "E.I.D.PARRY"
    name = re.sub(r"\W*\bP\.? ?J\.? ?S\.? ?C\b\W*$", "", name)
    name = re.sub(r", *(Japan|Germany|France|Switzerland|Netherlands|Singapore|Mauritius|Cyprus|Korea|U\.?S\.?A\.?)\.?$", "", name, flags=re.I)         # where it is
    name = re.sub(r"(\b(ltd|limited|plc)\b\.?),? *\(?U\.? ?K\.?\)?$", r"\1", name, flags=re.I).replace(")", ") ")
    if re.sub(r"(,? *\b(private|pvt|limited|ltd)\b\.?)+$", "", name, flags=re.I).isupper():
        name = name.upper()     # "E.I.D. PARRY (INDIA) Limited"
    calm = company_names.calm(name)
    if calm != name:            # "COLGATE-PALMOLIVE" has two capitals
        calm = re.sub(r"(?<=[a-z]-)[a-z]", lambda m: m[0].upper(), calm)
    words = re.sub(r"\bA/S$", "AS", re.sub(r"\b([BNS])[. ]\s?([VA])$", r"\1\2", calm.strip())).split()
    form = []
    while len(words) > 1 and (w := words[-1].strip("(),.").lower()) in FORMS | HERE:
        form.insert(0, (FORMS | HERE)[w])
        words.pop()
    words = [w.capitalize() if w in ("SRI", "THE", "TWO", "NEW", "SUN", "OIL", "ICE", "INN", "CO") else w for w in words]
    bare = " ".join(words).strip(" .,-")
    return f"{bare} {' '.join(form)}" if form and re.sub(r" india$", "", plain(own)) == re.sub(r" india$", "", plain(bare)) else bare


# ── the file ──────────────────────────────────────────────────────────────────

def known() -> dict[str, str]:
    """{plain name: name} of every company the exchange lists."""
    now = pd.read_csv(EQUITY, skipinitialspace=True, usecols=["NAME OF COMPANY"], keep_default_na=False)
    return {plain(n): company_names.without_limited(n) for n in now["NAME OF COMPANY"]}


def row(symbol: str, day: str, filed: str, lines: list[tuple], listed: dict[str, str]) -> dict:
    f = read(lines)
    return {"ticker": symbol, **kind_of(f, listed), "all": round(f["all"], 2), "day": day, "filed": str(filed)[:10]}


def whose_state(d: pd.DataFrame, listed: dict[str, str]) -> pd.DataFrame:
    """Of a state holding through another company: which state, by that company's own row, where it has one."""
    codes = pd.read_csv(EQUITY, skipinitialspace=True, usecols=["SYMBOL", "NAME OF COMPANY"], keep_default_na=False)
    code = {listed[plain(n)]: s for s, n in zip(codes["SYMBOL"], codes["NAME OF COMPANY"], strict=True)}
    of = d[(d["kind"] == "government") & (d["through"] == "")].set_index("ticker")["name"].to_dict()
    need = (d["kind"] == "government") & (d["through"] != "")
    d.loc[need, "name"] = [n or of.get(code.get(t, ""), "") for n, t in zip(d.loc[need, "name"], d.loc[need, "through"], strict=True)]
    return d


def write(new: list[dict], out: Path) -> pd.DataFrame:
    """The rows there and the new ones in their place, by ticker: of two of one company the later count, and of one day's the one sent later."""
    old = owner_kinds.rows(out)
    parts = [x for x in (old, pd.DataFrame(new, columns=owner_kinds.COLUMNS)) if len(x)]
    d = pd.concat(parts, ignore_index=True).sort_values(["ticker", "day", "filed"], kind="stable").drop_duplicates("ticker", keep="last")
    d = whose_state(d.fillna({"name": "", "through": ""}), known())
    d["part"], d["all"] = d["part"].astype(float).round(2), d["all"].astype(float).round(2)
    d.to_csv(out, index=False, lineterminator="\n")
    return d


def build(files: list[Path], out: Path) -> int:
    """From the filings read once (columns as in scripts/collect_owner_files.py), one company after the other."""
    import pyarrow.parquet as pq
    listed = known()
    got: dict[tuple, list] = {}
    for p in files:
        for b in pq.ParquetFile(p).iter_batches(columns=["symbol", "quarter", "sent", "line", "start", "end", "part", "value"], batch_size=200_000):
            for s, q, sent, *line in zip(*(b.column(i).to_pylist() for i in range(8)), strict=True):
                if line[0] in LINES:
                    got.setdefault((s, q, sent or ""), []).append(tuple(line))
    rows = [row(s, q, sent, lines, listed) for (s, q, sent), lines in sorted(got.items())]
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
            k = today.toordinal() * BSE_MOST % len(old)                # another ten each night: one that files no more must not hold up the rest
            files.read_bse(cache, old[k:] + old[:k], 1.5, held.set_index("ticker")["day"].to_dict(), min(left, BSE_MOST))
        listed = known()
        import gzip
        new = [json.loads(gzip.decompress(p.read_bytes())) for p in sorted(cache.glob("*.json.gz"))]
    rows = [row(d["symbol"], d["quarter"], d["sent"], [tuple(x) for x in d["lines"]], listed) for d in new]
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
