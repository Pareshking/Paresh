"""The rest of the day's bar for the long NSE file: open, high, low and volume on the basis of its closes (S338).

Owner, 27 Dec 2026: "Is NSE long file have Open, Close, Low, High etc saved? If not we should have it".

One row a stock and session, sorted by `ticker`, then `date`:
    ticker, date          today's ticker; the session
    open, high, low       the day's prices x price_factor; blank where the exchange printed none
    close                 the site's own adjusted close, the same float32 as nse_long_close.parquet
    volume                shares traded / share_factor
    value                 rupees traded that day on `exchange`, as printed: no split or dividend changes it
    raw_close             the close as traded
    price_factor          splits, bonuses, consolidations, demergers, rights, dividends of 10% or more: close / raw_close
    share_factor          the splits, bonuses and consolidations alone
    series, exchange      the series the row was read from; "BSE" where NSE has no row and BSE's day stands in (bse_fill.py)

**Volume is divided by share_factor, never by price_factor.** A demerger, a rights issue or a dividend lowers the price and gives
nobody more of the old shares, so dividing by it would invent trading before the ex-date.

Every price of a day is scaled by the same operations in the same order as its close, so a high that was at or above the close
stays there. Nothing is mended: a bar NSE or BSE printed wrong is written as printed and counted (`faults`). A name the close
file repeats (GUJFLUORO, the old ticker of GFLLIMITED) is not written twice: `repeats` in the report maps it.

Made by a job of its own after the price job (nse_long_ohlcv.yml, scripts/build_nse_long_ohlcv.py), from the rows that job read, by its
own functions: made_with() gives what its closes were made with. The closes themselves are the published file's, and a build that
does not come to each of them, to the last bit, stops. The day's open is not in the price job's raw pack, so it is kept in a pack
of its own (open_pack).

Readers: another site of the owner's, which reads the release each morning. No page of this app loads the file.
"""
from __future__ import annotations

from collections.abc import Iterable
from typing import Any

import numpy as np
import pandas as pd

from src.loaders import nse_adjusted as na
from src.loaders import nse_prices as npx
from src.loaders import nse_value

OHLCV_FILE = "nse_long_ohlcv.parquet"
REPORT_FILE = "nse_long_ohlcv_report.json"
OPEN_PACK_FILE = "nse_open_pack.parquet"
COLUMNS = ["ticker", "date", "open", "high", "low", "close", "volume", "value", "raw_close", "price_factor", "share_factor",
           "series", "exchange"]
FIELDS = ["open", "high", "low", "close", "volume", "value"]
NSE, BSE = "NSE", "BSE"

# The verdicts of nse_adjusted.action_factors that applied an action's own ratio.
RATIO_VERDICTS = ("applied", "date swapped", "small, applied")

# The hand corrections (data/nse_prices/notes.json) that multiplied or divided the shares, by the symbol and day they stand under there;
# the number is what they did to the shares, None: the correction's own factor. One not named here moved the price alone: a demerger, a rights
# issue, or a bonus in another kind of share. Kirloskar Brothers gave 15 shares for 20 and Asian Hotels 1 for 2, and both gave out a
# new company as well. tests/test_s338_adjusted_bars.py stops on a new correction that reads like a split and is not named.
SHARE_CORRECTIONS: dict[tuple[str, str], float | None] = {
    ("SHRIRAMFIN", "2025-01-10"): None, ("RAJESHEXPO", "2008-01-29"): None, ("RAMCOCEM", "2008-10-01"): None,
    ("JINDALSTEL", "2009-09-14"): None, ("RAMCOIND", "2009-09-14"): None, ("BHARTIARTL", "2009-07-24"): None,
    ("ALLCARGO", "2009-11-19"): None, ("GAMMNINFRA", "2009-10-26"): None, ("ENGINERSIN", "2010-05-06"): None,
    ("VEDL", "2008-08-08"): None, ("JMFINANCIL", "2008-09-08"): None, ("VINATIORGA", "2009-10-30"): None,
    ("JSLL", "2023-11-02"): None, ("JSLL", "2025-06-12"): None, ("GRAUWEIL", "2024-04-10"): None,
    ("NDL", "2012-03-23"): None, ("PAISALO", "2011-10-17"): None, ("SIGIND", "2018-08-29"): None,
    ("SHILCTECH", "2025-06-06"): None, ("ERAINFRA", "2008-09-17"): None, ("KWALITY", "2010-06-15"): None,
    ("KIRLOSBROS", "2010-04-20"): 1.333333, ("ASIANHOTNR", "2010-04-07"): 2.0,
}


