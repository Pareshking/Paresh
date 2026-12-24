"""Current model Portfolio view.

Portfolio is an accounting/presentation view of the Track Record's canonical
current book. It does not select stocks or calculate a competing model book.
"""
from __future__ import annotations


import numpy as np
import pandas as pd

from src.core.config import MODEL_BOOK_CAPITAL
from src.core.market_time import ist_now
from src.engine import book_accounting as ba


def live_month_state(live_period: str | None, today: pd.Timestamp | None = None) -> str:
    """Is the latest marked month still running, or closed but not yet frozen?

    "mtd"     the marked month is the calendar month in India now.
    "closed"  the calendar has moved on (1 Oct, with the 30 Sep close the
              latest price): the marked month is finished, but the Track
              Record freezes it only in the first days of the next month.
    "none"    nothing is marked.

    Presentation only: the ledger, the book and every return are unchanged.
    """
    if not live_period:
        return "none"
    now = pd.Timestamp(today if today is not None else ist_now().date())
    return "mtd" if pd.Period(live_period, freq="M") >= now.to_period("M") else "closed"


# _month_labels, tile_labels and basis_note were removed 24 Nov 2026 (S203 pf.view.1: nothing called them).


def _first_known(*cols: pd.Series) -> pd.Series:
    """Per row, the first value that is not missing. Filled as objects, so pandas never has to cast one column's
    dtype into another's (a str column filled from a mapped object column warns now and will raise)."""
    out = cols[0].astype(object)
    for col in cols[1:]:
        out = out.where(out.notna(), col.astype(object))
    return out


def build_portfolio_tracker(
    book: pd.DataFrame,
    rank_df: pd.DataFrame,
    capital: float,
    prices: pd.DataFrame | None = None,
    equity_curve: pd.Series | None = None,
) -> pd.DataFrame:
    """Enrich the canonical Track Record book with portfolio accounting.

    Membership and target weights come only from the canonical book. Ranking
    data supplies labels/current observations; prices are used only for day-P&L.
    When the account equity curve is supplied, new positions are sized from the
    account value immediately before their fill, and current weights are marked
    against the same account value shown in performance history.
    """
    if book is None or book.empty:
        return pd.DataFrame()

    out = book.copy()
    lookup = (
        rank_df.drop_duplicates("Symbol").set_index("Symbol")
        if rank_df is not None and not rank_df.empty
        else pd.DataFrame()
    )

    def mapped(column: str, default=np.nan):
        if isinstance(lookup, pd.DataFrame) and column in lookup.columns:
            return out["Symbol"].map(lookup[column])
        return pd.Series(default, index=out.index)

    company = mapped("Company Name", "").replace("", np.nan).fillna(mapped("Company", "").replace("", np.nan))
    if company.isna().any():
        # Not in today's ranking (it left the list): the name from NSE's lists, then the symbol (S198 (e) D6).
        from src.loaders.extra_universe_loader import fetch_company_names

        company = _first_known(company, out["Symbol"].astype(str).map(fetch_company_names()))
    out["Company"] = _first_known(company, out["Symbol"])
    # For Nifty 750, Industry is the canonical NSE industry taxonomy.  The
    # app may also carry TradingView sector/industry fields for other systems,
    # but Portfolio exposure must not silently replace the NSE taxonomy here.
    # A holding the ranking no longer lists (it left the system's list) reads NSE's sector, as the ranked names do,
    # then the record's own group, which the book carries, rather than "–" (S198 (e) D6: on the switched preview 11
    # holdings, 54.7% of Sector exposure, read "–").
    sector = mapped("Industry", "–").replace("", np.nan)
    if sector.isna().any():
        from src.loaders.nse_classification import fetch_sector_map

        nse = fetch_sector_map()
        own = out.get("Industry", pd.Series(np.nan, index=out.index)).replace({"": np.nan, "–": np.nan})
        sector = _first_known(sector, out["Symbol"].astype(str).str.upper().map(nse), own)
    out["Sector / Industry"] = _first_known(sector, pd.Series("–", index=out.index))
    out["Current Rank"] = pd.to_numeric(mapped("Rank"), errors="coerce")
    out["Market Cap (Cr)"] = pd.to_numeric(mapped("Market Cap (Cr)"), errors="coerce")

    for months in (1, 3, 6, 12):
        out[f"{months}M Return"] = pd.to_numeric(
            mapped(f"{months}M Return"), errors="coerce"
        )

    out["Target Weight %"] = pd.to_numeric(out["Weight %"], errors="coerce").fillna(0.0)
    # Shares are fixed at the original fill. A later rebalance may change the
    # target weight of a retained holding, but must never retroactively resize
    # its historical entry quantity.
    entry_weight = (
        pd.to_numeric(out["Entry Weight %"], errors="coerce")
        if "Entry Weight %" in out.columns
        else pd.Series(np.nan, index=out.index)
    )
    out["Entry Weight %"] = entry_weight.where(entry_weight.notna(), out["Target Weight %"])
    out["Entry Price"] = pd.to_numeric(out["Entry Price"], errors="coerce")
    out["Current Price"] = pd.to_numeric(out["Price Now"], errors="coerce")
    entry = pd.to_datetime(out["Entry Date"], errors="coerce")

    # Sizing, valuation and weights are the book's accounting, in src/engine/book_accounting (S264 C09-015).
    curve = ba.account_curve(equity_curve)
    out["Capital at Entry (₹)"] = entry.map(lambda d: ba.capital_before(curve, capital, d)).astype(float)
    fill = pd.to_datetime(book.attrs.get("fill_date"), errors="coerce")
    fill_px = ba.prices_at(out["Symbol"], prices, fill)
    out["Shares"], basis_px = ba.size_shares(
        out["Target Weight %"], out["Entry Weight %"], out["Entry Price"], out["Current Price"],
        out["Capital at Entry (₹)"], fill_px, curve, capital, fill)
    for col, values in ba.valuation(out["Shares"], basis_px, out["Current Price"], out["Entry Price"]).items():
        out[col] = values
    out["Weight %"] = ba.account_weights(out["Current Value (₹)"], out["Value at Rebalance (₹)"], curve, capital)
    out["Weight Drift %"] = out["Weight %"] - out["Target Weight %"]

    as_of = pd.to_datetime(book.attrs.get("as_of"), errors="coerce")
    if pd.isna(as_of):
        # India's date, as `today` above: the runner's clock is UTC and read a day short before 05:30 IST
        # (S264 C09-013).
        as_of = pd.Timestamp(ist_now().date())
    out["Holding Days"] = (as_of - entry).dt.days.fillna(0).astype(int)

    for col, values in ba.day_pnl(out["Symbol"], out["Shares"], entry, as_of, prices).items():
        out[col] = values

    out["Status"] = "Held"
    # Current Book is presented by return since entry: strongest first.
    # Sort the numeric field, not its formatted display string.
    return out.sort_values(
        ["Return since Entry %", "Symbol"], ascending=[False, True], na_position="last"
    ).reset_index(drop=True)


