"""Prices that reach back, and the studies of past prices the pages quote.

`daily` joins NSE's long daily file (src/loaders/nse_long.py, weekly, since 2008) to the site's own closes, so a reading "since
October 2021" counts sessions. `rule_on_past_prices` is what the site holds of the January 2027 rules run on past prices: the two numbers
of data/backtest_reference.json, and the way there from data/rule_on_past_prices.json, both written every Sunday by the job "Backtest
reference" (scripts/build_rule_past.py says what each part of the second file holds). `counted` gives one part of it.

A part that is missing or old brings "not here yet" back in its place. `results_day` is a study counted once (scripts/build_results_day_study.py).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.core import once
from src.core.logger import logger
from src.engine.breadth import ma_warmup
from src.newlook.lib.book_figures import to_show

FILE = Path(__file__).resolve().parents[3] / "data" / "backtest_reference.json"
MONTHS = 14                 # of the site's own closes, by which the places are counted: every span to a year, and some weeks before
WEEKLY = FILE.with_name("rule_on_past_prices.json")
TESTED = FILE.with_name("backtest_page.json")       # the new Backtest page's own figures; there once that page is
OLD = 45                # days the weekly file may end before the site's last evening
A_FIFTH = 20            # % of the money in cash from which a month end is told
RESULTS_DAY = FILE.with_name("results_day_study.json")
# Three studies are counted on the server since 2010 or 2012 instead of 1998 (studies.py: bad_months, best_two, led_again).


def _held(path: Path) -> dict:
    from src.loaders import app_pack
    return json.loads(Path(app_pack.resolve(path)).read_text(encoding="utf-8"))


def counted(part: str, day: pd.Timestamp | None = None, path: Path | None = None) -> dict | None:
    """One part of what the rule did on past prices ("on_past_prices", "record_rule", "checks", "since_1999"); None when the file is missing,
    cannot be read or ends more than OLD days before `day`."""
    path = path or WEEKLY
    try:
        held = _held(path)
        if day is not None and (pd.Timestamp(day) - pd.Timestamp(held["prices_to"])).days > OLD:
            return None
        return dict(held[part]) if held.get(part) else None
    except FileNotFoundError:
        return None                     # the job has not written it yet
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        logger.warning("%s: %s could not be read (%s); the page says so.", path.name, part, type(exc).__name__)
        return None


def tested_since_1999(path: Path = TESTED) -> dict | None:
    """The fall since July 1999 as the Backtest page has it: {pct, from, low, back, since, to, at_once}, None without its file. It stands before the
    Sunday job's own count, so that no two pages tell two falls: that page lets a share that closed at its daily limit wait until it can be sold (S349),
    which the Sunday job's run does not. `at_once`: the fall when every such share is sold all the same; `other_days`:
    the smallest and the largest fall of the same rule bought on other days of the month."""
    try:
        whole = _held(path)
        deep, dealt = whole["R"]["jan"]["deep"], {q["setting"]: q["worst_fall"] for q in whole["locked"]}
        return {"pct": whole["own"]["sets"][0]["fall"], "from": deep["from"], "low": deep["low"], "back": deep["whole"], "since": min(q[1] for q in whole["buys"]),
                "to": whole["F"]["last"], "at_once": dealt["trade anyway"], "other_days": (whole.get("J") or {}).get("days")}
    except FileNotFoundError:
        return None
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        logger.warning("%s: the fall since 1999 could not be read (%s); the Sunday job's stands.", path.name, type(exc).__name__)
        return None


EXPECTED_LEAD = 5           # points a year before tax that we expect of the rule, a little under half of its past lead (S386, docs/archive/S386_ODDS/README.md)
SURE = 1.645 + .842         # a lead counts as told from luck at 5 in 100, and is found so in 8 of 10 cases


def years_to_tell(path: Path = TESTED) -> dict | None:
    """In how many years a lead of EXPECTED_LEAD stands clear of luck in 8 of 10 cases, to the nearest five: {"lead", "years"}. The sum behind the
    sentence of the Backtest page ("about 65 years"), from that page's own months since July 1999; None without its file."""
    try:
        months = pd.DataFrame([[r[1], r[3]] for r in _held(path)["months"]], columns=["rule", "index"]).astype(float)
        lead = np.log1p(months["rule"] / 100) - np.log1p(months["index"] / 100)
        swing = float(lead.std(ddof=0)) * 12 ** .5 * 100
        return {"lead": EXPECTED_LEAD, "years": int(5 * round((SURE * swing / EXPECTED_LEAD) ** 2 / 5))} if len(months) > 60 else None
    except FileNotFoundError:
        return None
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        logger.warning("%s: its months could not be read (%s); the Dashboard names no years for it.", path.name, type(exc).__name__)
        return None


