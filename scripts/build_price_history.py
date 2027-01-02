#!/usr/bin/env python3
"""One adjusted price file and its traded value, 1 August 1997 to date (S342 A, S402; src/loaders/price_history.py reads it).

    python scripts/build_price_history.py --long data_cache/nse_long --early early      # writes into --long

--long holds the build of nse_long_prices.yml (nse_long_close/value.parquet, nse_long_report.json); --early the fixed files of
the years before 2010 (nse_before_2010_close/value.parquet, nse_index_rebuild/pre2010/publish_files.py).

**2008 and 2009 are in both.** The close is the long file's where it has one, and the early file's on a day only that has: a
day NSE did not deal in the share and BSE did. The two agree on every session both hold, or nothing is written (RATIO_TOL).
The money is the early file's to the end of 2009, NSE and BSE together, as a run from before 2010 has always read it; a share
only the long file holds keeps NSE's. So a floor in rupees reads both exchanges at the signal of 31 Dec 2009 and NSE from January.

**An early price is put on today's basis** by the ratio of the two files at the first session from it on that both hold, or at
the last one: what the long file has taken out since. A company with no session in common keeps the basis of 2009; the report names it.

Nothing is written when a company's ratio varies by over RATIO_TOL within the overlap (an action one file has and the other
has not), or when a price of the early file is not in the result.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.loaders import nse_early, nse_long  # noqa: E402
from src.loaders import price_history as ph  # noqa: E402

RATIO_TOL = 0.002
GAPS = Path(__file__).resolve().parents[1] / "nse_index_rebuild" / "pre2010" / "back_after_a_gap.csv"
# What the report of the long file says that the page reads; the rest stays in nse_long_report.json.
LONG_REPORT = ("built", "since", "until", "basis", "last_session", "symbols_priced")


def _day(frame: pd.DataFrame) -> pd.DataFrame:
    return frame.set_axis(pd.DatetimeIndex(frame.index).as_unit("ns").rename("date"), axis=0)


def scale(early: pd.DataFrame, long: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """(what each early price is multiplied by, the check of the two files over every session both hold)."""
    both = [c for c in early.columns if c in long.columns]
    ratio = long.loc[long.index < ph.OLD_TO, both].reindex(early.index) / early[both]
    drift = (ratio / ratio.bfill().iloc[0] - 1).abs()
    worst = drift.max()
    bad = worst[worst > RATIO_TOL]
    if len(bad):
        raise ValueError(f"{len(bad)} companies are not on one basis through 2008 and 2009, by up to: "
                         + ", ".join(f"{c} {v:.2%} on {drift[c].idxmax():%Y-%m-%d}" for c, v in bad.nlargest(12).items()))
    seen = ratio.notna()
    return ratio.bfill().ffill(), {
        "sessions": int(seen.any(axis=1).sum()), "companies": int(seen.any().sum()), "prices_compared": int(seen.to_numpy().sum()),
        "largest_difference": round(float(worst.max()), 6), "allowed": RATIO_TOL,
        "over_1_in_10000": {c: round(float(v), 6) for c, v in worst[worst > 1e-4].sort_values(ascending=False).items()}}


def back_after_a_gap(early: pd.DataFrame, long: pd.DataFrame, rows: pd.DataFrame) -> dict[str, float]:
    """{share NSE dealt in again years after the early file ends for it: what its early prices are multiplied by} (S342).

    The two files share no session, so the scale is the long file's own: its adjusted close on the first session back over
    `close_then`, NSE's close that day, times what happened inside the gap. A row is used only for the two days it names:
    a file that begins or ends elsewhere for the share has another gap, which nobody has looked into."""
    out = {}
    for r in rows.itertuples(index=False):
        if r.ticker in early.columns and r.ticker in long.columns:
            last, first = early[r.ticker].last_valid_index(), long[r.ticker].first_valid_index()
            if last == pd.Timestamp(r.last_early) and first == pd.Timestamp(r.first_long):
                out[r.ticker] = float(long.at[first, r.ticker]) / float(r.close_then) * float(r.factor_in_gap)
    return out


def later_tickers(names: list[str]) -> dict[str, str]:
    """{ticker of 2009: the last one its company has had since}, by NSE's symbol changes and ISINs and notes.json."""
    from src.loaders.nse_identity import auto_renames
    from src.loaders.nse_prices import DIR, landed_in

    notes = json.loads((DIR / "notes.json").read_text(encoding="utf-8"))
    step = {old: a["new_symbol"] if isinstance(a, dict) else str(a)
            for old, a in {**auto_renames(set(names)), **(notes.get("renames") or {})}.items()}
    return {n: landed_in(step, n) for n in names if n in step}


