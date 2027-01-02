#!/usr/bin/env python3
"""Each share's price limits and the closes at one, written every night for the new pages (S389).

    python scripts/build_price_limits.py --pack data_cache/nse_long/nse_raw_pack.parquet     # the nightly run
    python scripts/build_price_limits.py --pack ... --no-fetch                                # prices alone, asks the exchange for nothing

Runs in nse_long_prices.yml after the long file: that job holds NSE's raw daily rows since 2008 (the pack), so the history costs no download. The
first run writes data/at_limit_history.parquet from them (April 2016 to that day, once); every run then adds the newer sessions to data/at_limit.csv
and writes data/price_limits.json anew; a company whose number of shares changed gets a row in data/share_changes.csv. For a session it asks the
exchange for two files of the evening before (its list of securities, 1.3 MB, and its list of limits, 0.2 MB). Where one is refused or is not there,
the session is worked out from prices and asked for again on the next nights (RETRY), and a warning says so. What the evening did not give stays in
price_limits.json under the day of the list it is from (`limits_of`, `numbers_of`); `as_of` is the day of the prices alone (S430). Once a week it
counts anew what became of stuck shares (src/engine/limit_study.py). 17 s without the downloads (31 December 2026).

Read by: src/loaders/price_limits.py (Dashboard, Market, Screener, Stock, Portfolio, Actions, Watchlist, Data, Guide).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.core import nse_web  # noqa: E402
from src.core.http_headers import NSE as HEADERS  # noqa: E402
from src.loaders import price_limits as pl  # noqa: E402

RANGES = "https://nsearchives.nseindia.com/content/cm/NSE_CM_security_{:%d%m%Y}.csv.gz"
BANDS = "https://nsearchives.nseindia.com/content/equities/sec_list_{:%d%m%Y}.csv"
WAIT_S = 1.5
STUDY_DAYS = 6
RETRY = 5                 # sessions back that a worked-out day is asked for again
LEAST_SHARES = 1500       # a list of limits with fewer shares is a broken file (2,900 on 30 December 2026)


class Refused(RuntimeError):
    """The exchange refuses this machine: nothing more is asked for in this run."""


def fetch(url: str, get=requests.get) -> bytes | None:
    """The file, or None when there is none for that day. Raises Refused on 401, 403 and 429."""
    r = nse_web.archive_get(url, get, nse_web.not_a_page, headers=HEADERS, timeout=60)
    time.sleep(WAIT_S if get is requests.get else 0)
    if r.status_code in nse_web.REFUSED:
        raise Refused(f"HTTP {r.status_code}: {url}")
    return r.content if r.status_code == 200 and nse_web.not_a_page(r.content) else None


class Evening:
    """The exchange's two files of an evening, each asked for once in a run."""

    def __init__(self, ask=fetch):
        self.ask, self.held, self.closed = ask, {}, False

    def _one(self, url: str, day, read, least: int):
        key = (url, day)
        if key not in self.held:
            self.held[key] = None
            if not self.closed:
                try:
                    body = self.ask(url.format(day))
                    if body is None:
                        print(f"::warning::price limits: {url.format(day).rsplit('/', 1)[-1]} is not there; what is held of it stays, under its own day")
                    got = None if body is None else read(body)
                    if got is not None and len(got) < least:
                        raise ValueError(f"only {len(got)} shares")
                    self.held[key] = got
                except Refused as exc:
                    self.closed = True
                    print(f"::warning::price limits: {exc}; the rest of this run is worked out from prices")
                except (requests.RequestException, ValueError, OSError, EOFError) as exc:
                    print(f"::warning::price limits: {url.format(day).rsplit('/', 1)[-1]} could not be read ({type(exc).__name__}: {exc})")
        return self.held[key]

    def ranges(self, day):
        return self._one(RANGES, day, pl.read_ranges, LEAST_SHARES)

    def bands(self, day):
        return self._one(BANDS, day, pl.read_bands, LEAST_SHARES)


def read_pack(path: Path, since=pl.SINCE) -> pd.DataFrame:
    raw = pd.read_parquet(path, columns=["date", "series", "symbol", "close", "prev_close", "high", "low", "volume"],
                          filters=[("date", ">=", pd.Timestamp(since)), ("series", "in", list(pl.SERIES))])
    raw["date"] = pd.to_datetime(raw["date"]).astype("datetime64[ns]")
    for c in ("symbol", "series"):
        raw[c] = raw[c].astype(str)
    return raw.drop_duplicates(["date", "symbol", "series"], keep="last")


