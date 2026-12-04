"""Day-by-day agreement between NSE and Screener (and Yahoo, until 2 Oct 2026).

NSE's own bundle is the reference: it is the exchange's record of the day.
Two checks per stock on each date NSE published:

  level   Screener's close against NSE's close on the same day. Screener
          quotes the day as it traded, so these should match to the paisa;
          anything past LEVEL_TOL is a wrong or stale price.
  return  each source's one-day move against NSE's (close / previous close).
          Comparing MOVES, not price levels, is what made Yahoo usable here:
          its dividend adjustment shifted every older price a little, so its
          level drifted from NSE's over the years while its daily move still
          matched except on an ex-date -- where the gap is about the dividend
          yield, rarely near the 7% line.

Yahoo was retired as a price source on 2 Oct 2026. `yahoo_close` and the
`yahoo_return` column remain because both callers still take the argument:
scripts/nse_collect.py passes None, and scripts/nse_sample_check.py passes a
frame only when run with --yahoo. With None the column is empty and no Yahoo
row is flagged.

Nothing here decides a price. It lists where the sources disagree, for a
person to judge: scripts/nse_collect.py prints the list in the sync log (its
R2 copy, which no page read, was retired, S224 (d)).
"""

from __future__ import annotations

import pandas as pd

from src.loaders.nse_adjusted import SERIES_RANK

RETURN_TOL = 0.07   # owner, 2026-09-27: a gap above 7% is flagged
LEVEL_TOL = 0.01
# The boards a symbol is read from, best first: nse_adjusted's own ranking, so this check and the long
# file cannot read different series again (S257).
_RANK = {s: r for s, r in SERIES_RANK.items() if r <= 1}

CHECK_COLUMNS = ["date", "symbol", "check", "nse_close", "nse_return",
                 "screener_close", "screener_return", "yahoo_return", "gap"]


def nse_closes(prices: pd.DataFrame) -> pd.DataFrame:
    """One row per equity symbol: close and one-day return, EQ before BE, RR and IV.

    Index rows are MKT = Y with no symbol. IND_SEC = Y marks index MEMBER
    stocks (the Nifty 50 names), which are exactly the ones to keep. REITs (RR) and
    InvITs (IV) are index members too (BAGMANE, BIRET, EMBASSY), read as the long file
    and the market caps read them (nse_adjusted.SERIES_RANK, S152); until 1 Dec 2026 this
    check read EQ and BE only, so it listed the three REITs as missing at NSE every day.
    """
    eq = prices[(prices["series"].isin(list(_RANK))) & (prices["mkt"] != "Y")
                & (prices["symbol"] != "")]
    eq = eq.assign(_rank=eq["series"].map(_RANK)).sort_values("_rank", kind="stable")
    eq = eq.drop_duplicates("symbol").set_index("symbol")
    ret = eq["close"] / eq["prev_close"] - 1
    return pd.DataFrame({"close": eq["close"], "ret": ret})


def _day_and_prev(closes: pd.DataFrame, day: pd.Timestamp) -> tuple[pd.Series, pd.Series]:
    """A source's close on `day` and on its session before, per symbol."""
    closes = closes.sort_index()
    if day not in closes.index:
        empty = pd.Series(dtype=float)
        return empty, empty
    pos = closes.index.get_loc(day)
    today = closes.iloc[pos]
    prev = closes.iloc[pos - 1] if pos > 0 else pd.Series(index=closes.columns, dtype=float)
    return today, prev


def compare(nse_prices: pd.DataFrame, screener_close: pd.DataFrame | None,
            yahoo_close: pd.DataFrame | None, symbols: list[str]) -> pd.DataFrame:
    """Rows for every disagreement on NSE's date, among `symbols`."""
    day = pd.Timestamp(nse_prices["date"].iloc[0]).normalize()
    nse = nse_closes(nse_prices).reindex(symbols)
    s_today, s_prev = (_day_and_prev(screener_close, day) if screener_close is not None
                       else (pd.Series(dtype=float), pd.Series(dtype=float)))
    y_today, y_prev = (_day_and_prev(yahoo_close, day) if yahoo_close is not None
                       else (pd.Series(dtype=float), pd.Series(dtype=float)))
    s_close = s_today.reindex(symbols)
    s_ret = (s_today / s_prev - 1).reindex(symbols)
    y_ret = (y_today / y_prev - 1).reindex(symbols)

    rows = []
    if screener_close is not None and not len(s_today):
        # Screener's store has no row for NSE's day at all (a stale store). One
        # row says so; without it the check reported no flags, which read as
        # full agreement (S264 C05-044).
        rows.append({"date": day, "symbol": "", "check": "screener_missing_day",
                     "nse_close": float("nan"), "nse_return": float("nan"),
                     "screener_close": float("nan"), "screener_return": float("nan"),
                     "yahoo_return": float("nan"), "gap": float("nan")})

    def add(sym, check, gap):
        rows.append({"date": day, "symbol": sym, "check": check,
                     "nse_close": nse.at[sym, "close"], "nse_return": nse.at[sym, "ret"],
                     "screener_close": s_close.get(sym), "screener_return": s_ret.get(sym),
                     "yahoo_return": y_ret.get(sym), "gap": gap})

    for sym in symbols:
        n_close, n_ret = nse.at[sym, "close"], nse.at[sym, "ret"]
        if pd.isna(n_close):
            add(sym, "missing_at_nse", float("nan"))
            continue
        sc = s_close.get(sym)
        if screener_close is not None and len(s_today):
            if pd.isna(sc):
                add(sym, "missing_at_screener", float("nan"))
            elif abs(sc / n_close - 1) > LEVEL_TOL:
                add(sym, "screener_level", sc / n_close - 1)
        for name, r in (("screener_return", s_ret.get(sym)), ("yahoo_return", y_ret.get(sym))):
            if pd.notna(r) and pd.notna(n_ret) and abs(r - n_ret) > RETURN_TOL:
                add(sym, name, r - n_ret)
    return pd.DataFrame(rows, columns=CHECK_COLUMNS)
