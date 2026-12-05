"""Stock page chart: panes for price (a close line with its EMAs), volume and RS.

TradingView Lightweight Charts (src/ui/lw_chart.py: the library from the app's static
folder with a pinned CDN copy as fallback, no third-party component): drag pans, pinch
zooms, and the crosshair is the reading tool, with a legend that shows every series'
value under the pointer.

The price is a single dark line because both sources (Screener, NSE) carry the CLOSE
AND VOLUME ONLY. A candle needs a real open, high and low; the candle path that drew
them from Yahoo's bars had no production caller after Yahoo went (2 Oct 2026) and was
removed on 2 Dec 2026 (S264 C06-029; restorable from git if a source with a range
returns). Degrading each bar to a flat close instead draws a column of dojis, 250
one-pixel dashes that read as a rendering fault: a line is the honest shape of a
close-only series.
"""

from __future__ import annotations

from src.ui.tokens import C, SERIES, series_colour

import pandas as pd

import streamlit as st

from src.ui import lw_chart
from src.ui import page_kit as kit

# Palette shared with the rest of the app.
INK = C.ink
MUTED = C.muted
# Each overlay in its series colour (tokens.SERIES): one colour per series on every page (S193 G).
MA_COLOURS = {name: series_colour(name) for name in ("50D EMA", "200D EMA", "Nifty 500")}
assert all(name in SERIES for name in MA_COLOURS)
# Volume is context, not a signal: pale tints of the up and down colours.
VOL_UP, VOL_DOWN = C.up_line, C.down_line_2


class ChartUnavailable(RuntimeError):
    """The component could not be used; the caller should fall back."""


def _times(index: pd.DatetimeIndex) -> list[str]:
    return [pd.Timestamp(t).strftime("%Y-%m-%d") for t in index]


def _rising(close: pd.Series) -> pd.Series:
    """Which sessions closed up, for the volume bars: against the PREVIOUS CLOSE, since a
    close-only source has no open to compare with. (The old test needed an open on every
    session, so a frame with none drew the whole volume pane red on a stock that had risen
    fourfold.) The first bar has no predecessor; it is drawn as rising rather than inventing
    a fall."""
    return close >= close.shift(1).fillna(close)


def _volume(idx, vol, rising) -> list[dict]:
    rows = []
    for t, v, up in zip(_times(idx), vol, rising):
        if pd.isna(v) or float(v) <= 0:
            continue
        rows.append({
            "time": t,
            "value": float(v),
            "color": VOL_UP if bool(up) else VOL_DOWN,
        })
    return rows


def _tuples(idx, values) -> list[tuple[str, float]]:
    return [(t, float(v)) for t, v in zip(_times(idx), values) if pd.notna(v)]


def build_panes(
    close: pd.Series,
    *,
    volume: pd.Series | None = None,
    overlays: dict[str, pd.Series] | None = None,
    rs: pd.Series | None = None,
    height: int = 420,
    rs_name: str = "RS vs Nifty 500",
    volume_pane: int = 90,
    rs_height: int = 120,
) -> tuple[list[dict], bool]:
    """The price pane (a close line and its overlays), a Volume pane of height `volume_pane`
    (STOCK_REQUIREMENTS row 49) and an RS pane.

    Returns (panes, has_volume). Raises ChartUnavailable when the data cannot
    make a chart.
    """
    close = close.dropna()
    if close.empty:
        raise ChartUnavailable("no close prices")
    idx = close.index

    def _align(s: pd.Series | None) -> pd.Series:
        if s is None:
            return pd.Series(index=idx, dtype=float)
        return s.reindex(idx)

    rows = _tuples(idx, close.values)
    # Dark and heavier than the overlays: the price is the subject. It does not
    # change colour with the session; without an open there is no up or down
    # bar, and a line that switched would assert something the source lacks.
    price = {"name": "Price", "type": "line", "color": INK, "width": 2, "fmt": "price", "data": rows}

    series: list[dict] = [price]
    for name, values in (overlays or {}).items():
        data = _tuples(idx, _align(values).values)
        if data:
            series.append({"name": name, "type": "line", "color": MA_COLOURS.get(name, MUTED),
                           "width": 1.5, "fmt": "price", "data": data})

    panes = [{"height": height, "series": series}]
    vol_rows = _volume(idx, _align(volume).values, _rising(close).values)
    if vol_rows:
        panes.append({"height": int(volume_pane), "series": [
            {"name": "Volume", "type": "histogram", "volume": False, "fmt": "int", "color": VOL_UP,
             "data": [(r["time"], r["value"]) for r in vol_rows],
             "colors": [r["color"] for r in vol_rows]}]})
    rs_rows = _tuples(idx, _align(rs).values) if rs is not None else []
    if rs_rows:
        panes.append({"height": rs_height, "series": [
            {"name": rs_name, "type": "line", "color": C.up, "width": 1.5, "fmt": "lvl", "data": rs_rows}]})
    return panes, bool(vol_rows)