def add(raw: pd.DataFrame, have: pd.DataFrame, last_frozen: pd.Timestamp, days: pd.DatetimeIndex, evening: Evening | None) -> pd.DataFrame:
    """The closes at a limit after `last_frozen`: `have`, the sessions it lacks, and its newest worked-out ones asked for again."""
    new = days[days > last_frozen]
    done = set(have["date"])
    again = {d for d in new[-RETRY:] if d in done and (have.loc[have["date"] == d, "by"] == "c").any()} if evening else set()
    out = [have[~have["date"].isin(again)]]
    for d in new:
        if d in done and d not in again:
            continue
        rows, before = raw[raw["date"] == d], days[days < d]
        ranges = evening.ranges(before[-1]) if evening and len(before) else None
        bands = evening.bands(before[-1]) if evening and len(before) else None
        exact = ranges is not None and bands is not None
        out.append(pl.at_limit(rows, ranges, bands) if exact else pl.worked_out(rows))
        print(f"{d:%Y-%m-%d}: {len(out[-1])} closed at a limit, {int(out[-1]['all_day'].sum())} with one price all day "
              f"({'the limits of the exchange' if exact else 'worked out from prices'})")
    out = [x for x in out if len(x)]
    return pd.concat(out, ignore_index=True).sort_values(["date", "symbol", "series"], kind="stable") if out else have


def build_state(raw: pd.DataFrame, day: pd.Timestamp, evening: Evening | None, old: dict) -> dict:
    """One line a share that traded in the last month: [series, limit in % for the next session, number of shares, delivery only since]. What
    the exchange did not give stays as it was; a share it has no fixed limit for has none."""
    bands = evening.bands(day) if evening else None
    ranges = evening.ranges(day) if evening else None
    b = {} if bands is None else {(x.symbol, x.series): x.band for x in bands.itertuples()}
    n = {} if ranges is None else {(x.symbol, x.series): x.shares for x in ranges.itertuples()}
    out = {}
    recent = raw[raw["date"] > day - pd.Timedelta(days=31)]
    since = pl.delivery_since(raw[raw["symbol"].isin(set(recent["symbol"]))])
    for s in sorted(since):
        series, start = since[s]
        was = old.get(s, {})
        band = b.get((s, series)) if bands is not None else was.get("band")
        shares = n.get((s, series), was.get("shares"))
        out[s] = [series, None if band is None or pd.isna(band) else int(band), None if shares is None or pd.isna(shares) else int(shares),
                  None if start is None else f"{start:%Y-%m-%d}"]
    return out


def write_state(path: Path, day: pd.Timestamp, shares: dict, limits_of: pd.Timestamp | None, numbers_of: pd.Timestamp | None) -> None:
    """`day`: the session of the prices, which tell each share's series. The limits and the numbers of shares come in lists of their own, and either can
    be missing for an evening: each has the day of the list it is from, null where that is not known."""
    lines = ",\n".join(f"{json.dumps(s)}: {json.dumps(v)}" for s, v in shares.items())      # one line a share: a night changes a few
    of = ",\n".join(f'"{k}": {"null" if d is None else json.dumps(f"{d:%Y-%m-%d}")}' for k, d in (("as_of", day), ("limits_of", limits_of), ("numbers_of", numbers_of)))
    path.write_text(f'{{{of},\n"shares": {{\n{lines}\n}}}}\n', encoding="utf-8")


def note_changes(path: Path, day: pd.Timestamp, shares: dict, was: dict, companies: set[str]) -> int:
    """data/share_changes.csv: a row for each company whose number of shares is not the last one held. `was`: the state of the evening before, for
    the day the old number was last seen."""
    from src.loaders import share_counts
    have = pd.read_csv(path, keep_default_na=False) if path.exists() else pd.DataFrame(columns=share_counts.COLUMNS)
    held = share_counts.rows(changes=path).groupby("symbol")["shares"].last()
    now = {s: v[2] for s, v in shares.items() if v[0] in pl.MAIN and v[2] and s in companies}
    new = {s: n for s, n in now.items() if s not in held.index or abs(n - held[s]) >= 1}
    # The exchange enters its new numbers in one go at a month's end (29 to 30 December 2026: a fifth of all companies). More than half, or most of
    # them doubled or halved at once, is another unit or a shifted column.
    ratio = pd.Series({s: n / held[s] for s, n in new.items() if held.get(s)}, dtype=float).median()
    if len(have) and (len(new) > len(now) / 2 or len(new) > 20 and not .5 < ratio < 2):
        print(f"::warning::numbers of shares: {len(new)} of {len(now)} changed at once; none is written")
        return 0
    seen = f"{was.get('numbers_of') or was['as_of']:%Y-%m-%d}" if was else ""
    last = {s: v.get("shares") for s, v in was.get("shares", {}).items()}
    rows = pd.DataFrame([(f"{day:%Y-%m-%d}", s, n, seen if last.get(s) and s in held.index and abs(last[s] - held[s]) < 1 else "") for s, n in sorted(new.items())],
                        columns=share_counts.COLUMNS)
    out = pd.concat([x for x in (have, rows) if len(x)] or [rows], ignore_index=True)
    out.to_csv(path, index=False, lineterminator="\n")
    return len(rows)


