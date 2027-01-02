"""S465, a trial of earnings momentum by SUE on the quarters to March, June and September 2026. Definitions, the checks of the figures and the result:
docs/archive/S465_SUE_TRIAL_2027-01-03.md. Read-only research: nothing on the site imports it.

    python scripts/research/sue_trial.py PRICES OUT            every table, in the order of the report
    python scripts/research/sue_trial.py PRICES OUT figures    step a: the checks of the profits per share (failures.csv)
    python scripts/research/sue_trial.py PRICES OUT score      step b: the score, its other reading, the yardsticks near nought (scores.csv)
    python scripts/research/sue_trial.py PRICES OUT hand       step b: 20 companies drawn by chance, counted again from the filings
    python scripts/research/sue_trial.py PRICES OUT look       step b: the 25 largest scores up and down, with their figures
    python scripts/research/sue_trial.py PRICES OUT filed      step b: the same score from the profit as filed, where the filing says another one
    python scripts/research/sue_trial.py PRICES OUT known      step c: the session each result was known, and that no score is used before it
    python scripts/research/sue_trial.py PRICES OUT returns    step d: both tests, month by month, each beside 1,000 random cuts

PRICES: a folder with nse_long_close.parquet and nse_actions_pack.parquet. OUT: a scratch folder. No host is asked.

The score: (profit per share less that of four quarters before) over the standard deviation (ddof 0) of that change in the 8 quarters before the one
scored, 6 at least, and never less than the floor: 5 in 100 of the mean size of the profit per share in those quarters, or 2 paise.
"""
from __future__ import annotations

import logging
import re
import sys
import warnings
from itertools import pairwise
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from src.core.config import CRORE  # noqa: E402
from src.loaders import results_days, results_told, share_counts  # noqa: E402

REF = ROOT / "data" / "reference"
ENDS = pd.date_range("2023-09-30", "2026-09-30", freq="QE")          # the 13 quarters held
SCORED = pd.DatetimeIndex(["2026-03-31", "2026-06-30", "2026-09-30"])
DAY = pd.Timestamp("2027-01-01")                                     # the last close
YEAR, BEFORE, LEAST = 4, 8, 6                                        # quarters
LISTED_FROM = pd.Timestamp("2024-10-04")                             # the first day of data/nse_prices/actions.parquet; splits before: the day files
SAME, LITTLE = .01, .10                                              # of the figure: the same profit; a profit restated by a little
COUNT, PAISE = .05, .05                                              # of the profit per share, or so many rupees: how near profit over shares must come (rule 32)
ROUND = 1.25                                                         # crore: the source gives whole crores
FLOOR, LEAST_YARD = .05, .02                                         # the yardstick's floor: of the mean size of the profit per share, and rupees
HUGE = 10
BREAK = 1.5                                                          # so many times the shares, and no split: another company in all but name
DRAW = 465                                                           # the seed of every draw
FIVE, RIGHTS5 = ("HDFCBANK", "BAJFINANCE", "ADANIPOWER", "KOTAKBANK", "PIDILITIND"), ("UTKARSHBNK", "STALLION", "MAHLIFE", "SPANDANA", "EXICOM")


def quiet() -> None:
    logging.disable(logging.ERROR)
    warnings.filterwarnings("ignore")


# ── the score ────────────────────────────────────────────────────────────────────────────────────────────────────────
def changes(eps: pd.DataFrame, breaks: dict[str, list[pd.Timestamp]] | None = None) -> pd.DataFrame:
    """Each profit per share less that of four quarters before; empty where either is missing or a day of `breaks` lies between the two quarters' ends."""
    c = eps - eps.shift(YEAR, axis=1)
    for s, days in (breaks or {}).items():
        if s in c.index:
            for d in days:
                c.loc[s, [q for q in c.columns if q - pd.offsets.QuarterEnd(YEAR) < d <= q]] = np.nan
    return c


def score(eps: pd.DataFrame, quarter, breaks: dict | None = None, with_itself: bool = False, floor: bool = True) -> pd.DataFrame:
    """One line a company of `eps` (companies x quarter ends, every quarter a column): change, n (changes behind the yardstick), spread (their standard
    deviation), yard (the spread or the floor, the larger), sue. `with_itself`: the other reading, the last 8 changes with the one scored among them."""
    cols = pd.DatetimeIndex(eps.columns)
    if not (cols[1:] == cols[:-1] + pd.offsets.QuarterEnd(1)).all():
        raise ValueError("a quarter is missing among the columns")
    q, change = cols.get_loc(pd.Timestamp(quarter)), changes(eps, breaks)
    last = q + 1 if with_itself else q
    first = max(last - BEFORE, 0)
    behind = change.iloc[:, first: last]
    n, spread = behind.notna().sum(axis=1), behind.std(axis=1, ddof=0)
    usual = eps.iloc[:, first: last].abs().where(behind.notna()).mean(axis=1)
    yard = np.maximum(spread, np.maximum(FLOOR * usual, LEAST_YARD)) if floor else spread
    yard = yard.where(n >= LEAST)
    with np.errstate(divide="ignore", invalid="ignore"):
        return pd.DataFrame({"change": change.iloc[:, q], "n": n, "spread": spread, "usual": usual, "yard": yard, "sue": change.iloc[:, q] / yard})


# ── the figures ──────────────────────────────────────────────────────────────────────────────────────────────────────
def quarters() -> pd.DataFrame:
    q = pd.read_csv(REF / "screener_quarters.csv", parse_dates=["quarter_end", "fetched"], keep_default_na=False, na_values=[""])
    return q.sort_values(["symbol", "quarter_end"], ignore_index=True)


def steps(prices: str) -> dict[str, list[tuple[pd.Timestamp, float]]]:
    """{today's ticker: [(ex-date, how many shares one became)]} since the first quarter: splits, free shares, consolidations; to October 2024 from the
    exchange's day files. Free PREFERENCE shares are no split."""
    from src.engine.action_checks import load_announced
    plain, out = {"split", "bonus", "consolidation"}, {}
    a = pd.read_parquet(ROOT / "data" / "nse_prices" / "actions.parquet", columns=["symbol", "kind", "ex_date", "price_factor"])
    a = a[a["kind"].isin(plain) & a["price_factor"].notna()].assign(ex_date=lambda x: pd.to_datetime(x["ex_date"])).drop_duplicates(["symbol", "ex_date", "kind"])
    for (s, d), g in a[a["ex_date"].between(ENDS[0] + pd.Timedelta(days=1), DAY)].groupby(["symbol", "ex_date"]):
        out.setdefault(s, []).append((d, float(1 / g["price_factor"].prod())))
    for r in load_announced(ROOT / "data" / "corporate_actions_log.json").get("rows", []):          # those the nightly check knows and the list above lacks
        d = pd.Timestamp(r["ex_date"])
        if set(r["kinds"]) <= plain and (r.get("status") == "ok" or r.get("by") == "exchange") and r.get("factor") and ENDS[0] < d <= DAY \
                and not any(abs((d - x[0]).days) < 6 for x in out.get(r["symbol"], ())):
            out.setdefault(r["symbol"], []).append((d, 1 / r["factor"]))
    a = day_files(prices, ["split", "bonus", "consolidation"])
    a = a[a["price_factor"].notna() & ~a["purpose"].str.contains("NCRPS|PREF", na=False)]
    for (s, d), g in a.groupby(["symbol", "ex_date"]):
        out.setdefault(s, []).append((d, float(1 / g["price_factor"].prod())))
    for v in out.values():          # one split announced for two days, a week apart at most places: the later day counts
        v.sort()
        v[:] = [x for i, x in enumerate(v) if not any(y[0] - x[0] < pd.Timedelta(days=20) and abs(y[1] / x[1] - 1) < .01 for y in v[i + 1:])]
    return {s: v for s, v in out.items() if v}


RIGHT = re.compile(r"(\d+)\s*:\s*(\d+)\s*@\s*(?:PREMIUM|PREM|PR)?\.?\s*(?:RS|RE)?\.?\s*([\d.]+)", re.I)