# ── The stock page's chart (S182, mock-up v2 approved 23 Nov 2026) ──────────────
# Today's chart kept and restyled (STOCK_REQUIREMENTS rows 33, 47-49): price with
# the 50D EMA the ranking uses, Volume in its own pane, and the stock against
# Nifty Total Market beneath, set to 100 at the start of the range; 6M, 12M, 3Y as chips in the chart
# (S193 H2; owner, 23 Nov 2026: one period picker): three years are sent once and a chip redraws in place.

# All: the whole record held (S239 item 4, owner 28 Nov 2026: "Restore the 9"; it went in the 23 Nov mock-up).
RANGES = {"6M": 6, "12M": 12, "3Y": 36, "All": None}   # 12M, not 1Y (glossary 6)
DEFAULT_RANGE = "12M"
RANGE_WHY = "lately"   # recent movement opens on 12M (S193 H1)
RANGE_WORDS = {"6M": "6 months", "12M": "12 months", "3Y": "3 years", "All": "the whole record"}
RS_NAME = "RS against Nifty Total Market"


def ema(close: pd.Series | pd.DataFrame, span: int, min_prints: int,
        sessions: pd.Index | None = None) -> pd.Series | pd.DataFrame:
    """The exponential moving average as the ranking takes it: `close.ewm(span, min_periods=min_prints)` on
    the session calendar, a session without a close kept as a NaN row (the ranking's 50D EMA,
    `momentum.py`, on the ranking frame).

    pandas' default (`ignore_na=False`) counts that row: the older closes' weights decay across it as
    they do across a session that traded. Dropping the holes before the average (this chart's way
    until 4 Dec 2026) closes them up and weighs the older closes more, so the chart's line
    and the "% 50 EMA" beside it were two numbers (S264 D2-003). `min_prints` counts closes, not rows.

    `sessions` is the calendar, for a series that holds only the sessions it printed: the ranking
    frame's index. The result is then on `close`'s dates joined with it. None takes `close` as already
    on its calendar (a frame, or a frame's column with its NaNs). Here, not in `src/engine/metrics.py`,
    while the engine is frozen (1-5 Dec 2026); it may move there after.
    """
    if sessions is not None:
        close = close.reindex(pd.DatetimeIndex(close.index).union(pd.DatetimeIndex(sessions)))
    return close.ewm(span=span, min_periods=int(min_prints)).mean()


def long_ema(close: pd.Series, sessions: pd.Index | None = None) -> pd.Series:
    """The 200D EMA as the breadth readings count it (`market_questions._share_above_ema`: span 200, none before
    160 prints, on the daily frame with a stock's missing sessions left in), so the line on a stock's chart is
    the one Market's "above their 200D EMA" reads. `sessions`: the calendar, as for `ranking_ema`."""
    from src.engine.breadth import ema_warmup
    return ema(close, 200, ema_warmup(200), sessions)


def ranking_ema(close: pd.Series, sessions: pd.Index | None = None) -> pd.Series:
    """The 50D EMA the ranking reads: none before 30 prints (`EMA_MIN_PRINTS`; owner 10 Nov 2026,
    DATA_CORRECTNESS §5), on the ranking frame's sessions (`sessions`) with the stock's missing ones kept,
    as the ranking takes it (`ema`; owner, 4 Dec 2026: "the ranking's way", S264 D2-003). A stock's
    own closes alone close its holes up, and the line then differed from the "% 50 EMA" above it."""
    from src.engine.backtester import EMA_MIN_PRINTS
    return ema(close, 50, EMA_MIN_PRINTS, sessions)