def without_copies(history: Path, recent: Path, every: pd.DatetimeIndex, days: pd.DatetimeIndex) -> int:
    """Takes the closes of holidays out of the two files: the days the raw daily file holds (`every`) as a copy of the day before (not in `days`). They were
    written before 2 January 2027, when 58 such days passed for sessions. A day the raw file does not hold at all stays as it is. Returns how many rows went."""
    gone, copies = 0, every.difference(days)
    for path, read, write in ((history, pd.read_parquet, lambda d: d.to_parquet(history, index=False, compression="zstd")),
                              (recent, lambda p: pd.read_csv(p, keep_default_na=False), lambda d: d.to_csv(recent, index=False, lineterminator="\n"))):
        if path.exists():
            e = read(path)
            bad = pd.to_datetime(e["date"]).isin(copies).to_numpy()
            if bad.any():
                write(e[~bad].reset_index(drop=True))
                gone += int(bad.sum())
    if gone:
        print(f"closes at a limit on holidays taken out: {gone}")
    return gone


def study(path: Path, raw: pd.DataFrame, events: pd.DataFrame, long: Path | None, day: pd.Timestamp, again: bool = False) -> None:
    """data/at_limit_study.json, once a week: ten years of cases hardly move in a day. `again`: at once, as the closes it counts were mended."""
    from src.engine import limit_study
    from src.loaders import nse_identity
    try:
        if not again and (day - pd.Timestamp(json.loads(path.read_text(encoding="utf-8"))["to"])).days < STUDY_DAYS:
            return
    except (OSError, ValueError, KeyError):
        pass
    closes = pd.read_parquet(long) if long is not None and long.exists() else None
    found = limit_study.count(raw, events, nse_identity.symbol_changes(), closes)
    if found["one_price_days"] < 1000:
        raise ValueError("fewer than 1,000 cases since 2016: the history is not whole")
    path.write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print(f"study written: free the next day {found['one_price']} of 100 after one price all day, {found['moved']} when it still moved")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pack", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=ROOT / "data")
    ap.add_argument("--long", type=Path, help="the long file's adjusted closes, for what a stuck share did in the year after")
    ap.add_argument("--no-fetch", action="store_true")
    a = ap.parse_args(argv)
    history, recent, now = a.out / pl.HISTORY.name, a.out / pl.RECENT.name, a.out / pl.STATE.name
    raw = read_pack(a.pack)
    days = pl.sessions(raw)
    if not len(days):
        print("::error::price limits: the raw daily file holds no session")
        return 1
    mended = without_copies(history, recent, pd.DatetimeIndex(raw["date"].unique()), days)
    raw, evening = raw[raw["date"].isin(days)], None if a.no_fetch else Evening()
    if not history.exists():
        e = pl.worked_out(raw)
        e.astype({"symbol": "category", "series": "category", "side": "category", "by": "category"}).to_parquet(history, index=False, compression="zstd")
        print(f"history written: {len(e)} closes at a limit, {days[0]:%d %b %Y} to {days[-1]:%d %b %Y}, {history.stat().st_size / 1e6:.2f} MB")
    frozen = pd.to_datetime(pd.read_parquet(history, columns=["date"])["date"]).max()
    have = pl.tidy(pd.read_csv(recent, keep_default_na=False)) if recent.exists() else pd.DataFrame(columns=pl.COLUMNS)
    e = add(raw, have, frozen, days, evening)
    e.assign(date=pd.to_datetime(e["date"]).dt.strftime("%Y-%m-%d")).to_csv(recent, index=False, lineterminator="\n")
    old = pl.state(now) if now.exists() else {}
    if old and old["as_of"] > days[-1]:
        print(f"::warning::price limits: the raw daily file ends {days[-1]:%d %b}, before what is held ({old['as_of']:%d %b}); the state is left as it is")
        return 0
    shares = build_state(raw, days[-1], evening, old.get("shares", {}))
    if evening and evening.ranges(days[-1]) is not None:
        eq = pd.read_csv(ROOT / "data" / "reference" / "nse" / "equity_l.csv", usecols=["SYMBOL"])
        print(f"numbers of shares: {note_changes(a.out / 'share_changes.csv', days[-1], shares, old, set(eq['SYMBOL'].str.strip()))} changed")
    limits_of = days[-1] if evening and evening.bands(days[-1]) is not None else old.get("limits_of")
    numbers_of = days[-1] if evening and evening.ranges(days[-1]) is not None else old.get("numbers_of")
    write_state(now, days[-1], shares, limits_of, numbers_of)
    study(a.out / pl.STUDY.name, raw, pl.events(recent=recent, history=history), a.long, days[-1], again=bool(mended))
    print(f"PRICE_LIMITS last={days[-1]:%Y-%m-%d} recent={len(e)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