def rule_by_weather(index: pd.Series, near: str, path: Path = TESTED) -> dict | None:
    """The rule's lead over the Nifty 500, in points a month, after months that ended with the index above and below its 200-day average: {"long": since
    2010, "near": since the month `near`, "near_from"}. From the months of the Backtest page's file (shares of the Nifty 500); None without it."""
    try:
        held = pd.DataFrame([[r[0], r[1] - r[3]] for r in _held(path)["months"]], columns=["month", "lead"])
    except (OSError, ValueError, KeyError, TypeError, IndexError):
        return None
    s = index.dropna().sort_index()
    above = (s > s.ewm(span=200, min_periods=DRAWN).mean())[DRAWN - 1:]      # the site's average: recent days count more
    above = above.groupby(above.index.to_period("M")).last()
    lead = pd.Series(held["lead"].to_numpy(float), index=pd.PeriodIndex(held["month"], freq="M"))
    before = pd.Series(above.reindex(lead.index - 1).to_numpy(), index=lead.index)
    halves = lambda a: [lead[a:][before[a:] == w] for w in (True, False)]  # noqa: E731
    long, late = halves("2010-01"), halves(near)
    if min(map(len, [*long, *late])) < 12:
        return None
    return {"long": [to_show(x.mean()) for x in long], "near": [to_show(x.mean()) for x in late], "near_from": near}


def in_cash(path: Path = TESTED) -> list[list]:
    """[[month, % of the money in cash at its end]]: each time a fifth or more of the rule's money lay idle since July 1999, its fullest month.
    Counted from the Backtest page's own month ends (Nifty 500), with that page's line of a fifth (S378). [] without its file."""
    try:
        spells, before = [], False
        for day, idle, _ in _held(path)["lists"]:
            if now := round(idle, 1) >= A_FIFTH:
                if not before:
                    spells.append([])
                spells[-1].append((idle, day[:7]))
            before = now
        return [[month, to_show(idle)] for idle, month in map(max, spells)]
    except FileNotFoundError:
        return []
    except (OSError, ValueError, KeyError, TypeError) as exc:
        logger.warning("%s: the money in cash could not be read (%s); the Guide says how few shares passed.", path.name, type(exc).__name__)
        return []


def rule_on_past_prices(path: Path = FILE, day: pd.Timestamp | None = None, *, way: bool = False) -> dict:
    """What the site holds of the rule on past prices: {"fell_pct", "index_fell_pct", "since", "to", "a_year_pct", "index_a_year_pct"}, {} without the file. `way`: with
    how it fell and came back by week, from the weekly file; left out when the two files do not tell of the same fall. `since_1999`: the fall since
    July 1999, the Backtest page's before the weekly file's."""
    try:
        run = _held(path)["total_market_universe"]
        out = {"fell_pct": to_show(-run["rule"][1] * 100, 1), "index_fell_pct": to_show(-run["total_market"][1] * 100, 1), "since": run["from"], "to": run["to"],
               "a_year_pct": to_show(run["rule"][0] * 100, 1), "index_a_year_pct": to_show(run["total_market"][0] * 100, 1)}
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        logger.warning("%s: the rule on past prices could not be read (%s); the page says so.", path.name, type(exc).__name__)
        return {}
    if way:
        told, early = (counted(k, day, path.with_name(WEEKLY.name)) for k in ("on_past_prices", "since_1999"))
        if told and abs(told["fall"]["pct"] + out["fell_pct"]) <= .2:
            out["way"] = told
        if tested := tested_since_1999(path.with_name(TESTED.name)):
            early = {**(early or {}), **tested}
        if early:
            out["since_1999"] = early
    return out


DRAWN = ma_warmup(200)      # 160: the average of 200 days stands in a picture once a share has so many closes


def average_200(closes: pd.Series, record: pd.Series | None) -> pd.Series:
    """The average of 200 days as every page prints it: the record's own, which the rule sells by (S373). `record`: the closes it is counted on. They
    begin at the end of September 2024, so until the average has forgotten its first day (400 sessions) the one over all `closes` stands."""
    of = lambda x: x.ewm(span=200, min_periods=DRAWN).mean()  # noqa: E731
    if record is None:
        return of(closes)
    own = of(record)
    if len(record) and record.index[0] > closes.index[0] + pd.Timedelta(days=10):
        at = record.index[400 if len(record) > 400 else min(DRAWN, len(record) - 1)]
        own = pd.concat([of(closes)[:at - pd.Timedelta(days=1)], own[at:]])
    return own


def results_day(path: Path = RESULTS_DAY) -> dict | None:
    """How many of 100 shares moved more than 5% against the Nifty 500 on the session that answered their results, and on any other; the years."""
    try:
        d = _held(path)
        return {"moved": to_show(d["moved_results_day"]), "other": to_show(d["moved_other_day"]), "since": int(d["from"][:4]), "to": d["to"]}
    except (OSError, ValueError, KeyError, TypeError) as exc:
        logger.warning("%s could not be read (%s); the page says so.", path.name, type(exc).__name__)
        return None


