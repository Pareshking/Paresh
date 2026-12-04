"""The model book's accounting: shares held, their rupee value, weights and the day's P&L (S264 C09-015).

These were the body of src/ui/views/portfolio_view.build_portfolio_tracker, which also did the labels; the
arithmetic moved here unchanged (tests/test_s264_r15_rest.py pins it). The page only lays the figures out.

Shares are whole and fixed at the latest fill. The two honest rupee figures are the value at that fill and the move
since; no cost basis is carried for a holding's whole life (S111, owner 8 Nov 2026).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

# Whole shares are the floor of a float quotient, and a quotient that is a whole number can fall just under it:
# ₹11 lakh grown 10% at 50/50 is 1.1e6 / 1.1 = 999,999.9999999999, so 4,999 shares where 5,000 are bought (S264
# X00-008). The floor takes this tolerance from the January 2027 book's fill on (owner, 4 Dec 2026: "fills from the
# next rebalance on, no past fill restated"). Measured 4 Dec on the four systems' books filled 1 Dec 2026: no
# quotient of the 80 holdings was whole, the nearest 0.039 of a share under one, so none would have moved.
WHOLE_SHARE_TOLERANCE = 1e-9
WHOLE_SHARE_TOLERANCE_FROM = "2027-01"     # the first book month it applies to


def whole_shares(quotient: pd.Series, fill) -> pd.Series:
    """Whole shares from a quotient of shares: the floor, with WHOLE_SHARE_TOLERANCE for a fill on or after
    WHOLE_SHARE_TOLERANCE_FROM's month. 0 where there is no quotient."""
    fill = pd.to_datetime(fill, errors="coerce")
    tol = (WHOLE_SHARE_TOLERANCE if pd.notna(fill)
           and fill.to_period("M") >= pd.Period(WHOLE_SHARE_TOLERANCE_FROM, freq="M") else 0.0)
    return (quotient.fillna(0.0) + tol).apply(np.floor).astype(int)


def account_curve(equity_curve: pd.Series | None) -> pd.Series:
    """The account's value by date, numeric and sorted; empty without a curve."""
    if isinstance(equity_curve, pd.Series) and not equity_curve.empty:
        return pd.to_numeric(equity_curve, errors="coerce").dropna().sort_index()
    return pd.Series(dtype=float)


def capital_before(curve: pd.Series, capital: float, fill_date) -> float:
    """The account's value at its last point before `fill_date`: `capital` with no curve, no date, or no point before.

    The account compounds between rebalances, so a position is sized from the account just before its fill, not from
    the starting capital every month."""
    if pd.isna(fill_date) or curve.empty:
        return float(capital)
    prior = curve.loc[curve.index < pd.Timestamp(fill_date)]
    return float(prior.iloc[-1]) if not prior.empty else float(capital)


def prices_at(symbols: pd.Series, prices: pd.DataFrame | None, day) -> pd.Series:
    """Each symbol's close on `day`, or its last before it; NaN with no date, no prices or no close by then."""
    px = pd.Series(np.nan, index=symbols.index)
    if pd.notna(day) and prices is not None and not prices.empty:
        hist = prices.reindex(columns=symbols.tolist()).ffill().loc[:day]
        if not hist.empty:
            px = symbols.map(pd.to_numeric(hist.iloc[-1], errors="coerce"))
    return px