def with_shares(corrections: Iterable[dict[str, Any]] | None) -> list[dict[str, Any]]:
    """notes.json's corrections, each that changed the number of shares with its `share_factor` (SHARE_CORRECTIONS)."""
    out = []
    for c in corrections or []:
        key = (c["symbol"], str(c["before"]))
        if "share_factor" not in c and key in SHARE_CORRECTIONS:
            own = SHARE_CORRECTIONS[key]
            c = {**c, "share_factor": float(c["factor"]) if own is None else own}
        out.append(c)
    return out


def price_rows(prices: pd.DataFrame) -> pd.DataFrame:
    """The one row a stock's day is read from, as nse_adjusted.wide picks it: stocks only, and of several series the best ranked."""
    p = prices[prices["series"].isin(na.PRICE_SERIES) & (prices["symbol"].fillna("") != "")].copy()
    p["_r"] = p["series"].map(na.SERIES_RANK).fillna(9)
    return p.sort_values(["date", "symbol", "_r"]).drop_duplicates(["date", "symbol"], keep="first").drop(columns="_r")


def share_factors(factors: pd.DataFrame, verdicts: pd.DataFrame) -> pd.DataFrame:
    """The part of `factors` that multiplied the shares: splits, bonuses and consolidations.

    Read from each action's verdict, not from the factor's size: a demerger, a rights issue and a large dividend move the
    price and leave the count of old shares alone, so volume is divided by this and never by `factors`. A bonus and
    a dividend of one ex-date are two verdicts; a split filed with a scheme keeps the split's ratio.
    """
    out = pd.DataFrame(1.0, index=factors.index, columns=factors.columns)
    if verdicts.empty:
        return out
    v = verdicts[verdicts["verdict"].isin(RATIO_VERDICTS) & verdicts["bc_factor"].notna()
                 & verdicts["kind"].astype(str).str.contains("|".join(na.ACTION_KINDS))]
    day = dict(zip(pd.DatetimeIndex(factors.index).as_unit("ns"), factors.index, strict=True))      # the verdicts' sessions are in nanoseconds
    for r in v.itertuples(index=False):
        out.at[day[pd.Timestamp(r.session).as_unit("ns")], r.symbol] *= float(r.bc_factor)
    return out


def made_with(close: pd.DataFrame, actions: pd.DataFrame, notes: dict[str, Any], symbols: Iterable[str]) -> dict[str, Any]:
    """What nse_prices.adjusted_close makes the closes of `symbols` with, for build(): the joined raw closes, both grids of factors, the
    corrections applied, the joins, and the names that repeat another's series. `close`: NSE's raw closes, BSE's days filled in.

    The same steps in the same order as nse_prices._all_adjusted, which keeps none of it. If they ever part, build() stops: it makes each
    published close again from what this gives.
    """
    j = npx.on_todays_codes(close, actions, notes)
    prices = npx.join_landed(j.factors, j.landed, product=True)
    noted, _ = npx.on_joined_symbol(with_shares(notes.get("corrections")), j.closes.columns, j.renames)
    corrections, _, _ = npx.uncovered(noted, prices, j.renames)             # sets a listed factor a correction replaces to 1 in `prices`
    shares = npx.join_landed(share_factors(j.factors, j.verdicts), j.landed, product=True)
    at = {s: s if s in j.closes.columns else npx.landed_in(j.landed, s) for s in symbols}
    return {"raw": j.closes, "factors": prices,
            # where a correction replaced an action, the action's ratio goes with it: the correction names its own
            "share_factors": shares.where(prices != 1.0, 1.0), "corrections": corrections, "landed": dict(j.landed),
            "repeats": {s: t for s, t in at.items() if t != s and t in j.closes.columns}, "verdicts": j.verdicts}


