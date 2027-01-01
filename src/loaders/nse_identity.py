"""Which old NSE symbol is which current one: renames without a hand-kept ledger.

Owner, 2026-10-02: "Bhavcopy carries an ISIN. If you join on ISIN ... most
renames resolve themselves, and the ledger then only covers securities whose
ISIN changed." Two of NSE's own records, both committed:

  data/reference/nse/symbolchange.csv  NSE's list of ticker changes, 1999 on
                                       (scripts/sync_nse_reference.py)
  data/reference/nse/isin_history.csv  every (symbol, ISIN) the bhavcopy carried,
                                       22 Jun 2011 - 4 Jun 2021, first and last day
                                       (scripts/build_isin_history.py)
  data/reference/nse/equity_l.csv      today's listed symbols and their ISINs

An old symbol (not listed today) maps to a current one when NSE's list
chains it there, or when its last ISIN is a current symbol's ISIN, or -- an
ISIN changes with the face value (20MICRONS: INE144J01019, then
INE144J01027 after Rs 10 -> Rs 5) -- when the first nine characters (the
issuer and security type) match exactly one current ISIN. Measured
2026-10-02: 575 renames, 267 confirmed by both records, none in conflict
once the target must be listed today (the 21 in the ledger all among them).

A matched identity is not always one continuous price: a company restructured
in insolvency keeps its issuer code while the old equity is extinguished
(DHFL -> PIRAMALFIN). nse_prices.chain_symbols therefore joins an automatic
rename only where the two series meet: at most MAX_GAP_DAYS apart, the
price within MAX_JUMP across the join.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.core import once
from src.core.logger import read_failed

REFERENCE = Path(__file__).resolve().parents[2] / "data" / "reference" / "nse"
SYMBOLCHANGE = REFERENCE / "symbolchange.csv"
HEADING = "OLD SYMBOL"     # the second field of its heading row
ISIN_HISTORY = REFERENCE / "isin_history.csv"
EQUITY_L = REFERENCE / "equity_l.csv"

ISSUER_PREFIX = 9          # "INE144J01": country, issuer, security type
MAX_GAP_DAYS = 100         # last old session to first new session: a rename often comes with a
                           # suspension of weeks (CASTROL -> CASTROLIND 16 days, AVANTI -> AVANTIFEED 82)
MAX_JUMP = 0.25            # adjusted close across the join


def symbol_changes(path: Path = SYMBOLCHANGE) -> pd.DataFrame:
    """NSE's ticker changes: old, new, date (oldest first)."""
    try:
        raw = pd.read_csv(path, header=None, encoding="latin1",
                          names=["company", "old", "new", "date"], dtype=str)
    except (OSError, ValueError) as exc:
        read_failed(path, exc, "no NSE ticker change is joined")    # S264 C02-035: absent and broken were alike
        return pd.DataFrame(columns=["old", "new", "date"])
    raw = raw[raw["old"].str.strip().str.upper() != HEADING]   # NSE added a heading row on 1 Dec 2026 (S322 G9)
    out = pd.DataFrame({
        "old": raw["old"].str.strip().str.upper(),
        "new": raw["new"].str.strip().str.upper(),
        "date": pd.to_datetime(raw["date"].str.strip(), format="%d-%b-%Y", errors="coerce"),
    })
    return out[(out["old"] != "") & (out["new"] != "")].sort_values("date", kind="stable")


def current_isins(path: Path = EQUITY_L) -> dict[str, str]:
    """{ISIN: symbol} for every equity listed today."""
    try:
        raw = pd.read_csv(path, dtype=str)
    except (OSError, ValueError) as exc:
        read_failed(path, exc, "no rename is matched by ISIN")
        return {}
    raw.columns = [c.strip().upper() for c in raw.columns]
    return dict(zip(raw["ISIN NUMBER"].str.strip(), raw["SYMBOL"].str.strip().str.upper()))


