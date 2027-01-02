"""Every share the new pages can be asked about: the ranked ones of the four lists, the other listed ones, those that left, with their
closes and their changes. Read once for Watchlist and Data; the table of names alone (`names`) serves the Guide too and is kept."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd

from src.core import disk_memo
from src.core.logger import logger
from src.newlook.lib import at_hand, changes, listed, past_prices, systems, version
from src.newlook.lib.book_figures import iso, number

MARKET = "nifty_total_market"
FIRST = pd.Timestamp("2012-02-21")                            # of NSE's index file
YEARS = 4                       # of trading days the pages look back at the most; the index began in October 2021
LISTS = ("total_market", "nifty_1000", "smaller_companies", "nifty_500")      # the pages read some figures by their place here (Guide, Watchlist): a new list goes last
OWN_SHARES = LISTS[:3]          # the lists with shares no other one has: every share of the Nifty 500 stands in the first
ORDER = ("total_market", "smaller_companies", "nifty_1000", "nifty_500")      # whose place a share shows that stands in two of them
FILES = ("nse_indices_history.parquet", "nse_indices_recent.csv", "corporate_actions_log.json", "nse_prices/actions.parquet", "nse_prices/notes.json",
         "reference/nse/equity_l.csv", "reference/nse/symbolchange.csv", "reference/nse/namechange.csv", "reference/nse/MANIFEST.json",
         "reference/nse/isin_history.csv", "closes_beside.csv")


# The indices our lists and their sizes stand beside, and their names in the files the site keeps of a few indices alone (benchmark_indices.csv). The closes are the same.
ALONE = {"nifty_total_market": "nifty_total_market", "nifty_microcap_250": "microcap250", "nifty500_momentum_50": "nifty500_mom50", "nifty_50": "nifty50",
         "nifty_midcap_150": "midcap150", "nifty_smallcap_250": "smallcap250"}


def indices(day: pd.Timestamp):
    """NSE's indices to `day` (the site's copy: src/ui/indices_data.py, `frames`). When its older part or its last weeks are not here, the closes of the
    indices our lists stand beside come from the files the site keeps of those alone; what one of them costs for a profit is then not told, and no
    other index has a close there."""
    from dataclasses import replace

    from src.loaders import benchmark_indices, benchmark_store, total_market
    from src.newlook.lib.market_figures import SINCE
    from src.ui.indices_data import frames
    held = frames()
    if held is not None:
        held = held.until(day)
        if len(held.close) and held.close.index[0] <= SINCE and held.close.index[-1] >= day:
            return held
    have = {k: benchmark_indices.series(v) for k, v in ALONE.items()} | {MARKET: total_market.total_market(), "nifty_500": benchmark_store.read().get("nifty500", pd.Series(dtype=float))}
    have = pd.DataFrame({k: s.dropna() for k, s in have.items() if len(s)})
    have = have[(have.index >= FIRST) & (have.index <= day)]
    if held is None:
        if have.empty:
            raise ValueError("the index closes could not be read")
        from src.engine.indices_page import Frames
        held = Frames(*(pd.DataFrame(index=pd.DatetimeIndex([]), columns=have.columns, dtype=float) for _ in range(4)))
    logger.warning("New look: NSE's index file holds %s; the closes of %s come from the files of those alone.", f"{iso(held.close.index[0])} to {iso(held.close.index[-1])}" if len(held.close) else "no day", ", ".join(have.columns))
    short = not len(held.close) or held.close.index[0] > SINCE
    return replace(held, close=held.close.combine_first(have), **({"pe": held.pe[:0]} if short else {}))


@dataclass
class Everybody:
    lists: dict[str, systems.System | None]
    day: pd.Timestamp
    sessions: pd.DatetimeIndex
    index: pd.Series                    # the market's index to the day
    shares: listed.Listed
    changed: pd.DataFrame               # splits, free shares, parts split off (lib/changes.py)
    printed: pd.DataFrame               # closes as printed on their day, of the shares that changed
    ranked: pd.DataFrame                # daily closes since 2019 of the ranked shares
    beside: pd.DataFrame                # the last fourteen months of every other share the site has a price for
    waiting: dict[str, list] = field(default_factory=dict)
    names: dict[str, Any] = field(default_factory=dict)      # NAMES of the pages


def ends(frame: pd.DataFrame) -> dict[str, tuple[pd.Timestamp, float]]:
    """{share: (the day of its last close, that close)}, of the shares with one."""
    there = frame.notna().to_numpy()
    if not there.size:
        return {}
    held, at = there.any(axis=0), len(there) - 1 - there[::-1].argmax(axis=0)
    values, days = frame.to_numpy("float64"), frame.index
    return {s: (days[at[i]], float(values[at[i], i])) for i, s in enumerate(frame.columns) if held[i]}


def with_the_last(beside: pd.DataFrame, printed: pd.DataFrame, changed: pd.DataFrame) -> pd.DataFrame:
    """`beside` carried on with the closes NSE printed since each share's last one there. One that split in those days begins at the day of it, so
    that no change of a week is counted across it."""
    split = changed[(changed["kind"] != "dividend") & changed["code"].isin(printed.columns)].groupby("code")["date"].max() if len(changed) else pd.Series(dtype="datetime64[ns]")
    if printed.empty:
        return beside
    out = beside.reindex(beside.index.union(printed.index))
    never, last = pd.Timestamp("1900-01-01"), {s: d for s, (d, _) in ends(beside).items()}
    after = np.array([max(last.get(s, never) + pd.Timedelta(days=1), split.get(s, never)) for s in printed.columns], dtype="datetime64[ns]")
    new = printed.reindex(out.index)
    new = new.where(out.index.to_numpy()[:, None] >= after)
    new = new.loc[:, new.notna().any()]
    new = new.where(new.notna(), out.reindex(columns=new.columns))
    return pd.concat([out.drop(columns=[s for s in new if s in out.columns]), new], axis=1)


def closes(lists: dict[str, systems.System | None], day: pd.Timestamp, codes, changed: pd.DataFrame | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(daily closes since 2019 of the ranked shares, the last fourteen months of every share the site has a price for; of the listed shares it keeps no
    prices of, the exchange's closes of the last days, as printed)."""
    from src.loaders import closes_beside, nse_long, price_source, screener_cache
    own = None
    for y in lists.values():
        if y is not None:
            more = y.prices if own is None else y.prices[[c for c in y.prices.columns if c not in own.columns]].reindex(own.index)
            own = more if own is None else pd.concat([own, more], axis=1)
    own = own[:day]
    ranked = past_prices.daily(own, [], "2019-01-01")[0]
    more = [s for s in dict.fromkeys(codes) if s not in ranked.columns]
    since = day - listed.GONE
    exchange = nse_long.load_columns(more, start=since)
    held = price_source.from_screener(screener_cache.configured()[0])
    held = None if held is None else held.close[since:day]
    beside = pd.DataFrame(index=ranked.index[ranked.index >= since]) if exchange is None or exchange.empty else exchange[:day].astype(float)
    if held is not None:        # the exchange's own closes first; the store's where it has none
        extra = held[[s for s in more if s in held.columns]]
        both = [s for s in extra.columns if s in beside.columns]
        index = beside.index.union(extra.index)
        beside = beside.reindex(index)
        theirs, mine = ends(extra[both]), ends(beside[both])
        later = [s for s in both if s not in mine or theirs.get(s, (since,))[0] > mine[s][0]]
        beside[later] = extra[later].reindex(index)
        beside = pd.concat([beside, extra[[s for s in extra.columns if s not in both]].reindex(index)], axis=1)
    if changed is not None:
        lately, asked = closes_beside.lately(day), set(codes)           # also of a share a list knows and cannot rank yet
        beside = with_the_last(beside, lately[[s for s in lately.columns if s in asked]], changed)
    return ranked, beside


