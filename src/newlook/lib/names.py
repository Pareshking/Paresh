"""How the new pages name a company, a sector and a size of company. One place, so every page says the same."""
from __future__ import annotations

import re
from functools import lru_cache

import pandas as pd

from src.core import once
from src.core.company_names import SMALL, without_limited
from src.core.company_names import calm as _calm  # noqa: F401  (lib/listed.py names the shares of one list by it)
from src.core.logger import logger
from src.newlook.lib import version

OFFICIAL = ("reference/nse/equity_l.csv", "indices/ind_nanocap_list.csv", "indices/ind_nifty1000_list.csv")
# Names the exchange prints in capitals, abbreviates or keeps after a change; every other name is the exchange's own without "Ltd."
NAMES = {
    "SIGMAADV": "Sigma Advanced Systems", "SBC": "SBC Exports", "GCSL": "Gretex Corporate Services", "SHUKRAMED": "Shukra Medtech",
    "AEROPLANE": "Amir Chand Jagdish Kumar Exports", "KABRAEXTRU": "Kabra Extrusion", "ALIVUS": "Alivus Life Sciences",
    "HMAAGRO": "HMA Agro Industries", "SPECTRUM": "Spectrum Electrical Industries", "RATNAVEER": "Ratnaveer Precision Engineering",
    "WELSPUNLIV": "Welspun Living", "SONACOMS": "Sona BLW Precision Forgings", "THELEELA": "Leela Palaces Hotels & Resorts",
    "MBAPL": "Madhya Bharat Agro Products", "ABDL": "Allied Blenders and Distillers", "TFCILTD": "Tourism Finance Corporation of India",
    "PVRINOX": "PVR Inox", "ORIENTHOT": "Oriental Hotels", "RPEL": "Raghav Productivity Enhancers",
    "SETL": "Standard Engineering Technology", "SKYGOLD": "Sky Gold and Diamonds", "CORONA": "Corona Remedies",
    "JBCHEPHARM": "JB Chemicals & Pharmaceuticals",
    # where the exchange's name would leave two shares alike, or one nobody knows it by (S374)
    "TMPV": "Tata Motors (cars)", "TMCV": "Tata Motors (trucks)", "HEGRAPHITE": "HEG (graphite)", "HINDWAREAP": "Hindware Home Innovation",
    # the exchange's own list has a wrong letter, or leaves half a word
    "ZENSARTECH": "Zensar Technologies", "PANORAMA": "Panorama Studios International", "GENESYS": "Genesys International", "TRIVENI": "Triveni Engineering & Industries",
    "ITDC": "India Tourism Development Corporation",
}
# Short names a reader knows better than the first word of the full one.
SHORT = {
    "DIVISLAB": "Divi\u2019s", "SONACOMS": "Sona BLW", "THELEELA": "Leela", "SHYAMMETL": "Shyam Metalics", "SSWL": "Steel Strips",
    "SETL": "Standard Eng.", "PVRINOX": "PVR Inox", "HDFCBANK": "HDFC Bank", "HDFCLIFE": "HDFC Life", "HDFCAMC": "HDFC AMC",
    "ICICIBANK": "ICICI Bank", "ICICIGI": "ICICI Lombard", "ICICIPRULI": "ICICI Pru Life", "SBIN": "SBI", "SBILIFE": "SBI Life",
    "SBICARD": "SBI Cards", "WELSPUNLIV": "Welspun Living", "PGIL": "Pearl Global", "KPL": "Kwality Pharma", "AEROPLANE": "Amir Chand",
    "ORIENTHOT": "Oriental Hotels", "ANANDRATHI": "Anand Rathi", "NITINSPIN": "Nitin Spinners", "M&M": "M&M", "LT": "L&T", "BAJAJ-AUTO": "Bajaj Auto", "LICI": "LIC", "INFY": "Infosys", "ITC": "ITC",
    "MCX": "MCX", "GESHIP": "Great Eastern", "DIACABS": "Diamond Power", "NATIONALUM": "Nalco", "HINDCOPPER": "Hindustan Copper",
    "JBCHEPHARM": "JB Chemicals", "KMCSHIL": "KMC Speciality", "RRKABEL": "RR Kabel", "AUBANK": "AU Bank", "UNIONBANK": "Union Bank",
    "FEDERALBNK": "Federal Bank", "CANBK": "Canara Bank", "KTKBANK": "Karnataka Bank", "TECHM": "Tech Mahindra",
    "ASHOKLEY": "Ashok Leyland", "BHARATFORG": "Bharat Forge", "M&MFIN": "Mahindra Finance",
    "PINELABS": "Pine Labs", "ANUP": "Anup Eng.", "ARCIL": "Arcil", "GRAUWEIL": "Grauer & Weil",
    "BBOX": "Black Box", "ICIL": "Indo Count", "FINEORG": "Fine Organic", "PFOCUS": "Prime Focus", "FORCEMOT": "Force Motors",
    "WSTCSTPAPR": "West Coast Paper", "EMIL": "Electronics Mart",
    "TMPV": "Tata (cars)", "TMCV": "Tata (trucks)", "FACT": "FACT", "FIBE": "Fibe",
    "MAHABANK": "Bank of Mah.", "IRCTC": "IRCTC", "GICRE": "GIC Re", "ABCAPITAL": "Birla Capital", "FINPIPE": "Finolex Inds", "SWSOLAR": "Sterling Wilson",
    "SUNPHARMA": "Sun Pharma", "GRINFRA": "GR Infra", "TCS": "TCS", "HINDUNILVR": "Hind. Unilever",
    # the first word alone reads as a sector or a thing ("Healthcare stands 19% below its highest close"), and two words are too long for a picture: the
    # letters the company is known by, or its second word shortened (S415)
    "HCG": "HCG", "ACGL": "ACGL", "ENIL": "ENIL", "TCI": "TCI", "RBA": "RBA", "ACE": "ACE", "TARIL": "TARIL", "CONCOR": "Concor", "CHOICEIN": "Choice Intl.", "ENERGYDEV": "Energy Dev.", "HEALTHX": "Health X", "DREDGECORP": "Dredging Corp.",
    "INVPRECQ": "Investment Prec.",
    # known by two words
    "ANGELONE": "Angel One", "IDEA": "Vodafone Idea", "RELTD": "Ravindra Energy",
}
# NSE's 22 sectors in the short names every page uses.
SECTORS = {
    "Healthcare": "Healthcare", "Automobile and Auto Components": "Automobiles", "Consumer Services": "Consumer services",
    "Realty": "Property", "Textiles": "Textiles", "Oil Gas & Consumable Fuels": "Oil and gas", "Services": "Services",
    "Information Technology": "Technology", "Fast Moving Consumer Goods": "Everyday goods", "Consumer Durables": "Household goods",
    "Financial Services": "Finance", "Capital Goods": "Capital goods", "Chemicals": "Chemicals", "Telecommunication": "Telecom",
    "Power": "Power", "Metals & Mining": "Metals and mining", "Construction Materials": "Building materials",
    "Construction": "Construction", "Media Entertainment & Publication": "Media", "Forest Materials": "Forest products",
    "Diversified": "Diversified", "Utilities": "Utilities",
}
# First words too common to stand alone, whether or not another company of the lists begins with them.
COMMON = {"the", "shree", "shri", "sri", "new", "indian", "india", "national", "general", "standard", "united", "allied", "steel",
          "tourism", "life", "global", "first", "asian", "bombay", "tata", "bajaj", "adani", "jk", "gujarat", "madhya", "anand", "bliss",
          "share", "hotel", "jammu", "mahindra", "manaksia"}
