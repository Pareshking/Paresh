"""The owner's pyramid rule against the plain buffered rule (owner, 7 Dec 2026; read-only research).

Rule under test ("pyramid"):
  - each month-end close, rank the index's members of that day by their 3-month price return;
  - every stock ranked 1-25 gets a fresh, equal amount (one lot), whether new or already held;
  - a held stock ranked 26-50 is kept and gets nothing;
  - a held stock outside the top 50 (or no longer in the index) is sold whole.
  Two ways to treat the money a sale frees:
    paid_out  sale proceeds go back to the investor; every month's 25 lots are new money
    recycled  sale proceeds stay in the account (idle, 0%) and pay for the next buys first;
              new money only covers the shortfall
    full      a fixed Rs 6.25 L of new money every month; it and every sale's proceeds are split
              equally across that month's top 25 (always fully invested, so it compounds)
    reset     the owner's compounding rule (7 Dec 2026): as recycled, but the lot is reset at the first
              rebalance of each calendar year to the account's value (holdings and cash) / LOT_DIV;
              new money is whatever the month's buys need after the sale proceeds and cash. LOT_DIV 25
              is the rule as said; 100 makes a full 4-lot holding value / 25

Compared with:
  buffered  the same ranks, 25 holdings, kept while in the top 50, vacancies filled from the
            top; equal weight, rebalanced every month (a time-weighted portfolio)
  index     the same monthly money put into the index (price index)

Mechanics: signal at the last session of the month, fill at the next session's close; 15 bps
each way (30 bps a round trip); NSE long adjusted closes; members as they stood
(`membership_history.json`); a price may be at most 5 sessions old to rank or to buy; a sale
of a stock with no recent price uses its last close (counted).

Returns: XIRR (money-weighted, the investor's return on his own cash flows) and the
time-weighted a-year figure (the strategy's, free of the timing of money in and out).

    python scripts/research/pyramid_top25.py <nse_long_close.parquet> [out.json]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.engine import index_universe as iu  # noqa: E402
from src.engine.membership import members_on  # noqa: E402
from src.engine.metrics import calendar_years, max_drawdown  # noqa: E402

TOP_BUY, TOP_KEEP, LOOKBACK_M = 25, 50, 3
# Lots a holding may receive before adds stop (owner, 7 Dec 2026: "4 months or till 1 lakh"); None = no cap.
# A stock sold and bought again starts from zero.
MAX_LOTS = 4
LOT = 25_000.0
COST = 0.0015          # each way
STALE = 5              # sessions


def xirr(dates, flows) -> float:
    t = np.array([(d - dates[0]).days / 365.25 for d in dates])
    f = np.array(flows, dtype=float)
    lo, hi = -0.99, 10.0
    npv = lambda r: np.sum(f / (1 + r) ** t)  # noqa: E731
    for _ in range(200):
        mid = (lo + hi) / 2
        if npv(lo) * npv(mid) <= 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def a_year(curve: pd.Series) -> float:
    return (curve.iloc[-1] / curve.iloc[0]) ** (1 / calendar_years(curve.index[0], curve.index[-1])) - 1


def halves_a_year(curve: pd.Series) -> list[float]:
    """Per cent a year in 2010-17 and 2018-26. The second half starts at the last close of 2017 (rs_supertrend.halves):
    cut at each year's own closes, the move into 2018 was in neither half (S264 C14-005; again on 7 Dec, S311)."""
    from rs_supertrend import halves
    return [round(a_year(h) * 100, 2) for h in halves(curve.loc["2010":"2026"])]


def max_dd(curve: pd.Series) -> float:
    """The worst fall from a peak, a negative fraction: the engine's one helper (tests/test_drawdown_is_one_helper)."""
    return float(max_drawdown(curve))