def of_the_day(site: Any, page: str, first: bool = False) -> tuple[dict[str, systems.System | None], pd.Timestamp, pd.DatetimeIndex, pd.Series]:
    """(the four lists, None for one that is not here or stands on another day; the day of the prices; the market's trading days to
    it; the market's index). `first`: only the Nifty Total Market's list."""
    lists = {k: None for k in LISTS} | systems.all_of(site, *(systems.FIRST if first else ()))
    tm = lists["total_market"]
    if tm is None:
        raise ValueError("the prices of the Nifty Total Market's shares could not be read")
    day = tm.as_of
    for k in [k for k, y in lists.items() if y is not None and y.as_of != day]:
        logger.warning("New look: the %s list has prices to %s, %s to %s; its shares stand without a place.", k, iso(lists[k].as_of), page, iso(day))
        lists[k] = None
    index = indices(day).close[MARKET].dropna()
    return lists, day, trading_days(index.index[index.index <= day], tm.prices.index, day), index


def market_at(index: pd.Series, day: pd.Timestamp) -> float:
    """The market's index at the close of `day`, or of the last trading day before it. NaN when its file ends sooner: the close it ends with is of
    another day, and a change counted to it is not told beside a share's own."""
    return float(index.asof(day)) if len(index) and index.index[-1] >= day else float("nan")


