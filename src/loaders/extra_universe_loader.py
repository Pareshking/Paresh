"""The extra universe for the app: its member list and market caps.

Kept apart from the 750's loaders on purpose: the index loader fetches NSE's
live lists, and this list is our own. So the extra universe has its own list
reader, and nothing here touches the 750's.

Its prices come from the Screener store, which holds both universes, with NSE
for what Screener lacks (src/loaders/price_source.py). The Yahoo download that
used to sit here was removed (TODO S10, 13 Oct 2026).
"""

from __future__ import annotations

import functools
import os

import pandas as pd
import streamlit as st

from src.core.config import CRORE, REPO_DATA_DIR
from src.core.tickers import is_tradeable_symbol
from src.engine import extra_universe as xu
from src.loaders.app_pack import resolve as _pack
from src.loaders.nse_identity import price_tickers

LIST_PATH = os.path.join(REPO_DATA_DIR, "indices", "ind_nanocap_list.csv")
# NSE's Nifty 1000 list, written by the daily sync (S175).
NIFTY_1000_PATH = os.path.join(REPO_DATA_DIR, "indices", "ind_nifty1000_list.csv")
# NSE's Nifty 500 list, one of the files the 750's own tags are read from (config.INDEX_FILES).
NIFTY_500_PATH = os.path.join(REPO_DATA_DIR, "indices", "ind_nifty500list.csv")


def members(path: str = LIST_PATH) -> pd.DataFrame:
    """The current list in the index loader's shape: Symbol, Company Name, Industry, Indices."""
    if not os.path.exists(path):
        return pd.DataFrame(columns=["Symbol", "Company Name", "Industry", "Indices"])
    frame = pd.read_csv(_pack(path))
    frame["Symbol"] = frame["Symbol"].astype(str).str.strip().str.upper()
    frame = frame[frame["Symbol"].map(is_tradeable_symbol)].drop_duplicates("Symbol")
    # A stock NSE renamed is listed under the ticker its prices are read under
    # (nse_identity.price_tickers, S227): SHUKRAMED since 6 Dec 2026, as the list names it.
    renamed = {new: a["new_symbol"] for new, a in price_tickers(set(frame["Symbol"])).items()}
    if renamed:
        frame["Symbol"] = frame["Symbol"].replace(renamed)
        frame = frame.drop_duplicates("Symbol")
    return pd.DataFrame({
        "Symbol": frame["Symbol"].values,
        "Company Name": frame["Company Name"].fillna(frame["Symbol"]).values,
        "Industry": frame["Industry"].fillna(xu.UNCLASSIFIED).values,
        "Indices": xu.SHORT_FORM,
    }).reset_index(drop=True)


@st.cache_data(show_spinner=False, ttl=3600)
def fetch_members() -> pd.DataFrame:
    return members()


def nifty_1000_members(path: str = NIFTY_1000_PATH) -> pd.DataFrame:
    """NSE's Nifty 1000 list in the index loader's shape, NSE's own industry kept.

    Indices is NANOCAP_250_SHORT for every row: system_universe() keeps the
    750's own rows (and their tags) and uses this only for the other 250.
    """
    if not os.path.exists(path):
        return pd.DataFrame(columns=["Symbol", "Company Name", "Industry", "Indices"])
    frame = pd.read_csv(_pack(path))
    frame.columns = [str(c).strip() for c in frame.columns]
    frame["Symbol"] = frame["Symbol"].astype(str).str.strip().str.upper()
    frame = frame[frame["Symbol"].map(is_tradeable_symbol)].drop_duplicates("Symbol")
    return pd.DataFrame({
        "Symbol": frame["Symbol"].values,
        "Company Name": frame["Company Name"].fillna(frame["Symbol"]).values,
        "Industry": frame["Industry"].fillna(xu.UNCLASSIFIED).map(nse_industry).values,
        "Indices": xu.NANOCAP_250_SHORT,
    }).reset_index(drop=True)


def nifty_500_members(path: str = NIFTY_500_PATH) -> pd.DataFrame:
    """NSE's Nifty 500 list: which of the 750 the Nifty 500 ranks (S446). Their rows, tags and industries stay the 750's."""
    if not os.path.exists(path):
        return pd.DataFrame(columns=["Symbol"])
    frame = pd.read_csv(_pack(path))
    frame.columns = [str(c).strip() for c in frame.columns]
    symbols = frame["Symbol"].astype(str).str.strip().str.upper()
    return pd.DataFrame({"Symbol": symbols[symbols.map(is_tradeable_symbol)].drop_duplicates().values})


_LABELS_750: dict[str, str] | None = None
_UNMATCHED: set[str] = set()


def _industry_key(label) -> str:
    """A spelling-proof key: case, punctuation, spacing and "&" / "and" ignored."""
    import re
    return re.sub(r"[^a-z0-9]", "", str(label).lower().replace("&", "and"))