def rights(prices: str) -> dict[str, list[tuple[pd.Timestamp, float]]]:
    """{today's ticker: [(ex-date, k)]}: an offer of cheap new shares has a free part, as if one share became k: what the old shares and the new ones at
    their price are worth together, against the last close before the offer. The source lowers its old quarters by it (check 3)."""
    from src.loaders.nse_identity import auto_renames
    a = pd.concat([pd.read_parquet(ROOT / "data" / "nse_prices" / "actions.parquet", columns=["symbol", "kind", "ex_date", "purpose"]),
                   pd.read_parquet(Path(prices) / "nse_actions_pack.parquet", columns=["symbol", "kind", "ex_date", "purpose"]).query("ex_date < @LISTED_FROM")])
    a = a[(a["kind"] == "rights") & a["ex_date"].notna()].assign(ex_date=lambda x: pd.to_datetime(x["ex_date"]))
    a = a[(a["ex_date"] > ENDS[0]) & (a["ex_date"] <= DAY)]
    new = {old: v["new_symbol"] for old, v in auto_renames(set(a["symbol"])).items()}
    a = a.assign(symbol=a["symbol"].map(lambda s: new.get(s, s))).drop_duplicates(["symbol", "ex_date"])
    face = pd.read_csv(REF / "nse" / "equity_l.csv", skipinitialspace=True, keep_default_na=False).set_index("SYMBOL")["FACE VALUE"]
    at = Path(prices) / "nse_closes.parquet"
    there = set(pq.read_schema(at).names)
    px = pd.read_parquet(at, columns=sorted(set(a["symbol"]) & there))
    px.index = pd.DatetimeIndex(px.index)
    out: dict[str, list] = {}
    for s, d, text in a[["symbol", "ex_date", "purpose"]].itertuples(index=False):
        m = RIGHT.search(str(text))
        p = px[s].loc[: d - pd.Timedelta(days=1)].dropna() if s in px else []
        if m and len(p):
            part, issue = int(m[1]) / int(m[2]), float(m[3].strip(".")) + float(face.get(s, 1) or 1)
            out.setdefault(s, []).append((d, max((1 + part) / (1 + part * issue / p.iloc[-1]), 1.0)))
    return out


def unlisted(g: pd.DataFrame) -> list[tuple[pd.Timestamp, float]]:
    """Splits our lists lack (most of companies that only BSE lists): our number of shares jumps between two quarters, and profit over eps does not
    follow. Dated the day after the older quarter's end."""
    g = g[g["eps"].notna() & g["net_profit"].notna() & g["shares"].notna()]
    n, part, ends = g["shares"].to_numpy(float), g["eps"].abs().to_numpy(float), pd.DatetimeIndex(g["quarter_end"])
    net, out = g["net_profit"].abs().to_numpy(float), []
    for i in range(1, len(g)):
        k = n[i] / n[i - 1]
        if k < 1.19 and k > .84:
            continue
        a, b = slice(max(i - 4, 0), i), slice(i, i + 4)
        if not net[a].sum() or not net[b].sum() or not (part[a] * n[a]).sum() or not (part[b] * n[b]).sum():
            continue
        jump = (part[b] * n[b]).sum() / net[b].sum() / ((part[a] * n[a]).sum() / net[a].sum())
        if abs(np.log(jump / k)) < .25 * abs(np.log(k)):
            out.append((ends[i - 1] + pd.Timedelta(days=1), float(k)))
    return out


def moved(n: float, since, until, acts) -> float:
    """`n` shares of day `since` in the shares of day `until`."""
    for ex, k in acts:
        if pd.Timestamp(since) < ex <= pd.Timestamp(until):
            n *= k
    return n


def shares_at(ends, held, filed, until, acts) -> list[float]:
    """Crores of shares at each of `ends`, in the shares of day `until`: the ownership filing of that day or up to 20 days after it, else the number known
    that day. `held`: [(from, crore)], `filed`: {day: crore}."""
    out = []
    for e in ends:
        d = next((d for d in sorted(filed) if e <= d <= e + pd.Timedelta(days=20)), None)
        n = filed[d] if d is not None else share_counts.on(held, e)
        out.append(np.nan if n is None else moved(n, d or e, until, acts))
    return out


def near(a, b, part: float = SAME, by: float = ROUND):
    return np.abs(a - b) <= np.maximum(by, part * np.abs(b))


def table(prices: str) -> tuple[pd.DataFrame, dict]:
    """Every quarter of every company with what its filing says (f_...) and the number of shares at its end, moved to the day the source was read; and
    the steps they were moved by: splits, rights issues, splits our lists lack."""
    q, f = quarters(), pd.read_csv(REF / "nse_result_parts.csv", parse_dates=["quarter_end"], keep_default_na=False, na_values=[""])
    f = f[["symbol", "quarter_end", "group", "net", "owners", "assoc", "filed"]].rename(columns=lambda c: c if c in ("symbol", "quarter_end") else "f_" + c)
    t = q.merge(f, on=["symbol", "quarter_end"], how="left")
    acts, offers, held = steps(prices), rights(prices), share_counts.by_company()
    filed = share_counts.filings()
    whole = share_counts.totals()          # without a filing that gives the other side of a split for its day (IRB, 31 March 2026)
    paid = {s: dict(zip(g["date"], g["paid"] / CRORE)) for s, g in filed.groupby("symbol")}
    t["shares"], t["paid"], t["by_filing"] = np.nan, np.nan, False
    lacking = {}
    for s, g in t.groupby("symbol"):
        mine = [*acts.get(s, ()), *offers.get(s, ())]
        for c, x in (("shares", whole), ("paid", paid)):
            t.loc[g.index, c] = shares_at(g["quarter_end"], held.get(s), x.get(s, {}), g["fetched"].iloc[0], mine)
        lacking[s] = unlisted(t.loc[g.index])
        for ex, k in lacking[s]:
            t.loc[g.index[g["quarter_end"] < ex], ["shares", "paid"]] *= k
        t.loc[g.index, "by_filing"] = [any(e <= d <= e + pd.Timedelta(days=20) for d in whole.get(s, ())) for e in g["quarter_end"]]
    return t, {"splits": acts, "rights": offers, "lacking": {s: v for s, v in lacking.items() if v}}


# check 2: our net profit against the filing's, quarter by quarter. What a quarter can be:
FINE = ("the same", "the filing tells the owners' part alone", "a little apart", "the filing holds more than the quarter", "the filing has another unit")
OUT2 = ("company alone here, the filing is the group's", "ours holds more than the quarter", "another quarter's figure", "apart")


def against_filing(g: pd.DataFrame) -> list[str]:
    """One company's quarters (oldest first) -> what each is; "" without a filed profit."""
    ours, f, own, assoc = (g[c].to_numpy(float) for c in ("net_profit", "f_net", "f_owners", "f_assoc"))
    ends = pd.DatetimeIndex(g["quarter_end"])
    alone = (g["basis"] == "standalone").to_numpy() & (g["f_group"].astype(str) == "True").to_numpy()
    row = [all((a.to_period("Q") - b.to_period("Q")).n == 1 for b, a in pairwise(ends[max(i - 3, 0): i + 1])) for i in range(len(ends))]
    out, usual = [], float(np.nanmedian(np.abs(ours))) if np.isfinite(ours).any() else 0.0
    implied = (g["eps"] * g["shares"]).to_numpy(float)
    for i, (a, b) in enumerate(zip(ours, f)):
        if not np.isfinite(b) or not np.isfinite(a):
            out.append("")
            continue
        # a bank files the part of its associates below its net profit; the owners' part has it
        if near(a, b) or near(a, b + np.nan_to_num(assoc[i])) or (np.isfinite(own[i]) and own[i] != 0 and not alone[i] and near(a, own[i])):
            out.append("the same")
            continue
        if not alone[i] and abs(b) < abs(a) and near(b, implied[i], .02) and not (np.isfinite(own[i]) and own[i] != 0 and not near(own[i], b)):
            out.append("the filing tells the owners' part alone")
            continue
        sums = [ours[i - k: i + 1].sum() for k in (1, 2, 3) if i - k >= 0 and row[i]]
        theirs = [f[i - k: i + 1].sum() for k in (1, 2, 3) if i - k >= 0 and row[i]]
        big = max(abs(a), abs(b)) >= 5
        if any(np.isfinite(x) and abs(x - b) <= max(2, .03 * abs(b)) and abs(x - a) > .15 * abs(a) for x in sums) and big:
            out.append("the filing holds more than the quarter")
        elif any(near(a, b * k, .02, .6) for k in (.01, .1, 10, 100, 1e3, 1e5, 1e7)) and min(abs(a), abs(b)) > 0 and big:
            out.append("the filing has another unit")
        elif abs(a - b) <= LITTLE * max(abs(a), abs(b), usual):
            out.append("a little apart")
        elif alone[i]:
            out.append("company alone here, the filing is the group's")
        elif any(np.isfinite(x) and near(a, x) and abs(x - b) > .15 * abs(b) for x in theirs) and big:
            out.append("ours holds more than the quarter")
        elif max(abs(a), abs(b)) >= 20 and any(np.isfinite(f[j]) and abs(a - f[j]) <= .51 for j in range(len(f)) if j != i):
            out.append("another quarter's figure")
        else:
            out.append("apart")
    return out