# First words that read as a thing, a place or any company in a sentence ("Coffee closed at", "Time fell"): the second word goes with them where both
# have the room of a picture, else they stand alone.
PLAIN = frozenset(["action", "advanced", "agro", "alpine", "amines", "assam", "associated", "atlanta", "atlas", "automobile", "banaras", "bengal", "best", "brand", "bright", "california", "cambridge", "captain", "career", "chennai", "choice", "city", "coal", "coastal", "cochin", "coffee", "comfort", "commercial", "competent", "computer", "container", "control", "coral", "cords", "crystal", "data", "delphi", "diamines", "diffusion", "diligent", "dish", "dredging", "dynamic", "east", "eastern", "easy", "empire", "energy", "engineers", "entertainment", "essen", "excel", "foods", "frontier", "galaxy", "garden", "generic", "german", "glass", "globus", "golden", "grand", "gulf", "happiest", "happy", "heads", "health", "healthcare", "hemisphere", "heritage", "highway", "hind", "hisar", "home", "horizon", "hybrid", "impex", "info", "insecticides", "insolation", "intense", "investment", "kanpur", "karur", "knowledge", "laser", "latent", "lemon", "liberty", "lords", "loyal", "madras", "magadh", "maharashtra", "majestic", "makers", "mangalore", "mask", "master", "media", "metro", "milestone", "milky", "modern", "music", "mysore", "natural", "network", "next", "noida", "north", "northern", "odyssey", "onward", "optimus", "oracle", "orbit", "orchid", "orissa", "pace", "pacific", "page", "panama", "paramount", "park", "peninsula", "permanent", "platinum", "plaza", "popular", "prince", "prism", "prudential", "purple", "quadrant", "quality", "quick", "radiant", "rail", "regency", "renaissance", "responsive", "restaurant", "robust", "royal", "saint", "saurashtra", "scan", "shoppers", "signet", "silver", "solar", "southern", "summit", "superior", "swiss", "synergy", "tamil", "tamilnad", "tasty", "team", "techno", "tiger", "time", "tokyo", "transformers", "transport", "travel", "tree", "tube", "universal", "updater", "urban", "valor", "vibrant", "vintage", "vinyl", "virtual", "waterways", "wealth", "western", "wonder", "worth"])
LONGEST = 16
# A last word that is often shortened, before the exchange's code stands for the name: nobody finds "Aplltd" among twenty names (Alembic Pharmaceuticals)
BRIEF = (("Pharmaceuticals", "Pharma"), ("Infrastructure", "Infra"), ("Enterprises", "Ent."), ("Constructions", "Constr."), ("Foodworks", "Food"), ("Developments", "Dev."))
# "M. K.", "P N", "J.K.", "M & B", "Mrs.": letters before a name are no name ("ITC", "BLS" in capitals are one)
# "21st" alone names nothing
COUNTED = re.compile(r"\d+(?:st|nd|rd|th)", re.IGNORECASE)
INITIAL = re.compile(r"(?:\w\.)*\w\.?|Mrs?\.|Dr\.|&")


