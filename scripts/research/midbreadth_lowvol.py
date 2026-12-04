"""Engine test of the one new state lead from regime_audit.py (S243, 28 Nov 2026): in months whose signal close had
40-60% of the Nifty 500 above its 200D EMA, the less volatile names in the book's pool did better (126-session
volatility, downside volatility and idiosyncratic volatility, t 3.0-3.6 over 61 months).

Fixed before running: at a mid-breadth signal, no NEW buy among the most volatile fifth of that day's Nifty 500
members with a close of their own in the 126-session window (`calm_gate`); other months unchanged. Tested alone, on
top of skip 5, and on top of skip 5 + the Bollinger entry block. Pass: >= +0.5 pts a year in the run and in both
halves against the book it is added to, worst fall no deeper, above the 90th percentile of a null (the same months,
a random fifth of the same names blocked, 20 seeds).

    python scripts/research/midbreadth_lowvol.py <nse_long_close.parquet> <regime_dir with states.csv>

The run of 28 Nov ranked over every column of the frame (every stock ever in the Nifty 500, forward-filled), not over
that day's members: non-members counted, and a name that had left the market kept a flat price, so a volatility of 0,
and ranked calmest. Its blocked set was the most volatile fifth of all those columns, not a fifth of the day's names.
The rank is now within the day's members with a print in the window (S264 C14-023, 4 Dec 2026); not re-run since.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from combos_factorial import pct_b  # noqa: E402
from research_common import beats, curve, gains  # noqa: E402
from rs_supertrend import run, stats  # noqa: E402
from src.engine import index_universe as iu  # noqa: E402
from src.engine.backtester import _index_mask  # noqa: E402

VOL_WINDOW = 126


def calm_gate(close: pd.DataFrame, vol: pd.DataFrame, membership: dict | None, days, q: float = 0.80,
              rng: np.random.Generator | None = None) -> tuple[pd.DataFrame, list]:
    """True where a new buy is allowed. On each of `days` the names ranked are that day's index members
    (`_index_mask`) with a close of their own in the last VOL_WINDOW sessions; the most volatile (1 - q) of them are
    blocked, and a ranked member with no volatility yet (fewer than 100 sessions) is blocked, as the 28 Nov run did.
    Names outside that set are not ranked and stay allowed (S264 C14-023). With `rng`, a random (1 - q) of the same
    names is blocked instead (the null). A day before the membership record ranks every name with a close in the
    window; those days are returned so the run can say how many there were."""
    gate = pd.DataFrame(True, index=vol.index, columns=vol.columns)
    printed = close.reindex(index=vol.index, columns=vol.columns).notna().cumsum()
    no_record = []
    for d in days:
        i = vol.index.get_loc(d)
        start = printed.iloc[i - VOL_WINDOW] if i >= VOL_WINDOW else 0
        pool = (printed.iloc[i] - start) > 0
        mask = _index_mask(membership, vol.columns, d)
        if mask is None:
            no_record.append(d)
        else:
            pool &= mask
        if rng is None:
            gate.loc[d] = ~pool | (vol.loc[d].where(pool).rank(pct=True) <= q)
        else:
            gate.loc[d] = ~pool | (rng.random(len(pool)) >= 1 - q)
    return gate, no_record


def main(close_path: str, regime_dir: str, seeds: int = 20) -> None:
    close = pd.read_parquet(close_path)
    close.index = pd.DatetimeIndex(close.index)
    bench = pd.read_csv(ROOT / "data" / "benchmarks.csv", parse_dates=["date"]).set_index("date")["nifty500"]
    membership = iu.index_history("nifty_500")
    cols = sorted(iu.ever_members(membership) & set(close.columns))
    pf = close.loc[:, cols].astype("float64").ffill()
    st = pd.read_csv(Path(regime_dir) / "states.csv", index_col=0, parse_dates=True)
    mid = st.index[st["breadth"] == "mid"]
    vol = pf.pct_change(fill_method=None).rolling(VOL_WINDOW, min_periods=100).std(ddof=0)
    gate, no_record = calm_gate(close, vol, membership, mid)
    bb = pct_b(pf) <= 1.0
    print(f"mid-breadth signals: {len(mid)} of {len(st)}; ranked within the day's members on {len(mid) - len(no_record)}, "
          f"over every name with a close in the window on {len(no_record)} (before the membership record)")
    for label, base_gate, skip in (("alone", None, 0), ("on skip 5", None, 5), ("on skip 5 + BB", bb, 5)):
        b = stats(curve(run(close, bench, base_gate, "entry", score_skip=skip)))
        g = gate if base_gate is None else (gate & base_gate)
        x = stats(curve(run(close, bench, g, "entry", score_skip=skip)))
        d = gains(x, b)
        ok = beats(x, b)
        print(f"  {label:16s} {b['a year %']:.2f}% -> {x['a year %']:.2f}%  adds {d['a year %']:+.2f} "
              f"(2010-17 {d['2010-17 %']:+.2f}, 2018-26 {d['2018-26 %']:+.2f}); worst {b['worst fall %']:.1f} -> "
              f"{x['worst fall %']:.1f}  {'meets the halves rule' if ok else 'fails'}", flush=True)
        if label == "alone":
            rng = np.random.default_rng(9)
            null = []
            for _ in range(seeds):
                rg, _ = calm_gate(close, vol, membership, mid, rng=rng)
                null.append(stats(curve(run(close, bench, rg, "entry")))["a year %"] - b["a year %"])
            null = np.array(null)
            print(f"  NULL (same months, random fifth): mean {null.mean():+.2f}, p90 {np.percentile(null, 90):+.2f}, "
                  f"max {null.max():+.2f} -> real {d['a year %']:+.2f} is "
                  f"{'above' if d['a year %'] > np.percentile(null, 90) else 'inside'} p90", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