def _labels_750() -> dict[str, str]:
    """{key: label} for every industry the 750's own file (Nifty Total Market) uses."""
    global _LABELS_750
    if _LABELS_750 is None:
        path = os.path.join(REPO_DATA_DIR, "indices", "ind_niftytotalmarket_list.csv")
        try:
            frame = pd.read_csv(_pack(path))
            frame.columns = [str(c).strip() for c in frame.columns]
            _LABELS_750 = {_industry_key(v): str(v).strip() for v in frame["Industry"].dropna().unique()}
        except (OSError, KeyError, ValueError):
            _LABELS_750 = {}
    return _LABELS_750


def nse_industry(label) -> str:
    """NSE's industry in the 750's own spelling, matched automatically.

    The Nifty 1000 file wrote "Oil, Gas & Consumable Fuels" and "Media, Entertainment & Publication" where the 750's
    write them without commas, so one sector was two on Sectors and under the live sector cap (S194 F2). Owner,
    22 Nov 2026: "we should match both so in future same issue should be handled automatically". Every label is
    matched to the 750's label with the same key (case, punctuation, spacing, "&"/"and" ignored); a label the 750
    does not use at all is kept as NSE writes it and logged once by name.
    """
    text = " ".join(str(label).replace(",", " ").split())
    hit = _labels_750().get(_industry_key(label))
    if hit is not None:
        return hit
    if _labels_750() and text not in _UNMATCHED and text != xu.UNCLASSIFIED:
        _UNMATCHED.add(text)
        import logging
        logging.getLogger("nse_momentum").warning(
            "Nifty 1000 industry %r matches none of the 750's; kept as NSE writes it.", text)
    return text


@st.cache_data(show_spinner=False, ttl=3600)
def fetch_nifty_1000_members() -> pd.DataFrame:
    return nifty_1000_members()


def company_names(list_path: str = LIST_PATH, nifty_1000_path: str = NIFTY_1000_PATH) -> dict[str, str]:
    """{symbol: company name} from NSE's Nifty 1000 list and the system list, the system list last.

    A holding that has left the list it was bought from is not in today's ranking, which is where Portfolio reads
    names; it is in one of these, so it keeps its name (S198 (e) D6)."""
    out: dict[str, str] = {}
    for frame in (nifty_1000_members(nifty_1000_path), members(list_path)):
        out.update({str(s): str(n) for s, n in zip(frame["Symbol"], frame["Company Name"])
                    if str(n).strip() and str(n) != str(s)})
    return out


@st.cache_data(show_spinner=False, ttl=3600)
def fetch_company_names() -> dict[str, str]:
    return company_names()


def extra_members(system: str) -> pd.DataFrame:
    """The list a system adds to the 750: none, the ₹2,000 Cr list, or the Nifty 1000; for the Nifty 500 the part of it that
    it ranks. An unknown key is an error (S446)."""
    if xu.known(system) == xu.SYSTEM_750:
        return pd.DataFrame(columns=["Symbol"])
    if system == xu.SYSTEM_500:
        return nifty_500_members()
    return fetch_nifty_1000_members() if system == xu.SYSTEM_1000 else fetch_members()


def added_list(system: str) -> pd.DataFrame:
    """extra_members() read from the files as they are now, for the scripts that run once: the nightly rankings and the
    monthly freeze. They each chose the list with an "otherwise", which gave an unknown system the ₹2,000 Cr list (S446)."""
    if xu.known(system) == xu.SYSTEM_750:
        return pd.DataFrame(columns=["Symbol"])
    if system == xu.SYSTEM_500:
        return nifty_500_members()
    return nifty_1000_members() if system == xu.SYSTEM_1000 else members()


def nanocap_250(base: pd.DataFrame, n1000: pd.DataFrame) -> pd.DataFrame:
    """NIFTY NANOCAP 250: the Nifty 1000's members outside the current 750."""
    base_symbols = set(base["Symbol"].astype(str).str.upper()) if not base.empty else set()
    if n1000.empty:
        return n1000
    return n1000[~n1000["Symbol"].astype(str).str.upper().isin(base_symbols)].reset_index(drop=True)


def effective_nano(base: pd.DataFrame, extra: pd.DataFrame) -> pd.DataFrame:
    """Return Nano Cap candidates after giving the current 750 priority.

    The persisted Nano list is a month-end candidate set. Index rebalancing
    can move a candidate into the 750 before the next Nano rebuild, so the
    effective live Nano universe must always subtract the current 750.
    """
    base_symbols = set(base["Symbol"].astype(str).str.upper()) if not base.empty else set()
    out = extra[~extra["Symbol"].astype(str).str.upper().isin(base_symbols)].copy()
    assert_disjoint(base, out)
    return out.reset_index(drop=True)