def market_moved(index: pd.Series, day: pd.Timestamp, months) -> dict[int, float]:
    """{months: the market's change over them to the close of `day`, %; NaN when its file ends sooner}."""
    return {m: float(market_at(index, day) / index.asof(day - pd.DateOffset(months=m)) - 1) * 100 if len(index) else float("nan") for m in months}


def trading_days(held: pd.DatetimeIndex, prices: pd.DatetimeIndex, day: pd.Timestamp) -> pd.DatetimeIndex:
    """The market's trading days to `day`: those of the index's file (`held`); where it ends before the prices do, the days of the prices; where its
    older part is not here, the days of the site's long file of the Nifty 50."""
    from src.loaders import benchmark_store
    if not len(held) or held[-1] != day:
        logger.warning("New look: the index closes end on %s, the prices on %s.", iso(held[-1]) if len(held) else "no day", iso(day))
        late = prices[(prices <= day) & (prices > held[-1])] if len(held) else prices[prices <= day]
        held = held.append(late).union(pd.DatetimeIndex([day]))
    if held[0] > day - pd.DateOffset(years=YEARS):
        logger.warning("New look: the index closes begin on %s; the trading days before it are those of the Nifty 50.", iso(held[0]))
        long = benchmark_store.read().index
        held = long[long < held[0]].union(held)
    return held


def read(site: Any, page: str, first: bool = False) -> Everybody:
    """`first`: only the Nifty Total Market's own shares; what is said of the others is that they are still being read. The whole is at hand for the page
    made after this one, unless a list was missing."""
    if first:
        return _read(site, page, True)
    return at_hand.of("everybody", lambda: (systems.state(), _version()), lambda: _read(site, page), lambda e: all(e.lists.values()))