# check 4: profit over profit per share against the number of shares
def against_shares(g: pd.DataFrame) -> list[str]:
    """One company's quarters -> what profit over shares says of `eps`, to 5 in 100 or 5 paise (no more than a tenth of its usual profit per share): "fits";
    "fits, paid-up shares"; "others' part" (the group's profit has a part of outside owners that no filing here tells: up to 35 in 100); "does not fit"; "" without
    the numbers."""
    out, usual = [], g["eps"].abs().median()
    for r in g.itertuples():
        if not np.isfinite(r.eps) or not np.isfinite(r.net_profit) or not np.isfinite(r.shares):
            out.append("")
            continue
        fine = lambda p, n: np.isfinite(p) and abs(r.eps - p / n) <= max(COUNT * abs(p / n), min(PAISE, .1 * usual), .006 + .5 / n * (p == r.net_profit))  # noqa: B023, E731
        told = r.f_owners if np.isfinite(r.f_owners) and r.f_owners != 0 else np.nan
        who = (told, r.f_net, r.net_profit)
        if any(fine(p, r.shares) for p in who):
            out.append("fits")
        elif np.isfinite(r.paid) and any(fine(p, r.paid) for p in who):
            out.append("fits, paid-up shares")
        elif r.basis == "consolidated" and not np.isfinite(told) and abs(r.eps * r.shares - r.net_profit) <= .35 * abs(r.net_profit):
            out.append("others' part")
        else:
            out.append("does not fit")
    return out


def over_splits(g: pd.DataFrame, acts) -> list[dict]:
    """Each split, free share or consolidation between the first and the last quarter of a company: shares implied by the profit per share (profit over
    eps, both added up over the quarters of each side, in the shares of the day of reading) after it over before it. 1: the source moved the old
    quarters; 1/k: it did not. None where a side has no profit to count from."""
    out = []
    g = g[g["eps"].notna() & g["net_profit"].notna() & g["shares"].notna()]
    for ex, k in acts:
        a, b = g[g["quarter_end"] < ex].tail(4), g[g["quarter_end"] >= ex].head(4)
        if ex > DAY or not len(a) or not len(b):
            continue
        part = [float((x["eps"].abs() * x["shares"]).sum() / x["net_profit"].abs().sum()) if x["net_profit"].abs().sum() >= 2 else np.nan for x in (a, b)]
        ratio = part[0] / part[1] if all(np.isfinite(p) and p > 0 for p in part) else np.nan
        out.append({"ex": ex, "k": k, "ratio": ratio, "says": "not measured" if not np.isfinite(ratio) else
                    "restated" if abs(np.log(ratio)) < abs(np.log(k)) / 2 else "not restated" if abs(np.log(ratio / k)) < abs(np.log(k)) / 2 else "unclear",
                    "read before": bool(ex > g["fetched"].iloc[0])})
    return out


def settled(g: pd.DataFrame, says: list[str]) -> list[str]:
    """`against_shares` looked at again with the company's other quarters beside it. "does not fit" becomes
    "others' part, not told": the group's filings fit to the owners' part and that part is not the whole, so a quarter without a filing cannot be held against its net profit;
    "the same part all along": profit over eps is the same multiple of our number of shares in every quarter: one basis, and a score has no unit."""
    out = list(says)
    bad = [i for i, x in enumerate(says) if x == "does not fit"]
    if not bad:
        return out
    r = (g["eps"] * g["shares"] / g["net_profit"]).replace([np.inf, -np.inf], np.nan).to_numpy(float)
    big = g["net_profit"].abs().to_numpy() >= 5
    told = (g["f_owners"].notna() & (g["f_owners"] != 0)).to_numpy()
    fits = np.array([x.startswith("fits") for x in says])
    shared = told & fits & (np.abs(g["f_owners"] - g["f_net"]).to_numpy(float) > np.maximum(.03 * g["f_net"].abs().to_numpy(float), .3))
    if (g["basis"] == "consolidated").all() and shared.sum() >= 2:
        for i in bad:
            if not told[i]:
                out[i] = "others' part, not told"
    seen = r[big & np.isfinite(r)]
    if len(seen) >= 6 and seen.min() > 0 and seen.max() / seen.min() < 1.35:
        for i in bad:
            out[i] = "the same part all along" if out[i] == "does not fit" else out[i]
    return out


# check 7: four quarters against the year's own accounts
def against_years(q: pd.DataFrame) -> pd.DataFrame:
    """The financial years to March 2025 and 2026 of each company: its four quarters added up (net profit, profit per share) and the year's figure, where both
    stand on the same basis."""
    y = pd.read_csv(REF / "screener_companies.csv", parse_dates=["period_end"], keep_default_na=False, na_values=[""])
    y = y[(y["part"] == "accounts") & (y["months"] == 12)][["symbol", "period_end", "basis", "net_profit", "eps"]]
    rows = []
    for end in pd.DatetimeIndex(["2025-03-31", "2026-03-31"]):
        four = q[q["quarter_end"].isin(pd.date_range(end=end, periods=4, freq="QE"))].groupby("symbol").agg(
            n=("eps", "count"), net=("net_profit", "sum"), eps=("eps", "sum"), basis=("basis", "first"))
        rows.append(four[four["n"] == 4].reset_index().merge(y[y["period_end"] == end], on=["symbol", "basis"], suffixes=("", "_year")))
    d = pd.concat(rows, ignore_index=True)
    d = d[~d["symbol"].isin(set(year_ends()))]         # a year that ends elsewhere, or was cut to nine months, is another sum
    d["fits"] = near(d["net"], d["net_profit"], .03, 2.5)
    d["far"] = ~near(d["net"], d["net_profit"], LITTLE, 2.5)
    return d


def year_ends() -> dict[str, str]:
    """{company: the month its newest full year ends in}, of those whose year does not end in March."""
    y = pd.read_csv(REF / "screener_companies.csv", parse_dates=["period_end"], keep_default_na=False, na_values=[""])
    y = y[(y["part"] == "accounts") & (y["period_end"] > pd.Timestamp("2023-06-30")) & y["months"].notna()].sort_values("period_end")
    last = y.groupby("symbol").tail(3)
    last = last[last["period_end"].dt.month != 3]
    return last.groupby("symbol")["period_end"].apply(lambda x: ", ".join(f"{d:%b %Y}" for d in x)).to_dict()


def day_files(prices: str, kinds: list[str]) -> pd.DataFrame:
    """The exchange's day files for the months before October 2024 (today's tickers): symbol, ex_date, kind, purpose, price_factor. Some write day and month the
    wrong way round: the reading nearer to the file's own day counts."""
    from src.loaders.nse_identity import auto_renames
    a = pd.read_parquet(Path(prices) / "nse_actions_pack.parquet", columns=["date", "symbol", "ex_date", "purpose", "kind", "price_factor"])
    a = a[a["kind"].isin(kinds) & a["ex_date"].notna()].copy()
    a["date"], a["ex_date"] = pd.to_datetime(a["date"]), pd.to_datetime(a["ex_date"])
    other = pd.to_datetime(a["ex_date"].dt.strftime("%Y-%d-%m"), errors="coerce", format="%Y-%m-%d")
    a["ex_date"] = a["ex_date"].where(~((other - a["date"]).abs() < (a["ex_date"] - a["date"]).abs()), other)
    a = a[(a["ex_date"] > ENDS[0]) & (a["ex_date"] < LISTED_FROM)].drop_duplicates(["symbol", "ex_date", "kind"])
    new = {old: v["new_symbol"] for old, v in auto_renames(set(a["symbol"])).items()}
    return a.assign(symbol=a["symbol"].map(lambda s: new.get(s, s)))


def split_offs(prices: str) -> dict[str, list[pd.Timestamp]]:
    """{today's ticker: the days a part of its business was split off}, since the first quarter."""
    a = pd.read_parquet(ROOT / "data" / "nse_prices" / "actions.parquet", columns=["symbol", "kind", "ex_date"])
    a = pd.concat([a[(a["kind"] == "demerger") & (a["ex_date"] <= DAY)], day_files(prices, ["demerger"])])
    return a.groupby("symbol")["ex_date"].apply(lambda x: sorted(set(x))).to_dict()