def schedule(close: pd.DataFrame, hist: dict, start: pd.Timestamp):
    """(signal date, fill date, ranked Series rank by symbol) for each month."""
    idx = close.index
    fresh = close.ffill(limit=STALE)
    month_end = pd.Series(idx, index=idx).groupby(idx.to_period("M")).last()
    out = []
    for sig in month_end:
        if sig < start:
            continue
        pos = idx.get_loc(sig)
        if pos + 1 >= len(idx):
            break
        mem = members_on(hist, sig, canonical=True)
        if mem is None:
            continue
        back = idx.searchsorted(sig - pd.DateOffset(months=LOOKBACK_M), side="right") - 1
        cols = sorted(mem & set(close.columns))
        now, then = fresh.iloc[pos][cols], fresh.iloc[back][cols]
        ret = (now / then - 1).dropna()
        ranks = ret.rank(ascending=False, method="first").astype(int)
        out.append((sig, idx[pos + 1], ranks, len(mem), len(ret)))
    return out


def run_pyramid(close, sched, mode: str, max_lots: int | None = MAX_LOTS, lot_div: float = 25.0):
    """Replay the rule: daily account value, external money in per day, holdings, largest weight, the investor's
    cash flows (money in negative), and counts."""
    last = close.ffill()
    fresh = close.ffill(limit=STALE)
    fills = {fill: (ranks) for _, fill, ranks, _, _ in sched}
    first = sched[0][1]
    days = close.index[close.index >= first]
    shares: dict[str, float] = {}
    lots: dict[str, int] = {}
    cash = 0.0
    lot_now, year = LOT, days[0].year
    val, ext, nhold, topw, flows, cashw = [], [], [], [], [], []
    stale = trades = 0
    for d in days:
        e = 0.0
        if d in fills:
            ranks = fills[d]
            if mode == "reset" and d.year != year:
                year = d.year
                lot_now = (sum(q * last.at[d, s] for s, q in shares.items()) + cash) / lot_div
            top_buy = set(ranks[ranks <= TOP_BUY].index)
            keep = set(ranks[ranks <= TOP_KEEP].index)
            proceeds = 0.0
            for s in [s for s in shares if s not in keep]:
                stale += bool(pd.isna(fresh.at[d, s]))
                proceeds += shares.pop(s) * last.at[d, s] * (1 - COST)
                lots.pop(s, None)
                trades += 1
            buyable = [s for s in top_buy if not pd.isna(fresh.at[d, s])
                       and (max_lots is None or lots.get(s, 0) < max_lots)]
            if mode == "full":
                lot = (TOP_BUY * LOT + proceeds + cash) / len(buyable) if buyable else 0.0
            else:
                lot = lot_now
            need = 0.0
            for s in buyable:
                shares[s] = shares.get(s, 0.0) + lot * (1 - COST) / fresh.at[d, s]
                lots[s] = lots.get(s, 0) + 1
                need += lot
                trades += 1
            if mode == "full":
                cash = (TOP_BUY * LOT + proceeds + cash) - need   # nothing left to buy: kept for next month
                e = TOP_BUY * LOT
                flows.append((d, -e))
            elif mode in ("recycled", "reset"):
                cash += proceeds
                use = min(cash, need)
                cash -= use
                e = need - use
                flows.append((d, -e))
            else:
                e = need - proceeds
                flows.append((d, proceeds - need))
        row = last.loc[d]
        mv = {s: q * row[s] for s, q in shares.items()}
        tot = sum(mv.values()) + cash
        cashw.append(cash / tot if tot > 0 else 0.0)
        val.append(tot)
        ext.append(e)
        nhold.append(len(shares))
        topw.append(max(mv.values()) / tot if mv and tot > 0 else 0.0)
    return (pd.Series(val, index=days), pd.Series(ext, index=days), pd.Series(nhold, index=days),
            pd.Series(topw, index=days), flows, stale, trades, pd.Series(cashw, index=days))


def twr(value: pd.Series, ext: pd.Series) -> pd.Series:
    """Time-weighted index: each day's return with that day's external money taken out (money arrives at the
    fill's close, so it earns nothing that day)."""
    r = (value - ext) / value.shift(1) - 1
    r.iloc[0] = 0.0
    return (1 + r).cumprod()