def assert_disjoint(base: pd.DataFrame, nano: pd.DataFrame) -> None:
    """Hard invariant: effective Nano and the current 750 may never overlap."""
    base_symbols = set(base["Symbol"].astype(str).str.upper()) if not base.empty else set()
    nano_symbols = set(nano["Symbol"].astype(str).str.upper()) if not nano.empty else set()
    overlap = sorted(base_symbols & nano_symbols)
    if overlap:
        raise ValueError(
            "NANO universe disjointness invariant violated: " + ", ".join(overlap)
        )


def system_universe(system: str, base: pd.DataFrame, extra: pd.DataFrame) -> pd.DataFrame:
    """The stocks a system ranks: 750, effective Nano Cap, their union, or the Nifty 1000.

    `extra` is the list the system adds (extra_members): the ₹2,000 Cr list,
    or for the Nifty 1000 NSE's list. One definition for the app and the
    nightly precompute. The persisted Nano
    list is only a candidate list; the current 750 always has priority. An
    unknown key is an error, no longer the 750 (S446).
    """
    if xu.known(system) == xu.SYSTEM_1000:
        # The 750 with its own rows and tags, then NSE's other 250 (NIFTY NANOCAP 250). NSE's own Nifty 1000 file
        # decides who is in (owner, 2 Dec 2026, S263 C-F8): a Total Market stock that file does not list
        # (HEGRAPHITE, added to the Total Market on 27 Nov) is not ranked under the 1000, as its book leaves it out.
        listed = set(extra["Symbol"].astype(str).str.strip().str.upper()) if len(extra) and "Symbol" in extra else set()
        core = base[base["Symbol"].astype(str).str.upper().isin(listed)] if listed else base
        return pd.concat([core, nanocap_250(base, extra)], ignore_index=True)
    if system == xu.SYSTEM_500:
        # The 750's own rows of NSE's 500 (S446). Without NSE's list there is no Nifty 500: an empty universe stops the
        # night's ranking, where the 750 under its name would be believed.
        listed = set(extra["Symbol"].astype(str).str.strip().str.upper()) if len(extra) and "Symbol" in extra else set()
        return base[base["Symbol"].astype(str).str.upper().isin(listed)].reset_index(drop=True)
    nano = effective_nano(base, extra)
    if list_rule() == ULTRA_NANO:
        nano = outside_nifty_1000(nano)
    if system == xu.SYSTEM_NANO:
        return nano
    if system != xu.SYSTEM_COMBINED:
        return base
    return pd.concat([base, nano], ignore_index=True)


def outside_nifty_1000(nano: pd.DataFrame) -> pd.DataFrame:
    """An Ultra Nano Cap list less the Nifty 1000 of today (S198 (e)).

    The list is built outside the Nifty 1000 on its month-end session; a stock NSE adds to the Nifty 1000 before the
    next list is ranked there, as the 750 keeps priority over the ₹2,000 Cr list (effective_nano). Without the
    Nifty 1000 file the list is ranked as built.
    """
    n1000 = fetch_nifty_1000_members()
    if n1000.empty or nano.empty:
        return nano
    inside = set(n1000["Symbol"].astype(str).str.upper())
    return nano[~nano["Symbol"].astype(str).str.upper().isin(inside)].reset_index(drop=True)


def split_symbols(system: str, idx_info: pd.DataFrame) -> tuple[list[str], list[str]]:
    """(core, extra): the part the 750's price files serve, and the rest."""
    symbols = idx_info["Symbol"].unique().tolist()
    tags = (idx_info.set_index("Symbol")["Indices"].astype(str)
            if "Indices" in idx_info else pd.Series(dtype=str))
    nano = xu.known(system) == xu.SYSTEM_NANO
    extra = [s for s in symbols if nano or tags.get(s, "") == xu.SHORT_FORM]
    extra_set = set(extra)
    return [s for s in symbols if s not in extra_set], extra


def list_market_caps(symbols: list[str], path: str = LIST_PATH) -> pd.Series:
    """The extra universe's market caps from its month-end list, in rupees.

    Not fetch_market_caps: its repo snapshot holds only the 750, and NSE's PR
    archive is not certain to answer production (it did on 11 Dec 2026, one
    reading, S303 F6; docs/DATA_CORRECTNESS.md). (Its third fallback, one Yahoo request per stock,
    went with Yahoo on 2 Oct 2026.)
    """
    listed = pd.read_csv(_pack(path)) if os.path.exists(path) else None
    if listed is None or "MarketCapCr" not in listed.columns:
        return pd.Series(dtype=float)
    listed["Symbol"] = listed["Symbol"].astype(str).str.strip().str.upper()
    caps = listed.drop_duplicates("Symbol").set_index("Symbol")["MarketCapCr"] * CRORE
    return _by_price_ticker(caps, symbols, path).dropna()