def breaks(t: pd.DataFrame, prices: str) -> dict[str, list[pd.Timestamp]]:
    """{company: the days after which it is another one}: a part split off, or BREAK times as many shares between two quarters (or that part of them) without a
    split: a merger, a rescue, a split before its listing that the source did not carry back. Such a jump is dated the day after the older quarter's end."""
    out = {s: list(v) for s, v in split_offs(prices).items()}
    for s, g in t[t["eps"].notna() & t["shares"].notna()].groupby("symbol"):
        for (_, a), (_, b) in pairwise(g[["quarter_end", "shares"]].iterrows()):
            if max(a["shares"], b["shares"]) >= BREAK * min(a["shares"], b["shares"]):
                out.setdefault(s, []).append(a["quarter_end"] + pd.Timedelta(days=1))
    return {s: sorted(v) for s, v in out.items()}


def figures(prices: str, out: Path) -> pd.DataFrame:
    """Every check of step a: the counts printed, every failing company with its reason in failures.csv, and who is left out. Returns the quarters
    with their verdicts."""
    t, acts = table(prices)
    t["by the filing"], t["by the shares"] = "", ""
    splits, twice, gaps = [], [], []
    for s, g in t.groupby("symbol"):
        t.loc[g.index, "by the filing"] = against_filing(g)
        t.loc[g.index, "by the shares"] = settled(g, against_shares(g))
        splits += [{"symbol": s, **x} for x in over_splits(g, acts["splits"].get(s, ()))]
        e = g.set_index("quarter_end")["eps"].reindex(ENDS)
        gaps += [(s, d, "before its first quarter here" if d < g["quarter_end"].min() else "after its last quarter here" if d > g["quarter_end"].max() else "between two") for d in ENDS if d not in set(g["quarter_end"])]
        gaps += [(s, d, "no profit per share") for d in g.loc[g["eps"].isna(), "quarter_end"]]
        twice += [(s, b, e[b]) for a, b in pairwise(ENDS) if np.isfinite(e[a]) and e[a] == e[b]]
    fails: list[tuple] = []

    def fail(check, symbol, quarter, why, left_out, gap=np.nan):
        fails.append((check, symbol, quarter if isinstance(quarter, str) else f"{quarter:%Y-%m}", why, "yes" if left_out else "no", gap))

    def off(a, b):
        return round(100 * abs(a - b) / max(abs(b), 1e-9), 1)
    who = t["symbol"].nunique()
    full = t.groupby("symbol")["eps"].count()
    print(f"companies {who}, of them with all 13 profits per share {int((full == len(ENDS)).sum())}")
    # 1
    bases = t.groupby("symbol")["basis"].nunique()
    f = t[t["f_net"].notna()]
    for r in f[f["by the filing"] == OUT2[0]].itertuples():
        fail("1 basis", r.symbol, r.quarter_end, f"company alone here ({r.net_profit:g}), the group filed ({r.f_net:g})", True, off(r.net_profit, r.f_net))
    other = f[(f["basis"] == "consolidated") & (f["f_group"].astype(str) != "True")]
    print(f"1 one basis in all quarters: {int((bases == 1).sum())} of {who}; the company alone where the group filed another profit: "
          f"{f.loc[f['by the filing'] == OUT2[0], 'symbol'].nunique()} companies; the group here, the company alone in the filing: {other['symbol'].nunique()} companies, "
          f"{int(other['by the filing'].isin(FINE).sum())} of {len(other)} quarters with the same profit")
    # 2
    print("2 net profit against the filing, quarters:", f["by the filing"].value_counts().to_dict())
    print("  companies with a filing in any quarter", f["symbol"].nunique(), "; every quarter fine", int(f.groupby("symbol")["by the filing"].apply(lambda x: x.isin(FINE).all()).sum()),
          "; none held", who - f["symbol"].nunique())
    for r in f[f["by the filing"].isin(FINE[2:] + OUT2[1:])].itertuples():
        fail("2 net profit", r.symbol, r.quarter_end, f"{r[t.columns.get_loc('by the filing') + 1]}: {r.net_profit:g} here, {r.f_net:g} filed", r[t.columns.get_loc("by the filing") + 1] in OUT2, off(r.net_profit, r.f_net))
    # 3
    d = pd.DataFrame(splits)
    print("3 splits, free shares, consolidations between two quarters of a company:", len(d), d["says"].value_counts().to_dict(), "; of those measured, the ratio after / before:",
          {k: round(v, 3) for k, v in d["ratio"].describe(percentiles=[.05, .5, .95]).items() if k in ("min", "5%", "50%", "95%", "max")})
    for r in d[~d["says"].isin(["restated"])].itertuples():
        fail("3 splits", r.symbol, r.ex, f"1 share became {r.k:g}: {r.says}", r.says == "not restated")
    print("  five of them: the last quarter before, the owners' profit as filed over the shares of that day, and what the source shows now")
    for s in FIVE:
        ex, k = [x for x in acts["splits"][s] if x[0] > pd.Timestamp("2025-03-31")][0]
        a = t[(t["symbol"] == s) & (t["quarter_end"] < ex)].iloc[-1]
        p = a["f_owners"] if np.isfinite(a["f_owners"]) and a["f_owners"] else a["f_net"]
        print(f"   {s}: 1 became {k:g} on {ex:%d %b %Y}; {a['quarter_end']:%b %Y}: {p:,.0f} crore over {a['shares'] / k:,.2f} crore shares = {p / a['shares'] * k:.2f}; the source {a['eps']:.2f} = {p / a['shares'] * k / a['eps']:.2f} times less")
    print("  rights issues: the source's profit per share before one, times the shares moved by the free part, over the profit:")
    for s in RIGHTS5:
        ex, k = acts["rights"][s][-1]
        a = t[(t["symbol"] == s) & (t["quarter_end"] < ex)].tail(2)
        p = a["f_owners"].where(a["f_owners"].notna() & (a["f_owners"] != 0), a["net_profit"])
        print(f"   {s}: {ex:%d %b %Y}, one share counts as {k:.3f}; the fit after the move {(a['eps'] * a['shares']).sum() / p.sum():.3f}, without it {(a['eps'] * a['shares']).sum() / k / p.sum():.3f}")
    print("  splits and other steps of the share number our lists lack:", sum(len(v) for v in acts["lacking"].values()), "in", len(acts["lacking"]), "companies")
    for s, v in acts["lacking"].items():
        for ex, k in v:
            fail("3 splits", s, ex, f"our number of shares becomes {k:.3g} times as many, profit over profit per share does not: restated, the day is not in our lists", False)
    # 4
    print("4 profit over shares, quarters:", t["by the shares"].replace("", "no number of shares").value_counts().to_dict())
    bad = t[t["by the shares"] == "does not fit"]
    print("  companies with a quarter that does not fit:", bad["symbol"].nunique())
    for r in bad.itertuples():
        p = r.f_owners if np.isfinite(r.f_owners) and r.f_owners else r.net_profit
        fail("4 shares", r.symbol, r.quarter_end, f"{r.eps:g} a share here; {p:g} crore over {r.shares:.4g} crore shares is {p / r.shares:.2f}", True, off(r.eps, p / r.shares))
    # 5
    zero, year = t[t["eps"] == 0], year_ends()
    g = pd.DataFrame(gaps, columns=["symbol", "quarter", "why"])
    masked = wide(t).isna() & t.pivot(index="symbol", columns="quarter_end", values="eps").reindex(columns=ENDS).eq(0)
    print("5 a nought with a profit behind it, taken as not filed:", int(masked.sum().sum()), "quarters of", int(masked.any(axis=1).sum()), "companies")
    print("5 quarters missing:", g["why"].value_counts().to_dict(), "; companies", g["symbol"].nunique(), "; nought", len(zero), "quarters of", zero["symbol"].nunique(),
          "companies; the same profit per share twice in a row", len(twice), "times in", len({x[0] for x in twice}), "companies; another year's end than March in the last three years:", len(year))
    for s, x in g.groupby("symbol"):
        inside = x[x["why"].isin(["between two", "no profit per share"])]
        fail("5 missing", s, f"{x['quarter'].min():%Y-%m}", f"{len(x)} of 13 missing" + (f", {len(inside)} of them in between" if len(inside) else ", before it was listed or after it ended"), False)
    for r in zero.itertuples():
        fail("5 nought", r.symbol, r.quarter_end, f"0 a share on a profit of {r.net_profit:g} crore", False)
    for s, q, e in twice:
        fail("5 twice", s, q, f"{e:g} a share, as in the quarter before", False)
    for s, when in year.items():
        if s in full.index:
            fail("5 year's end", s, when.split(", ")[-1], f"years ended {when}", False)
    # 6
    days = t.groupby("symbol")["fetched"].nunique()
    after = [(s, x[0]) for s, v in acts["splits"].items() for x in v if s in full.index and x[0] > t.loc[t["symbol"] == s, "fetched"].iloc[0]]
    print(f"6 one day of reading for all quarters of a company: {int((days == 1).sum())} of {who}; a split after that day: {len(after)} companies, all 13 quarters before it: {[s for s, _ in after]}")
    for s, d in after:
        fail("6 read before a split", s, d, f"read {t.loc[t['symbol'] == s, 'fetched'].iloc[0]:%d %b %Y}: every quarter stands in the shares before it", False)
    # 7
    y = against_years(t)
    print("7 four quarters against the year's accounts, years to March 2025 and 2026:", len(y), "years of", y["symbol"].nunique(), "companies; within 3%:", int(y["fits"].sum()),
          "; over 10% apart:", int(y["far"].sum()), "in", y.loc[y["far"], "symbol"].nunique(), "companies")
    for r in y[~y["fits"]].itertuples():
        fail("7 the year", r.symbol, r.period_end, f"four quarters {r.net:g}, the year {r.net_profit:g} crore", bool(r.far), off(r.net, r.net_profit))
    apart = breaks(t, prices)
    for s, v in apart.items():
        for ex in v:
            if s in full.index and ENDS[0] < ex <= ENDS[-1]:
                fail("8 another company", s, ex, "a part split off, or 1.5 times the shares without a split: no change is counted across this day", False)
    print("8 no change counted across a day on which the company became another:", sum(s in full.index for s in apart), "companies")
    d = pd.DataFrame(fails, columns=["check", "symbol", "quarter", "why", "left_out", "apart_pct"]).sort_values(["check", "symbol", "quarter"])
    d.to_csv(out / "failures.csv", index=False)
    for check, g in d[(d["left_out"] == "yes") & d["apart_pct"].notna()].groupby("check"):
        worst = g.sort_values("apart_pct", ascending=False).drop_duplicates("symbol").head(10)
        print(f"  worst ten, {check}: " + "; ".join(f"{x.symbol} {x.quarter} {x.why}" for x in worst.itertuples()))
    gone = sorted(set(d.loc[d["left_out"] == "yes", "symbol"]))
    for key, name in LISTS.items():
        ever = set().union(*(members(key, m) for m in pd.date_range("2026-05-01", "2026-12-01", freq="MS")))
        x = d[(d["left_out"] == "yes") & d["symbol"].isin(ever)]
        print(f"  ever in {name} from May to December 2026: {len(ever)} companies, left out {x['symbol'].nunique()}: " + "; ".join(
            f"{s} ({', '.join(sorted({c.split(' ', 1)[0] for c in g['check']}))})" for s, g in x.groupby("symbol")))
    print("left out by name:", len(gone), "of", who, "; by check:", d[d["left_out"] == "yes"].groupby("check")["symbol"].nunique().to_dict())
    t["left out"] = t["symbol"].isin(gone)
    t.to_pickle(out / "quarters.pkl")
    return t


