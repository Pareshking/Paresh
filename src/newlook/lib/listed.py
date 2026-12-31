"""Every share a reader may type: the ranked ones, the other shares listed on the NSE, those that are gone, and what each was called before.

One table for Watchlist, Guide and Data, so that a search gives the same answer on all three. The names are lib/names.py's; old codes and
old names come from NSE's own lists of changes (data/reference/nse) and the site's renames (src/loaders/nse_identity.py).
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

import pandas as pd

from src.core.logger import logger
from src.loaders.nse_adjusted import PRICE_SERIES
from src.newlook.lib import names

ROOT = Path(__file__).resolve().parents[3]
NSE = ROOT / "data" / "reference" / "nse"
# A company that became two shares: what a reader still types, the two of today and what tells them apart. `ask`: the short question beside it.
TWO = ({"typed": "TATAMOTORS", "name": "Tata Motors", "into": ["TMPV", "TMCV"], "lab": ["cars", "trucks"], "date": "2025-10-14", "ask": "cars or trucks?"},
       {"typed": "HEG", "name": "HEG", "into": ["HEGAM", "HEGRAPHITE"], "lab": ["Advanced Materials", "graphite"], "date": "2026-09-07"})
# Where the exchange's name would leave two shares alike, or one nobody knows it by.
TOLD_APART = {"TMPV": "Tata Motors (cars)", "TMCV": "Tata Motors (trucks)", "HEGRAPHITE": "HEG (graphite)", "HINDWAREAP": "Hindware"}
NICK = (("L&T", "LT"), ("HUL", "HINDUNILVR"), ("SBI", "SBIN"), ("TCS", "TCS"), ("Airtel", "BHARTIARTL"), ("Maruti Suzuki", "MARUTI"), ("BOB", "BANKBARODA"),
        ("LIC", "LICI"), ("LIC of India", "LICI"))
ORDINARY = tuple(s for s in PRICE_SERIES if s not in ("RR", "IV", "T0", "SM", "ST", "SZ"))     # NSE's ordinary shares: no trust, no one-day lane, no small-company board
FOR_DELIVERY = tuple(s for s in ORDINARY if s != "EQ")      # these trade for delivery only
NEWS = pd.DateOffset(months=1)      # how long a new code or name is news
GONE = pd.Timedelta(days=400)       # how long a share that is no longer listed is still known
OLD_NAMES = pd.Timestamp("2024-01-01")      # of a share that is not ranked, the names since then


def plain(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower().replace("&", "and"))


def _text(value) -> str:
    return re.sub(r"\s+", " ", "" if value is None or value != value else str(value)).strip()


@dataclass
class Listed:
    ranked: pd.Series                   # code -> the ranking's company name, the larger company first
    day: pd.Timestamp

    @cached_property
    def nse(self) -> pd.DataFrame:
        """NSE's list of shares: name, series, first day."""
        try:
            raw = pd.read_csv(NSE / "equity_l.csv", dtype=str)
        except (OSError, ValueError) as exc:
            logger.warning("New look: NSE's list of shares not read (%s): only ranked shares are known.", type(exc).__name__)
            return pd.DataFrame(columns=["name", "series", "first"])
        raw.columns = [c.strip() for c in raw.columns]
        out = pd.DataFrame({"name": raw["NAME OF COMPANY"].map(_text), "series": raw["SERIES"].str.strip(),
                            "first": pd.to_datetime(raw["DATE OF LISTING"].str.strip(), format="%d-%b-%Y", errors="coerce")})
        out.index = raw["SYMBOL"].str.strip()
        return out[~out.index.duplicated()]

    @cached_property
    def _step(self) -> dict[str, str]:
        """{an old code: the next one}: NSE's list, the same security by its ISIN, then the site's own renames."""
        from src.loaders import nse_identity
        same = nse_identity.resolve()
        out = dict(zip(same["old"], same["new"])) if same.empty else {o: n for o, n, how in zip(same["old"], same["new"], same["source"]) if how == "isin"}
        changes = nse_identity.symbol_changes()
        out |= dict(zip(changes["old"], changes["new"]))
        try:
            held = json.loads((ROOT / "data" / "nse_prices" / "notes.json").read_text(encoding="utf-8"))["renames"]
            out |= {o: n["new_symbol"] for o, n in held.items()}
        except (OSError, ValueError, KeyError, TypeError) as exc:
            logger.warning("New look: the site's renames not read (%s).", type(exc).__name__)
        return out

    def today(self, code: str) -> str | None:
        """The code this one has today, when that is a ranked or a listed share."""
        seen: set[str] = set()
        while code not in self.ranked.index and code not in self.others:
            if code in seen or code not in self._step:
                return None
            seen.add(code)
            code = self._step[code]
        return code

    @cached_property
    def renamed(self) -> pd.DataFrame:
        from src.loaders import nse_identity
        c = nse_identity.symbol_changes()
        return c[(c["date"] > self.day - NEWS) & (c["date"] <= self.day)]

    @property
    def code_changes(self) -> int:
        """How many listed companies changed their code in the last twelve months."""
        from src.loaders import nse_identity
        c = nse_identity.symbol_changes()
        c = c[(c["date"] > self.day - pd.DateOffset(years=1)) & (c["date"] <= self.day) & (c["old"] != c["new"])]
        return int(c["new"].isin(self.nse.index).sum())

    @cached_property
    def new_code(self) -> dict[str, str]:
        """{the code our prices still have: the one the exchange uses since}, for a change our source has not taken over yet."""
        return {o: n for o, n in zip(self.renamed["old"], self.renamed["new"]) if o in self.ranked.index and n not in self.ranked.index and o != n}

    @cached_property
    def others(self) -> dict[str, str]:
        """{code: name} of the listed shares that are not ranked."""
        typed, taken = {t["typed"] for t in TWO}, set(self.new_code.values())
        ls = self.nse[self.nse["series"].isin(ORDINARY)]
        return {s: self.name(s) for s in sorted(ls.index) if s not in self.ranked.index and s not in typed and s not in taken and "-RE" not in s}

    def name(self, code: str) -> str:
        """The name every new page gives the share; NSE's list where the ranking prints it in capitals or has none."""
        if code in TOLD_APART:
            return TOLD_APART[code]
        ours, theirs = _text(self.ranked.get(code)), _text(self.nse["name"].get(code))
        return names.full(code, theirs or ours if not ours or ours == ours.upper() else ours)

    @cached_property
    def old_codes(self) -> dict[str, str]:
        typed = {t["typed"] for t in TWO} | set(self.new_code)
        out = {o: self.today(o) for o in self._step if o not in self.ranked.index and o not in self.others and o not in typed}
        return {o: n for o, n in sorted(out.items()) if n and re.fullmatch(r"[A-Z0-9&._-]+", o)}

    @cached_property
    def _names_before(self) -> pd.DataFrame:
        try:
            n = pd.read_csv(NSE / "namechange.csv", dtype=str).iloc[:, :4]
        except (OSError, ValueError) as exc:
            logger.warning("New look: NSE's list of old names not read (%s).", type(exc).__name__)
            return pd.DataFrame(columns=["code", "old", "new", "date"])
        n.columns = ["code", "old", "new", "date"]
        for c in ("code", "old", "new"):
            n[c] = n[c].map(_text)
        n["date"] = pd.to_datetime(n["date"].str.strip(), format="%d-%b-%Y", errors="coerce")
        return n

    @cached_property
    def old_names(self) -> list[list[str]]:
        """[old name, today's code], where the old name does not begin as today's does."""
        out, seen = [], set()
        for code, old, date in self._names_before[["code", "old", "date"]].itertuples(index=False):
            now = self.today(code)
            if now is None or re.search(r"\bMF\b|ETF", old) or now in self.others and not date >= OLD_NAMES:
                continue
            old, a, b = names.full("", old), plain(names.full("", old)), plain(self.name(now))
            if a and not a.startswith(b) and not b.startswith(a) and (a, now) not in seen:
                seen.add((a, now))
                out.append([old, now])
        return out

    @cached_property
    def full_names(self) -> list[list[str]]:
        """[NSE's own full name, code] where a page's name does not begin with it."""
        return [[names._calm(re.sub(r"[ ,]+(ltd|limited)\.?$", "", n, flags=re.I)), s] for s in self.ranked.index
                if (n := _text(self.nse["name"].get(s))) and plain(re.sub(r"[ ,]+(ltd|limited)\.?$", "", n, flags=re.I)) != plain(self.name(s))]

    @cached_property
    def news(self) -> dict[str, list[str]]:
        """{code: [the old code, the new name if our prices' source still has the old one, the day]} of the last month."""
        out = {}
        for o, n, d in self.renamed[["old", "new", "date"]].itertuples(index=False):
            key = next((k for k, v in self.new_code.items() if v == n), n)
            if o != n and (key in self.ranked.index or key in self.others):
                b = self._names_before
                b = b.loc[(b["code"] == n) & (b["date"] > self.day - NEWS), "new"].map(lambda t: names.full("", t))
                out[key] = [o, b.iloc[-1] if len(b) and plain(b.iloc[-1]) != plain(self.name(key)) else "", str(d.date())]
        return out

    def gone(self, last: dict[str, tuple[pd.Timestamp, float]]) -> list[list]:
        """[code, name, day of its last close, that close] of the shares NSE lists no more. `last`: {code: (day, close)} from NSE's own closes."""
        typed = {t["typed"] for t in TWO}
        named = self._names_before.drop_duplicates("code", keep="last").set_index("code")["new"]
        out = []
        for s, (day, close) in sorted(last.items()):
            if self.day - GONE < day < self.day and s not in typed and len(self.nse) and self.today(s) is None:
                out.append([s, TOLD_APART.get(s) or names.full(s, named.get(s)), str(day.date()), round(close, 2)])
        return out

    def table(self, gone: list[list]) -> dict:
        """What the three pages' search reads (`NAMES` in their scripts)."""
        known = set(self.ranked.index) | set(self.others)
        return {"nick": [list(n) for n in NICK if n[1] in known], "n": [[s, self.name(s)] for s in self.ranked.index], "l": [[s, n] for s, n in self.others.items()],
                "oc": self.old_codes, "on": self.old_names, "full": self.full_names, "gone": gone,
                "two": [t for t in TWO if set(t["into"]) <= known], "now": self.news, "nc": self.new_code}
