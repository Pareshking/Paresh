"""NSE's index levels with dividends (its total return index, "TRI"), for the Backtest (S331, owner 27 Dec 2026:
"add the index with dividends") and for the style indices of the Indices page (S461).

    python scripts/sync_index_total_return.py          # the days since each file's last, daily in nse_reference_sync.yml
    python scripts/sync_index_total_return.py --seed   # every day from 1 Jun 1999
    python scripts/sync_index_total_return.py --seed --styles   # the style indices alone, each from its first public day

Writes data/reference/nse/index_total_return.csv: date, then one column per index of the Backtest's universes; and
index_total_return_styles.csv: one column per style index that has been public for nearly five years, which is what the
Indices page sets against the Nifty 500. A style index that reaches that age is asked for from its first public day on
the next run. Read by src/loaders/index_total_return.py. A day already held is never rewritten: a different figure for
it stops the run (of the styles: leaves that index as it was), and so does a day on which the level moves more than 1%
apart from the price index in data/benchmarks.csv (of the styles: in the app's copy of the index closes).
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
from src.core.http_headers import NIFTY_INDICES_API, browser  # noqa: E402
from src.loaders.index_total_return import FILE, INDICES, STYLES_FILE, read, read_styles  # noqa: E402

SITE = "https://www.niftyindices.com"
PAGE = SITE + "/reports/historical-data"
FIRST = pd.Timestamp("1999-06-01")
OVERLAP = 10          # days asked for again, to see that NSE still says what we hold
APART = .01
PRICE = {"nifty_500": "nifty500", "nifty_50": "nifty50"}
PAUSE = 2             # seconds between two questions
YEARS = 4.9           # a style index is asked for from this age: the page shows it from five years on (index_counts.clever)
ENDED = 31            # days without a close after which NSE no longer makes an index
REFUSALS = 3          # of the styles, after which the rest wait for the next night
# Days on which the price index in NSE's daily files left its path and came back to it, the level with dividends right: NSE Indices' own history of
# the price index has the Equal Weight at 10625.06 and 10619.50 on 29 May and 1 June 2015 (daily files: 10485.21 and 10477.77), and the Low
# Volatility 30 3.9 to 4.2% higher from 6 October 2016 to 3 May 2017 (read 2 Jan 2027).
PRICE_WRONG = {"nifty100_equal_weight": ("2015-05-29", "2015-06-02"), "nifty100_low_volatility_30": ("2016-10-06", "2017-05-04")}


def parse(rows: list[dict]) -> pd.Series:
    s = pd.Series({pd.to_datetime(r["Date"], format="%d %b %Y"): float(str(r["TotalReturnsIndex"]).replace(",", "")) for r in rows},
                  dtype=float)
    return s[s > 0].sort_index()


def site() -> requests.Session:
    web = requests.Session()
    web.get(PAGE, headers=browser(accept="text/html"), timeout=40).raise_for_status()     # its cookies
    return web


def ask(web: requests.Session, name: str, start: pd.Timestamp, end: pd.Timestamp) -> pd.Series:
    what = {"name": name, "startDate": f"{start:%d-%b-%Y}", "endDate": f"{end:%d-%b-%Y}", "indexName": name}
    time.sleep(PAUSE)
    r = web.post(SITE + "/BackPage/getTotalReturnIndexString", headers=NIFTY_INDICES_API, timeout=90,
                 data=json.dumps({"cinfo": json.dumps(what).replace('"', "'")}))
    r.raise_for_status()
    return parse(r.json())


def fetch(web: requests.Session, start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    return pd.DataFrame({key: ask(web, name, start, end) for key, name in INDICES.items()}).rename_axis("date")


def merged(held: pd.DataFrame, new: pd.DataFrame) -> pd.DataFrame:
    """`held` with the days it lacks; raises when NSE now says otherwise for a day held."""
    both = held.index.intersection(new.index)
    apart = (new.loc[both, held.columns] / held.loc[both] - 1).abs() > 1e-6 if len(held) else pd.DataFrame()
    if apart.to_numpy().any():
        raise ValueError(f"NSE's figure changed for days already held: {[f'{d:%Y-%m-%d}' for d in apart.index[apart.any(axis=1)]]}")
    add = new.loc[new.index.difference(held.index)]
    return add if held.empty else pd.concat([held, add]).sort_index()


def check(levels: pd.DataFrame, price: pd.DataFrame, which: dict[str, str] = PRICE) -> None:
    """The level with dividends moves with the price index, day by day, and gains on it over the whole."""
    for key, col in which.items():
        two = pd.concat([levels[key], price[col]], axis=1, join="inner", keys=["with", "price"]).dropna()
        moves = two.pct_change().dropna()
        bad = moves[((moves["with"] - moves["price"]).abs() > APART) & ~moves.index.isin(pd.to_datetime(list(PRICE_WRONG.get(key, ()))))]
        if len(bad):
            raise ValueError(f"{key}: more than {APART:.0%} apart from the price index on {[f'{d:%Y-%m-%d}' for d in bad.index]}")
        if len(two) > 250 and not two["with"].iloc[-1] / two["with"].iloc[0] > two["price"].iloc[-1] / two["price"].iloc[0]:
            raise ValueError(f"{key}: no gain over the price index, so not a level with dividends")


# ── the style indices of the Indices page ─────────────────────────────────────

def styles_wanted(close: pd.DataFrame, names: dict[str, str], groups: dict[str, str]) -> dict[str, pd.Timestamp]:
    """The style indices the page sets against the Nifty 500, and the first public day of each: those older than the file of closes have none."""
    day, out = close.index[-1], {}
    for k in close.columns:
        s = close[k].dropna()
        if groups.get(k) == "Strategy" and k in names and len(s) and s.index[0] > close.index[0] \
                and (day - s.index[0]).days / 365.25 >= YEARS and s.index[-1] >= day - pd.Timedelta(days=ENDED):
            out[k] = s.index[0]
    return out


def grown(held: pd.Series, new: pd.Series) -> pd.Series:
    """One index's `held` days and those it lacks, to the paisa NSE gives; raises when NSE now says otherwise for a day held."""
    out = merged(held.dropna().to_frame("x"), new.to_frame("x"))
    return out["x"].round(2)