# ── the score of each quarter ────────────────────────────────────────────────────────────────────────────────────────
def wide(t: pd.DataFrame, value: str = "eps") -> pd.DataFrame:
    """companies x the 13 quarters. A nought with a profit of a paisa a share or more behind it is not a figure (rule 31)."""
    v = t[value].mask((t["eps"] == 0) & (t["net_profit"].abs() > .01 * t["shares"].fillna(0)))
    return t.assign(v=v).pivot(index="symbol", columns="quarter_end", values="v").reindex(columns=ENDS)


def members(key: str, day) -> set[str]:
    from src.engine import index_universe as iu
    from src.engine.membership import members_on
    return set(members_on(iu.index_history(key), pd.Timestamp(day).date(), canonical=True))


LISTS = {"nifty_500": "Nifty 500", "nifty_total_market": "the 750"}
LIST_DAY = {q: q + pd.DateOffset(months=2) for q in SCORED}          # the list a quarter's scores are shown for: that of two months after its end


def fifth(x: pd.Series) -> pd.Series:
    """1 (lowest) to 5 (highest) of the values there are, equal ones by name; a company's place times five over how many, rounded up."""
    x = x.dropna().sort_index()
    place = x.rank(method="first")
    return np.ceil(5 * place / len(x)).astype(int)


def alike(a: pd.Series, b: pd.Series) -> float:
    """The rank correlation of two columns: 1, the same order."""
    return float(a.rank().corr(b.rank()))


def scores(t: pd.DataFrame, prices: str) -> pd.DataFrame:
    """One line a company and scored quarter, those left out without a score: both readings, what the yardstick rests on, and where the figures are from."""
    e, apart = wide(t), breaks(t, prices)
    gone = set(t.loc[t["left out"], "symbol"])
    same = t.assign(seen=t["f_net"].notna(), other=t["by the filing"].isin(OTHER)).pivot(index="symbol", columns="quarter_end", values=["seen", "other"])
    out = []
    for q in SCORED:
        a, b, c = score(e, q, apart), score(e, q, apart, with_itself=True), score(e, q, apart, floor=False)
        a["sue_with_itself"], a["sue_no_floor"] = b["sue"], c["sue"]
        for name in ("seen", "other"):
            a[name] = same[name].reindex(columns=ENDS[: ENDS.get_loc(q) + 1]).eq(True).sum(axis=1)
        a["left out"] = a.index.isin(gone)
        a.loc[a["left out"], ["sue", "sue_with_itself", "sue_no_floor"]] = np.nan
        a["figures from"] = np.where(a["other"] > 0, "table, a filing differs", np.where(a["seen"] > 0, "table, filings held agree", "table, no filing held"))
        out.append(a.assign(quarter=q).reset_index())
    return pd.concat(out, ignore_index=True)


OTHER = ("a little apart", "apart", "company alone here, the filing is the group's", "another quarter's figure", "ours holds more than the quarter")


def step_score(t: pd.DataFrame, prices: str, out: Path) -> pd.DataFrame:
    d = scores(t, prices)
    d.to_csv(out / "scores.csv", index=False)
    ever = set().union(*(members("nifty_total_market", m) for m in pd.date_range("2026-05-01", "2026-12-01", freq="MS")))
    d[d["symbol"].isin(ever)].rename(columns={"seen": "quarters_seen_in_a_filing", "other": "of_them_told_otherwise", "figures from": "figures_from"})[
        ["symbol", "quarter", "sue", "change", "yard", "n", "sue_with_itself", "quarters_seen_in_a_filing", "of_them_told_otherwise", "figures_from", "left out"]].round(3).sort_values(["quarter", "symbol"]).to_csv(out / "scores_750.csv", index=False)
    for q in SCORED:
        for key, name in LISTS.items():
            m = members(key, LIST_DAY[q])
            x = d[(d["quarter"] == q) & d["symbol"].isin(m)]
            none = x[x["sue"].isna()]
            print(f"{q:%b %Y}, {name}: {len(m)} members, scored {int(x['sue'].notna().sum())}; without: left out {int(none['left out'].sum())}, this quarter's change missing "
                  f"{int((~none['left out'] & none['change'].isna()).sum())}, fewer than 6 changes before {int((~none['left out'] & none['change'].notna()).sum())}")
            y = x.dropna(subset=["sue", "sue_with_itself"])
            f, g = fifth(y.set_index("symbol")["sue"]), fifth(y.set_index("symbol")["sue_with_itself"])
            h = fifth(y.set_index("symbol")["sue_no_floor"])
            print(f"   the two readings: rank correlation {alike(y['sue'], y['sue_with_itself']):.3f}; of {int((f == 5).sum())} in the highest fifth {int(((f == 5) & (g == 5)).sum())} are the same, "
                  f"of the lowest {int(((f == 1) & (g == 1)).sum())}; the floor in place of the spread {int((y['yard'] > y['spread']).sum())}, it moves {int((f != h).sum())} to another fifth; "
                  f"spread of 2 paise or less {int((y['spread'] <= LEAST_YARD).sum())}; score beyond 10 up or down {int((y['sue'].abs() > HUGE).sum())} (without the floor {int((y['sue_no_floor'].abs() > HUGE).sum())})")
            print("   score, middle and fifths' bounds:", y["sue"].quantile([.2, .5, .8]).round(2).tolist(), "; spread over the usual profit per share, 5th of 100 and middle:", (y["spread"] / y["usual"]).quantile([.05, .5]).round(3).tolist())
    return d