# ── the day's open, which the price job's raw pack does not hold ─────────────

KEYS = ["date", "symbol", "series"]
OPEN_COLUMNS = [*KEYS, "open", "bars"]


def day_marks(rows: pd.DataFrame) -> dict[pd.Timestamp, int]:
    """One number a session for its rows (symbol, series, close, high, low, volume): the same in any order of the rows, another for any other
    value. The open pack keeps the number of the rows its opens were read beside, so a session that was revised since is read again.
    The numbers of two parts of one session add up (modulo 2**64)."""
    r = rows[["symbol", "series"]].astype(object).fillna("").assign(**{c: rows[c].astype(float) for c in ("close", "high", "low", "volume")})
    got = pd.util.hash_pandas_object(r, index=False).groupby(pd.DatetimeIndex(rows["date"]).as_unit("ns")).sum()
    return {d: int(v) for d, v in got.items()}


def open_rows(rows: pd.DataFrame, marks: dict[pd.Timestamp, int]) -> pd.DataFrame:
    """The open pack's rows for the sessions of `rows`, with each session's number from `marks`."""
    out = rows[[*KEYS, "open"]].assign(date=pd.DatetimeIndex(rows["date"]).as_unit("ns"))
    return out.assign(bars=out["date"].map(marks).astype("uint64"))[OPEN_COLUMNS]


def write_opens(opens: pd.DataFrame, path) -> None:
    opens.sort_values(KEYS, kind="stable").to_parquet(path, index=False, compression="zstd", compression_level=9,
                                                      use_dictionary=[*KEYS, "bars"], column_encoding={"open": "BYTE_STREAM_SPLIT"})


def with_opens(prices: pd.DataFrame, opens: pd.DataFrame) -> pd.DataFrame:
    """NSE's raw rows with each row's `open`, by session, symbol and series; the order of the rows stays."""
    first = opens.drop_duplicates(KEYS, keep="first")[[*KEYS, "open"]]
    key = prices[KEYS].assign(date=pd.DatetimeIndex(prices["date"]).as_unit("ns"))
    return prices.assign(open=key.merge(first, on=KEYS, how="left", validate="many_to_one")["open"].to_numpy())


# ── the bars ─────────────────────────────────────────────────────────────────

def bse_rows(cells: pd.DataFrame, bse: pd.DataFrame) -> pd.DataFrame:
    """BSE's own bar for each day bse_fill took from BSE. `bse` needs date, code, open, high, low, shares, value."""
    c = cells.assign(date=pd.to_datetime(cells["date"]).astype("datetime64[ns]"), code=cells["bse_code"].astype("int64"))
    b = bse[bse["code"].isin(c["code"].unique())].drop_duplicates(["date", "code"], keep="first")
    b = b.assign(date=pd.to_datetime(b["date"]).astype("datetime64[ns]"))[["date", "code", "open", "high", "low", "shares", "value"]]
    out = c.merge(b, on=["date", "code"], how="left")
    return out.assign(close=out["bse_close"], volume=out["shares"].astype(float), series=BSE, exchange=BSE)[
        ["date", "symbol", "series", "exchange", *FIELDS]]


def in_rupees(p: pd.DataFrame) -> pd.Series:
    """`value` in rupees: the days R2's mirror rows carry x 1e5 are divided back, as the long file's traded value is."""
    ratio = (p["value"] / (p["close"] * p["volume"])).replace([np.inf, -np.inf], np.nan).groupby(p["date"]).transform("median")
    return p["value"].where(~nse_value.is_scaled(ratio), p["value"] / nse_value.MIRROR_SCALE)