def recent_listings(since: pd.Timestamp, path: Path = EQUITY_L) -> dict[str, pd.Timestamp]:
    """{symbol: listing date} for every equity NSE lists today that it listed on or after `since` (S236 F18: the
    Screener's search finds a stock too new to rank)."""
    try:
        raw = pd.read_csv(path, dtype=str)
    except (OSError, ValueError) as exc:
        read_failed(path, exc, "no recent listing is named")
        return {}
    raw.columns = [c.strip().upper() for c in raw.columns]
    if "DATE OF LISTING" not in raw.columns:
        return {}
    d = pd.to_datetime(raw["DATE OF LISTING"].str.strip(), format="%d-%b-%Y", errors="coerce")
    keep = d >= since
    return dict(zip(raw.loc[keep, "SYMBOL"].str.strip().str.upper(), d[keep]))


def isin_history(path: Path = ISIN_HISTORY) -> pd.DataFrame:
    """symbol, isin, first, last: each pair the bhavcopy carried."""
    try:
        return pd.read_csv(path, parse_dates=["first", "last"])
    except (OSError, ValueError) as exc:
        read_failed(path, exc, "no rename is matched by ISIN history")
        return pd.DataFrame(columns=["symbol", "isin", "first", "last"])


def resolve(changes: pd.DataFrame | None = None, history: pd.DataFrame | None = None,
            current: dict[str, str] | None = None) -> pd.DataFrame:
    """old, new, source ("nse_list", "isin", "isin_prefix", or "nse_list+isin..."),
    conflict -- one row per old symbol: NSE's list chain to its last ticker
    (listed today or not), or the ISIN to a ticker listed today."""
    changes = symbol_changes() if changes is None else changes
    history = isin_history() if history is None else history
    current = current_isins() if current is None else current
    listed = set(current.values())
    by_prefix: dict[str, set[str]] = {}
    for isin, sym in current.items():
        by_prefix.setdefault(isin[:ISSUER_PREFIX], set()).add(sym)

    step = dict(zip(changes["old"], changes["new"]))       # oldest first: the latest wins

    def follow(sym: str) -> str | None:
        """The last ticker of NSE's chain, listed today or not: a company later
        merged or delisted (BHUSANSTL -> TATASTLBSL, merged into Tata Steel in
        2021) still traded under its new ticker, and a backtest of those years
        must hold it under one series."""
        seen = set()
        while sym in step and sym not in seen:
            seen.add(sym)
            sym = step[sym]
        return sym if seen else None

    last = history.sort_values("last").groupby("symbol").tail(1).set_index("symbol")["isin"].to_dict() if len(history) else {}

    def by_isin(sym: str) -> tuple[str | None, str]:
        isin = last.get(sym)
        if not isinstance(isin, str):
            return None, ""
        if isin in current:
            return current[isin], "isin"
        hits = by_prefix.get(isin[:ISSUER_PREFIX], set())
        return (next(iter(hits)), "isin_prefix") if len(hits) == 1 else (None, "")

    rows = []
    for sym in sorted(set(step) | set(last)):
        if sym in listed:
            continue                     # a listed symbol is never re-pointed
        by_list = follow(sym)
        via, how = by_isin(sym)
        if by_list and by_list not in listed and via:
            by_list = None               # a listed ticker by ISIN beats a list chain that ends unlisted
        if by_list and via and by_list != via:
            rows.append({"old": sym, "new": None, "source": f"nse_list|{how}",
                         "conflict": f"NSE list says {by_list}, {how} says {via}"})
        elif by_list or via:
            src = f"nse_list+{how}" if by_list and via else ("nse_list" if by_list else how)
            rows.append({"old": sym, "new": by_list or via, "source": src, "conflict": ""})
    return pd.DataFrame(rows, columns=["old", "new", "source", "conflict"])


def auto_renames(present: set[str] | None = None, **kwargs) -> dict[str, dict]:
    """{old: {"new_symbol", "evidence", "auto": True}} for the old symbols in
    `present` (all when None), conflicts left out."""
    table = resolve(**kwargs) if kwargs else once.of("nse renames", resolve)      # four readers of one page ask for it
    table = table[table["conflict"] == ""]
    if present is not None:
        table = table[table["old"].isin(present)]
    return {r.old: {"new_symbol": r.new, "evidence": r.source, "auto": True}
            for r in table.itertuples()}