def styles(web: requests.Session, held: pd.DataFrame, close: pd.DataFrame, names: dict[str, str], groups: dict[str, str]) -> tuple[pd.DataFrame, list[str]]:
    """(the file's new content, what went wrong): one index that is refused or changed keeps what is held of it, and the others go on."""
    out, wrong, refused, today = {k: held[k].dropna() for k in held}, [], 0, pd.Timestamp.today().normalize()
    for k, first in styles_wanted(close, names, groups).items():
        mine = out.get(k, pd.Series(dtype=float))
        start = first if mine.empty else mine.index[-1] - pd.Timedelta(days=OVERLAP)
        try:
            new = ask(web, names[k].upper(), start, today)
            more = grown(mine, new[first:])
            if more.empty or more.index[0] != first:
                raise ValueError("no level for its first public day")
            check(more.to_frame(k), close[[k]], {k: k})
            out[k] = more
        except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
            wrong.append(f"{k}: {exc}")
            refused += isinstance(exc, requests.RequestException)
            if refused >= REFUSALS:
                wrong.append("the rest was not asked for")
                break
    return pd.DataFrame(out).sort_index().rename_axis("date"), wrong


def write(levels: pd.DataFrame, path: Path) -> None:
    levels.to_csv(path, date_format="%Y-%m-%d", float_format="%.2f", lineterminator="\n")


def universes(web: requests.Session, seed: bool) -> None:
    held = pd.DataFrame(columns=list(INDICES), dtype=float) if seed else read()
    if held.empty and not seed:
        raise SystemExit("no file to add to: run with --seed")
    start = FIRST if seed else held.index[-1] - pd.Timedelta(days=OVERLAP)
    out = merged(held, fetch(web, start, pd.Timestamp.today().normalize()))
    check(out, pd.read_csv(ROOT / "data" / "benchmarks.csv", parse_dates=["date"]).set_index("date"))
    write(out, FILE)
    print(f"{len(out) - len(held)} days added, {len(out)} held, to {out.index[-1]:%Y-%m-%d}")


def style_indices(web: requests.Session, seed: bool) -> int:
    from src.engine.indices_page import frames
    from src.loaders import nse_indices
    held = pd.DataFrame(dtype=float) if seed else read_styles()
    if held.empty and not seed and STYLES_FILE.exists():
        raise SystemExit(f"{STYLES_FILE.name} could not be read: it is not written over")
    ix = frames(nse_indices.read_compact(), nse_indices.groups())
    out, wrong = styles(web, held, ix.close, ix.names, ix.groups)
    for w in wrong:
        print(f"::warning::index with dividends, {w}")
    if len(out):
        write(out, STYLES_FILE)
        print(f"styles: {len(out.columns)} indices, {len(out)} days, to {out.index[-1]:%Y-%m-%d}")
    return 1 if wrong else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", action="store_true")
    ap.add_argument("--styles", action="store_true", help="the style indices alone")
    a = ap.parse_args(argv)
    web, failed = site(), 0
    if not a.styles:
        try:
            universes(web, a.seed)
        except (requests.RequestException, ValueError) as exc:          # the styles are another file: one fault does not hold back both
            print(f"::warning::index with dividends: {exc}")
            failed = 1
    return style_indices(web, a.seed) or failed


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
