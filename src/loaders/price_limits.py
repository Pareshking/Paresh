"""Each share's price limits, and the days it closed at one (S389).

The exchange lets a share move so far in a day and no further: 2, 5, 10 or 20% from the close before. A share at its lowest price allowed finds no
buyer who pays more; one at its highest finds no seller who takes less. Shares with futures and options have no fixed limit: the exchange widens
their range during the day, so they are never counted here.

What the daily file can show, and what it cannot
  - It holds each day's highest, lowest and closing price. The close is the average of the last half hour's trades, so a close AT the limit says that
    every trade of the last half hour was at it: "closed at its limit". When the highest and the lowest price are that same price, the share had one
    price all day ("stuck", for one at its lowest).
  - It does not hold the orders. Someone may still have sold at the limit (the volume says how much changed hands), and a share that reached its
    limit in the last minutes only, and so closed near it and not at it, is not counted.

Four files, written each night by scripts/build_price_limits.py (nse_long_prices.yml), read by the new pages:
  data/price_limits.json            every share: series, limit in % for the next session, number of shares, since when every trade must be delivered;
                                    `as_of` the day of the prices, `limits_of` and `numbers_of` the evenings of the exchange's two lists
  data/at_limit.csv                 each close at a limit since the history's last day: date, code of that day, series, side, one price all day, source
  data/at_limit_history.parquet     the same since April 2016, written once
  data/at_limit_study.json          what became of shares at their lowest price allowed, once a week (src/engine/limit_study.py)

Two sources of a limit. `by` = "x": the exchange's own file of the evening before (the lowest and highest price it will take). `by` = "c": worked out
from the close before and the four limits, for the years before this job. Tried against the exchange's own daily list of shares that reached a limit
on six days (2011 to 2026): docs/archive/S389_NIGHTLY.md.
"""
from __future__ import annotations

import gzip
import io
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.core.logger import logger
from src.loaders.nse_adjusted import COPY_SHARE, SERIES_RANK

ROOT = Path(__file__).resolve().parents[2]
STATE = ROOT / "data" / "price_limits.json"
RECENT = ROOT / "data" / "at_limit.csv"
HISTORY = ROOT / "data" / "at_limit_history.parquet"
STUDY = ROOT / "data" / "at_limit_study.json"
SINCE = pd.Timestamp("2016-04-01")          # the micro and small companies' lists begin then; so do the pages' counts
SMALL_BOARD = ("SM", "ST", "SZ")
SERIES = tuple(s for s in SERIES_RANK if s not in ("RR", "IV", "T0"))         # companies; trusts and the same-day trades have their own
MAIN = tuple(s for s in SERIES if s not in SMALL_BOARD)
DELIVERY = ("BE", "BZ", "ST", "SZ")         # every purchase must be paid and taken: no buying and selling within the day
BANDS = (2, 5, 10, 20)
COLUMNS = ["date", "symbol", "series", "side", "all_day", "by"]
# the steps of price, and since when: one of 5 paise for all shares until June 2024, finer and coarser ones by price since
TICKS = ((.05, "2008-01-01"), (.01, "2024-06-10"), (.1, "2025-04-15"), (.5, "2025-04-15"), (1., "2025-04-15"), (5., "2025-04-15"))
HALF_PAISA = .004
LATELY = pd.Timedelta(days=30)              # so long a run of closes at a limit must be able to be seen
STALE = pd.Timedelta(days=5)                # a weekend and a holiday: an older list of who must deliver says nothing of today


# ---- the exchange's two files