def _list_tickers(symbols, path: str = LIST_PATH) -> dict[str, str]:
    """{price ticker: list ticker}: the inverse of the S227 rename members() applies.

    members() ranks a renamed stock under the ticker its prices are read under, which can differ from
    the list's (SHUKRAPHAR from 1 to 6 Dec 2026, while NSE's market-cap snapshot and the month-end list
    carried SHUKRAMED). A cap is looked up under the list ticker and reported under the ranked one
    (audit C02-005, 2 Dec 2026). Empty when the two agree, as for SHUKRAMED since 6 Dec.
    """
    try:
        listed = set(pd.read_csv(_pack(path))["Symbol"].astype(str).str.strip().str.upper())
    except (OSError, KeyError, ValueError):
        return {}
    wanted = set(symbols)
    return {a["new_symbol"]: new for new, a in price_tickers(listed).items() if a["new_symbol"] in wanted}


def _by_price_ticker(caps: pd.Series, symbols, path: str = LIST_PATH) -> pd.Series:
    """`caps` (indexed by NSE's ticker) read for `symbols` (the ranked tickers), indexed by the latter."""
    back = _list_tickers(symbols, path)
    out = caps.reindex([back.get(s, s) for s in symbols])
    out.index = list(symbols)
    return out


def system_market_caps(symbols, nse_path: str | None = None, list_path: str = LIST_PATH) -> pd.Series:
    """Market caps in rupees for a system's ranked stocks (S193 C, K4).

    NSE's file (data/nse_market_caps.csv) holds the Nifty 1000 only: on 30 Oct it priced
    192 of the 411 stocks on the > ₹2,000 Cr list (₹7.2 lakh Cr of ₹36.9 lakh Cr), so a share
    "of the list's market value" left out every stock outside the Nifty 1000. NSE's daily file has
    them all; the nightly snapshot now keeps the list's stocks too (scripts/sync_data.py). A stock
    the snapshot still lacks takes its month-end value from the list itself.
    """
    from src.core.config import REPO_MCAP_FILE

    symbols = [str(s) for s in symbols]
    path = nse_path or REPO_MCAP_FILE
    try:
        nse = pd.read_csv(_pack(path)).set_index("Symbol")["MarketCap"]
        nse = _by_price_ticker(pd.to_numeric(nse[~nse.index.duplicated()], errors="coerce"), symbols, list_path)
    except (OSError, KeyError, ValueError):
        nse = pd.Series(index=symbols, dtype=float)
    missing = [s for s in symbols if pd.isna(nse.get(s))]
    if missing:
        nse = nse.fillna(list_market_caps(missing, list_path))
    return nse.dropna()


HISTORY_PATH = os.path.join(REPO_DATA_DIR, "nanocap_membership.json")
ULTRA_NANO = "ultra_nano"   # scripts/build_extra_universe.ULTRA_NANO: the month entry's "rule" from the January 2027 list


def list_rule(path: str = HISTORY_PATH) -> str:
    """The rule the current list was built by: "ultra_nano" from the 30 Dec 2026 list (S198 (e)), else "".

    Pages name the system by it (extra_universe.nano_terms), so the names change the night the first Ultra Nano Cap
    list is written, with no code change after the 24 Dec freeze (S278)."""
    return membership_summary(path).get("rule", "")


def list_states(path: str = HISTORY_PATH) -> dict[str, str]:
    """The newest list's stocks as ultra_nano states: its symbols eligible, its tracked names tracked (S198 (e))."""
    from src.engine import ultra_nano as un

    entry = _newest(path)[1]
    states = {str(s): un.TRACKED for s in entry.get("tracked") or []}
    states.update({str(s): un.ELIGIBLE for s in entry.get("symbols") or []})
    return states


def _newest(path: str) -> tuple[str, dict]:
    """(the newest month's session, its entry), read once per change of the file: pages ask for the system's name
    many times a run."""
    try:
        st_ = os.stat(_pack(path))
    except OSError:
        return "", {}
    return _newest_at(_pack(path), (st_.st_mtime_ns, st_.st_size))


@functools.lru_cache(maxsize=4)
def _newest_at(path: str, _stamp: tuple[int, int]) -> tuple[str, dict]:
    import json

    try:
        with open(path, encoding="utf-8") as fh:
            months = json.load(fh).get("months", {})
    except (OSError, ValueError):
        return "", {}
    if not months:
        return "", {}
    as_of = max(months)
    return as_of, months[as_of]


def membership_summary(path: str = HISTORY_PATH) -> dict:
    """The newest month's list: count, the session it came from, its first day in use, and its rule."""
    as_of, entry = _newest(path)
    if not as_of:
        return {}
    return {"as_of": as_of, "effective_from": entry.get("effective_from"),
            "count": entry.get("count", len(entry.get("symbols", []))), "rule": entry.get("rule", "")}