def price_tickers(listed: set[str], ids_path: Path | str | None = None,
                  renames: dict[str, dict] | None = None) -> dict[str, dict]:
    """{list ticker: {"new_symbol": the ticker its prices are read under}} for a stock NSE renamed
    while it was on Nano Cap's lists (both tickers appear in `listed`, or the new one alone).

    Nano Cap's prices come from Screener by its company-id map (data/screener_company_ids.json).
    When NSE renames a stock its month-end list carries the new ticker. Two cases:

    - The id map carries the new ticker too, under the same company id: the store holds the
      company under both and price_source.read_renamed reads its whole history under the new
      one. A list that names the old ticker is read under the new, as the index lists' ticker
      changes are (S227, owner 6 Dec 2026: "let's do it now only": SHUKRAPHAR is read as
      SHUKRAMED, NSE's ticker from 20 Nov 2026, in every month, so a book that held it keeps
      it: one name, no sale and no buy).
    - The id map carries only the old ticker: the history is filed under it, so the new
      ticker is read under the old one (S227, 1 Dec 2026: without it the ranking found no
      price under SHUKRAMED and the fill would have sold the holding as "left the list").

    The membership reads either as an alias (members_on(canonical=True)).
    """
    ids = _screener_ids(ids_path)
    if not ids:
        return {}
    if renames is None:
        try:
            renames = auto_renames()
        except Exception:  # noqa: BLE001  (no reference files: no aliases, as before)
            return {}
    out: dict[str, dict] = {}
    for old, rec in renames.items():
        new = rec.get("new_symbol")
        if not new or new == old or new not in listed or old not in ids:
            continue
        if ids.get(new) == ids[old]:
            if old in listed:
                out[old] = {"new_symbol": new, "evidence": f"NSE renamed {old} to {new}; prices read under "
                                                           f"{new} (Screener id {ids[old]})", "auto": True}
        else:
            out[new] = {"new_symbol": old, "evidence": f"prices filed under {old} (Screener id {ids[old]})",
                        "auto": True}
    return out


def _screener_ids(ids_path: Path | str | None = None) -> dict[str, str]:
    """{ticker: Screener company id} from data/screener_company_ids.json, or {} when unreadable."""
    from src.core.config import SCREENER_IDS_FILE
    import json
    try:
        ids = json.loads(Path(ids_path or SCREENER_IDS_FILE).read_text(encoding="utf-8")).get("ids") or {}
    except (OSError, ValueError):
        return {}
    return {str(k): str(v) for k, v in ids.items()} if isinstance(ids, dict) else {}


def screener_renames(present, ids_path: Path | str | None = None,
                     renames: dict[str, dict] | None = None) -> dict[str, str]:
    """{old ticker: new ticker} for a stock NSE renamed whose two tickers are both in `present`
    (the Screener store's columns) under the same Screener company id.

    Once the id map carries the new ticker too, the sync writes the company's prices under the new
    one and the old ticker stops at its last print (S272: SHUKRAPHAR stopped at its 30 Nov 2026
    close while SHUKRAMED, Screener id 2733 as well, went on). price_source.read_renamed joins the
    two under the ticker price_tickers reads the stock under.
    The rename itself must be NSE's (auto_renames); a shared id alone is not enough.
    """
    present = {str(s) for s in present}
    ids = _screener_ids(ids_path)
    by_id: dict[str, int] = {}
    for sym in present & set(ids):
        by_id[ids[sym]] = by_id.get(ids[sym], 0) + 1
    if not any(n > 1 for n in by_id.values()):
        return {}   # no company under two tickers: the rename tables are not read
    if renames is None:
        try:
            renames = auto_renames(present)
        except Exception:  # noqa: BLE001  (no reference files: nothing read across)
            return {}
    out: dict[str, str] = {}
    for old, rec in renames.items():
        new = rec.get("new_symbol")
        if (new and new != old and old in present and new in present
                and old in ids and ids.get(new) == ids[old]):
            out[old] = new
    return out