def read_ranges(body: bytes) -> pd.DataFrame:
    """The exchange's list of securities of an evening (NSE_CM_security_<day>.csv.gz): symbol, series, low, high (the prices it takes on the NEXT
    session), shares. Raises ValueError when it is not that file."""
    raw = pd.read_csv(io.BytesIO(gzip.decompress(body) if body[:2] == b"\x1f\x8b" else body), dtype=str, keep_default_na=False,
                      usecols=lambda c: c in ("TckrSymb", "SctySrs", "PricRg", "IssdCptl", "DelFlg"))
    if not {"TckrSymb", "SctySrs", "PricRg", "IssdCptl"} <= set(raw.columns):
        raise ValueError("not the list of securities: " + ", ".join(raw.columns[:6]))
    raw = raw[raw["SctySrs"].isin(SERIES) & (raw.get("DelFlg", "N") != "Y")]
    ends = raw["PricRg"].str.extract(r"^\s*([\d.]+)\s*-\s*([\d.]+)\s*$").astype("float64")
    out = pd.DataFrame({"symbol": raw["TckrSymb"].str.strip().str.upper(), "series": raw["SctySrs"], "low": ends[0], "high": ends[1],
                        "shares": pd.to_numeric(raw["IssdCptl"], errors="coerce")})
    return out[(out["low"] > 0) & (out["high"] > out["low"])].drop_duplicates(["symbol", "series"]).reset_index(drop=True)


def read_bands(body: bytes) -> pd.DataFrame:
    """The exchange's list of limits of an evening (sec_list_<day>.csv): symbol, series, band in % for the NEXT session, None where it is not fixed."""
    raw = pd.read_csv(io.BytesIO(body), dtype=str, keep_default_na=False, encoding_errors="replace")
    raw.columns = [c.strip() for c in raw.columns]
    if not {"Symbol", "Series", "Band"} <= set(raw.columns):
        raise ValueError("not the list of limits: " + ", ".join(raw.columns[:6]))
    out = pd.DataFrame({"symbol": raw["Symbol"].str.strip().str.upper(), "series": raw["Series"].str.strip(),
                        "band": pd.to_numeric(raw["Band"], errors="coerce")})
    return out[out["series"].isin(SERIES)].drop_duplicates(["symbol", "series"]).reset_index(drop=True)


# ---- who closed at a limit

def _rows(day: pd.DataFrame, side: np.ndarray, by: str) -> pd.DataFrame:
    hit = side != ""
    d = day[hit]
    return pd.DataFrame({"date": d["date"], "symbol": d["symbol"], "series": d["series"], "side": side[hit],
                         "all_day": (d["high"] == d["low"]).astype("int8"), "by": by})[COLUMNS].reset_index(drop=True)


def at_limit(day: pd.DataFrame, ranges: pd.DataFrame, bands: pd.DataFrame) -> pd.DataFrame:
    """The shares of one session that closed at the lowest ("L") or the highest ("H") price the exchange allowed. `day`: that session's rows of the
    raw daily file; `ranges` and `bands`: the exchange's files of the evening before. A share without a fixed limit is left out."""
    d = day[day["series"].isin(SERIES) & (day["volume"] > 0)].merge(bands, on=["symbol", "series"], how="inner")
    d = d[d["band"].notna()].drop(columns="band").merge(ranges.rename(columns={"low": "least", "high": "most"})[["symbol", "series", "least", "most"]],
                                                       on=["symbol", "series"], how="inner")
    side = np.where((d["close"] - d["least"]).abs() < HALF_PAISA, "L", np.where((d["close"] - d["most"]).abs() < HALF_PAISA, "H", ""))
    return _rows(d, side, "x")


def worked_out(raw: pd.DataFrame) -> pd.DataFrame:
    """The same from prices alone, for sessions whose files are not held: the close is the day's lowest (highest) price and stands where one of the
    four limits puts it, to one step of price. The 2% limit belongs to shares every trade of which must be delivered. Where a step of
    price is over a quarter of the limit (a share of ₹1), one step would pass for a limit, so that limit is not looked for."""
    d = raw[raw["series"].isin(SERIES) & (raw["volume"] > 0) & (raw["prev_close"] > 0)]
    base, close = d["prev_close"].to_numpy("float64"), d["close"].to_numpy("float64")
    low, high = close <= d["low"].to_numpy("float64") + HALF_PAISA, close >= d["high"].to_numpy("float64") - HALF_PAISA
    strict, day = d["series"].isin(DELIVERY).to_numpy(), d["date"].to_numpy("datetime64[ns]")
    side = np.full(len(d), "", dtype=object)
    for band in BANDS:
        least, most = base * (100 - band) / 100, base * (100 + band) / 100
        for tick, since in TICKS:
            fine = (side == "") & (day >= np.datetime64(since)) & (tick * 100 <= base * band / 4) & ((tick <= .05) | (tick <= base * .0011)) & (strict | (band != 2))
            side[fine & low & (np.abs(close - least) < tick - 1e-6)] = "L"          # the exchange has rounded up, down and to the nearest step
            side[fine & (side == "") & high & (np.abs(close - most) < tick - 1e-6)] = "H"
    return _rows(d, side, "c")


