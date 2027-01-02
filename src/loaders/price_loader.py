"""
The benchmark and market-regime readers.

There is no downloader here any more. Prices come from the Screener store, with
NSE for what Screener lacks (src/loaders/price_source.py); the benchmark comes
from data/benchmarks.csv (src/loaders/benchmark_store.py). The Yahoo download
path, its parquet cache and the yfinance dependency were removed on
13 Oct 2026 (TODO S10); the field helpers that shaped Yahoo's frames
(extract_ohlcv and the four behind it) went on 2 Dec 2026 (S264 C02-027), with
the two research scripts that read the retired prices.parquet.
"""

from __future__ import annotations

import math

import pandas as pd
import streamlit as st

from src.core.config import BENCHMARK_SYMBOL
from src.core.logger import logger
from src.core.types import MarketRegime, RegimeData


@st.cache_data(show_spinner=False, ttl=3600)
def fetch_benchmark_history(
    period: str = "2y", symbol: str = BENCHMARK_SYMBOL
) -> pd.Series:
    """Return a benchmark price series, the V1 benchmark by default.

    Read from data/benchmarks.csv (NSE's daily index closes, Screener's for
    older history), not Yahoo (owner, 2026-10-02). Same signature and the same
    empty-series contract as before, so no caller changes.
    """
    from src.loaders import benchmark_store

    try:
        return benchmark_store.history(period=period, symbol=symbol)
    except Exception as e:
        logger.warning(f"Failed to read benchmark {symbol}: {e}")
        return pd.Series(dtype=float, name=symbol)


# get_market_regime's symbol for Nifty Total Market, joined to the Nifty 500 before its launch on 14 Oct 2021
# (S165): the Market page's trend reads the same line, so the header and that page agree.
TOTAL_MARKET_REGIME = "nifty_total_market"


def _regime_close(benchmark_symbol: str) -> tuple[pd.Series, str]:
    """The closes the regime reads and the index's name, as the header prints it."""
    if benchmark_symbol == TOTAL_MARKET_REGIME:
        from src.engine import market_questions as mq
        from src.loaders import benchmark_indices as bi
        return mq.join_market(fetch_benchmark_history(period="max"), bi.series(bi.TOTAL_MARKET))
    return fetch_benchmark_history(period="max", symbol=benchmark_symbol), "Nifty 500"


def warm_regime(benchmark_symbol: str = BENCHMARK_SYMBOL) -> None:
    """Read the regime's closes into their caches and compute nothing (S264 C01-003).

    app.py runs this in its start-up pool, beside the price work, so the call bounded by the prices' last session
    finds the history already read. The pool used to compute an unbounded regime that the bounded one always replaced.
    Never raises, as that call did not: the bounded call reads the closes again and logs its own failure."""
    try:
        _regime_close(benchmark_symbol)
    except Exception as exc:  # noqa: BLE001  a warm-up; _market_regime reads again and warns
        logger.debug("Regime warm-up failed (%s: %s); the bounded read will try again.", type(exc).__name__, exc)


def get_market_regime(benchmark_symbol: str = BENCHMARK_SYMBOL, end: str | None = None) -> RegimeData:
    """_market_regime, through a cache of plain values (S232): st.cache_data pickles what it keeps, and
    a pull that re-imported src/ between building a RegimeData and writing it made pickle find another
    class under the same name ("PicklingError: Can't pickle RegimeData", owner's log, 24 Nov 2026)."""
    status, price, dma, dist, name = _market_regime_values(benchmark_symbol, end)
    return RegimeData(status=MarketRegime(status), current_price=price, dma_200=dma, distance_pct=dist,
                      index_name=name)


@st.cache_data(show_spinner=False, ttl=3600)
def _market_regime_values(benchmark_symbol: str, end: str | None) -> tuple[str, float, float, float, str]:
    r = _market_regime(benchmark_symbol, end)
    return (r.status.value, float(r.current_price), float(r.dma_200), float(r.distance_pct), str(r.index_name))


get_market_regime.clear = _market_regime_values.clear  # type: ignore[attr-defined]


def _market_regime(benchmark_symbol: str = BENCHMARK_SYMBOL, end: str | None = None) -> RegimeData:
    """
    Computes market regime by comparing benchmark index price with its 200 DMA.
    `benchmark_symbol=TOTAL_MARKET_REGIME` reads Nifty Total Market (S165) and names it in `index_name`.
    `end` (the prices' last session, "YYYY-MM-DD") bounds the index: after NSE's close the file has
    today's Screener close while the stocks end on the last nightly sync, and the header read
    "Nifty 500 23,764" (23 Nov) beside "Prices · closes of 20 Nov" (S216, 23 Nov 2026).
    Reuses fetch_benchmark_history (2y window, already cached) so no second
    HTTP round-trip is needed at cold start.
    """
    try:
        # The argument is honoured rather than decorative: this read
        # BENCHMARK_SYMBOL internally, so asking for any other index
        # silently returned the Nifty 500 regime under that index's name.
        from src.engine.breadth import ema_warmup
        # The whole series, not two years: a 200D EMA over a 2-year window
        # has not converged, so the header read 2.9% above where the market
        # questions card, which uses the full series, read +3.0 (audit, 8 Nov
        # 2026). Both now measure the same thing on the same history.
        close_s, name = _regime_close(benchmark_symbol)

        if close_s is None or close_s.empty:
            return RegimeData(
                status=MarketRegime.UNKNOWN,
                current_price=0.0,
                dma_200=0.0,
                distance_pct=0.0,
                index_name=name,
            )

        close_s = pd.to_numeric(close_s, errors="coerce").dropna()
        if end is not None:
            close_s = close_s[close_s.index <= pd.Timestamp(end)]
        if close_s.empty:
            return RegimeData(status=MarketRegime.UNKNOWN, current_price=0.0, dma_200=0.0, distance_pct=0.0,
                              index_name=name)
        price = float(close_s.iloc[-1])
        # The 200D EMA, as Breadth and Sectors use (pre-launch audit F7): the
        # header said "3.1% above 200D average" from a simple average (2.97% on
        # the EMA) while Breadth counted stocks above their 200D EMA.
        dma = float(close_s.ewm(span=200, min_periods=ema_warmup(200)).mean().iloc[-1])
        # Under 160 closes the average is NaN, and `price >= NaN` is False: the header read BEARISH
        # against no average at all (S264 C02-028).
        if not math.isfinite(dma):
            return RegimeData(status=MarketRegime.UNKNOWN, current_price=price, dma_200=0.0, distance_pct=0.0,
                              index_name=name)
        dist = ((price - dma) / dma * 100) if dma > 0 else 0.0
        status = MarketRegime.BULLISH if price >= dma else MarketRegime.BEARISH

        return RegimeData(
            status=status,
            current_price=price,
            dma_200=dma,
            distance_pct=dist,
            index_name=name,
        )
    except Exception as e:
        logger.warning(f"Failed to compute market regime: {e}")
        return RegimeData(
            status=MarketRegime.UNKNOWN,
            current_price=0.0,
            dma_200=0.0,
            distance_pct=0.0,
        )
