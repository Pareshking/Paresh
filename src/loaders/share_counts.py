"""How many shares each company has, now and on past days (S389).

Two files, one row for each change of a company's number of shares:
  nse_index_rebuild/shares/counts.csv   since the 1990s, collected by hand to 24 December 2026, each with its source (S335, its README)
  data/share_changes.csv                every change seen since, written each night by scripts/build_price_limits.py from the exchange's own list of
                                        securities: date (the evening it was seen), symbol, shares, before (the evening the old number was last
                                        seen; empty where the hand-made file was already behind)

A number is that of its own day, before later splits. `steps` ({symbol: [(ex-date, how many shares one became)]}, price_to_profit.split_steps) turns
it into today's shares. The two numbers around a split carry its date; other changes are dated by the evening or the month end they were first seen.
"""
from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

import pandas as pd

from src.core.config import CRORE
from src.core.logger import logger

ROOT = Path(__file__).resolve().parents[2]
BY_HAND = ROOT / "nse_index_rebuild" / "shares" / "counts.csv"
CHANGES = ROOT / "data" / "share_changes.csv"
COLUMNS = ["date", "symbol", "shares", "before"]


def _read(path: Path, names: dict[str, str]) -> pd.DataFrame:
    from src.loaders import app_pack
    try:
        d = pd.read_csv(app_pack.resolve(path), usecols=lambda c: c in names, keep_default_na=False).rename(columns=names)
        d["date"], d["shares"] = pd.to_datetime(d["date"], format="%Y-%m-%d", errors="coerce"), pd.to_numeric(d["shares"], errors="coerce")
        return d.loc[d["date"].notna() & (d["shares"] > 0), ["date", "symbol", "shares"]]
    except FileNotFoundError:
        pass
    except (OSError, ValueError, KeyError) as exc:
        logger.warning("%s: the numbers of shares could not be read (%s); the pages say so.", path.name, type(exc).__name__)
    return pd.DataFrame({"date": pd.Series(dtype="datetime64[ns]"), "symbol": pd.Series(dtype=str), "shares": pd.Series(dtype="float64")})


def later_codes(since: str = "2026-12-20") -> dict[str, str]:
    """{code: today's code} of the codes the exchange changed after the hand-made files were closed (they carry that day's codes)."""
    from src.loaders import nse_identity
    c = nse_identity.symbol_changes()
    out: dict[str, str] = {}
    for old, new in c.loc[c["date"] > pd.Timestamp(since), ["old", "new"]].itertuples(index=False) if len(c) else ():
        out = {k: new if v == old else v for k, v in out.items()} | {old: new}
    return {k: v for k, v in out.items() if k != v}


def rows(by_hand: Path = BY_HAND, changes: Path = CHANGES) -> pd.DataFrame:
    """date, symbol (today's code), shares: one row for each change, oldest first."""
    a = _read(by_hand, {"ticker": "symbol", "from": "date", "shares": "shares"})
    b = _read(changes, {"symbol": "symbol", "date": "date", "shares": "shares"})
    d = pd.concat([a, b], ignore_index=True)
    d["symbol"] = d["symbol"].replace(later_codes())
    return d.drop_duplicates(["symbol", "date"], keep="last").sort_values(["symbol", "date"], kind="stable").reset_index(drop=True)


def by_company(symbols: Iterable[str] | None = None, until=None, **paths) -> dict[str, list[tuple[pd.Timestamp, float]]]:
    """{symbol: [(from, shares in crore)]}, the form price_to_profit.Inputs.counts reads."""
    r = rows(**paths)
    if symbols is not None:
        r = r[r["symbol"].isin(set(symbols))]
    if until is not None:
        r = r[r["date"] <= pd.Timestamp(until)]
    return {s: list(zip(g["date"], g["shares"] / CRORE, strict=True)) for s, g in r.groupby("symbol", sort=False)}


FEWER = 50      # under this part of its next number, a company had not yet made the shares it came to the exchange with


def from_listing(held: list[tuple[pd.Timestamp, float]], first) -> list[tuple[pd.Timestamp, float]]:
    """The numbers of a company that came to the exchange on `first`. Before that a large company may have a few thousand shares; a new number is dated by
    the evening it was first seen, which can be weeks after the listing (Atomberg: 59,957 shares to March 2026, 54.87 crore seen on 30 December, listed on
    the 18th). It came with them, so they count from its first day."""
    return [(pd.Timestamp(first), n) if i and held[i - 1][0] < first < d and held[i - 1][1] < n / FEWER else (d, n) for i, (d, n) in enumerate(held)] if first == first and first is not None else held


def on(held: list[tuple[pd.Timestamp, float]] | None, day) -> float | None:
    """The number of shares on `day`, in crore; None before the first one held."""
    n = [x for d, x in held or () if d <= pd.Timestamp(day)]
    return n[-1] if n else None


def more(held: list[tuple[pd.Timestamp, float]] | None, day, since, steps: Iterable[tuple[pd.Timestamp, float]] = ()) -> float | None:
    """How many more shares on `day` than on `since`, in %, splits and free shares apart; None where one of the two numbers is not held."""
    now, then = on(held, day), on(held, since)
    if now is None or then is None:
        return None
    for ex, k in steps:
        if pd.Timestamp(since) < ex <= pd.Timestamp(day):
            then *= k
    return (now / then - 1) * 100


def by_quarter(held: list[tuple[pd.Timestamp, float]] | None, day, steps: Iterable[tuple[pd.Timestamp, float]] = (), quarters: int = 9) -> list[tuple[pd.Timestamp, float]]:
    """[(a quarter's end, shares in crore)] of the last quarters before `day`, all in today's shares; the quarters before the first number held are left out, and those before the company had the shares it came to the exchange with."""
    ends = pd.date_range(end=pd.Timestamp(day), periods=quarters, freq="QE")
    out = []
    for end in ends:
        n = on(held, end)
        if n is not None:
            for ex, k in steps:
                n *= k if end < ex <= pd.Timestamp(day) else 1
            out.append((end, n))
    return [(end, n) for end, n in out if n >= out[-1][1] / FEWER]