@lru_cache(maxsize=2)
def _whole(_stamp: tuple) -> dict[str, str]:
    """{code: the company's name in NSE's list of listed companies} of the shares outside the Nifty 1000: for these the site's list has the name of the day's file of
    prices, which is cut after 25 letters and shortened ("Sunrakshakk Indus IND L", S415). NSE's index lists write their own companies' names whole."""
    paths = [version.held(f) for f in OFFICIAL]
    try:
        every, small, large = (pd.read_csv(p, dtype=str, skipinitialspace=True) for p in paths)
        own = dict(zip(every["SYMBOL"].str.strip(), every["NAME OF COMPANY"].str.strip()))
        return {s: own[s] for s in set(small["Symbol"]) - set(large["Symbol"]) if s in own}
    except (OSError, ValueError, KeyError) as exc:
        logger.warning("The companies' whole names could not be read (%s: %s); those of the day's file of prices stand.", type(exc).__name__, exc)
        return {}


def full(symbol: str, name) -> str:
    """The company's name without "Ltd.", with a typographic apostrophe; its code when no name is held."""
    if symbol in NAMES:
        return NAMES[symbol]
    # the files' states are asked once for a page that is being made: one table of names asks for 20,000 of them
    name = once.of("whole names", lambda: _whole(tuple(version.stamp(version.held(f)) for f in OFFICIAL))).get(symbol, name)
    return without_limited("" if name is None or name != name else str(name)) or symbol


@lru_cache(maxsize=2)
def _listed(_stamp: tuple) -> dict[str, str]:
    try:
        t = pd.read_csv(version.held(OFFICIAL[0]), dtype=str, skipinitialspace=True, usecols=["SYMBOL", "NAME OF COMPANY"]).dropna()
        return {s: NAMES.get(s) or without_limited(n) or s for s, n in zip(t["SYMBOL"].str.strip(), t["NAME OF COMPANY"])}
    except (OSError, ValueError):
        return {}


def listed() -> dict[str, str]:
    """{code: the name} of every company on NSE's own list; empty where the list is not here."""
    return _listed(version.stamp(version.held(OFFICIAL[0])))


def shorts(names: dict[str, str]) -> dict[str, str]:
    """{symbol: a short name for a picture}: the first words of the full name that no other company in `names`, nor another listed one, begins with
    (a list of twenty shares called Manaksia Steels "Manaksia", which is another company), two at least when the first is a common one, never cut
    inside a word; the exchange's code when that is too long."""
    words = {s: n.split() for s, n in names.items()}
    begins: dict[str, int] = {}
    here = {n.lower() for n in names.values()}
    for w in [*words.values(), *(n.split() for s, n in listed().items() if s not in names and n.lower() not in here)]:
        for n in range(1, len(w) + 1):
            key = " ".join(w[:n]).lower()
            begins[key] = begins.get(key, 0) + 1
    out = {}
    for s, w in words.items():
        if s in SHORT:
            out[s] = SHORT[s]
            continue
        n = 1 if len(w) == 1 or (w[0].lower() not in COMMON and len(w[0]) > 3) else 2
        while n < len(w) and (w[n - 1].lower() in SMALL or COUNTED.fullmatch(w[n - 1]) or all(INITIAL.fullmatch(x) for x in w[:n]) or begins[" ".join(w[:n]).lower()] > 1):
            n += 1
        if n == 1 and len(w) > 1 and w[0].lower() in PLAIN:
            k = next((k for k in range(2, len(w) + 1) if w[k - 1].lower() not in SMALL and not INITIAL.fullmatch(w[k - 1])), 1)
            n = k if len(" ".join(w[:k])) <= LONGEST else 1
        out[s] = " ".join(w[:n]).rstrip(",")
        for long, brief in BRIEF if len(out[s]) > LONGEST else ():
            out[s] = out[s].replace(long, brief)
        if len(out[s]) > LONGEST:      # still too long for a picture: the exchange's code, which is one word and unique
            out[s] = s.capitalize() if len(s) > 4 else s
    return out


def sector_or_none(nse) -> str | None:
    """The sector in the pages' short name, None where none is given: "not given" is no sector to rank in or to open."""
    name = sector(nse)
    return None if name == "Not given" else name


def sector(nse) -> str:
    """NSE's sector in the pages' short name; a sector we do not know keeps NSE's name. NSE's files write "Oil, Gas" and "Oil Gas": one sector."""
    text = "" if nse is None or nse != nse else str(nse).strip()
    return SECTORS.get(" ".join(text.replace(",", " ").split()), text or "Not given")