def once(t: pd.DataFrame) -> pd.DataFrame:
    """The part of a quarter's profit that its filing calls one-off or a business sold, of the profit (as if it bore no tax)."""
    f = pd.read_csv(REF / "nse_result_parts.csv", parse_dates=["quarter_end"], keep_default_na=False, na_values=[""])[["symbol", "quarter_end", "once", "gone"]]
    t = t[["symbol", "quarter_end", "net_profit"]].merge(f, on=["symbol", "quarter_end"], how="left")
    t["part"] = (t["once"].fillna(0) + t["gone"].fillna(0)) / t["net_profit"].abs().clip(lower=1)
    return t.pivot(index="symbol", columns="quarter_end", values="part").reindex(columns=ENDS)


def step_look(t: pd.DataFrame, d: pd.DataFrame) -> None:
    """The 25 largest scores up and down of each list's three quarters together, with the figures they are made of, for the eye."""
    e, part = wide(t), once(t)
    ok = (t["by the filing"] == "the same") & t["by the shares"].str.startswith(("fits", "others"))
    ok = dict(zip(zip(t["symbol"], t["quarter_end"]), ok))
    who = {q: members("nifty_500", LIST_DAY[q]) for q in SCORED}
    x = d[d["sue"].notna() & np.array([s in who[q] for s, q in zip(d["symbol"], d["quarter"])])].sort_values("sue")
    for name, y in (("largest up", x.tail(25).iloc[::-1]), ("largest down", x.head(25))):
        big = [max(abs(part.loc[r.symbol].iloc[ENDS.get_loc(r.quarter) - j]) for j in (0, YEAR)) > .25 for r in y.itertuples()]
        filed = [ok[r.symbol, r.quarter] and ok[r.symbol, r.quarter - pd.offsets.QuarterEnd(YEAR)] for r in y.itertuples()]
        print(f"{name}: both quarters as filed {sum(filed)} of {len(y)}; a one-off or a sold business of over 25 in 100 of the profit in one of the two {sum(big)}")
        for r in y.itertuples():
            k = ENDS.get_loc(r.quarter)
            now, was = part.loc[r.symbol].iloc[k], part.loc[r.symbol].iloc[k - YEAR]
            print(f"  {r.symbol:12s} {r.quarter:%b %Y} {r.sue:7.2f}  change {r.change:8.2f} over {r.yard:6.2f}{' (floor)' if r.yard > r.spread else ''}; eps {' '.join(f'{v:g}' for v in e.loc[r.symbol].iloc[: k + 1])}"
                  f"; one-offs of 100 profit: {100 * now:.0f} now, {100 * was:.0f} a year before; {'both quarters as filed' if ok[r.symbol, r.quarter] and ok[r.symbol, ENDS[k - YEAR]] else 'not both seen in a filing'}")
    for q in SCORED:
        k, m = ENDS.get_loc(q), sorted(who[q] & set(d.loc[(d["quarter"] == q) & d["sue"].notna(), "symbol"]))
        odd = part.loc[m].iloc[:, [k - YEAR, k]].abs().gt(.25).any(axis=1)
        f = fifth(d[(d["quarter"] == q)].set_index("symbol")["sue"].reindex(m))
        print(f"{q:%b %Y}: of {len(m)} scored members {int(odd.sum())} have a one-off or a sold business of over 25 in 100 of the profit in the quarter or the one a year before; "
              f"of the highest fifth {int(odd[f[f == 5].index].sum())} of {int((f == 5).sum())}, of the lowest {int(odd[f[f == 1].index].sum())} of {int((f == 1).sum())}")


def step_filed(t: pd.DataFrame, d: pd.DataFrame, prices: str) -> None:
    """The table's figures against the filings': every quarter whose filing tells another profit (beyond 1 in 100 and 1.25 crore) is taken from the filing,
    its owners' profit over the shares of the quarter's end, and the score counted again. Companies left out for that very difference are in, on both sides."""
    own = t["f_owners"].where(t["f_owners"].notna() & (t["f_owners"] != 0), t["f_net"])
    other = t["by the filing"].isin(OTHER) & t["shares"].notna()
    a, apart = t.assign(other_eps=t["eps"].where(~other, own / t["shares"])), breaks(t, prices)
    first, second = wide(t), wide(a, "other_eps")
    touched = set(t.loc[other, "symbol"])
    unsure = set(t.loc[t["left out"], "symbol"]) - touched
    for q in SCORED:
        k = ENDS.get_loc(q)
        m = sorted((members("nifty_500", LIST_DAY[q]) & set(first.index)) - unsure)
        x, y = score(first.loc[m], q, apart)["sue"], score(second.loc[m], q, apart)["sue"]
        both = x.notna() & y.notna()
        f, g = fifth(x[both]), fifth(y[both])
        mine = [s for s in f.index if s in touched and not np.allclose(first.loc[s].iloc[: k + 1], second.loc[s].iloc[: k + 1], equal_nan=True)]
        kept = [s for s in mine if s not in set(t.loc[t["left out"], "symbol"])]
        far = [s for s in mine if abs(f[s] - g[s]) >= 2]
        print(f"{q:%b %Y}, Nifty 500: {len(f)} scored on both; with a quarter that the filing tells otherwise {len(mine)}, of them in another fifth by the filings {int((f[mine] != g[mine]).sum())}, two fifths or more away {len(far)} {far}; "
              f"of the {len(kept)} of them that stay in the trial {int((f[kept] != g[kept]).sum())}; all others moved by these {int((f != g).sum()) - int((f[mine] != g[mine]).sum())}")
    for q in SCORED:
        x = d[(d["quarter"] == q) & d["sue"].notna() & d["symbol"].isin(members("nifty_500", LIST_DAY[q]))]
        n = ENDS.get_loc(q) + 1
        print(f"{q:%b %Y}: a score rests on up to {n} quarters; filings seen for a middle of {x['seen'].median():.0f} of them (at most {int(x['seen'].max())}); scores with a quarter that the filing tells otherwise {int((x['other'] > 0).sum())} of {len(x)}")


def step_hand(t: pd.DataFrame, prices: str) -> None:
    """20 scores drawn by chance, counted in plain arithmetic, apart from `score`: once from the table's figures, once with the seven filed quarters made from the
    filing (owners' profit, or the whole where no other owners are told, over the filed number of shares) to the paisa."""
    d, apart = scores(t, prices), breaks(t, prices)
    who = {q: members("nifty_500", LIST_DAY[q]) for q in SCORED}
    pool = d[d["sue"].notna() & (d["seen"] >= 5) & np.array([s in who[q] for s, q in zip(d["symbol"], d["quarter"])])]
    pick = pool.drop_duplicates("symbol").sample(20, random_state=DRAW)["symbol"]
    pool = pool[pool["symbol"].isin(pick)].groupby("symbol").sample(1, random_state=DRAW).sort_values("symbol")
    right = near_ = paisa = filed_n = 0
    for r in pool.itertuples():
        g = t[t["symbol"] == r.symbol].set_index("quarter_end")
        table_ = {q: g.loc[q, "eps"] for q in g.index}
        filed = dict(table_)
        for q in g.index:
            own = g.loc[q, "f_owners"] if np.isfinite(g.loc[q, "f_owners"]) and g.loc[q, "f_owners"] else g.loc[q, "f_net"]
            whole = g.loc[q, "f_net"]
            if np.isfinite(own) and np.isfinite(g.loc[q, "shares"]):
                ways = [round(own / g.loc[q, "shares"], 2), round(whole / g.loc[q, "shares"], 2)]       # rule 27: the owners' line can hold another sum
                filed[q] = min(ways, key=lambda v: abs(v - table_[q]))
                filed_n += 1
                paisa += abs(filed[q] - table_[q]) < .0101
        got = []
        for v in (table_, filed):
            diffs = []
            for k in range(8, 0, -1):
                q = r.quarter - pd.offsets.QuarterEnd(k)
                p = q - pd.offsets.QuarterEnd(4)
                if q in v and p in v and v[q] == v[q] and v[p] == v[p] and not any(p < x <= q for x in apart.get(r.symbol, ())):
                    diffs.append((v[q] - v[p], abs(v[q])))
            mean = sum(x for x, _ in diffs) / len(diffs)
            spread = (sum((x - mean) ** 2 for x, _ in diffs) / len(diffs)) ** .5
            got.append((v[r.quarter] - v[r.quarter - pd.offsets.QuarterEnd(4)]) / max(spread, .05 * sum(x for _, x in diffs) / len(diffs), .02))
        right += abs(got[0] - r.sue) < .005
        near_ += abs(got[1] - r.sue) < .1
        print(f"  {r.symbol:12s} {r.quarter:%b %Y}: script {r.sue:6.2f}, by hand from the table {got[0]:6.2f}, with the filings {got[1]:6.2f}")
    print(f"equal to two decimals from the table {right} of 20; within 0.1 with the filed quarters {near_} of 20; profits per share made from the filings equal to the table's to a paisa {paisa} of {filed_n}")


