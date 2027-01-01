"""The name of every company the Backtest's rules ever held (S388).

One that is listed today has its name in NSE's equity_l.csv; the page may put its own short form over it (the codes stand beside the
names). One that is gone has the name it had when the rules last held it, from NSE's files of changed names and codes, then from the
repository's two lists of companies that are gone. A code none of them knows stays as it is.
"""
from __future__ import annotations

import csv
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NSE = ROOT / "data" / "reference" / "nse"
GONE = (ROOT / "data" / "reference" / "historical_industries.csv", ROOT / "nse_index_rebuild" / "pre2010" / "names.csv")
# After the split of October 2025 the old company's code and TMPV are the cars, TMCV the trucks.
TOLD = {"TMPV": "Tata Motors (cars)", "TATAMOTORS": "Tata Motors (cars)", "TMCV": "Tata Motors (trucks)"}
SMALL = {"and", "of", "the", "&", "for"}
# Capitals that are initials though they hold a vowel.
INITIALS = ("ABB IBP BEML BHEL ITC SRF MRF CRISIL JSW DLF GMR NCC IRB ICICI HDFC IDBI IDFC TVS KEC BPCL HMT NIIT ACC CESC CEAT MMTC NMDC NTPC SKF UTV IFCI PTC RPG KSB CMC GTL PSL "
            "SREI BASF ESAB FAG NHPC LIC VST UPL JK JB BGR 3M TNPL GHCL DCM DCW EID EIH PVR RCF GVK HCL BLB IG KCP KPIT KPR LT MM NRB OCL PI SKS SJVN TTK VIP WNS ZF HEG IPCA IDI BSL "
            "IVRCL HLV DVR EPL BSE GAIL REC RHI HFCL KRBL ICRA")
KEEP = set(INITIALS.split())


def tidy(name: str) -> str:
    """The name without "Ltd." and without the remarks behind it ("- Old", "Erstwhile"), in ordinary letters when it is all capitals."""
    n = re.sub(r"\s*-\s*(old|merge|merged|arrangement|sus|suspended|delisted|erstwhile)\.?\s*$", "", name.replace("*", "").strip(), flags=re.I)
    n = re.sub(r"\s+", " ", re.sub(r"\s*\(?erstwhile\)?\s*$", "", n, flags=re.I).replace(".", " ")).strip()
    for end in (r"\s*\(?\b(limited|ltd)\b\)?(?=\s*(DVR)?$)", r"\s*\((india|i)\)\s*$", r"\s+(company|co)$"):
        n = re.sub(end, "", n, flags=re.I).strip(" ,-&")
    if n == n.upper():
        words = n.split(" ")
        n = " ".join(w if w in KEEP or (len(w) < 4 and not re.search("[AEIOU]", w)) else w.lower() if w.lower() in SMALL and i else w.capitalize() for i, w in enumerate(words))
    return re.sub(r"^I T C\b", "ITC", n).replace("'", "’")


def _rows(name: str) -> list[list[str]]:
    with (NSE / name).open(encoding="utf-8-sig", errors="replace", newline="") as f:
        return [[x.strip() for x in r] for r in csv.reader(f)][1:]


def _gone() -> dict[str, str]:
    out: dict[str, str] = {}
    with GONE[0].open(encoding="utf-8-sig", newline="") as f:
        out |= {r["NSE_SYMBOL"].strip(): r["COMPANY_NAME"] for r in csv.DictReader(f) if r["NSE_SYMBOL"].strip()}
    with GONE[1].open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            for c in r["nse_tickers"].split():
                out.setdefault(c, r["name"])
    return out


def names(last_held: dict[str, str]) -> dict[str, str]:
    """{code: name} for `last_held` {code: 'YYYY-MM-DD'}."""
    now = {r[0]: r[1] for r in _rows("equity_l.csv")}
    renamed: dict[str, list[tuple[str, str, str]]] = {}
    for r in _rows("namechange.csv"):
        if len(r) > 3:
            renamed.setdefault(r[0], []).append((datetime.strptime(r[3].title(), "%d-%b-%Y").date().isoformat(), r[1], r[2]))
    codes = [r for r in _rows("symbolchange.csv") if len(r) > 2]
    moved, came, gone = {o: (n, new) for n, o, new, *_ in codes}, {new: n for n, _, new, *_ in codes}, _gone()

    def exchange(c: str, day: str, seen: tuple = ()) -> str | None:
        later = [r for r in sorted(renamed.get(c, [])) if r[0] > day]
        if later:
            return later[0][1]
        if c in now:
            return now[c]                       # under a code it took later
        if c in renamed:
            return sorted(renamed[c])[-1][2]
        if c in moved:
            name, new = moved[c]
            return (exchange(new, day, (*seen, c)) if new not in seen else None) or name
        return came.get(c)

    return {c: TOLD.get(c) or tidy(now.get(c) or exchange(c, day) or gone.get(c) or c) for c, day in last_held.items()}
