"""One long price file of every Nifty 500 member, August 1997 to 2009, split- and bonus-adjusted (S331). Research only.

    python nse_index_rebuild/pre2010/fetch_prices.py --out data_cache/nse_1994_2009    # NSE's files, about ten minutes
    python nse_index_rebuild/pre2010/build_prices.py data_cache/nse_1994_2009 BSE          # writes data_cache/nse_long_1997_2009.parquet
    python nse_index_rebuild/pre2010/build_prices.py data_cache/nse_early_raw.parquet BSE  # the same from the saved rows (publish_files.py)

BSE is bse_history.parquet, BSE's daily table for these companies (R2 `reference/bse_history`): its close stands on a day NSE did not
deal in the share, marked `exchange` BSE, by the rules of bse_days.py. `bse_value` is the money BSE traded that day; `value` is NSE's.

One row per company and session. `company` is the last ticker of its chain (names.csv), `symbol` the one it traded under that day.
Prices: as NSE printed them, and `adj_close` with every action of actions.csv taken out of the days before it, by the rules of
src/loaders/nse_adjusted.py (a dividend counts from 10% of the price, a demerger at its own fall).

**The line with more shares traded is used, not EQ first (F77):** until early 2002 a share could trade in EQ and BE at different
prices, and EQ often printed a few shares at a stale one.

**A stray print is left out:** a session of up to 2,000 shares closing at under half or over twice the prices on both sides of it (F85). **Open, high and low are blank**
where NSE printed 0: no trade in the normal market that day, only a close from other trades (Amtek Auto, Feb 2002 to Jul 2003).

**`gap_days` is the days since the company's session before.** A share NSE did not deal in for months, or years (Hindustan Zinc: 1,331 days), has
no return a ranking may use across that gap; a holder did earn it, so the series is not cut.

**`market_share` is the share's part of all of NSE's turnover that day, in millionths.** A filter on traded value is the backtest's choice, off unless asked for (user, 26 Dec
2026), and a rupee amount does not carry across eras: NSE traded Rs 2,662 crore a day in 2001 and Rs 1,22,724 crore in 2026.

**`industry` and `sector`** are NSE's own at the time where a notice names them (industry.csv, `basis`); the first label also serves the days before it.

The run ends with what is still a move of a fifth or more in a day and is not in falls_to_explain.csv: read that list before a backtest.
"""
from __future__ import annotations

import csv
import re
import sys
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bse_days  # noqa: E402

TICKER_CHANGES = HERE.parents[1] / "data" / "reference" / "nse" / "symbolchange.csv"  # NSE's own table
START, END = "1997-08-01", "2009-12-31"
SERIES = {"EQ", "AE", "BE", "BZ"}  # AE: the dematerialised line to June 2001
COLUMNS = {"SYMBOL": "symbol", "SERIES": "series", "OPEN": "open", "HIGH": "high", "LOW": "low", "CLOSE": "close",
           "TOTTRDQTY": "volume", "TOTTRDVAL": "value"}