def by_close(before: float, close: float, band: float | None) -> str:
    """"L" or "H" when a close stands where its limit puts it, from the close before and the limit alone; "" at neither. For the day whose own list is not
    here yet: the exchange names its limits the evening before. Tried on 30 and 31 December 2026: 35 of 45 found, none wrongly."""
    if not band or not before > 0 or not close > 0:
        return ""
    for side, k in (("L", -1), ("H", 1)):
        far = abs(close - before * (100 + k * band) / 100)
        if any(far < tick - 1e-6 for tick, _ in TICKS if tick * 100 <= before * band / 4 and (tick <= .01 or tick <= before * .0011)):
            return side
    return ""


LEAST_ROWS = 100            # a day with fewer rows is no session, and no copy of one


def _days(raw: pd.DataFrame) -> pd.DataFrame:
    """For each day of the raw daily file: how many rows it has (`size`), and the part of them with the close and the volume of the day before (`mean`)."""
    d = raw[["date", "symbol", "series", "close", "volume"]].sort_values(["symbol", "series", "date"], kind="stable")
    days = pd.DatetimeIndex(sorted(d["date"].unique()))
    at = pd.Series(days.get_indexer(d["date"]), index=d.index)
    same = (d["symbol"] == d["symbol"].shift()) & (d["series"] == d["series"].shift()) & (at == at.shift() + 1) & (d["close"] == d["close"].shift()) & (d["volume"] == d["volume"].shift())
    return same.groupby(at).agg(["mean", "size"]).set_axis(days)


def sessions(raw: pd.DataFrame) -> pd.DatetimeIndex:
    """The days that were sessions: not one with few rows, and not a copy. The raw daily file repeats the day before on 73 holidays since May 2021: nine of ten
    shares have its close and its volume (`nse_adjusted.copied_sessions` finds the same days in a wide table). Not every row has to be the same: rows the
    exchange's file left out were added to the real days alone, and by the sum of all volumes 58 of the 73 passed for sessions until 2 January 2027
    (S369, 12). `raw`: date, symbol, series, close, volume."""
    g = _days(raw)
    return pd.DatetimeIndex(g.index[(g["size"] >= LEAST_ROWS) & (g["mean"] <= COPY_SHARE)])


def copies_in(pack: Path) -> pd.DatetimeIndex:
    """The holidays on which the whole raw daily file repeats the day before, for a reader that takes a few shares from it."""
    raw = pd.read_parquet(pack, columns=["date", "symbol", "series", "close", "volume"])
    g = _days(raw.assign(date=pd.to_datetime(raw["date"]).astype("datetime64[ns]")))
    return pd.DatetimeIndex(g.index[(g["size"] >= LEAST_ROWS) & (g["mean"] > COPY_SHARE)])


def delivery_since(raw: pd.DataFrame) -> dict[str, tuple[str, pd.Timestamp | None]]:
    """{symbol: (its series on its last session, the first session of the unbroken run on which every trade had to be delivered, None if not now)}"""
    r = raw.loc[raw["series"].isin(SERIES), ["symbol", "date", "series"]].sort_values(["symbol", "date", "series"]).drop_duplicates(["symbol", "date"])
    strict = r["series"].isin(DELIVERY)
    free = r["date"].where(~strict).groupby(r["symbol"]).max()                   # the last session it was traded freely
    out, last = {}, r.groupby("symbol").last()
    starts = r[strict & ~(r["date"] <= r["symbol"].map(free))].groupby("symbol")["date"].min()
    for s, series in last["series"].items():
        out[s] = (series, starts.get(s) if series in DELIVERY else None)
    return out