def _daily_path(replay: pd.Series | None, months: dict, key: str, capital: float) -> pd.Series:
    """Daily account value through the frozen months.

    The ledger gives one return per month; the backtest replay gives the path inside it.
    Each month's replay path is bent so it ends exactly on the ledger's month return
    (frozen months are the record), then chained from the previous month-end value.
    A month the replay does not cover contributes only its month-end point.
    """
    ordered = sorted(months)
    if not ordered:
        return pd.Series(dtype=float)
    rp = pd.to_numeric(replay, errors="coerce").dropna() if replay is not None else pd.Series(dtype=float)
    if not rp.empty:
        rp = rp[~rp.index.duplicated()].sort_index()
    first = pd.Period(ordered[0], freq="M")
    dates = [first.start_time - pd.Timedelta(days=1)]
    values = [float(capital)]
    value = float(capital)
    for m in ordered:
        period = pd.Period(m, freq="M")
        ret = pd.to_numeric((months[m] or {}).get(key), errors="coerce")
        end_value = value * (1.0 + float(ret)) if pd.notna(ret) else value
        days = rp.loc[period.start_time:period.end_time] if not rp.empty else rp
        before = rp.loc[:period.start_time - pd.Timedelta(days=1)] if not rp.empty else rp
        prev = float(before.iloc[-1]) if not before.empty else (float(days.iloc[0]) if len(days) else np.nan)
        if len(days) >= 2 and np.isfinite(prev) and prev > 0 and pd.notna(ret):
            ratio_end = float(days.iloc[-1]) / prev
            fix = (1.0 + float(ret)) / ratio_end if ratio_end > 0 else 1.0
            n = len(days)
            for k, (d, v) in enumerate(days.items(), start=1):
                dates.append(pd.Timestamp(d))
                values.append(value * (float(v) / prev) * fix ** (k / n))
            values[-1] = end_value
        else:
            dates.append(period.end_time)
            values.append(end_value)
        value = end_value
    return pd.Series(values, index=pd.DatetimeIndex(dates), dtype=float)


