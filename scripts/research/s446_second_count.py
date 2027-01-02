"""S446, a second count of the Nifty 500's January 2027 portfolio: the rule written out again from its words, in plain
pandas, on NSE's long price file instead of the ranking's price store. It uses nothing of the engine, so it can disagree.

    python scripts/research/s446_second_count.py --prices nse_long_close.parquet --held docs/archive/S446_NIFTY_500

Taken from the saved files, not counted again: the 20 shares held in December (months_2026.csv), each share's industry and
NSE's list of 500.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DAY = pd.Timestamp("2026-12-30")
WEIGHTS = {1: 0.10, 3: 0.30, 6: 0.30, 9: 0.20, 12: 0.10}   # months back: its part of the score


def table(px: pd.DataFrame) -> pd.DataFrame:
    """Each share on DAY: its score, its close against the one-year high and the two averages."""
    px = px.loc[:DAY].astype(float)
    moves = np.log(px.ffill(limit=5)).diff().where(px.notna())
    total, parts = 0.0, 0.0
    for months, part in WEIGHTS.items():
        start = px.index[px.index <= DAY - pd.DateOffset(months=months)][-1]
        opened = px.loc[:start].tail(6).ffill().iloc[-1]
        inside = moves.loc[moves.index > start]
        ratio = np.log(px.iloc[-1] / opened) / (inside.std(ddof=0) * np.sqrt(inside.notna().sum()))
        mid, spread = ratio.mean(), ratio.std(ddof=0)
        ratio = ratio.clip(mid - 3 * spread, mid + 3 * spread)
        z = ((ratio - ratio.mean()) / ratio.std(ddof=0)).clip(-3, 3)
        total, parts = total + z.fillna(0) * part, parts + z.notna() * part
    year = px.loc[px.index[px.index <= DAY - pd.DateOffset(years=1)][-1]:]
    high = year.max().where(year.notna().sum() >= 126)
    enough = px.notna().sum() >= 30
    return pd.DataFrame({"score": total / parts.replace(0, np.nan), "of_high": px.iloc[-1] / high,
                         "over_50": (px.iloc[-1] / px.ewm(span=50).mean().iloc[-1]).where(enough),
                         "over_200": (px.iloc[-1] / px.ewm(span=200).mean().iloc[-1]).where(enough)})


def choose(t: pd.DataFrame, held: list[str], industry: dict[str, str]) -> tuple[list[str], pd.Series]:
    """The 20 shares of January, and each passing share's place."""
    near = t["of_high"] >= 0.80
    passes = near & ((t["over_50"] > 1) | ((t["over_200"] > 1) & t.index.isin(held)))
    place = t.loc[passes & t["score"].notna(), "score"].rank(ascending=False, method="first").astype(int).sort_values()
    out: list[str] = []
    for s in [s for s in place.index if s in held and place[s] <= 90] + [s for s in place.index if s not in held]:
        if len(out) < 20 and sum(industry.get(x) == industry.get(s) for x in out) < 8:
            out.append(s)
    return out, place


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--prices", type=Path, required=True)
    ap.add_argument("--held", type=Path, required=True, help="the folder of january_2027.json and months_2026.csv")
    args = ap.parse_args()
    listed = pd.read_csv(ROOT / "data" / "indices" / "ind_nifty500list.csv")
    px = pd.read_parquet(args.prices)
    if isinstance(px.columns, pd.MultiIndex):
        px = px.xs("Close", axis=1, level=-1)
    px.index = pd.DatetimeIndex(px.index).normalize()
    px = px.loc["2024-09-30":, [s for s in listed["Symbol"] if s in px.columns]]
    held = pd.read_csv(args.held / "months_2026.csv").set_index("month").at["2026-12", "shares"].split()
    saved = json.loads((args.held / "january_2027.json").read_text(encoding="utf-8"))
    t = table(px)
    mine, place = choose(t, held, dict(zip(listed["Symbol"], listed["Industry"])))
    theirs = {s["symbol"]: s["place"] for s in saved["shares"]}
    print(f"{args.prices.name}: {px.shape[1]} of {len(listed)} shares, {len(place)} pass")
    print("the same 20 shares:", set(mine) == set(theirs), "| only here:", sorted(set(mine) - set(theirs)), "| only saved:", sorted(set(theirs) - set(mine)))
    print("places that differ (here, saved):", {s: (int(place[s]), theirs[s]) for s in theirs if s in place and place[s] != theirs[s]})
    print("next in line, not bought:", [f"{s} {place[s]}" for s in place.index if s not in mine][:5])
    near = t.loc[sorted(set(held) | set(mine))]
    print(near.assign(place=place).round(4).sort_values("of_high").to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