# ---- what the pages read

def tidy(e: pd.DataFrame) -> pd.DataFrame:
    e = e[[c for c in COLUMNS if c in e.columns]].copy()
    if not set(COLUMNS) <= set(e.columns):
        raise ValueError("columns missing")
    e["date"] = pd.to_datetime(e["date"])
    for c in ("symbol", "series", "side", "by"):
        e[c] = e[c].astype(str)
    e["all_day"] = e["all_day"].astype("int8")
    return e


def _resolved(path: Path) -> Path:
    from src.loaders import app_pack
    return Path(app_pack.resolve(path))


def events(since=None, recent: Path = RECENT, history: Path = HISTORY) -> pd.DataFrame:
    """Every close at a limit, oldest first, with the code of that day; an empty frame when the files are not there or cannot be read."""
    parts = []
    for path, read in ((history, pd.read_parquet), (recent, pd.read_csv)):
        try:
            parts.append(tidy(read(_resolved(path), **({"keep_default_na": False} if read is pd.read_csv else {}))))
        except FileNotFoundError:
            continue
        except (OSError, ValueError, KeyError, TypeError) as exc:
            logger.warning("%s: closes at a price limit could not be read (%s); the pages say so.", path.name, type(exc).__name__)
    if not parts:
        return pd.DataFrame(columns=COLUMNS)
    e = pd.concat(parts, ignore_index=True).drop_duplicates(["date", "symbol", "series"], keep="last").sort_values(["date", "symbol"], kind="stable")
    return (e if since is None else e[e["date"] >= pd.Timestamp(since)]).reset_index(drop=True)


def state(path: Path = STATE) -> dict:
    """{"as_of", "limits_of", "numbers_of", "shares": {code: {"series", "band", "shares", "delivery_since"}}}; {} when it is not there or cannot be read.

    `as_of` is the day of the prices and of each share's series. The limits are those the exchange named on the evening of `limits_of` for the session
    after it; that is another evening when its list did not come, and None in a file written before S430."""
    try:
        held = json.loads(_resolved(path).read_text(encoding="utf-8"))
        day, *own = (None if (d := held.get(k)) is None else pd.Timestamp(d) for k in ("as_of", "limits_of", "numbers_of"))
        if day is None or pd.isna(day):
            raise ValueError("no day")
        return {"as_of": day, "limits_of": own[0], "numbers_of": own[1],
                "shares": {s: dict(zip(("series", "band", "shares", "delivery_since"), v, strict=True)) for s, v in held["shares"].items()}}
    except FileNotFoundError:
        return {}
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        logger.warning("%s: the shares' price limits could not be read (%s); the pages say so.", path.name, type(exc).__name__)
        return {}


def study(path: Path = STUDY) -> dict:
    """What became of shares that closed at their lowest price allowed; {} when it is not there or cannot be read."""
    try:
        held = json.loads(_resolved(path).read_text(encoding="utf-8"))
        return held if isinstance(held, dict) and held.get("one_price") is not None and held.get("moved") is not None else {}
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as exc:
        logger.warning("%s: what became of stuck shares could not be read (%s); the pages say so.", path.name, type(exc).__name__)
        return {}


