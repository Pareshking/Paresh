"""Whose each company is, in kind: the Government, a parent company by its name, a family, people, a trust (S400).

data/reference/nse/owner_kinds.csv, one row a company, written by scripts/build_owner_kinds.py from the files companies send the exchange each quarter.
Its rules, each with an example: docs/archive/S359_COMPANIES/rules.md, section 4. No private person's name stands in it.

Read by: src/newlook/figures/stock.py, whose words say "the main owners" where this file says nothing.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.core.logger import logger

FILE = "reference/nse/owner_kinds.csv"
COLUMNS = ["ticker", "kind", "name", "through", "part", "all", "day", "filed", "why"]
KINDS = ("government", "parent", "owner", "family", "persons", "person", "trust", "together", "small", "none", "unknown")
FOUNDERS, FAMILY, FAMILIES = "founders", "founding", "founding families"
PEOPLE = ("family", "persons", "person")
PEOPLE_ = "people"
# What the filing does not say and a document of the company does: code -> (the name the filing gives, or that it gives people, or "unknown";
# the kind, where another; the name to show). A kind given here is that of all promoters together, unless it ends in "+": then others stand beside it.
# Each with its sentence, document and page in docs/archive/S359_COMPANIES/known_owners.md. It counts only while the filing names the same owner.
KNOWN: dict[str, tuple[str, str, str]] = {
    "RELIANCE": (PEOPLE_, "", FAMILY), "SUNPHARMA": (PEOPLE_, "", FAMILY), "INFY": (PEOPLE_, "", FAMILIES), "ADANIPORTS": (PEOPLE_, "", FAMILY),
    "HCLTECH": (PEOPLE_, "", FAMILY), "ASIANPAINT": (PEOPLE_, "", FAMILIES), "DMART": (PEOPLE_, "", FAMILY), "WIPRO": (PEOPLE_, "", FAMILY),
    "SOLARINDS": (PEOPLE_, "", FAMILY), "PIDILITIND": (PEOPLE_, "", FAMILY), "APOLLOHOSP": (PEOPLE_, "", FAMILY), "ZYDUSLIFE": (PEOPLE_, "", FAMILY),
    "MEESHO": (PEOPLE_, "", FOUNDERS), "LODHA": (PEOPLE_, "", FAMILY), "LENSKART": (PEOPLE_, "", FOUNDERS), "CIPLA": (PEOPLE_, "", FAMILY),
    "MANKIND": (PEOPLE_, "", FAMILY), "DIXON": (PEOPLE_, "", FAMILY), "MUTHOOTFIN": (PEOPLE_, "", FAMILY), "HEROMOTOCO": (PEOPLE_, "", FAMILY),
    "PERSISTENT": (PEOPLE_, "", FAMILY), "LUPIN": (PEOPLE_, "", FAMILY), "GLENMARK": (PEOPLE_, "", FAMILY), "MOTILALOFS": (PEOPLE_, "", FOUNDERS),
    "AUBANK": (PEOPLE_, "", FAMILY), "NAUKRI": (PEOPLE_, "", FOUNDERS), "PRESTIGE": (PEOPLE_, "", FAMILY), "KALYANKJIL": (PEOPLE_, "", FAMILY),
    "ALKEM": (PEOPLE_, "", FAMILIES), "HAVELLS": ("QRG Investments and Holdings", "family", FAMILY), "LALPATHLAB": (PEOPLE_, "", FAMILY),
    "BHARTIARTL": (PEOPLE_, "", FAMILY), "KOTAKBANK": (PEOPLE_, "", FAMILY), "JSWSTEEL": (PEOPLE_, "", FAMILY), "JINDALSTEL": (PEOPLE_, "", FAMILY),
    "DLF": (PEOPLE_, "", FAMILY), "GROWW": (PEOPLE_, "", FOUNDERS), "DRREDDY": (PEOPLE_, "", FAMILY), "GODREJCP": (PEOPLE_, "", FAMILY),
    "KIRLOSENG": (PEOPLE_, "", FAMILY), "BAJAJHLDNG": (PEOPLE_, "", FAMILY), "BAJAJ-AUTO": ("Bajaj Holdings & Investment", "family", FAMILY),
    "BAJAJFINSV": ("Bajaj Holdings & Investment", "family", FAMILY), "JIOFIN": (PEOPLE_, "", FAMILY), "ADANIENT": (PEOPLE_, "", FAMILY),
    "ADANIPOWER": (PEOPLE_, "", FAMILY), "ADANIGREEN": (PEOPLE_, "", FAMILY), "ADANIENSOL": (PEOPLE_, "", FAMILY),
    "JSL": ("a family; JSL Overseas Holding", "family", FAMILY), "ASHOKLEY": ("Hinduja Automotive", "family", ""),
    "ATGL": ("TotalEnergies Holdings; a family", "together", "the Adani Group; TotalEnergies"),
    "IDEA": ("unknown", "together", "the Vodafone Group; the Aditya Birla Group"), "GMRAIRPORT": ("unknown", "together", "the GMR Group; Groupe ADP"),
    "GODREJPROP": ("Godrej Industries", "parent+", "Godrej Industries"), "SRF": ("Kama Holdings", "parent", "Kama Holdings"),
    "GILLETTE": ("Procter and Gamble Overseas India", "parent", "Procter & Gamble"), "TATACOMM": ("Panatone Finvest", "owner", "the Tata Group"),
    "BENARAS": ("The Indian Hotels Company", "parent+", "The Indian Hotels Company"), "NESTLEIND": ("Nestle S.A.", "parent", "Nestlé"),
    "PFIZER": ("Pfizer East India", "parent", "Pfizer Inc"), "GLAXO": ("unknown", "parent", "GSK"),
    "LINDEINDIA": ("The BOC Group", "parent", "Linde plc"), "UNITDSPR": ("Diageo Relay", "parent", "Diageo"),
    "GVT&D": ("Grid Equipments", "parent", "GE Vernova"), "BOSCHLTD": ("Robert Bosch Internationale Beteiligungen", "parent", "Robert Bosch GmbH"),
    "BRITANNIA": ("Associated Biscuits International", "parent", "Associated Biscuits International"),
    "FORTIS": ("Northern TK Venture", "owner", "IHH Healthcare"), "MPHASIS": ("BCP Topco IX", "fund", "Blackstone"),
    "AMBUJACEM": ("Holderind Investments", "family", ""), "M&M": (PEOPLE_, "", FAMILY), "DIVISLAB": (PEOPLE_, "", FAMILY),
    "GRASIM": (PEOPLE_, "", FAMILY), "HINDALCO": (PEOPLE_, "", FAMILY), "INDIGO": (PEOPLE_, "", FAMILY), "MOTHERSON": (PEOPLE_, "", FAMILY),
    "LAURUSLABS": (PEOPLE_, "", FAMILY), "VBL": (PEOPLE_, "", FAMILY), "MARICO": (PEOPLE_, "", FAMILY), "AUROPHARMA": (PEOPLE_, "", FAMILIES),
    "POLYCAB": (PEOPLE_, "", FAMILY), "VEDL": (PEOPLE_, "", FAMILY), "VAML": (PEOPLE_, "", FAMILY), "JSWENERGY": (PEOPLE_, "", FAMILY),
    "APLLTD": ("unknown", "family", FAMILY), "VTL": ("unknown", "family", FAMILY), "RTNPOWER": ("unknown", "family", FAMILY),
    "UBL": ("unknown", "parent+", "Heineken"), "NETWORK18": ("unknown", "parent", "Reliance Industries"),
    "GRINDWELL": ("unknown", "parent+", "Saint-Gobain"), "ORIENTHOT": ("unknown", "owner+", "The Indian Hotels Company"),
    "BIRLACORPN": ("unknown", "owner", "the MP Birla Group"), "LUMAXIND": ("unknown", "together", "the founding family; Stanley Electric"),
    "ASAHIINDIA": ("unknown", "together", "the Labroo family; AGC; Maruti Suzuki"),
    "DREDGECORP": ("Visakhapatnam Port Authority; Deendayal Port Authority; Jawaharlal Nehru Port Authority; Paradip Port Authority", "government", "India<four of its ports"),
    "HONAUT": ("HAIL Mauritius", "parent", "Honeywell International"), "CRISIL": ("S and P India L L C", "parent", "S&P Global"),
    "CIEINDIA": ("Participaciones Internacionales Autometal, DOS S.L", "parent", "CIE Automotive S.A."),
    "VSTIND": ("The Raleigh Investment Company", "owner", "British American Tobacco"),
    "THELEELA": ("Project Ballet Bangalore Holdings (Difc)", "fund", "Brookfield"), "IGIL": ("BCP Asia II Topco", "fund", "Blackstone"),
    "EUREKAFORB": ("Lunolux", "fund", "Advent International"),
}
OLD = pd.DateOffset(months=15)          # a count older than this says nothing of today's owner


def rows(path: Path) -> pd.DataFrame:
    """The whole file, as written; empty where there is none."""
    try:
        d = pd.read_csv(path, dtype={"ticker": str, "name": str, "through": str, "why": str}, keep_default_na=False, usecols=COLUMNS)[COLUMNS]
    except FileNotFoundError:
        return pd.DataFrame(columns=COLUMNS)
    except (OSError, ValueError, KeyError) as exc:
        logger.warning("%s: the kinds of owners could not be read (%s); the page says 'the main owners'.", Path(path).name, type(exc).__name__)
        return pd.DataFrame(columns=COLUMNS)
    for c in ("part", "all"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    return d[d["kind"].isin(KINDS)].drop_duplicates("ticker", keep="last").reset_index(drop=True)


def read(path: Path, day: pd.Timestamp) -> dict[str, dict]:
    """{code: its row} of each company whose count is not too old on `day`."""
    d = rows(path)
    at = pd.to_datetime(d["day"], format="%Y-%m-%d", errors="coerce")
    d = d[(at >= day - OLD) & (at <= day)]
    return {r["ticker"]: _known(r) for r in d.to_dict("records")}


def _known(r: dict) -> dict:
    seen, kind, name = KNOWN.get(r["ticker"], ("", "", ""))
    filed = PEOPLE_ if r["kind"] in PEOPLE else r["name"] or r["kind"]
    if seen != filed:
        return r
    name, _, through = name.partition("<")          # the Government, and what it holds it through
    return r | {"kind": kind.rstrip("+") or r["kind"], "name": name} | ({"through": through} if through else {}) | ({"part": r["all"]} if kind and not kind.endswith("+") else {})
