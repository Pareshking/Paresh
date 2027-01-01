"""Prices and industries for stocks that were in the index and later were not.

The app's deep price history is the CURRENT constituents' (price_loader). A
backtest scored on the index as it stood must also be able to hold a name that
has since been dropped, or the pool it picks from is only the survivors, which
flatters the result. In 2026, 54 to 98 of the 750 members at each month end had
no prices at all.

data/former_member_prices.parquet holds the adjusted closes of every stock that
was a member at any recorded date and is not in the current universe, filed under
its current ticker. scripts/sync_former_member_prices.py maintains it; this module
only reads it and joins it onto a price frame.

Names with no usable history (merged out of existence, so neither Screener nor NSE's
committed closes have them) are listed in the sidecar JSON rather than hidden.
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any
from collections.abc import Iterable

import pandas as pd

from src.core import once
from src.core.config import TV_CLASSIFICATION_FILE
from src.engine.membership import members_on
from src.loaders.app_pack import resolve as _pack

REPO_DATA = Path(__file__).resolve().parents[2] / "data"
PRICES_FILE = REPO_DATA / "former_member_prices.parquet"
META_FILE = REPO_DATA / "former_member_prices.json"
INDEX_FILE = REPO_DATA / "indices" / "ind_niftytotalmarket_list.csv"
# Fewer valid sessions than this is not a price history; it is a stray print.
MIN_SESSIONS = 60


def symbols_needed(history: dict[str, Any] | None, columns: Iterable[str]) -> list[str]:
    """Every name the record ever lists as a member (under its current ticker)
    that the price frame does not already carry."""
    if not history or not history.get("baseline"):
        return []
    dates = [history["baseline"]["date"]] + [c["date"] for c in history.get("changes") or []]
    union: set[str] = set()
    for d in dates:
        union |= members_on(history, d, canonical=True) or set()
    return sorted(union - set(columns))


def load() -> pd.DataFrame:
    """The stored adjusted closes, or an empty frame when there is no file."""
    if not PRICES_FILE.exists():
        return pd.DataFrame()
    return once.file(PRICES_FILE, pd.read_parquet).copy(deep=False)


def unavailable() -> list[str]:
    """Names the sync could not find usable prices for."""
    try:
        return list(json.loads(META_FILE.read_text(encoding="utf-8")).get("unavailable", []))
    except (OSError, ValueError):
        return []


def out_of_date(needed: Iterable[str], stored: Iterable[str], missing: Iterable[str]) -> list[str]:
    """Names on which the committed file disagrees with the membership record.

    The file is right when every former member the record needs is either priced
    or listed as unavailable, and nothing listed unavailable has stopped being
    needed. A name that leaves the index between the monthly runs (IGLSPIRITS,
    13 Nov 2026, S135) breaks the first; one that rejoins it breaks the second.
    Empty means the file is up to date.
    """
    return sorted((set(needed) - set(stored)) ^ set(missing))


def dates_behind(stored: pd.DataFrame, newest) -> bool:
    """Whether the stored file ends before `newest`, the newest NSE close on file.

    Membership alone (out_of_date) let the file sit on 13 Nov 2026 for 224 of its 258
    names: the Nano page valued BODALCHEM, which left the list, at its 13 Nov close
    (158.59) while the record's frame had NSE's 30 Nov (141.37). The nightly run now
    also rebuilds when the file's dates fall behind (1 Dec 2026)."""
    if stored is None or stored.empty or newest is None or pd.isna(newest):
        return False
    return pd.Timestamp(stored.index.max()).normalize() < pd.Timestamp(newest).normalize()


def with_former_members(adj_close: pd.DataFrame, history: dict[str, Any] | None = None,
                        *, stored: pd.DataFrame | None = None) -> pd.DataFrame:
    """`adj_close` plus a column for each stored former member it lacks.

    Only names the membership record lists are added, so a stale file can never
    widen the pool beyond the index's own members, and with no record nothing is
    added at all. The backtester's membership mask then decides on every date who
    may be held; the extra columns on their own select nothing.
    """
    extra = load() if stored is None else stored
    if extra.empty or adj_close.empty or not history:
        return adj_close
    wanted = set(symbols_needed(history, adj_close.columns))
    keep = [c for c in extra.columns if c in wanted]
    if not keep:
        return adj_close
    add = extra[keep].reindex(adj_close.index).astype("float32")
    return pd.concat([adj_close, add], axis=1)


def industry_for(symbols: Iterable[str], *, tv_file: Path | str = TV_CLASSIFICATION_FILE,
                 index_file: Path | str = INDEX_FILE, as_of=None,
                 changes_file: Path | str | None = None) -> dict[str, str]:
    """An NSE industry for each of `symbols`, for the sector cap.

    The index files label only the CURRENT members, so a former member has no NSE
    industry on file. Its TradingView industry is mapped to the NSE industry most
    of the current members with that TradingView industry carry (leave-one-out
    accuracy 82% on the 750). A name nothing can place falls to "Other", which the
    cap treats as one group.

    `as_of`: the TradingView labels in force at the end of that day, every recorded
    change after it undone (tv_loader.labels_as_of, S264 C10-047), for the votes and
    the names alike. None is the file as it is. The index file is today's either way.
    """
    idx = pd.read_csv(_pack(index_file))
    idx.columns = [str(c).strip() for c in idx.columns]
    tv = pd.read_csv(_pack(tv_file))
    tv.columns = [str(c).strip() for c in tv.columns]
    if as_of is not None:
        from src.loaders import tv_loader
        changes = tv_loader.read_changes(str(changes_file or tv_loader.TV_CLASSIFICATION_CHANGES_FILE))
        tv = tv_loader.labels_as_of(tv, changes, as_of)
    nse = dict(zip(idx["Symbol"], idx["Industry"]))
    votes: dict[str, Counter] = defaultdict(Counter)
    sector_votes: dict[str, Counter] = defaultdict(Counter)
    # A blank label (a stock TradingView has not been asked about yet, tv_loader's reconcile) is no
    # vote and places no one (S264 C02-034): NaN would otherwise pool every blank row under one key.
    def label(v) -> str | None:
        return None if pd.isna(v) or not str(v).strip() else v

    for sym, sector, industry in zip(tv["Symbol"], tv["TV_Sector"], tv["TV_Industry"]):
        if sym in nse:
            if label(industry) is not None:
                votes[industry][nse[sym]] += 1
            if label(sector) is not None:
                sector_votes[sector][nse[sym]] += 1
    cls = {r.Symbol: (label(r.TV_Sector), label(r.TV_Industry)) for r in tv.itertuples()}

    def top(counter: Counter) -> str | None:
        return sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] if counter else None

    listed = _nifty_1000_industries()
    out: dict[str, str] = {}
    for s in symbols:
        sector, industry = cls.get(s, (None, None))
        # NSE's own industry from the Nifty 1000 list, only for a name nothing else places:
        # every name placed before keeps its industry, so no backtest's cap moves (S175).
        out[s] = (top(votes.get(industry, Counter())) or top(sector_votes.get(sector, Counter()))
                  or listed.get(s) or "Other")
    return out


def _nifty_1000_industries() -> dict[str, str]:
    """{symbol: NSE industry} from the Nifty 1000 list, in the 750's spelling; {} without it."""
    try:
        from src.loaders.extra_universe_loader import nifty_1000_members
        frame = nifty_1000_members()
    except (OSError, ValueError, KeyError):
        return {}
    return {str(s): str(i) for s, i in zip(frame["Symbol"], frame["Industry"])
            if str(i) and str(i) != "Unclassified"}