class AtLimit:
    """The closes at a limit as the pages ask for them. `known` is False when the site does not hold the session `day`: then nothing is known of it,
    which is not the same as no share at its limit. Of every session since 2016 some shares stand in the files (18 at least), so a session without
    one is a session the files lack (`held`): the limits of the day can be here and its closes not, as the two come in files of their own."""

    def __init__(self, day, calendar=None, changes: pd.DataFrame | None = None, recent: Path = RECENT, history: Path = HISTORY, now: Path = STATE):
        self.day = pd.Timestamp(day)
        self.state = state(now)
        self.shares = self.state.get("shares", {})
        self.as_of, self.limits_of = self.state.get("as_of"), self.state.get("limits_of")
        e = events(recent=recent, history=history)
        e = e[e["date"] <= self.day]
        self.events, self.held = e, frozenset(e["date"])
        self._calendar = None if calendar is None else pd.DatetimeIndex(calendar)
        late = self._calendar[(self._calendar > self.day - LATELY) & (self._calendar <= self.day)] if calendar is not None else []
        self.known = self.as_of is not None and self.as_of >= self.day
        if self.known and (self.day not in self.held or len(late) and late[0] < min(self.held)):        # days running are counted back from the day
            logger.warning("%s, %s: the closes at a price limit to %s are not all here; the pages say so.", Path(history).name, Path(recent).name, self.day.date())
            self.known = False
        if self.as_of is not None and self.as_of < self.day - STALE:            # who must deliver is another list by now
            self.shares = {}
        elif self.limits_of != self.as_of:      # the evening's list of limits did not come: an older one is not told as the next session's (S430)
            self.shares = {s: {**v, "band": None} for s, v in self.shares.items()}
        self._was: dict[str, list[tuple[str, pd.Timestamp]]] = {}               # today's code: [(the code before, the day it changed)]
        if changes is None:
            from src.loaders import nse_identity
            changes = nse_identity.symbol_changes()
        for old, new, d in changes[changes["date"] >= SINCE][["old", "new", "date"]].itertuples(index=False) if len(changes) else ():
            self._was.setdefault(new, []).append((old, d))
        self._by = e.groupby("symbol", sort=False).indices            # {code: its rows}: five thousand small tables would take 70 MB
        last = None if self._calendar is None else self._calendar[self._calendar <= self.day].max()
        self._last = frozenset(e.loc[e["date"] == last, "symbol"])    # the codes at a limit on the last session: no other has a run to it

    def of(self, symbol: str, before: pd.Timestamp | None = None) -> pd.DataFrame:
        """The share's closes at a limit, those under its earlier codes too."""
        e = self.events.iloc[self._by.get(symbol, [])]
        e = e if before is None else e[e["date"] < before]
        for old, d in self._was.get(symbol, ()):
            if before is None or d < before:
                past = self.of(old, d)
                if len(past):
                    e = pd.concat([past, e[e["date"] >= d]])
        return e

    def _codes(self, symbol: str) -> set[str]:
        """Today's code and every one the share had before."""
        out, more = set(), [symbol]
        while more:
            if (s := more.pop()) not in out:
                out.add(s)
                more += [old for old, _ in self._was.get(s, ())]
        return out

    def days(self, symbol: str, side: str = "L", all_day: bool | None = None) -> list[pd.Timestamp]:
        e = self.of(symbol)
        e = e[(e["side"] == side) & (True if all_day is None else (e["all_day"] == int(all_day)))]
        return sorted(set(e["date"]))

    def on(self, symbol: str, day) -> tuple[str, bool] | None:
        """(side, one price all day) when the share closed at a limit on `day`."""
        e = self.of(symbol)
        e = e[e["date"] == pd.Timestamp(day)]
        return None if e.empty else (str(e["side"].iloc[-1]), bool(e["all_day"].iloc[-1]))

    def sides(self, symbols, since) -> dict[str, dict[str, str]]:
        """{session on file from `since` on: {share, by today's code: "L" or "H"}}, for `symbols`. A session that is not a key is not on file."""
        since = pd.Timestamp(since)
        out: dict[str, dict[str, str]] = {f"{d:%Y-%m-%d}": {} for d in sorted(self.held) if d >= since}
        lately = frozenset(self.events.loc[self.events["date"] >= since, "symbol"])
        for s in map(str, symbols):
            if not lately.isdisjoint(self._codes(s)):
                e = self.of(s)
                for d, side in e.loc[e["date"] >= since, ["date", "side"]].itertuples(index=False):
                    out[f"{d:%Y-%m-%d}"][s] = str(side)
        return out

    def run(self, symbol: str, side: str = "L", all_day: bool | None = None) -> int:
        """On how many sessions running, up to `day`, it closed at that limit. Needs the calendar of sessions."""
        if self._calendar is None or not self.known or self._last.isdisjoint(self._codes(symbol)):
            return 0
        have, n = set(self.days(symbol, side, all_day)), 0
        for d in self._calendar[self._calendar <= self.day][::-1]:
            if d not in have:
                break
            n += 1
        return n