# ── the day it was known ─────────────────────────────────────────────────────────────────────────────────────────────
def sessions(prices: str) -> pd.DatetimeIndex:
    return pd.DatetimeIndex(pd.read_parquet(Path(prices) / "nse_long_close.parquet", columns=[]).index)


def known(days: pd.DatetimeIndex) -> pd.DataFrame:
    """symbol, quarter, told, hour, r: the first telling of each scored quarter's result and the row of `days` whose close answers it. Told at 15:30 or later, or on
    a day without trading: the next session. Announcements that only spoke of a result are taken out as the stock page does (results_told.by_meeting); where
    that leaves a day without an hour, the next session too. No announcement held: the hour of the company's data file, which comes after the news."""
    f = pd.read_csv(REF / "nse_result_parts.csv", usecols=["symbol", "quarter_end", "filed"], parse_dates=["quarter_end"], keep_default_na=False, na_values=[""])
    k = results_told.by_meeting(results_told.read(DAY), results_days.read(DAY), f)
    k = k[k["quarter"].isin(SCORED)].merge(f[f["quarter_end"].isin(SCORED)].rename(columns={"quarter_end": "quarter", "filed": "file"}), on=["symbol", "quarter"], how="outer")
    k["by"] = np.where(k["told"].notna(), "announcement", "data file")
    k["told"], k["hour"] = k["told"].fillna(pd.to_datetime(k["file"])), k["hour"].astype("boolean").fillna(True).astype(bool)
    k = k[k["told"].notna()].reset_index(drop=True)
    at = k["told"].where(k["hour"], k["told"].dt.normalize() + results_told.CLOSED)
    k["r"] = days.get_indexer(results_told.answered(at, days).fillna(pd.Timestamp("1900-01-01")))
    return k[k["r"] >= 0].reset_index(drop=True)


def latest(d: pd.DataFrame, k: pd.DataFrame, days: pd.DatetimeIndex, i: int) -> pd.DataFrame:
    """Each company's newest score known at the close of row i of `days`, out six month ends after its quarter's end: symbol -> sue, quarter, told, r."""
    x = d[d["sue"].notna()].merge(k, on=["symbol", "quarter"])
    x = x[(x["r"] <= i) & (x["quarter"] + pd.offsets.MonthEnd(6) >= days[i])]
    return x.sort_values("quarter").drop_duplicates("symbol", keep="last").set_index("symbol")


def rank_rows(days: pd.DatetimeIndex) -> list[int]:
    """The second-last session of each month from April to December 2026."""
    last = pd.Series(range(len(days)), index=days).groupby(days.to_period("M")).last()
    return [int(last[m]) - 1 for m in pd.period_range("2026-04", "2026-12", freq="M")]


def step_known(d: pd.DataFrame, prices: str, out: Path) -> None:
    days = sessions(prices)
    k = known(days)
    k.assign(session=days[k["r"]]).drop(columns="r").to_csv(out / "known.csv", index=False)
    for q in SCORED:
        m, x = members("nifty_500", LIST_DAY[q]), k[k["quarter"] == q]
        s = d[(d["quarter"] == q) & d["sue"].notna()]
        print(f"{q:%b %Y}: results told {len(x)}, of them at 15:30 or later {int((x['told'] - x['told'].dt.normalize() >= results_told.CLOSED).sum())}, without an hour {int((~x['hour']).sum())}, by the data file alone {int((x['by'] == 'data file').sum())}; "
              f"days after the quarter's end, 5th, middle, 95th of 100: {(x['told'].dt.normalize() - x['quarter']).dt.days.quantile([.05, .5, .95]).astype(int).tolist()}; "
              f"scored members of the Nifty 500 without a telling: {sorted(set(s['symbol']) & m - set(x['symbol']))}")
    late = k[k["file"].notna()]
    gap = (late["told"] - pd.to_datetime(late["file"])).dt.total_seconds() / 3600
    print(f"against the company's data file: told before it {int((gap <= 0).sum())}, after it {int((gap > 0).sum())} (then the later hour counts); told more than 20 days before it {int((gap < -480).sum())}")
    early = uses = 0
    for i in rank_rows(days):
        x = latest(d, k, days, i)
        close = days[i] + results_told.CLOSED
        uses, early = uses + len(x), early + int((x["told"] >= close).sum())
        for key, name in LISTS.items():
            m = members(key, days[i + 1] + pd.Timedelta(days=1))
            have = x[x.index.isin(m)]
            print(f"  rank {days[i]:%d %b %Y}, bought {days[i + 1]:%d %b}: {name} {len(m)} members, with a score {len(have)} ({100 * len(have) / len(m):.0f} of 100): { {f'{a:%b}': int(b) for a, b in have['quarter'].value_counts().sort_index().items()} }")
    print(f"scores used {uses:,}; used before their hour: {early}")


# ── the returns ──────────────────────────────────────────────────────────────────────────────────────────────────────
COST, TOP, BOOK, DRAWS, HALF = .003, 90, 20, 1000, .5                # a round trip; the first of our order; a book; random cuts; so much of a list must have a score
BOOKS = ("fifth 1", "fifth 2", "fifth 3", "fifth 4", "fifth 5", "the list", "the 90", "lower half", "upper half", "the 20", "20 after the drop", "20 of the upper half")
GAPS = (("highest less lowest fifth", "fifth 5", "fifth 1", True), ("highest fifth less the list", "fifth 5", "the list", False),
        ("the 90: upper less lower half", "upper half", "lower half", True), ("the 90: upper half less all", "upper half", "the 90", False),
        ("20 after the drop less the 20", "20 after the drop", "the 20", False), ("20 of the upper half less the 20", "20 of the upper half", "the 20", False))