def _extend_curve(curve: pd.Series | None, daily: pd.Series | None) -> pd.Series | None:
    """A curve carried on by daily returns after its last point (S286's closed month)."""
    if curve is None or daily is None or len(curve) == 0 or len(daily) == 0:
        return curve
    c = pd.to_numeric(curve, errors="coerce").dropna().sort_index()
    d = pd.to_numeric(daily, errors="coerce").fillna(0.0)
    d = d[d.index > c.index[-1]]
    if c.empty or d.empty:
        return curve
    return pd.concat([c, float(c.iloc[-1]) * (1.0 + d).cumprod()])


def build_portfolio_history(
    record: dict,
    capital: float,
    ledger: dict | None = None,
    live_meta: dict | None = None,
    today: pd.Timestamp | None = None,
) -> dict:
    """Build frozen history plus the current live month-to-date point.

    A month closed but not yet frozen is chained from the record's daily curve, as the freeze
    will write it (S286), so the value, the month table and the daily path keep it.
    """
    from src.engine.track_record import awaiting_freeze

    months = (ledger or {}).get("months", {})
    # A Nifty 1000 month formed without some members is refused by the freeze (S175): it is not
    # awaiting the freeze, so it is not chained as if it were.
    pending = {} if (record or {}).get("unpriced") else awaiting_freeze(ledger, live_meta)
    ordered = sorted(months) + sorted(pending)
    strategy_value = float(capital)
    benchmark_value = float(capital)
    equity_dates = []
    equity_rows = []
    benchmark_dates = []
    benchmark_rows = []
    monthly_rows = []
    monthly_grid_rows = []
    if ordered:
        first = pd.Period(ordered[0], freq="M")
        base = first.start_time - pd.Timedelta(days=1)
        equity_dates.append(base)
        equity_rows.append(strategy_value)
        benchmark_dates.append(base)
        benchmark_rows.append(benchmark_value)
        for key in ordered:
            entry = (months.get(key) if key in months else pending[key]) or {}
            s_ret = pd.to_numeric(entry.get("strategy"), errors="coerce")
            b_ret = pd.to_numeric(entry.get("benchmark"), errors="coerce")
            if pd.notna(s_ret):
                strategy_value *= 1.0 + float(s_ret)
            if pd.notna(b_ret):
                benchmark_value *= 1.0 + float(b_ret)
            period = pd.Period(key, freq="M")
            equity_dates.append(period.end_time)
            equity_rows.append(strategy_value)
            benchmark_dates.append(period.end_time)
            benchmark_rows.append(benchmark_value)
            if key in pending:
                monthly_rows.append({
                    "Month": period.strftime("%b %Y"),
                    "Period": key,
                    "Strategy Net": float(s_ret) if pd.notna(s_ret) else np.nan,
                    "Benchmark": float(b_ret) if pd.notna(b_ret) else np.nan,
                    "Alpha vs Benchmark": float(s_ret - b_ret) if pd.notna(s_ret) and pd.notna(b_ret) else np.nan,
                    "Origin": "Closed, awaiting freeze",
                    "Universe": "–",
                    "Frozen On": "–",
                    "Priced From": (live_meta or {}).get("as_of") or "–",
                    "Config": "Closed month, not yet frozen",
                })
                continue
            monthly_rows.append({
                "Month": period.strftime("%b %Y"),
                "Period": key,
                "Strategy Net": float(s_ret) if pd.notna(s_ret) else np.nan,
                "Benchmark": float(b_ret) if pd.notna(b_ret) else np.nan,
                "Alpha vs Benchmark": float(s_ret - b_ret) if pd.notna(s_ret) and pd.notna(b_ret) else np.nan,
                "Origin": "Recorded" if entry.get("origin") == "recorded" else "Backfilled",
                "Universe": "Point-in-time" if entry.get("universe") == "point_in_time" else "Current list",
                "Frozen On": entry.get("finalized_on") or "–",
                "Priced From": entry.get("data_as_of") or "–",
                "Config": entry.get("config") or "–",
            })
    equity = pd.Series(equity_rows, index=pd.DatetimeIndex(equity_dates), dtype=float)
    benchmark = pd.Series(benchmark_rows, index=pd.DatetimeIndex(benchmark_dates), dtype=float)

    monthly_grid_rows = list(monthly_rows)
    live_period_key = None
    live_mtd = {"strategy": np.nan, "benchmark": np.nan}

    # The ledger deliberately stops at the last closed month. Portfolio must
    # also show the current live month-to-date point, otherwise its
    # "since-inception" figure lags the same live record used by Track Record.
    live_meta = live_meta or {}
    live_s = pd.to_numeric(live_meta.get("strategy_mtd"), errors="coerce")
    live_b = pd.to_numeric(live_meta.get("benchmark_mtd"), errors="coerce")
    live_mtd["strategy"] = live_s
    live_mtd["benchmark"] = live_b
    live_period_raw = live_meta.get("mtd_period")
    if live_period_raw and not pd.notna(live_s):
        # The fill session of a month's book (to the December 2026 book the month's first
        # session; S245): the new book is bought at its close, so there is a month and a book
        # but no return yet. Name the month so the page says so, and add
        # no point to the equity curve or the calendar grid.
        live_period_key = str(pd.Period(live_period_raw, freq="M"))
    if pd.notna(live_s) and live_period_raw:
        live_period = pd.Period(live_period_raw, freq="M")
        live_period_key = str(live_period)
        live_state = live_month_state(live_period_key, today)
        live_end = live_period.end_time
        if live_end > equity.index[-1] if not equity.empty else True:
            base_value = float(equity.iloc[-1]) if not equity.empty else float(capital)
            base_benchmark = float(benchmark.iloc[-1]) if not benchmark.empty else float(capital)
            equity = pd.concat([equity, pd.Series([base_value * (1.0 + float(live_s))], index=[live_end])])
            if pd.notna(live_b):
                benchmark = pd.concat([benchmark, pd.Series([base_benchmark * (1.0 + float(live_b))], index=[live_end])])
            if pd.notna(live_s) or pd.notna(live_b):
                monthly_grid_rows.append({
                    "Month": live_period.strftime("%b %Y"),
                    "Period": str(live_period),
                    "Strategy Net": float(live_s) if pd.notna(live_s) else np.nan,
                    "Benchmark": float(live_b) if pd.notna(live_b) else np.nan,
                    "Alpha vs Benchmark": float(live_s - live_b) if pd.notna(live_s) and pd.notna(live_b) else np.nan,
                    "Origin": "Live MTD" if live_state == "mtd" else "Closed, awaiting freeze",
                    "Universe": "Current list",
                    "Frozen On": "–",
                    "Priced From": live_meta.get("as_of") or "–",
                    "Config": "Live month-to-date" if live_state == "mtd" else "Closed month, not yet frozen",
                })
    # The daily path walks the frozen months, the closed ones awaiting the freeze, and a month
    # that closed at today's close, whose sessions the record gives as `closed_leg` (S286):
    # without them the 31 Dec 2026 night read December as one step and 226 sessions for 2026.
    path_months = {**months, **pending}
    replay_s, replay_b = record.get("equity_curve"), record.get("benchmark")
    leg = live_meta.get("closed_leg")
    if isinstance(leg, pd.DataFrame) and not leg.empty and live_period_key and pd.notna(live_s):
        path_months[live_period_key] = {"strategy": float(live_s),
                                        "benchmark": float(live_b) if pd.notna(live_b) else None}
        replay_s = _extend_curve(replay_s, leg.get("strategy"))
        replay_b = _extend_curve(replay_b, leg.get("benchmark"))
    equity_daily = _daily_path(replay_s, path_months, "strategy", capital)
    benchmark_daily = _daily_path(replay_b, path_months, "benchmark", capital)
    closed = record.get("closed_trades")
    tradebook = record.get("tradebook")
    return {
        "equity": equity,
        "benchmark": benchmark,
        "equity_daily": equity_daily,
        "benchmark_daily": benchmark_daily,
        # No drawdown, monthly table, month state or benchmark total here: no page read them, and a max
        # drawdown on this month-end series is shallower than the daily one Portfolio shows (S264 C09-012).
        "monthly_grid": pd.DataFrame(monthly_grid_rows),
        "mtd_period": live_period_key,
        # Account-level cumulative returns are derived from the exact equity
        # series displayed on this page. They therefore chain the same frozen
        # months plus the same live/closed-awaiting-freeze month as Track Record.
        "strategy_total_return": (
            float(equity.iloc[-1] / capital - 1.0)
            if not equity.empty and capital > 0 else np.nan
        ),
        "strategy_mtd": float(live_mtd["strategy"]) if pd.notna(live_mtd["strategy"]) else np.nan,
        "benchmark_mtd": float(live_mtd["benchmark"]) if pd.notna(live_mtd["benchmark"]) else np.nan,
        "trades": closed.copy() if isinstance(closed, pd.DataFrame) else pd.DataFrame(),
        "tradebook": tradebook.copy() if isinstance(tradebook, pd.DataFrame) else pd.DataFrame(),
    }