def day_rows(prices: pd.DataFrame, cells: pd.DataFrame | None = None, bse: pd.DataFrame | None = None) -> pd.DataFrame:
    """One row a raw ticker and session: NSE's, the one nse_adjusted.wide reads the close from, and BSE's filled days.

    `prices` needs `open` (with_opens); `cells` is bse_fill.fill's list of the days it took from BSE."""
    p = price_rows(prices)
    p = p.reindex(columns=["date", "symbol", "series", *FIELDS]).assign(exchange=NSE)
    p["value"] = in_rupees(p)
    parts = [p] if cells is None or cells.empty else [p, bse_rows(cells, bse)]
    out = pd.concat(parts, ignore_index=True)
    out["date"] = pd.to_datetime(out["date"]).astype("datetime64[ns]")
    # NSE prints 0 for a price nobody traded at in the normal market
    out[["open", "high", "low"]] = out[["open", "high", "low"]].where(out[["open", "high", "low"]] > 0).astype(float)
    return out


def build(published: pd.DataFrame, detail: dict[str, Any], rows: pd.DataFrame) -> pd.DataFrame:
    """The long table for the closes `published` (nse_long_close.parquet as it stands on the release) from day_rows()' rows.

    `detail` is made_with()'s. Each cell is read from the row its close came from: the joins across renames are made on row numbers.
    It stops when the two do not hold the same sessions and the same days of each stock, when a row's close is not the joined raw close,
    and when one adjusted close is not, to the last bit, the published one.
    """
    raw, repeats = detail["raw"], detail["repeats"]
    days = pd.DatetimeIndex(raw.index).astype("datetime64[ns]")
    rows = rows.reset_index(drop=True)
    adj = published
    if not days.equals(pd.DatetimeIndex(adj.index).astype("datetime64[ns]")):
        raise ValueError(f"the rows hold {len(days)} sessions to {days[-1].date()}, the published closes {len(adj)} to {adj.index[-1].date()}")
    at = rows.assign(_n=np.arange(len(rows), dtype="float64")).pivot(index="date", columns="symbol", values="_n")
    at = npx.join_landed(at.reindex(days), detail["landed"])
    cols = sorted(c for c in adj.columns if c not in repeats)
    lost = sorted({s for s in repeats.values() if s not in set(cols)})
    if lost:
        raise ValueError(f"the close file repeats series it does not hold: {lost[:5]}")
    if lost := sorted(set(cols) - set(raw.columns)):
        raise ValueError(f"{len(lost)} stocks of the close file have no row: {lost[:5]}")
    grid = adj[cols].to_numpy()
    there = ~np.isnan(raw[cols].to_numpy(dtype=float))
    if n := int((there & np.isnan(grid)).sum()):
        at_i, at_j = np.argwhere(there & np.isnan(grid))[0]
        raise ValueError(f"{n} closes of the rows are not in the published file, the first {cols[at_j]} {days[at_i].date()}")
    j, i = np.nonzero(~np.isnan(grid.T))                  # ticker by ticker, each in date order
    n = at.reindex(columns=cols).to_numpy()[i, j]
    if np.isnan(n).any():
        raise ValueError(f"{int(np.isnan(n).sum())} adjusted closes have no row of the day behind them")
    day = rows.iloc[n.astype("int64")]
    raw_close = day["close"].to_numpy(dtype=float)
    if not np.array_equal(raw_close, raw[cols].to_numpy(dtype=float)[i, j]):
        raise ValueError("a row's close is not the raw close the adjusted close was made from")
    before = days.to_numpy()[i]
    where = {c: k for k, c in enumerate(cols)}
    first = np.searchsorted(j, np.arange(len(cols) + 1))

    def taken_out(values: np.ndarray, factors: pd.DataFrame, field: str) -> np.ndarray:
        """As nse_adjusted.adjust and then nse_prices.correct do to the closes, on the cells alone."""
        after = na.factor_after(factors.reindex(index=raw.index, columns=cols)).to_numpy()[i, j]
        out = values * after
        for c in detail["corrections"]:
            k = where.get(c["symbol"])
            if k is not None and c.get(field):
                part = slice(first[k], first[k + 1])
                out[part] *= np.where(before[part] < np.datetime64(pd.Timestamp(c["before"])), float(c[field]), 1.0)
        return out

    ones = np.ones(len(raw_close))
    shares = taken_out(ones, detail["share_factors"], "share_factor")
    out = {"ticker": pd.Categorical.from_codes(j, categories=cols), "date": before}
    out |= {f: taken_out(day[f].to_numpy(dtype=float), detail["factors"], "factor").astype("float32")
            for f in ("open", "high", "low", "close")}
    if len(other := np.flatnonzero(out["close"] != grid[i, j])):
        k = other[0]
        raise ValueError(f"{len(other)} adjusted closes are not the published ones, the first {cols[j[k]]} {days[i[k]].date()}: "
                         f"{out['close'][k]} made, {grid[i[k], j[k]]} published")
    out["volume"] = (day["volume"].to_numpy(dtype=float) / shares).astype("float32")
    out["value"] = day["value"].to_numpy(dtype=float).astype("float32")
    out |= {"raw_close": raw_close.astype("float32"), "price_factor": taken_out(ones, detail["factors"], "factor"),
            "share_factor": shares, "series": pd.Categorical(day["series"]), "exchange": pd.Categorical(day["exchange"])}
    return pd.DataFrame(out)[COLUMNS]