def run_buffered(close, sched):
    """25 names, kept while ranked in the top 50, vacancies from the top, equal weight each month."""
    last = close.ffill()
    fresh = close.ffill(limit=STALE)
    fills = {fill: ranks for _, fill, ranks, _, _ in sched}
    days = close.index[close.index >= sched[0][1]]
    held: dict[str, float] = {}   # shares per ₹1 of NAV
    nav = 1.0
    out, turn = [], []
    for d in days:
        row = last.loc[d]
        if held:
            nav = sum(q * row[s] for s, q in held.items())
        if d in fills:
            ranks = fills[d]
            keep = [s for s in held if s in ranks.index and ranks[s] <= TOP_KEEP]
            for s in ranks.sort_values().index:
                if len(keep) >= TOP_BUY:
                    break
                if s not in keep and not pd.isna(fresh.at[d, s]):
                    keep.append(s)
            old_w = {s: q * row[s] / nav for s, q in held.items()} if held else {}
            new_w = {s: 1 / len(keep) for s in keep}
            t = sum(abs(new_w.get(s, 0) - old_w.get(s, 0)) for s in set(old_w) | set(new_w)) / (2 if held else 1)
            nav *= 1 - COST * t * (2 if held else 1)   # cost on both legs traded
            held = {s: nav * w / row[s] for s, w in new_w.items()}
            turn.append(t)
        out.append(nav)
    return pd.Series(out, index=days), float(np.mean(turn[1:])) if len(turn) > 1 else 0.0


def flows_xirr(curve: pd.Series, flows) -> tuple[float, float]:
    """The same money in, on the same days, into a unit price series `curve`; (XIRR, value at the end)."""
    units = sum(-f / curve.asof(d) for d, f in flows)
    end = units * curve.iloc[-1]
    return xirr([d for d, _ in flows] + [curve.index[-1]], [f for _, f in flows] + [end]), end


def sip_xirr(curve: pd.Series, dates, amount: float):
    """Monthly `amount` into a unit price series `curve` on `dates`; terminal value at the curve's end."""
    units = sum(amount / curve.asof(d) for d in dates)
    flows = [-amount] * len(dates) + [units * curve.iloc[-1]]
    return xirr(list(dates) + [curve.index[-1]], flows), units * curve.iloc[-1]


def index_curve(key: str) -> pd.Series:
    if key == "nifty_500":
        b = pd.read_csv(ROOT / "data/benchmarks.csv", parse_dates=["date"]).set_index("date")["nifty500"]
    else:
        d = pd.read_parquet(ROOT / "data/nse_indices_history.parquet")
        b = d[d.key == key].set_index("date")["close"]
    return b.sort_index().dropna()