def window(close: pd.Series, months: int | None) -> pd.Series:
    """The sessions from the last on or before the date `months` back to the last; every session for None (All).
    The rule of every return window (S211, GLOSSARY 15), so the relative strength a range's heading prints starts on
    the session the returns table's window opens on. A stock with less history than the range shows all of it."""
    c = close.dropna()
    if c.empty or months is None:
        return c
    before = c.index[c.index <= c.index[-1] - pd.DateOffset(months=months)]
    return c[c.index >= before[-1]] if len(before) else c


def relative_strength(close: pd.Series, market: pd.Series | None) -> pd.Series:
    """The stock over the market, 100 at the first session of `close`; the market
    is carried to the stock's sessions (a market close on each of them)."""
    if market is None or close.empty:
        return pd.Series(dtype=float)
    m = pd.to_numeric(market, errors="coerce").dropna().sort_index()
    m = m.reindex(m.index.union(close.index)).ffill().reindex(close.index)
    both = pd.DataFrame({"s": close, "m": m}).dropna()
    if len(both) < 2:
        return pd.Series(dtype=float)
    ratio = both["s"] / both["m"]
    return ratio / ratio.iloc[0] * 100


def price_chart_panes(close_full: pd.Series, volume: pd.Series | None, market: pd.Series | None,
                      months: int | None, sessions: pd.Index | None = None) -> tuple[list[dict], bool]:
    """The three panes for a range: price, its 50D EMA and 200D EMA, Volume, RS against the market.
    `sessions`: the ranking frame's index, the calendar both EMAs are taken on."""
    close = window(close_full, months)
    overlays = {"50D EMA": ranking_ema(close_full, sessions), "200D EMA": long_ema(close_full, sessions)}
    return build_panes(close, volume=volume, overlays=overlays,
                       rs=relative_strength(close, market), rs_name=RS_NAME,
                       height=320, volume_pane=90, rs_height=130)


def range_starts(close_full: pd.Series) -> list[list[str]]:
    """[[label, first session YYYY-MM-DD], ...] for each range, by `window`'s rule."""
    out = []
    for lab, months in RANGES.items():
        w = window(close_full, months)
        if len(w):
            out.append([lab, f"{w.index[0]:%Y-%m-%d}"])
    return out


def chart_panes_all(close_full: pd.Series, volume: pd.Series | None, market: pd.Series | None,
                    sessions: pd.Index | None = None) -> tuple[list[dict], bool, dict]:
    """The longest range's panes, sent once, and the chips that cut them (S193 H2). Relative strength is
    marked to be set to 100 again at each range's first session, so 6M and 12M read as they did."""
    panes, has_volume = price_chart_panes(close_full, volume, market, None, sessions)
    for p in panes:
        for s in p["series"]:
            if s.get("name") == RS_NAME:
                s["rebase"] = True
    ranges = {"default": DEFAULT_RANGE, "why": RANGE_WHY, "chips": range_starts(close_full)}
    return panes, has_volume, ranges


def render_price_chart(symbol: str, close_full: pd.Series, volume: pd.Series | None,
                       market: pd.Series | None, follow: dict | None = None,
                       sessions: pd.Index | None = None) -> None:
    """The chart with its range chips, one line of readout per pane. `follow` ({"sel", "html": {range: ...}})
    is the host heading the chips rewrite; `sessions` the ranking frame's index, for the EMAs."""
    try:
        panes, has_volume, ranges = chart_panes_all(close_full, volume, market, sessions)
        if follow:
            ranges["follow"] = follow
        lw_chart.render(panes, one_line=True, ranges=ranges,
                        label=f"{symbol}: price, 50D EMA and 200D EMA, volume, and relative strength against "
                              "Nifty Total Market. Arrow keys move the reading; the range buttons above redraw it.")
    except ChartUnavailable as exc:
        from src.core.logger import logger
        logger.warning("No chart for %s: %s", symbol, exc)   # the cause goes to the log, not the page
        kit.empty(f"No chart for {symbol}.", "There are no closes to draw; the figures on the page still hold.")
        return
    if not has_volume:
        st.caption("Volume unavailable for this symbol.")