def faults(bars: pd.DataFrame) -> dict[str, np.ndarray]:
    """Which rows hold a bar no market can have made, or no bar: {what: a mask}. Reported, never mended."""
    o, h, low, c = (bars[k].to_numpy() for k in ("open", "high", "low", "close"))
    with np.errstate(invalid="ignore"):
        return {"no open": np.isnan(o), "no high or low": np.isnan(h) | np.isnan(low), "no volume": ~(bars["volume"].to_numpy() > 0),
                "high under the close": h < c, "low over the close": low > c, "high under the open": h < o,
                "low over the open": low > o, "high under the low": h < low}


def summary(bars: pd.DataFrame) -> dict[str, Any]:
    """Counts for the build's report."""
    from_bse = bars["exchange"].eq(BSE).to_numpy()
    bad = {k: {"NSE": int((m & ~from_bse).sum()), "BSE": int((m & from_bse).sum())} for k, m in faults(bars).items()}
    wrong = bars.loc[bars["high"] < bars["low"], ["ticker", "date"]].head(50)
    opens = 1 - pd.Series(bars["open"].isna().to_numpy()).groupby(bars["date"].dt.year.to_numpy()).mean()
    return {"rows": len(bars), "tickers": int(bars["ticker"].nunique()), "sessions": int(bars["date"].nunique()),
            "first_session": str(bars["date"].min().date()), "last_session": str(bars["date"].max().date()),
            "rows_from_bse": int(from_bse.sum()), "faults": bad,
            "high_under_the_low": [f"{t} {d.date()}" for t, d in zip(wrong["ticker"], wrong["date"])],
            "rows_with_an_open_by_year": {int(y): round(float(v), 4) for y, v in opens.items()}}


def write(bars: pd.DataFrame, path) -> None:
    """Sorted by ticker then date, so a reader that asks for one stock reads one part of the file."""
    prices = ["open", "high", "low", "close", "volume", "value", "raw_close"]
    bars.to_parquet(path, index=False, compression="zstd", compression_level=9, row_group_size=250_000,
                    use_dictionary=[c for c in bars.columns if c not in prices],
                    column_encoding=dict.fromkeys(prices, "BYTE_STREAM_SPLIT"))
