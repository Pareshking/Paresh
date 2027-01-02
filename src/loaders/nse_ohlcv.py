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

Readers: another site of the owner's, which reads the release each morning. No page of this app loads the file.
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.loaders import nse_adjusted as na
from src.loaders import nse_prices as npx
from src.loaders import nse_value

OHLCV_FILE = "nse_long_ohlcv.parquet"
EARLY_FILE = "nse_early_ohlcv.parquet"
COLUMNS = ["ticker", "date", "open", "high", "low", "close", "volume", "value", "raw_close", "price_factor", "share_factor",
           "series", "exchange"]
FIELDS = ["open", "high", "low", "close", "volume", "value"]
NSE, BSE = "NSE", "BSE"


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
    """One row a raw ticker and session: NSE's, the one nse_adjusted.wide reads the close from, and BSE's filled days."""
    p = na.price_rows(prices)
    p = p.reindex(columns=["date", "symbol", "series", *FIELDS]).assign(exchange=NSE)
    p["value"] = in_rupees(p)
    parts = [p] if cells is None or cells.empty else [p, bse_rows(cells, bse)]
    out = pd.concat(parts, ignore_index=True)
    out["date"] = pd.to_datetime(out["date"]).astype("datetime64[ns]")
    # NSE prints 0 for a price nobody traded at in the normal market
    out[["open", "high", "low"]] = out[["open", "high", "low"]].where(out[["open", "high", "low"]] > 0).astype(float)
    return out


def build(adj: pd.DataFrame, detail: dict[str, Any], rows: pd.DataFrame) -> pd.DataFrame:
    """The long table for the closes `adj` (nse_prices.adjusted_close, with its `detail`) from day_rows()' rows.

    Each cell is read from the row its close came from: the joins across renames are made on row numbers, and a
    row whose close is not the joined raw close stops the build.
    """
    raw, repeats = detail["raw"], detail["repeats"]
    days = pd.DatetimeIndex(raw.index).astype("datetime64[ns]")
    rows = rows.reset_index(drop=True)
    at = rows.assign(_n=np.arange(len(rows), dtype="float64")).pivot(index="date", columns="symbol", values="_n")
    at = npx.join_landed(at.reindex(days), detail["landed"])
    cols = sorted(c for c in adj.columns if c not in repeats)
    lost = sorted({s for s in repeats.values() if s not in set(cols)})
    if lost:
        raise ValueError(f"the close file repeats series it does not hold: {lost[:5]}")
    grid = adj[cols].to_numpy()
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
    if not np.array_equal(out["close"], grid[i, j]):
        raise ValueError("an adjusted close is not the close file's")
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
    opens = 1 - pd.Series(bars["open"].isna().to_numpy()).groupby(bars["date"].dt.year.to_numpy()).mean()
    return {"rows": len(bars), "tickers": int(bars["ticker"].nunique()), "sessions": int(bars["date"].nunique()),
            "first_session": str(bars["date"].min().date()), "last_session": str(bars["date"].max().date()),
            "rows_from_bse": int(from_bse.sum()), "faults": bad,
            "rows_with_an_open_by_year": {int(y): round(float(v), 4) for y, v in opens.items()}}


def write(bars: pd.DataFrame, path) -> None:
    """Sorted by ticker then date, so a reader that asks for one stock reads one part of the file."""
    prices = ["open", "high", "low", "close", "volume", "value", "raw_close"]
    bars.to_parquet(path, index=False, compression="zstd", compression_level=9, row_group_size=250_000,
                    use_dictionary=[c for c in bars.columns if c not in prices],
                    column_encoding=dict.fromkeys(prices, "BYTE_STREAM_SPLIT"))


def join(early: pd.DataFrame, long: pd.DataFrame, repeats: dict[str, str] | None = None, start: str = "2010-01-01") -> pd.DataFrame:
    """1997 to date in one table, on today's basis: early_history.join_close for the whole bar.

    A stock in both files keeps the early file's days before `start`, its prices and volume scaled by what the long file has
    taken out since, read at the last session both hold. The two factors are read apart: a demerger of 2015 moves the
    prices of 1999 and leaves their volume alone. `repeats` (nse_long_report.json, "ohlcv") gives an early name its ticker of today.
    """
    day = pd.Timestamp(start)
    old, before, after = early[early["date"] < day], long[long["date"] < day], long[long["date"] >= day]
    names = lambda f: f["ticker"].astype(str)  # noqa: E731
    old, before, after = (f.assign(ticker=names(f)) for f in (old, before, after))
    old["ticker"] = old["ticker"].map(lambda t: (repeats or {}).get(t, t))
    both = old.merge(before, on=["ticker", "date"], suffixes=("", "_long")).drop_duplicates("ticker", keep="last").set_index("ticker")
    price = old["ticker"].map(both["close_long"] / both["close"]).fillna(1.0).to_numpy(dtype="float32")     # float32, as join_close
    share = old["ticker"].map(both["share_factor_long"] / both["share_factor"]).fillna(1.0).to_numpy()
    for f in ("open", "high", "low", "close"):
        old[f] = old[f] * price
    old["volume"] = (old["volume"].astype(float) / share).astype("float32")
    old["price_factor"], old["share_factor"] = old["price_factor"] * price, old["share_factor"] * share
    only = before[~before["ticker"].isin(old["ticker"].unique())]
    out = pd.concat([old, only, after], ignore_index=True).sort_values(["ticker", "date"], kind="stable", ignore_index=True)
    return out.astype({c: "category" for c in ("ticker", "series", "exchange")})[COLUMNS]
