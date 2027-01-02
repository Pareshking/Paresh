"""How many shares each company has, now and on past days (S389, S461).

Two files with the exchange's number, one row for each change of it:
  nse_index_rebuild/shares/counts.csv   since the 1990s, collected by hand to 24 December 2026, each with its source (S335, its README)
  data/share_changes.csv                every change seen since, written each night by scripts/build_price_limits.py from the exchange's own list of
                                        securities: date (the evening it was seen), symbol, shares, before (the evening the old number was last
                                        seen; empty where the hand-made file was already behind)

And the companies' own number, from their ownership filings:
  data/reference/nse/shares_filed.csv   the total of each filing, of its own day (scripts/collect_filed_shares.py)

The exchange counts a new share once it is admitted to trading, which can be half a year after the company made it: on 1 January 2027 its list had
24.78 crore shares of Granules, the company's filing of 30 September 27.28. Where the two differ the company's own number counts from the day of its
filing, until the exchange's list has caught up (`joined`).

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
FILED = ROOT / "data" / "reference" / "nse" / "shares_filed.csv"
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


# A company whose filings give a total that its own notes take back: the list counts. HMT files 120.41 crore shares and says beside it that the cut of
# the President's 84.85 crore is not in them (its filings of 2025).
TAKEN_BACK = {"HMT"}


def filings(path: Path | None = FILED) -> pd.DataFrame:
    """date, symbol (today's code), shares (all), paid (those fully paid), one row for each filing, oldest first; empty without the file: the pages then
    count with the exchange's list alone."""
    from src.loaders import app_pack
    none = pd.DataFrame({"date": pd.Series(dtype="datetime64[ns]"), "symbol": pd.Series(dtype=str), "shares": pd.Series(dtype="float64"), "paid": pd.Series(dtype="float64")})
    if path is None:
        return none
    try:
        d = pd.read_csv(app_pack.resolve(path), usecols=["symbol", "date", "shares", "paid"], keep_default_na=False)
        d["date"] = pd.to_datetime(d["date"], format="%Y-%m-%d", errors="coerce")
        d["shares"], d["paid"] = pd.to_numeric(d["shares"], errors="coerce"), pd.to_numeric(d["paid"], errors="coerce")
    except FileNotFoundError:
        return none
    except (OSError, ValueError, KeyError) as exc:
        logger.warning("shares_filed.csv: the companies' own numbers of shares could not be read (%s); the exchange's list counts alone.", type(exc).__name__)
        return none
    d["symbol"] = d["symbol"].replace(later_codes())
    return d.loc[d["date"].notna() & (d["shares"] > 0) & (d["paid"] > 0) & ~d["symbol"].isin(TAKEN_BACK), ["date", "symbol", "shares", "paid"]].sort_values(["symbol", "date"], kind="stable").reset_index(drop=True)


SAME = .003         # two numbers of shares are one: a page shows no difference of this size
WRONG = 3           # a filing so many times the list, or so small a part of it, is of another size of share or a slip: the list counts
NEAR = pd.Timedelta(days=45)        # a filing is sent within three weeks of the day it counts: so near may a split lie whose other side it gives


def _split(a: float, b: float) -> bool:
    """Whether `a` shares can have become of `b`, or the other way round, by a split or free shares alone: 2 for 1, 3 for 2, 11 for 10."""
    k = max(a, b) / min(a, b)
    return k > 1.09 and any(abs(k * q / round(k * q) - 1) < .001 for q in range(1, 11))


def _other_side(listed: list[tuple[pd.Timestamp, float]], day: pd.Timestamp, *numbers: float) -> bool:
    """Whether a filing gives for `day` the number of the other side of a split: the old one just after it, or the new one just before. Beside that
    day's list it would read as half the shares, or as twice as many."""
    at = on(listed, day)
    near = [n for i, (d, n) in enumerate(listed) if d <= day + NEAR and (i + 1 == len(listed) or listed[i + 1][0] > day - NEAR)] if at else ()
    return any(_split(n, at) and abs(x / n - 1) <= SAME for n in near for x in numbers)


def _both(listed: list[tuple[pd.Timestamp, float]], filed: list[tuple[pd.Timestamp, float, float]]) -> Iterable[tuple[pd.Timestamp, float, tuple[float, float] | None]]:
    """(day, what the exchange's list says, the company's own (all shares, those fully paid) while they count and None while the list does).

    The list takes over again when it reaches the company's number or goes past it, when it grows (more new shares) or is cut to a part (shares put
    together), or when a later filing agrees with it. What it says on the way there, a part of the new shares admitted, is not the number of all."""
    close = lambda a, b: abs(a / b - 1) <= SAME  # noqa: E731
    list_, own = None, None
    filed = [x for x in filed if not _other_side(listed, *x)]
    for day, a_filing, n, paid in sorted([(d, 0, n, n) for d, n in listed] + [(d, 1, n, paid) for d, n, paid in filed]):
        if a_filing:
            if list_ is None:
                continue                      # a company the list has no number of: nothing to hold the filing against
            own = None if close(n, list_) or close(paid, list_) or not 1 / WRONG < n / list_ < WRONG else (n, paid)
        else:
            was, list_ = list_, n
            if own is not None and was is not None and (close(n, own[0]) or close(n, own[1]) or (n > own[0]) != (was > own[0]) or n > max(was, own[0]) * (1 + SAME) or n < min(was, own[0]) * .7):
                own = None
        yield day, list_, own


def joined(listed: list[tuple[pd.Timestamp, float]], filed: list[tuple[pd.Timestamp, float, float]]) -> list[tuple[pd.Timestamp, float]]:
    """One company's numbers, (from, shares): the exchange's list, and the company's own number from the day of a filing that differs from it."""
    out: list[tuple[pd.Timestamp, float]] = []
    for day, list_, own in _both(listed, filed):
        now = list_ if own is None else own[0]
        if not out or out[-1][1] != now:
            if out and out[-1][0] == day:
                out.pop()
            out.append((day, now))
    return out


def _by(rows_: pd.DataFrame, *columns: str) -> dict[str, list[tuple]]:
    return {s: list(zip(g["date"], *(g[c] / CRORE for c in columns), strict=True)) for s, g in rows_.groupby("symbol", sort=False)}


def totals(path: Path | None = FILED, **paths) -> dict[str, dict[pd.Timestamp, float]]:
    """{symbol: {the day a filing counts: all shares in it, in crore}}, in the shares of that day; without those of the other side of a split."""
    f = filings(path)
    if f.empty:
        return {}
    r = rows(**paths)
    listed = _by(r[r["symbol"].isin(set(f["symbol"]))], "shares")
    return {s: {d: n for d, n in x if not _other_side(listed.get(s, []), d, n)} for s, x in _by(f, "shares").items()}


def times_the_list(day, filed: Path | None = FILED, **paths) -> dict[str, float]:
    """{symbol: how many times the exchange's number of shares the company's own is on `day`}, of those where its own counts. The exchange's market value
    of a company is its price times the shares in the list; only fully paid ones are in it."""
    f = filings(filed)
    f = f[f["date"] <= pd.Timestamp(day)]
    if f.empty:
        return {}
    own, r = _by(f, "shares", "paid"), rows(**paths)
    r = r[r["symbol"].isin(own) & (r["date"] <= pd.Timestamp(day))]
    last = {s: list(_both(x, own[s]))[-1] for s, x in _by(r, "shares").items()}
    return {s: theirs[1] / list_ for s, (_, list_, theirs) in last.items() if theirs is not None and abs(theirs[1] / list_ - 1) > SAME}


def by_company(symbols: Iterable[str] | None = None, until=None, filed: Path | None = FILED, **paths) -> dict[str, list[tuple[pd.Timestamp, float]]]:
    """{symbol: [(from, shares in crore)]}, the form price_to_profit.Inputs.counts reads."""
    r, f = rows(**paths), filings(filed)
    if symbols is not None:
        r, f = r[r["symbol"].isin(set(symbols))], f[f["symbol"].isin(set(symbols))]
    if until is not None:
        r, f = r[r["date"] <= pd.Timestamp(until)], f[f["date"] <= pd.Timestamp(until)]
    own = _by(f, "shares", "paid")
    return {s: joined(x, own[s]) if s in own else x for s, x in _by(r, "shares").items()}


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
