"""How much of an index lies in each sector and in its ten largest companies, as the index company prints it at a month's end (S389).

data/reference/nse/index_weights.csv: date, index (this site's key), kind ("sector", "company"), name, weight in %. One block a month for the Nifty
50, the Nifty 500 and the Nifty Total Market, from December 2026 on; written by scripts/collect_index_weights.py.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.core.logger import logger

FILE = Path(__file__).resolve().parents[2] / "data" / "reference" / "nse" / "index_weights.csv"
COLUMNS = ["date", "index", "kind", "name", "weight"]
FINANCE = "Financial Services"
SECTORS = frozenset({
    "Automobile and Auto Components", "Capital Goods", "Chemicals", "Construction", "Construction Materials", "Consumer Durables", "Consumer Services", "Diversified",
    "Fast Moving Consumer Goods", FINANCE, "Forest Materials", "Healthcare", "Information Technology", "Media, Entertainment & Publication", "Metals & Mining",
    "Oil, Gas & Consumable Fuels", "Power", "Realty", "Services", "Telecommunication", "Textiles", "Utilities"})
NOT_COMPANIES = frozenset({"P/E", "P/B", "Dividend Yield"})


def latest(index: str, until=None, path: Path | None = None) -> dict:
    """{"on", "sectors": {name: %}, "companies": {name: %}, "ten": %, "finance": %} of the newest month's end by `until`; {} when none is held."""
    try:
        d = pd.read_csv(path or FILE, dtype={"weight": "float64"})
        d = d[d["index"] == index].assign(date=lambda x: pd.to_datetime(x["date"], format="%Y-%m-%d"))
        d = d if until is None else d[d["date"] <= pd.Timestamp(until)]
        d = d[d["date"] == d["date"].max()]
    except FileNotFoundError:
        return {}
    except (OSError, ValueError, KeyError, TypeError) as exc:
        logger.warning("index_weights.csv: could not be read (%s); the pages say so.", type(exc).__name__)
        return {}
    s, c = (d.loc[d["kind"] == k].set_index("name")["weight"] for k in ("sector", "company"))
    if s.empty or len(c) != 10:
        return {}
    return {"on": d["date"].iloc[0], "sectors": s.to_dict(), "companies": c.to_dict(), "ten": round(float(c.sum()), 2), "finance": round(float(s.get(FINANCE, 0)), 2)}


def part(inner: str, outer: str, until=None, path: Path | None = None) -> tuple[pd.Timestamp, float] | None:
    """(the month's end, how much of the index `outer` lies in its part `inner`, in %). A company has the same money in both, so its weight in the one over
    its weight in the other says it; those among the ten largest of both are taken together. None when they are not of one day, or when the companies
    do not say the same as far as two decimals go."""
    a, b = latest(inner, until, path), latest(outer, until, path)
    both = [c for c in a.get("companies", {}) if c in b.get("companies", {})]
    if len(both) < 5 or a["on"] != b["on"]:
        return None
    x, y = (pd.Series(d["companies"])[both] for d in (a, b))
    if ((y - .01) / (x + .01)).max() > ((y + .01) / (x - .01)).min():
        logger.warning("index_weights.csv: the companies of %s and %s do not agree on %s; the parts are worked out from the index levels.", inner, outer, a["on"].date())
        return None
    return a["on"], float(y.sum() / x.sum() * 100)