def study(close_all, key: str, start: str, bench_key: str):
    hist = iu.index_history(key)
    cols = sorted(iu.ever_members(hist) & set(close_all.columns))
    close = close_all[cols].astype("float64")
    sched = schedule(close, hist, pd.Timestamp(start))
    fills = [f for _, f, *_ in sched]
    end = close.index[-1]
    res = {"universe": key, "first signal": str(sched[0][0].date()), "first fill": str(fills[0].date()),
           "last session": str(end.date()), "months": len(sched),
           "ranked a month (median)": int(np.median([n for *_, n in sched])),
           "members a month (median)": int(np.median([m for *_, m, _ in sched]))}
    for mode, cap in (("paid_out", MAX_LOTS), ("recycled", MAX_LOTS), ("full", MAX_LOTS), ("full", None)):
        name = f"pyramid_{mode}" + ("" if cap else "_no_cap")
        val, ext, nh, tw, flows, stale, trades, cw = run_pyramid(close, sched, mode, cap)
        terminal = float(val.iloc[-1])
        dates = [d for d, _ in flows] + [end]
        amounts = [f for _, f in flows] + [terminal]
        put_in = -sum(min(f, 0) for _, f in flows)
        taken_out = sum(max(f, 0) for _, f in flows)
        curve = twr(val, ext)
        res[name] = {"XIRR %": round(xirr(dates, amounts) * 100, 2),
                     "time-weighted a year %": round(a_year(curve) * 100, 2),
                     "max drawdown (time-weighted) %": round(max_dd(curve) * 100, 1),
                     "net money in, Rs Cr": round(put_in / 1e7, 2), "net paid out, Rs Cr": round(taken_out / 1e7, 2),
                     "profit, Rs Cr": round((terminal + taken_out - put_in) / 1e7, 2),
                     "value at end, Rs Cr": round(terminal / 1e7, 2),
                     "holdings (median / max)": [int(nh.median()), int(nh.max())],
                     "largest stock, share of account (median / max) %": [round(tw.median() * 100, 1),
                                                                          round(tw.max() * 100, 1)],
                     "trades": trades, "sales on a price > 5 sessions old": stale}
    bcurve, turnover = run_buffered(close, sched)
    ic_all = index_curve(bench_key)
    ic_all = ic_all[ic_all.index <= close.index[-1]]
    for div in (25, 100):
        val, ext, nh, tw, flows, stale, trades, cw = run_pyramid(close, sched, "reset", MAX_LOTS, div)
        put_in = -sum(f for _, f in flows)
        terminal = float(val.iloc[-1])
        topup = pd.Series([-f for _, f in flows], index=[d for d, _ in flows])
        curve = twr(val, ext)
        bx, bend = flows_xirr(bcurve, flows)
        ix, iend = flows_xirr(ic_all, flows)
        yearly = topup.groupby(topup.index.year).sum()
        res[f"pyramid_reset_value_over_{div}"] = {
            "XIRR %": round(xirr([d for d, _ in flows] + [close.index[-1]],
                                 [f for _, f in flows] + [terminal]) * 100, 2),
            "time-weighted a year %": round(a_year(curve) * 100, 2),
            "max drawdown (time-weighted) %": round(max_dd(curve) * 100, 1),
            "money in, Rs Cr": round(put_in / 1e7, 2), "value at end, Rs Cr": round(terminal / 1e7, 2),
            "profit, Rs Cr": round((terminal - put_in) / 1e7, 2),
            "largest month's top-up, Rs Cr": round(topup.max() / 1e7, 2),
            "top-up by year, Rs Cr": {int(y): round(v / 1e7, 2) for y, v in yearly.items()},
            "largest stock, share of account (median / max) %": [round(tw.median() * 100, 1),
                                                                 round(tw.max() * 100, 1)],
            "idle cash, share of account (median / at end) %": [round(cw.median() * 100, 1),
                                                                round(cw.iloc[-1] * 100, 1)],
            "same money into the plain rule: XIRR %, value Rs Cr": [round(bx * 100, 2), round(bend / 1e7, 2)],
            "same money into the index: XIRR %, value Rs Cr": [round(ix * 100, 2), round(iend / 1e7, 2)]}
    sip = 25 * LOT
    bx, bend = sip_xirr(bcurve, fills, sip)
    res["buffered"] = {"XIRR % (same Rs 6.25 L a month, no payouts)": round(bx * 100, 2),
                       "time-weighted a year %": round(a_year(bcurve) * 100, 2),
                       "max drawdown %": round(max_dd(bcurve) * 100, 1),
                       "turnover one way a month %": round(turnover * 100, 1),
                       "value at end, Rs Cr": round(bend / 1e7, 2),
                       "profit, Rs Cr": round((bend - sip * len(fills)) / 1e7, 2)}
    ic = index_curve(bench_key)
    ic = ic[ic.index <= end]
    ix, iend = sip_xirr(ic, fills, sip)
    icw = ic[ic.index >= fills[0]]
    res["index"] = {"name": bench_key, "XIRR % (same Rs 6.25 L a month)": round(ix * 100, 2),
                    "a year %": round(a_year(icw) * 100, 2), "max drawdown %": round(max_dd(icw) * 100, 1),
                    "value at end, Rs Cr": round(iend / 1e7, 2), "money in, Rs Cr": round(sip * len(fills) / 1e7, 2),
                    "profit, Rs Cr": round((iend - sip * len(fills)) / 1e7, 2)}
    return res


def main(path: str, out: str | None) -> None:
    close = pd.read_parquet(path)
    runs = [study(close, "nifty_500", "2009-12-01", "nifty_500"),
            study(close, "nifty_total_market", "2021-10-01", "nifty_total_market"),
            study(close, "nifty_500", "2021-10-01", "nifty_500")]
    runs[2]["universe"] = "nifty_500 (Total Market's window)"
    text = json.dumps(runs, indent=1)
    print(text)
    if out:
        Path(out).write_text(text)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