def _from_the_fill(table: pd.DataFrame, prices: pd.DataFrame | None, fill, benchmark_close: pd.Series | None,
                   value: float):
    """A system with no frozen month yet: its holdings marked each session from the fill (S193 B7).

    The month-end curve such a system falls back to is one point, dated at the end of the running
    month (the Nifty 1000, 20 Nov 2026: "30 Nov", after the data date), so Portfolio read "the book
    has 1 session", a tracking error of 0.0% and "from December 2027". The fill session's close is
    the first point, the cash residual held throughout; the benchmark is rebased to it.
    """
    if pd.isna(fill) or prices is None or prices.empty or table is None or table.empty:
        return None
    px = prices.reindex(columns=table["Symbol"].tolist()).ffill().loc[fill:]
    if len(px) < 2:
        return None
    shares = table.set_index("Symbol")["Shares"].reindex(px.columns).fillna(0.0)
    held = (px * shares).sum(axis=1)
    eq = held + (float(value) - float(held.iloc[-1]))
    if px.index[-1] == prices.index[-1]:
        eq.iloc[-1] = float(value)
    # The money put in on the session before the fill, as a frozen record starts (₹1 Cr at the
    # month-end before its first fill), so the book's return is after its buying costs.
    before = prices.index[prices.index < px.index[0]]
    if len(before):
        eq = pd.concat([pd.Series([float(MODEL_BOOK_CAPITAL)], index=[before[-1]]), eq])
    bm = pd.Series(dtype=float)
    if benchmark_close is not None and len(benchmark_close):
        bc = pd.to_numeric(benchmark_close, errors="coerce").dropna().reindex(eq.index, method="ffill")
        if pd.notna(bc.iloc[0]) and bc.iloc[0]:
            bm = (bc / float(bc.iloc[0]) * float(eq.iloc[0])).dropna()
    return eq, bm


