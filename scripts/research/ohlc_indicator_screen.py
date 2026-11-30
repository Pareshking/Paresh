"""The indicators that need highs and lows, screened like the 27 of S243 Level A (owner, 30 Nov 2026: accepted the
suggestion to run them where R2 can be read; INDICATOR_SEARCH_2026-11-28.md "still not checked").

Two steps, from two data-latest release assets (no R2 access needed):
  build   NSE's raw rows (nse_raw_pack.parquet, written by every long-file build) and the long close file: each
          day's high and low scaled by that day's factor in the long file, so they agree with the close the
          screen ranks on (see build's note).
  screen  each indicator's monthly rank correlation (IC) with the next month's return, inside the book's pool (the
          top 60 of the stocks passing the record's buy rules, Nifty 500 as it stood), with 20 placebos, by
          indicator_screen.monthly_ics.

Fixed BEFORE running, with the direction expected to be good:
  adx14         +1  trend strength, Wilder ADX(14)
  di_spread14   +1  (+DI - -DI)(14): the up-move's lead over the down-move
  stoch_k14     -1  Stochastic %K(14): where the close sits in the 14-session range (high = stretched)
  atr_pct14     -1  ATR(14) / close: day-range risk
  parkinson21   -1  Parkinson volatility from the high-low range, 21 sessions
  clv20         +1  close location in the day's range, 20-session mean (closing near the high = buying into the close)
Bar, as Level A: t >= 3 over the whole run and t >= 1.5 in each half (2010-17, 2018-26). Anything that passes then
goes to the engine against a random-gate null, as the %B gate did; nothing passes straight into a rule.

    python scripts/research/ohlc_indicator_screen.py build <nse_raw_pack.parquet> <nse_long_close.parquet> <ohlc_dir>
    python scripts/research/ohlc_indicator_screen.py screen <nse_long_close.parquet> <nse_long_value.parquet> <ohlc_dir> [out.csv]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

N = 14
SPEC_OHLC = {
    "adx14": (+1, "trend", "Wilder ADX(14)"),
    "di_spread14": (+1, "trend", "+DI(14) minus -DI(14)"),
    "stoch_k14": (-1, "reversal", "Stochastic %K(14)"),
    "atr_pct14": (-1, "risk", "ATR(14) / close"),
    "parkinson21": (-1, "risk", "Parkinson high-low volatility, 21 sessions"),
    "clv20": (+1, "volume", "close location in the day's range, 20-session mean"),
}


def wilder(x: pd.DataFrame, n: int = N) -> pd.DataFrame:
    return x.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()


def indicators(close: pd.DataFrame, high: pd.DataFrame, low: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Each indicator as a date x symbol frame. A day missing its high or low is left out (NaN), not guessed."""
    prev = close.shift(1)
    tr = pd.concat([high - low, (high - prev).abs(), (low - prev).abs()]).groupby(level=0).max()
    tr = tr.reindex(close.index)
    atr = wilder(tr)
    up, down = high.diff(), -low.diff()
    plus_dm = up.where((up > down) & (up > 0), 0.0)
    minus_dm = down.where((down > up) & (down > 0), 0.0)
    plus_di = 100 * wilder(plus_dm) / atr
    minus_di = 100 * wilder(minus_dm) / atr
    dx = 100 * (plus_di - minus_di).abs() / (plus_di + minus_di).replace(0, np.nan)
    hh, ll = high.rolling(N, min_periods=N).max(), low.rolling(N, min_periods=N).min()
    rng = (high - low).replace(0, np.nan)
    return {
        "adx14": wilder(dx),
        "di_spread14": plus_di - minus_di,
        "stoch_k14": 100 * (close - ll) / (hh - ll).replace(0, np.nan),
        "atr_pct14": atr / close,
        "parkinson21": np.sqrt((np.log(high / low) ** 2).rolling(21, min_periods=15).mean() / (4 * np.log(2))),
        "clv20": (((close - low) - (high - close)) / rng).rolling(20, min_periods=15).mean(),
    }