def cut(v: np.ndarray, parts: int) -> np.ndarray:
    """1 (lowest) to `parts` for each value, 0 where there is none: place times parts over how many, rounded up. Equal values in the order they stand (by name)."""
    out = np.zeros(len(v), int)
    has = np.flatnonzero(np.isfinite(v))
    order = has[np.argsort(v[has], kind="stable")]
    out[order] = -(-parts * np.arange(1, len(order) + 1) // max(len(order), 1))
    return out


def books(v: np.ndarray, order: np.ndarray) -> dict[str, np.ndarray]:
    """The twelve groups of one month, as places in the list. v: each member's score, nan for none, members by name; order: those our rule may buy, best first."""
    fifths, halves, top = cut(v, 5), cut(v, 2), np.sort(order[:TOP])
    of_top = cut(v[top], 2)
    out = {f"fifth {k}": np.flatnonzero(fifths == k) for k in range(1, 6)}
    out |= {"the list": np.arange(len(v)), "the 90": top, "lower half": top[of_top == 1], "upper half": top[of_top == 2], "the 20": order[:BOOK],
            "20 after the drop": order[halves[order] != 1][:BOOK]}
    out["20 of the upper half"] = order[np.isin(order, out["upper half"])][:BOOK]
    return out


def turned(book: np.ndarray, before: np.ndarray | None, n: int) -> tuple[np.ndarray, float]:
    """Equal weights over `book` (columns of n) and half the sum of all changes in weight against the weights that stood before."""
    w = np.zeros(n)
    w[book] = 1 / max(len(book), 1)
    return w, float(np.abs(w - (0 if before is None else before)).sum() / 2)


def run(months: list[dict], values: list[np.ndarray], n: int) -> tuple[np.ndarray, np.ndarray]:
    """Return and turnover, groups x months. A month marked `fresh` is bought from cash; else the weights before are last month's as its prices left them."""
    gain, turn, stood = np.full((len(BOOKS), len(months)), np.nan), np.full((len(BOOKS), len(months)), np.nan), [None] * len(BOOKS)
    for m, (x, v) in enumerate(zip(months, values, strict=True)):
        b = books(v, x["order"])
        for k, name in enumerate(BOOKS):
            if not len(b[name]):
                stood[k] = None
                continue
            at = x["cols"][b[name]]
            w, turn[k, m] = turned(at, None if x["fresh"] else stood[k], n)
            gain[k, m] = x["r"][b[name]].mean()
            grown = np.zeros(n)
            grown[at] = w[at] * (1 + x["r"][b[name]])
            stood[k] = grown / grown.sum()
    return gain, turn


def gaps(gain: np.ndarray, turn: np.ndarray, after: bool) -> np.ndarray:
    """The six gaps x months. After costs: each group bears its own; where one side is sold against the other, the costs of both are taken off."""
    at, cost = {b: k for k, b in enumerate(BOOKS)}, COST * turn * after
    return np.array([gain[at[a]] - gain[at[b]] - cost[at[a]] + (-1 if sold else 1) * cost[at[b]] for _, a, b, sold in GAPS])


def ground(d: pd.DataFrame, prices: str, key: str) -> tuple[list[dict], list[str], pd.DatetimeIndex]:
    """Each rank day from April to December 2026: members with a close on the day of purchase, their newest known score, our order, the return to the next purchase."""
    from scripts.research import earnings_momentum as em
    s, h = em.page_inputs(prices, key, "2024-01")
    px, days = h["close"], sessions(prices)
    k, rows = known(days), rank_rows(days)
    q = em.Quick(None, s, h, signals=[int(i) for i in px.index.get_indexer(days[rows])])
    out, n = [], len(rows)
    for m, (i, (at, _month, order, buy, _hold, _sector)) in enumerate(zip(rows, q.months, strict=True)):
        who = members(key, days[i + 1] + pd.Timedelta(days=1))
        close = px.iloc[at + 1]
        names = sorted(c for c in who if c in q.at and np.isfinite(close[c]))
        cols = np.array([q.at[c] for c in names])
        end = q.months[m + 1][0] + 1 if m + 1 < n else len(px) - 1
        new = latest(d, k, days, i).reindex(names)
        place = {c: j for j, c in enumerate(cols)}
        ours = np.array([place[j] for j in order if j in place])
        out.append({"rank": px.index[at], "bought": px.index[at + 1], "end": px.index[end], "cols": cols, "names": names, "v": new["sue"].to_numpy(float), "quarter": new["quarter"].to_numpy(),
                    "ours": ours, "order": ours[buy[cols[ours]]], "r": q.ff[end, cols] / q.ff[at + 1, cols] - 1})
        out[-1]["counts"] = np.isfinite(out[-1]["v"]).mean() >= HALF and m + 1 < n
    first = next(m for m, x in enumerate(out) if x["counts"])
    for m, x in enumerate(out):
        x["fresh"] = m <= first
    return out, q.cols, days


def beside(real: float, chance: np.ndarray) -> str:
    low, middle, high = np.percentile(chance, [5, 50, 95])
    return f"{100 * real:6.2f} (chance {100 * low:6.2f} {100 * middle:6.2f} {100 * high:6.2f}; beats {int((chance < real).sum()):4d} of {len(chance)})"


def step_returns(d: pd.DataFrame, prices: str, out: Path) -> None:
    for key, name in LISTS.items():
        months, cols, _ = ground(d, prices, key)
        n, count = len(cols), np.array([x["counts"] for x in months])
        values = [x["v"] for x in months]
        gain, turn = run(months, values, n)
        line = {}                                                      # a random number for each company's quarter, kept until the next result
        ids = [np.array([line.setdefault((a, b), len(line)) if np.isfinite(v) else -1 for a, b, v in zip(x["names"], x["quarter"], x["v"], strict=True)]) for x in months]
        rng, draws, both = np.random.default_rng(DRAW), [], []
        for _ in range(DRAWS):
            number = np.append(rng.random(len(line)), np.nan)
            w = [number[i] for i in ids]
            g, t = run(months, w, n)
            draws.append((gaps(g, t, False), gaps(g, t, True)))
            both.append([shared(x, v) for x, v in zip(months, w, strict=True)])
        before, after, both = np.array([a for a, _ in draws]), np.array([b for _, b in draws]), np.array(both)
        print(f"\n{name}: months that count {int(count.sum())}: {', '.join(f'{x['end']:%b}' for x in months if x['counts'])}; purchased {months[0]['bought']:%d %b %Y} to {months[-1]['bought']:%d %b %Y}, last close {months[-1]['end']:%d %b %Y}")
        print(" return of each group, in 100: " + " | ".join(BOOKS))
        for m, x in enumerate(months):
            b = books(x["v"], x["order"])
            print(f"  {x['bought']:%d %b} to {x['end']:%d %b}{' ' if x['counts'] else '*'} " + " ".join(f"{100 * v:6.2f}" for v in gain[:, m]) + "; shares " + " ".join(str(len(b[k])) for k in BOOKS))
        print("  average        " + " ".join(f"{100 * v:6.2f}" for v in gain[:, count].mean(axis=1)))
        print("  after costs    " + " ".join(f"{100 * v:6.2f}" for v in (gain - COST * turn)[:, count].mean(axis=1)))
        late = count & ~np.array([x["fresh"] for x in months])
        print("  changed a month" + " ".join(f"{100 * v:6.1f}" for v in turn[:, late].mean(axis=1)))
        for g, (title, *_rest) in enumerate(GAPS):
            real, paid = gaps(gain, turn, False)[g], gaps(gain, turn, True)[g]
            print(f" {title}: average {beside(real[count].mean(), before[:, g, count].mean(axis=1))}; after costs {beside(paid[count].mean(), after[:, g, count].mean(axis=1))}; months above nought {int((real[count] > 0).sum())} of {int(count.sum())}")
            for m, x in enumerate(months):
                print(f"   {x['bought']:%d %b} to {x['end']:%d %b}{' ' if x['counts'] else '*'} {beside(real[m], before[:, g, m])}")
        own, moved_ = run(months, [our_place(x) for x in months], n)
        own = gaps(own, moved_, False)[:2]
        print(" looked at afterwards, not in the plan: fifths by our own order in place of SUE: " + "; ".join(
            f"{GAPS[g][0]} {100 * own[g][count].mean():.2f} ({' '.join(f'{100 * v:.2f}' for v in own[g][count])})" for g in (0, 1)))
        print(" how alike, each month: names in common of the 20 and the 20 after the drop, of the 20 and the 20 of the upper half, highest fifth among the 90 (by chance, the middle); rank correlation of SUE with our order")
        for m, x in enumerate(months):
            a = shared(x, x["v"])
            print(f"   {x['bought']:%d %b}{' ' if x['counts'] else '*'} {a[0]} ({np.median(both[:, m, 0]):.0f}), {a[1]} ({np.median(both[:, m, 1]):.0f}), {a[2]} ({np.median(both[:, m, 2]):.0f}) of {len(books(x['v'], x['order'])['fifth 5'])}; {with_ours(x):.2f}")
        pd.DataFrame(gain.T, columns=BOOKS, index=[f"{x['bought']:%Y-%m-%d}" for x in months]).to_csv(out / f"returns_{key}.csv")
        pd.to_pickle(months, out / f"months_{key}.pkl")


def shared(x: dict, v: np.ndarray) -> tuple[int, int, int]:
    b = books(v, x["order"])
    return tuple(len(np.intersect1d(b[p], b[q])) for p, q in (("the 20", "20 after the drop"), ("the 20", "20 of the upper half"), ("fifth 5", "the 90")))


def our_place(x: dict) -> np.ndarray:
    """Each member's place in our order as a number, the best the highest; nan for those our rule does not rank."""
    v = np.full(len(x["v"]), np.nan)
    v[x["ours"]] = -np.arange(len(x["ours"]), dtype=float)
    return v


def with_ours(x: dict) -> float:
    """The rank correlation of SUE with our order over the members that have both: 1, the same order."""
    both = pd.DataFrame({"sue": x["v"], "ours": our_place(x)}).dropna()
    return alike(both["sue"], both["ours"])


def main() -> None:
    quiet()
    prices, out = sys.argv[1], Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    step = sys.argv[3] if len(sys.argv) > 3 else "all"
    said = lambda text: print(f"\n== {text}", flush=True)  # noqa: E731
    if step in ("all", "figures") or not (out / "quarters.pkl").exists():
        said("a. the figures")
        figures(prices, out)
    t = pd.read_pickle(out / "quarters.pkl")
    d = scores(t, prices)
    if step in ("all", "score"):
        said("b. the score")
        step_score(t, prices, out)
    if step in ("all", "look"):
        said("b. the largest")
        step_look(t, d)
    if step in ("all", "filed"):
        said("b. as filed")
        step_filed(t, d, prices)
    if step in ("all", "hand"):
        said("b. twenty by hand")
        step_hand(t, prices)
    if step in ("all", "known"):
        said("c. the day it was known")
        step_known(d, prices, out)
    if step in ("all", "returns"):
        said("d. the returns")
        step_returns(d, prices, out)


if __name__ == "__main__":
    main()