def one_block(frame: pd.DataFrame) -> pd.DataFrame:
    """The same closes in one piece of memory. Joined and re-indexed frames keep a piece for every company, and the ranking of a past day
    then takes seven times as long (1.1 s against 7.5 s for 14 days of the 750, 31 December 2026); the answers are the same."""
    once.step()
    return pd.DataFrame(frame.to_numpy("float64", copy=True), index=frame.index, columns=frame.columns)


def join(long: pd.DataFrame | None, own: pd.DataFrame, ours: pd.Timestamp | None = None) -> pd.DataFrame:
    """The long file's closes, then `own` after its last day. The two may stand on different splits, so each company's old part is
    put on `own`'s basis at the last day both have; a company the long file lacks keeps its own column.

    `ours`: from the day after this one the closes of `own` stand for themselves (`on_ours`)."""
    if long is None or long.empty:
        return one_block(own)
    long = long[long.index <= own.index[-1]].astype("float64")
    after = own[own.index > long.index[-1]]
    both = [c for c in own.columns if c in long.columns]
    a, b = long[both], own[both].reindex(long.index)
    common = a.where(b.notna()).ffill().iloc[-1]
    scale = (b.where(a.notna()).ffill().iloc[-1] / common).where(lambda s: s > 0).fillna(1.0)
    old = long.copy()
    old[both] = a * scale
    extra = own[[c for c in own.columns if c not in long.columns]].reindex(long.index)
    out = one_block(pd.concat([pd.concat([old, extra], axis=1), after.reindex(columns=[*old.columns, *extra.columns])]))
    return out if ours is None else on_ours(out, own, ours)


def on_ours(joined: pd.DataFrame, own: pd.DataFrame, ours: pd.Timestamp | None = None) -> pd.DataFrame:
    """`joined` (`join`) with the site's own closes from the day after `ours` on, by itself MONTHS before the last one; changed in place. The long file takes a
    very large dividend out of the older prices, and the site's own closes, by which the places are counted, do not: PTC India fell 17.6% in six
    months by the one and 27.0% by the other, and the middle power company 12.3% in a year on Market and 16.5% on Sectors (S415). So every span to a
    year is counted from these on all pages. Where the site has no close the joined one stands, on the site's basis; so do all older ones. A share
    begins with its first day in `joined`, as before: our own may hold closes of the other exchange from before it came to the NSE (`under_a_year`)."""
    ours = own.index[-1] - pd.DateOffset(months=MONTHS) if ours is None else ours
    both = [c for c in joined.columns if c in own.columns]
    near = joined.loc[joined.index > ours - pd.DateOffset(months=2), both]
    there = np.logical_or.accumulate(near.notna().to_numpy(), axis=0) | joined.loc[joined.index <= near.index[0], both].notna().any().to_numpy()
    mine = own[both].reindex(near.index)        # in one piece of memory (`one_block`): a third of a second less
    mine = pd.DataFrame(np.where(there, mine.to_numpy("float64"), np.nan), index=near.index, columns=mine.columns)
    by = (mine / near).where(lambda r: r > 0).ffill().bfill().fillna(1.0)
    first = near.index > ours
    if not first.any():
        return joined
    before = by[~first].iloc[-1] if (~first).any() else by.iloc[0]
    moved = before.index[(before - 1).abs() > 1e-9]
    if len(moved):
        joined.loc[joined.index <= ours, moved] *= before[moved]
    joined.loc[joined.index > ours, both] = mine[first].fillna((near * by)[first]).to_numpy()
    return joined


def daily(own: pd.DataFrame, wanted, since: str, filed: bool = False) -> tuple[pd.DataFrame, pd.Timestamp | None]:
    """(daily closes of `wanted` since `since`, the long file's last day). Without the long file, None and the site's own closes alone,
    which are daily for about the last year. `filed`: the long file's closes to its last day, as the counts of data/breadth_history.csv and the
    questions of past prices are made from them; else the last MONTHS are the site's own (`on_ours`)."""
    from src.loaders import nse_long
    once.step()
    wanted = sorted(set(wanted) | set(own.columns))
    long = nse_long.load_columns(wanted, start=pd.Timestamp(since))
    return join(long, own, None if filed else own.index[-1] - pd.DateOffset(months=MONTHS)), None if long is None or long.empty else min(long.index[-1], own.index[-1])


def trades_as_recorded(history: dict | None) -> bool:
    """Whether the record's past trades can be worked out on what they were worked out on: the lists of members (`history`) and NSE's own closes. Without
    one of them others come out, of other months, and nothing may be counted of them."""
    from src.loaders import nse_prices
    return bool(history) and nse_prices.load() is not None


def under_a_year(closes: pd.DataFrame, day: pd.Timestamp) -> int:
    """How many of these shares have less than a year of prices on the NSE. `closes`: what `daily` gives, which begins with a share's first day there; the
    ranking may hold older ones of the other exchange (TIMEX, on the NSE since 20 April 2026)."""
    return int((closes.apply(pd.Series.first_valid_index) > day - pd.DateOffset(years=1)).sum())