def daily_with_live(history: dict, table: pd.DataFrame, prices: pd.DataFrame | None, meta: dict,
                     benchmark_close: pd.Series | None, value: float, current: float):
    """The daily curves: frozen months, then the live month from today's holdings.

    The live month is the sized holdings marked each session since the latest fill, plus
    the cash residual, so its last point is the account value shown at the top.
    Falls back to the month-end curve if no daily path exists.
    """
    eq = history["equity_daily"]
    bm = history["benchmark_daily"]
    fill = pd.to_datetime(meta.get("fill_date"), errors="coerce")
    if len(eq) < 2:
        first = _from_the_fill(table, prices, fill, benchmark_close, value)
        return first if first is not None else (history["equity"], history["benchmark"])
    if pd.notna(fill) and prices is not None and not prices.empty and not table.empty:
        px = prices.reindex(columns=table["Symbol"].tolist()).ffill().loc[fill:]
        px = px[px.index > eq.index[-1]]
        if len(px):
            shares = table.set_index("Symbol")["Shares"].reindex(px.columns).fillna(0.0)
            cash = float(value) - float(current)
            live = (px * shares).sum(axis=1) + cash
            # The table marks today's holdings at their current price, the
            # store at its adjusted close; the two differ in the paise, which
            # read as ₹28,27,941 under the chart against ₹28,27,942 above it
            # (audit F11). Today's point is the account value itself.
            if px.index[-1] == prices.index[-1]:
                live.iloc[-1] = float(value)
            eq = pd.concat([eq, live])
            if benchmark_close is not None and len(benchmark_close):
                bc = pd.to_numeric(benchmark_close, errors="coerce").dropna()
                base = bc.loc[:history["equity_daily"].index[-1]]
                if len(base) and len(bm):
                    ratio = bc.reindex(live.index, method="ffill") / float(base.iloc[-1])
                    bm = pd.concat([bm, (ratio * float(bm.iloc[-1])).dropna()])
    return eq[~eq.index.duplicated()], bm[~bm.index.duplicated()]


def render_portfolio_view(prices: pd.DataFrame, rank_df: pd.DataFrame, system: str | None = None) -> None:
    """Render the model book: src/ui/views/portfolio_page.py (mock-up v3, owner approved 20 Nov 2026).

    `prices` is the longest continuous adjusted-close history (app.py passes
    `deep_adj_close`). `system` is the system app.py served, which after a failed load is the 750 while the
    address keeps the chosen one (S310 F14); None reads the address.
    """
    from src.ui.views import portfolio_page
    portfolio_page.render(prices, rank_df, system)