def close(early: pd.DataFrame, long: pd.DataFrame, later: dict[str, str] | None = None, gaps: pd.DataFrame | None = None) -> tuple[pd.DataFrame, dict[str, Any]]:
    """(closes 1997 to date on today's basis, what the report says). `later`: a ticker of 2009 -> its company's today."""
    early, long = _day(early), _day(long)
    if early.index[-1] >= ph.OLD_TO or long.index[0] < ph.SPLIT or long.index[0] > early.index[-1]:
        raise ValueError(f"the early file is {early.index[0]:%Y-%m-%d} to {early.index[-1]:%Y-%m-%d}, the long one from {long.index[0]:%Y-%m-%d}")
    by, check = scale(early, long)
    none = by.columns[by.isna().all()]
    over = {c: f for c, f in (back_after_a_gap(early, long, gaps) if gaps is not None else {}).items() if c in none}
    by = by.assign(**over)
    none = sorted(set(none) - set(over))
    old = (early * by.reindex(columns=early.columns).fillna(1.0)).astype("float32")
    ended = [c for c in early.columns if c not in long.columns]
    out = long.reindex(index=early.index.union(long.index), columns=[*long.columns, *ended]).astype("float32")
    grid, more = out.to_numpy(copy=True), old.reindex(index=out.index, columns=out.columns).to_numpy()
    take = np.isnan(grid) & ~np.isnan(more)
    grid[take] = more[take]
    out = pd.DataFrame(grid, index=out.index, columns=out.columns)
    lost = int((early.notna() & ~(out.reindex(index=early.index, columns=early.columns) > 0)).to_numpy().sum())
    if lost:
        raise ValueError(f"{lost} prices of the early file are not in the result")
    at = int(early.index.searchsorted(ph.SPLIT))
    own = early.loc[early.index >= ph.SPLIT, [c for c in early.columns if c in long.columns]]
    extra = (own.notna() & long.reindex(index=own.index, columns=own.columns).isna()).sum()
    twice = {c: t for c, t in (later or {}).items() if c in ended and t in long.columns}
    return out, {
        "sessions": len(out), "first_session": f"{out.index[0]:%Y-%m-%d}", "last_session": f"{out.index[-1]:%Y-%m-%d}",
        "sessions_before_the_split": at, "companies": out.shape[1], "prices": int(out.notna().to_numpy().sum()),
        "companies_in_both": len(by.columns), "companies_that_ended_before_2010": len(ended),
        "companies_only_in_the_long_file": out.shape[1] - early.shape[1],
        "no_session_to_scale_by": {c: {"last_early": f"{early[c].last_valid_index():%Y-%m-%d}", "first_long": f"{long[c].first_valid_index():%Y-%m-%d}"} for c in none},
        "scaled_across_a_gap": {c: round(f, 6) for c, f in over.items()},
        "days_of_2008_and_2009_only_the_early_file_has": {c: int(n) for c, n in extra[extra > 0].items()},
        # one company under its ticker of 2009 and under a later one: the first ends in 2009, the second runs from 2008
        "one_company_in_two_columns": twice,
        "the_two_files_in_2008_and_2009": check}


def value(early: pd.DataFrame, long: pd.DataFrame, like: pd.DataFrame) -> pd.DataFrame:
    """Traded value on every session of `like` (the closes) for its companies, and ALL to 2009."""
    early, long = _day(early), _day(long)
    out = long.reindex(index=like.index, columns=[*like.columns, nse_early.ALL]).astype("float32")
    part = early.reindex(index=like.index, columns=out.columns)
    return part.fillna(out).astype("float32")


def write(frame: pd.DataFrame, path: Path, early: list[str], ended: list[str], report: dict[str, Any]) -> None:
    """Two blocks, split at ph.SPLIT, with what a reader must know in the footer."""
    table = pa.Table.from_pandas(frame)
    meta = {"early": early, "ended": ended, "report": report}
    table = table.replace_schema_metadata({**(table.schema.metadata or {}), ph.META: json.dumps(meta, separators=(",", ":")).encode()})
    at = int(frame.index.searchsorted(ph.SPLIT))
    with pq.ParquetWriter(path, table.schema, compression="zstd") as out:
        for a, b in ((0, at), (at, len(frame))):
            out.write_table(table.slice(a, b - a), row_group_size=max(b - a, 1))


def build(long_close: pd.DataFrame, long_value: pd.DataFrame, long_report: dict[str, Any], early: Path, out: Path) -> dict[str, Any]:
    """Write both files and the report; on any fault none of them is left behind."""
    paths = [out / f for f in (ph.CLOSE_FILE, ph.VALUE_FILE, ph.REPORT_FILE)]
    for p in paths:
        p.unlink(missing_ok=True)
    e = pd.read_parquet(early / ph.EARLY_CLOSE)
    frame, facts = close(e, long_close, later_tickers([str(c) for c in e.columns if c not in long_close.columns]), pd.read_csv(GAPS))
    money = value(pd.read_parquet(early / ph.EARLY_VALUE), long_value, frame)
    names, ended = list(map(str, e.columns)), [str(c) for c in frame.columns if c not in long_close.columns]
    # The close and value files of one build share it; the page never puts the blocks of two builds together.
    revision = hashlib.sha256(np.ascontiguousarray(frame.to_numpy())).hexdigest()[:16]
    report = {**{k: long_report.get(k) for k in LONG_REPORT}, "revision": revision, "history": facts}
    try:
        write(frame, paths[0], names, ended, report)
        write(money, paths[1], [*names, nse_early.ALL], ended, report)
        paths[2].write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    except BaseException:
        for p in paths:
            p.unlink(missing_ok=True)
        raise
    return report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--long", type=Path, required=True)
    ap.add_argument("--early", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=None, help="default: --long")
    a = ap.parse_args(argv)
    try:
        out = a.out or a.long
        out.mkdir(parents=True, exist_ok=True)
        report = build(pd.read_parquet(a.long / nse_long.CLOSE_FILE), pd.read_parquet(a.long / nse_long.VALUE_FILE),
                       json.loads((a.long / nse_long.REPORT_FILE).read_text(encoding="utf-8")), a.early, out)
    except (OSError, ValueError, KeyError) as exc:
        print(f"::error::the one price file was not built: {type(exc).__name__}: {exc}")
        return 1
    print(json.dumps(report, indent=1))
    print({f: round((out / f).stat().st_size / 1e6, 1) for f in (ph.CLOSE_FILE, ph.VALUE_FILE)}, "MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