def chains(names: Path = HERE / "names.csv", changes: Path = TICKER_CHANGES) -> dict[str, str]:
    """{NSE ticker: its company's key}. Tickers named together, or through a shared one, are one company.

    A company that changed its ticker after leaving the index is followed through NSE's own table: a holder kept the share.
    """
    key: dict[str, str] = {}
    with open(names, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            tickers = r["nse_tickers"].split()
            if not tickers:
                continue
            old = {key[t] for t in tickers if t in key}
            new = r["ticker_in_2010_list"] or tickers[-1]
            key.update({t: new for t, k in key.items() if k in old})
            key.update(dict.fromkeys(tickers, new))
    c = pd.read_csv(changes, encoding="latin1", skipinitialspace=True).iloc[:, 1:4].set_axis(["old", "new", "date"], axis=1)
    c["date"] = pd.to_datetime(c["date"], format="%d-%b-%Y", errors="coerce")
    c = c[c["date"].between(START, "2010-01-31")].sort_values("date")
    for _ in range(3):  # a second change can name a ticker the first one added
        for old, new in zip(c["old"].str.strip(), c["new"].str.strip()):
            if (old in key) != (new in key):  # both known: two companies of the table, or already joined
                key[new if old in key else old] = key.get(old) or key[new]
    return key


def read_day(path: Path, every: bool = False) -> pd.DataFrame:
    """One session's rows, renamed: the equity lines, or with `every` each line NSE printed."""
    with zipfile.ZipFile(path) as z:
        name = z.namelist()[0]
        if not z.getinfo(name).file_size:
            return pd.DataFrame(columns=[*COLUMNS.values(), "date"])
        with z.open(name) as f:
            d = pd.read_csv(f, usecols=list(COLUMNS), skipinitialspace=True)
    d = d.rename(columns=COLUMNS)
    d["symbol"], d["series"] = d["symbol"].astype(str).str.strip(), d["series"].astype(str).str.strip()
    return (d if every else d[d["series"].isin(SERIES)]).assign(date=pd.Timestamp(path.stem))


def stray_prints(rows: pd.DataFrame, times: float = 2.0, thin: int = 2000) -> pd.Series:
    """Sessions of up to 2,000 shares whose close is under half, or over twice, the middle close of the five sessions before AND of the five after.

    One trade at a mistyped price: Alpine Industries closed at Rs 0.10 on 1998-06-22 on 100 shares, between closes of Rs 5 and Rs 2.75.
    """
    by = rows.groupby("company")["close"]
    before = pd.concat([by.shift(i) for i in range(1, 6)], axis=1).median(axis=1)
    after = pd.concat([by.shift(-i) for i in range(1, 6)], axis=1).median(axis=1)
    c = rows["close"]
    far = ((c * times < before) & (c * times < after)) | ((c > times * before) & (c > times * after))
    return far & (rows["volume"] <= thin)


# SEBI moved shares to rolling settlement in stages, on 2 Jul and 31 Dec 2001. Between them 385 of these companies traded in two lines on
# NSE, EQ and BE, and BE was the busier on 80% of the days (NSE, "Legend of series": each changed its meaning on 2 Jul 2001).
TWO_LINES = (pd.Timestamp("2001-07-02"), pd.Timestamp("2001-12-28"))


def busiest_line(rows: pd.DataFrame, key: dict[str, str]) -> pd.DataFrame:
    """One row per company and session: of its lines that day, the one with the most shares traded; BE when it traded in TWO_LINES.

    Taking the busier each day changed lines 9,302 times in those six months, and the two differ by over 5% on one day in seven.
    BE first changes 2,986 times and is nearer to BSE's close: 1.49% off in the middle against 1.53%, over 5% off on 16.7% of days
    against 17.2%. EQ first is further (1.83%). Chosen on that, not on a backtest (S342)."""
    rows = rows.assign(company=rows["symbol"].map(key)).dropna(subset=["company"])
    rows = rows[rows["close"] > 0]
    rows = rows.assign(_main=rows["date"].between(*TWO_LINES) & rows["series"].eq("BE")).sort_values(["company", "date", "_main", "volume"], kind="stable")
    rows = rows.drop(columns="_main")
    rows = rows.drop_duplicates(["company", "date"], keep="last").reset_index(drop=True)
    printed = rows.columns.intersection(["open", "high", "low"])
    rows[printed] = rows[printed].where(rows[printed] > 0)
    rows = rows[~stray_prints(rows)].reset_index(drop=True)
    return rows.assign(gap_days=rows.groupby("company")["date"].diff().dt.days)


def locked_moves(s: pd.Series, day: pd.Timestamp) -> list[tuple[pd.Timestamp, float]]:
    """[(session, its move)] for two or more sessions in a row falling at one daily limit straight after a demerger's `day`.

    Falls only: against what a holder of both shares had, taking them out is nearer in 11 of 13 runs down and 3 of 10 runs up
    (../locked_demergers.csv; user, 26 Dec 2026: "Yes"). The limit price is rounded to a tick; the 0.0015 is for dear shares.
    """
    after, run = s[s.index >= day].dropna(), []
    for prev, now, when in zip(after.iloc[:-1], after.iloc[1:], after.index[1:]):
        if prev < 2 or not any(abs(now - prev * (1 - lim)) <= max(0.06, 0.0015 * prev) for lim in (0.05, 0.10, 0.20)):
            break
        run.append((when, float(now / prev)))
    return run if len(run) >= 2 else []


def adjust(prices: pd.DataFrame, actions: pd.DataFrame, key: dict[str, str]) -> pd.DataFrame:
    """adj_close: each action's factor on every session before it."""
    prices = prices.assign(factor=1.0)
    for a in actions.itertuples():
        mine = prices["company"] == key[a.ticker]
        prices.loc[mine & (prices["date"] < a.date), "factor"] *= a.factor
        if "demerger" in str(getattr(a, "action", "")).lower():      # then locked at its daily limit: no price found yet (locked_moves)
            own = prices.loc[mine].set_index("date")["close"]
            for when, move in locked_moves(own, a.date):
                prices.loc[mine & (prices["date"] < when), "factor"] *= move
    return prices.assign(adj_close=prices["close"] * prices["factor"])


MORE_OR_FEWER = re.compile(r"bonus|split|\bspl\b|consolidation|capital reduc", re.I)      # the holder's shares changed in number
SOMETHING_ELSE = re.compile(r"dividend|rights|demerger|debenture|dvr|non-voting|site's long file", re.I)     # and the price moved for more


def share_factors(prices: pd.DataFrame, actions: pd.DataFrame, key: dict[str, str], named: Path = HERE / "share_factors.csv") -> pd.Series:
    """The part of `factor` that is splits, bonuses and consolidations: volume is divided by it (S338, src/loaders/nse_ohlcv.py).

    An action whose words are only one of those counts whole; a dividend, rights issue or demerger counts nothing. One that is both, one
    whose words do not say, and one after which the count of shares shows more happened, is read from share_factors.csv, and the build stops when it is missing there.
    """
    own = {(r.date, key[r.ticker]): r.share_factor for r in pd.read_csv(named, parse_dates=["date"]).itertuples()}
    out = pd.Series(1.0, index=prices.index)
    for a in actions.itertuples():
        event, words = (a.date, key[a.ticker]), str(a.action)
        ratio = own.pop(event, None)
        if ratio is None:
            ratio = a.factor if MORE_OR_FEWER.search(words) else 1.0
            if SOMETHING_ELSE.search(words) and (ratio != 1.0 or "long file" in words):
                raise ValueError(f"{a.date:%Y-%m-%d} {a.ticker}: '{words}' needs its own row in {named.name}")
        if ratio != 1.0:
            out[(prices["company"] == event[1]) & (prices["date"] < a.date)] *= ratio
    if own:
        raise ValueError(f"{named.name} names actions actions.csv does not have: {sorted(own)}")
    return out


def add_industry(prices: pd.DataFrame, labels: pd.DataFrame, names: pd.DataFrame, key: dict[str, str]) -> pd.DataFrame:
    """industry and sector: the company's latest label on or before the day, else its first."""
    company = {n: key[t.split()[0]] for n, t in zip(names["name"], names["nse_tickers"]) if t}
    lab = labels.assign(company=labels["name"].map(company), date=pd.to_datetime(labels["from"].replace("", "1900-01-01")))
    lab = lab.dropna(subset=["company"]).sort_values("date").drop_duplicates(["company", "date"])
    lab.loc[~lab.duplicated("company"), "date"] = pd.Timestamp("1900-01-01")
    lab = lab.assign(date=lab["date"].astype(prices["date"].dtype))[["company", "date", "industry", "sector"]]
    out = pd.merge_asof(prices.sort_values("date"), lab.sort_values("date"), on="date", by="company")
    return out.sort_values(["company", "date"], kind="stable").reset_index(drop=True)


def big_moves(prices: pd.DataFrame, limit: float = 0.8) -> pd.DataFrame:
    """Adjusted moves below x0.8 or above x1.25 between two sessions of a company."""
    move = prices["adj_close"] / prices.groupby("company")["adj_close"].shift(1)
    return prices.assign(move=move.round(3))[(move < limit) | (move > 1 / limit)]


def ended(*how: str, key: dict[str, str]) -> list[str]:
    """The companies whose NSE share ended in one of these ways (endings.csv, `how`)."""
    e = pd.read_csv(HERE / "endings.csv", dtype=str, keep_default_na=False)
    return sorted({key.get(c, c) for c in e.loc[e["how"].isin(how), "company"]})


def main(argv: list[str]) -> int:
    raw, key = Path(argv[0]), chains()
    if raw.suffix == ".parquet":
        rows = pd.read_parquet(raw, filters=[("date", ">=", pd.Timestamp(START)), ("date", "<=", pd.Timestamp(END)), ("series", "in", sorted(SERIES))])
    else:
        days = [p for p in sorted(raw.glob("*.zip")) if START.replace("-", "") <= p.stem <= END.replace("-", "")]
        with ProcessPoolExecutor() as ex:
            rows = pd.concat(ex.map(read_day, days, chunksize=50), ignore_index=True)
    actions = pd.read_csv(HERE / "actions.csv", parse_dates=["date"])
    own = busiest_line(rows, key)
    prices, holes = bse_days.add(own, pd.read_parquet(argv[1], columns=["company", "code", "date", "close", "volume", "value"]), actions, key, frozenset(ended("restructured", key=key)))
    print(f"{len(prices) - len(own):,} days filled from BSE; the holes by what became of them:")
    print(holes.assign(why=holes["why"].replace("", "filled")).groupby("why")[["sessions", "bse_traded", "filled"]].agg(["size", "sum"]).to_string())
    prices = adjust(prices, actions, key)
    total = rows.groupby("date")["value"].sum()
    prices["market_share"] = (prices["value"] / prices["date"].map(total) * 1e6).round(2)
    read = dict(dtype=str, keep_default_na=False)
    prices = add_industry(prices, pd.read_csv(HERE / "industry.csv", **read), pd.read_csv(HERE / "names.csv", **read), key)
    out = raw.parent / "nse_long_1997_2009.parquet"
    prices.to_parquet(out, index=False)
    print(f"{len(prices):,} rows, {prices['company'].nunique()} companies, {prices['date'].nunique()} sessions -> {out}")
    known = pd.read_csv(HERE / "falls_to_explain.csv", parse_dates=["date"]).assign(company=lambda d: d["ticker"].map(key))
    left = big_moves(prices).merge(known[["company", "date", "status"]], on=["company", "date"], how="left")
    print("moves of a fifth or more, by year and what falls_to_explain.csv says of them:")
    print(left.assign(fall=left["move"] < 1, status=left["status"].fillna("not in it"), year=left["date"].dt.year)
          .groupby(["fall", "status", "year"]).size().unstack(fill_value=0).to_string())
    left.to_csv(raw.parent / "nse_long_1997_2009_big_moves.csv", index=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