def _read(site: Any, page: str, first: bool = False) -> Everybody:
    lists, day, sessions, index = of_the_day(site, page, first)
    ranking = pd.concat([y.ranking for k in ORDER if (y := lists[k]) is not None]).drop_duplicates("Symbol")
    ranking = ranking.sort_values("Market Cap (Cr)", ascending=False, kind="stable")
    shares = listed.Listed(ranking.set_index("Symbol")["Company Name"], day)
    changed, printed = (pd.DataFrame(columns=changes.COLS), pd.DataFrame()) if first else changes.table(day)
    ranked, beside = closes(lists, day, [] if first else [*shares.others, *(printed.columns if len(printed) else ())], None if first else changed)

    last = {s: end for s, end in ends(printed).items() if s not in shares.ranked.index}
    for s, end in ends(beside).items():
        if s not in shares.others and (s not in last or end[0] > last[s][0]):
            last[s] = end
    waiting = {r.code: [r.kind, iso(r.date), *([ended] if (ended := changes.ENDED.get((r.code, iso(r.date)))) else [])] for r in changed.itertuples() if r.status == "waiting"}
    names = shares.table([[*g, waiting.get(g[0], 0)] for g in shares.gone(last)])
    if not first and all(lists.values()):
        disk_memo.get("newlook_names", _version(), lambda: names, slot="names")
    return Everybody(lists, day, sessions, index, shares, changed, printed, ranked, beside, waiting, names)


# ── the rows of shares no list ranks ──────────────────────────────────────────

def unranked(all_: Everybody) -> pd.DataFrame:
    """The closes of every listed share without a place: those the lists leave out, and those a list holds the prices of and that are too young for a place."""
    young = [s for s in all_.shares.others if s in all_.ranked.columns and s not in all_.beside.columns]
    return all_.beside if not young else pd.concat([all_.beside, all_.ranked.loc[all_.day - listed.GONE:, young]], axis=1).sort_index()


WIDEST = .205           # the exchange's widest limit of a day: a larger step in a price we cannot check is no change of the week


def beside_rows(shares: listed.Listed, closes: pd.DataFrame, sessions: pd.DatetimeIndex, waiting: dict[str, list]) -> dict[str, dict]:
    """The listed shares no list of this site ranks: close, the week's change, the day of the last close when that is not today's, its first
    day where no close is held."""
    day, seven = sessions[-1], sessions[sessions <= sessions[-1] - pd.Timedelta(days=7)][-1]
    week = closes.loc[seven:day]
    out = {}
    for s in shares.others:
        row: dict[str, Any] = {}
        p = closes[s].dropna() if s in closes.columns else closes.iloc[:0, 0]
        if p.empty:
            first = shares.nse["first"].get(s)
            if pd.notna(first) and first > day - pd.DateOffset(years=1):
                row["first"] = iso(first)
        else:
            row["close"] = number(p.iloc[-1], 2)
            if p.index[-1] != day:
                row["last"] = iso(p.index[-1])
            else:
                w = week[s].dropna()
                if w.index[0] == seven and (w.pct_change().abs().iloc[1:] <= WIDEST).all():
                    row["w"] = round((float(w.iloc[-1]) / float(w.iloc[0]) - 1) * 100, 1) + 0.0
        if s in waiting:
            row["why"] = waiting[s]
        if s in shares.nse.index and shares.nse["series"][s] in listed.FOR_DELIVERY:
            row["dl"] = 1
        out[s] = row
    return out


def send_on(rows: dict[str, Any], names: dict[str, Any], printed: pd.DataFrame) -> None:
    """Adds to `rows` where a code leads that is no share of its own any more: {"to": [codes]}; of a company that became two shares its last
    printed close before that day too."""
    for t in names["two"]:
        rows[t["typed"]] = {"to": t["into"]}
        p = printed[t["typed"]] if t["typed"] in printed.columns else printed.get(t["into"][0])
        p = None if p is None else p[:pd.Timestamp(t["date"]) - pd.Timedelta(days=1)].dropna()
        if p is not None and len(p):
            rows[t["typed"]] |= {"before": number(p.iloc[-1], 2), "day": iso(p.index[-1])}
    for old, now in names["oc"].items():
        rows.setdefault(old, {"to": [now]})
    for now in names["nc"].items():
        rows.setdefault(now[1], {"to": [now[0]]})


def _version() -> str:
    return version.of("names", FILES)


def names(site: Any, page: str) -> dict[str, Any]:
    """The table of names, kept until a night's new prices or files."""
    return disk_memo.get("newlook_names", _version(), lambda: read(site, page).names, slot="names")