def build(pack_path: str, close_path: str, out_dir: str) -> None:
    """High and low adjusted exactly as the long file adjusted the close, so all three agree.

    The long build joins renames, applies splits, bonuses, consolidations, demergers, rights, large dividends and the
    notes.json corrections; redoing that for the high and low risks a second answer. Instead each day's factor is
    read off the long file itself (adjusted close / NSE's raw close for the same company that day, after the same
    rename join) and applied to that day's raw high and low. A day with no NSE row (a BSE-filled close) gets no high
    or low. A cell whose adjusted range does not contain the long file's close is dropped and counted.
    """
    sys.path.insert(0, str(ROOT / "scripts"))
    from build_nse_long_prices import wanted_symbols
    from src.loaders import nse_adjusted as na
    from src.loaders import nse_prices as npx
    from src.loaders.nse_identity import auto_renames

    import json

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    long_close = pd.read_parquet(close_path)
    long_close.index = pd.DatetimeIndex(long_close.index)
    prices = pd.read_parquet(pack_path, columns=["date", "series", "symbol", "close", "prev_close", "high", "low",
                                                 "volume", "value"])
    prices["date"] = pd.to_datetime(prices["date"])
    notes = json.loads((npx.DIR / "notes.json").read_text(encoding="utf-8"))
    # As build_nse_long_prices.main: the symbols kept and the old tickers renamed into them.
    renames = {**auto_renames(set(prices["symbol"].dropna().unique())), **(notes.get("renames") or {})}
    _keep, raw = wanted_symbols(notes, renames)
    w = na.wide(prices[prices["symbol"].isin(raw)])
    del prices
    copies = na.copied_sessions(w["close"], w["volume"])
    w = {k: w[k].drop(index=copies.index, errors="ignore") for k in ("close", "high", "low")}
    # As nse_prices.adjusted_close: the same rename join, then the same column for an old symbol asked by name.
    renames = {**auto_renames(set(w["close"].columns)), **(notes.get("renames") or {})}
    landed: dict[str, str] = {}
    npx.chain_symbols(w["close"], renames, [], landed)
    j = {k: npx.join_landed(f, landed) for k, f in w.items()}
    for s in long_close.columns:
        succ = npx.landed_in(landed, s)
        if s not in j["close"].columns and succ in j["close"].columns:
            for k in j:
                j[k][s] = j[k][succ]
    j = {k: f.reindex(index=long_close.index, columns=long_close.columns) for k, f in j.items()}
    ratio = long_close.astype("float64") / j["close"]
    high, low = j["high"] * ratio, j["low"] * ratio
    c = long_close.astype("float64")
    bad = (high < c * (1 - 1e-4)) | (low > c * (1 + 1e-4)) | (low > high) | (low <= 0)
    n_bad, n_cells = int(bad.sum().sum()), int(high.notna().sum().sum())
    high, low = high.mask(bad), low.mask(bad)
    no_raw = int((c.notna() & j["close"].isna()).sum().sum())
    for k, f in (("close", c), ("high", high), ("low", low)):
        f.to_parquet(out / f"{k}.parquet")
    print(f"{c.shape[1]} symbols x {c.shape[0]} sessions; high/low cells {n_cells:,}; dropped as outside their "
          f"close {n_bad:,} ({n_bad / max(n_cells, 1):.3%}); closes with no NSE row (no high/low) {no_raw:,}; "
          f"renames joined {len(landed)}", flush=True)


def screen(close_path: str, value_path: str, ohlc_dir: str, out: str | None) -> None:
    import indicator_screen as isc

    d = Path(ohlc_dir)
    hi, lo, cl = (pd.read_parquet(d / f"{k}.parquet") for k in ("high", "low", "close"))
    for f in (hi, lo, cl):
        f.index = pd.DatetimeIndex(f.index)

    def build_ohlc(pf, bench, val, sector):
        cols = [c for c in pf.columns if c in cl.columns]
        ind = indicators(cl.reindex(index=pf.index, columns=cols), hi.reindex(index=pf.index, columns=cols),
                         lo.reindex(index=pf.index, columns=cols))
        return {k: v.reindex(columns=pf.columns) for k, v in ind.items()}

    isc.build = build_ohlc
    isc.SPEC = {**isc.SPEC, **SPEC_OHLC}
    ic, sp = isc.monthly_ics(close_path, value_path, n_placebo=20)
    tt = lambda x: x.mean() / (x.std(ddof=0) / np.sqrt(len(x))) if len(x) > 3 else np.nan  # noqa: E731
    rows = []
    for n in ic.columns:
        s, w = ic[n].dropna(), sp[n].dropna() * 100
        rows.append({"indicator": n, "months": len(s), "mean IC": s.mean(), "t": tt(s),
                     "t 2010-17": tt(s[s.index < isc.HALF]), "t 2018-26": tt(s[s.index >= isc.HALF]),
                     "good third minus bad third, %/mo": w.mean()})
    df = pd.DataFrame(rows).set_index("indicator")
    real = df.index.isin(list(SPEC_OHLC))
    ok = (df["t"] >= 3.0) & (df["t 2010-17"] >= 1.5) & (df["t 2018-26"] >= 1.5)
    df["PASS"] = pd.Series(["-"] * len(df), index=df.index, dtype=object)
    df.loc[real, "PASS"] = ok[real].map({True: "PASS", False: "fail"})
    pd.set_option("display.width", 200)
    print(df.round(3).sort_values("t", ascending=False).to_string())
    plac = df[df.index.str.startswith("placebo")]["t"].abs()
    print(f"\npassing the bar: {int((df['PASS'] == 'PASS').sum())} of {int(real.sum())}; "
          f"placebos: largest |t| {plac.max():.2f}, |t| >= 2 in {int((plac >= 2).sum())} of {len(plac)}")
    if out:
        df.round(4).to_csv(out)


if __name__ == "__main__":
    if sys.argv[1] == "build":
        build(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        screen(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5] if len(sys.argv) > 5 else None)