def size_shares(target_pct: pd.Series, entry_pct: pd.Series, entry_px: pd.Series, now_px: pd.Series,
                capital_at_entry: pd.Series, fill_px: pd.Series, curve: pd.Series, capital: float,
                fill) -> tuple[pd.Series, pd.Series]:
    """Whole shares held today, and the price each was sized at.

    At every rebalance the model sets each holding to the weight it struck, so today's shares are those the latest
    fill left: the account at that fill x the struck weight / the price at the fill. Sizing a kept name from its
    first entry would let winners outgrow the account (holdings above 100% of it, negative cash).

    The curve holds month-ends, so the account before the fill is before the old book's last close and before the
    fill's costs; sized on it, the book held more than the ledger's account (at ₹1 crore cash read -₹34,041). When the
    curve's last point is today's, after the fill, the account at the fill is that value over the book's growth since
    the fill at its target weights.

    Without any fill price the shares are sized at entry: the account before entry x the entry weight / entry price."""
    if fill_px.notna().any():
        base = capital_before(curve, capital, fill)
        size_px = fill_px.where(fill_px.notna(), entry_px)
        w = target_pct / 100.0
        ok = size_px.gt(0) & now_px.gt(0)
        if (not curve.empty and curve.index[-1] >= fill and ok.all()
                and 0 < w.sum() <= 1.0 + 1e-9):
            growth = float((w * now_px / size_px).sum()) + (1.0 - float(w.sum()))
            if growth > 0:
                base = float(curve.iloc[-1]) / growth
        shares = whole_shares((base * target_pct / 100.0) / size_px.replace(0, np.nan), fill)
        return shares, size_px
    shares = whole_shares((capital_at_entry * entry_pct / 100.0) / entry_px.replace(0, np.nan), fill)
    return shares, entry_px


def valuation(shares: pd.Series, basis_px: pd.Series, now_px: pd.Series, entry_px: pd.Series) -> pd.DataFrame:
    """Value at Rebalance, Current Value and P&L since Rebalance in whole rupees, and Return since Entry %.

    Today's shares were set at the latest fill, so their value there is the honest base (owner, 8 Nov 2026: shares x
    the first entry price made a trimmed winner look small, CUPID ₹2.56 lakh while it held ₹6.85 lakh). The one honest
    return is the price's rise per share since entry, which needs no basis."""
    at_rebalance = (shares * basis_px).round(0)
    current = (shares * now_px).round(0)
    return pd.DataFrame({
        "Value at Rebalance (₹)": at_rebalance,
        "Current Value (₹)": current,
        "P&L since Rebalance (₹)": (current - at_rebalance).round(0),
        "Return since Entry %": np.where(entry_px > 0, (now_px / entry_px - 1.0) * 100.0, np.nan),
    }, index=shares.index)


def account_weights(current_value: pd.Series, value_at_rebalance: pd.Series, curve: pd.Series,
                    capital: float) -> np.ndarray:
    """Each holding's share of the account, in %: against the curve's last value, the account the performance
    history shows; with no curve, against the holdings plus the cash the last rebalance left."""
    total_value = (
        float(curve.iloc[-1])
        if not curve.empty and float(curve.iloc[-1]) > 0
        else float(current_value.sum()) + max(float(capital) - float(value_at_rebalance.sum()), 0.0)
    )
    return np.where(total_value > 0, current_value / total_value * 100.0, 0.0)


def day_pnl(symbols: pd.Series, shares: pd.Series, entry: pd.Series, as_of: pd.Timestamp,
            prices: pd.DataFrame | None) -> pd.DataFrame:
    """Day P&L (₹), Previous Value (₹) and Day P&L %: today's shares across the last two sessions of `prices`.

    NaN where either close is missing, and all NaN with fewer than two sessions. A holding bought at today's close had
    no day's move: a broker shows 0 for it (1 Dec 2026, every system read "0.0% +₹1,76,776"; S263 D-F6)."""
    cols = ["Day P&L (₹)", "Previous Value (₹)", "Day P&L %"]
    if prices is None or prices.empty or len(prices.index) < 2:
        return pd.DataFrame(np.nan, index=symbols.index, columns=cols)
    p = prices.reindex(columns=symbols.tolist()).ffill()
    prev = symbols.map(pd.to_numeric(p.iloc[-2], errors="coerce")).astype(float)
    curr = symbols.map(pd.to_numeric(p.iloc[-1], errors="coerce")).astype(float)
    held = shares.astype(float)
    pnl = held * (curr - prev)
    prev_value = held * prev
    out = pd.DataFrame({cols[0]: pnl, cols[1]: prev_value,
                        cols[2]: np.where(prev_value > 0, pnl / prev_value * 100.0, np.nan)}, index=symbols.index)
    bought_today = entry.dt.normalize() == pd.Timestamp(as_of).normalize()
    out.loc[bought_today, cols[0]] = 0.0
    out.loc[bought_today, cols[2]] = 0.0
    return out
