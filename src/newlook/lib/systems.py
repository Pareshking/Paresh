"""The three lists the new pages follow, each with its own prices, ranking, book and plan.

app.py loads one system for a run: the one the address or Configuration names. A page that shows all three asks here for the
other two. They are made by the same steps from the same shared store, kept frames and published ranking; nothing is ranked
again unless the published ranking does not fit the prices, as in app.py. A list that cannot be read is None: the page says so.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from typing import Any

import pandas as pd

from src.core import code_reload, once
from src.core import startup_metrics as metrics
from src.core.logger import logger
from src.engine.extra_universe import SYSTEM_500, SYSTEM_750, SYSTEM_1000, SYSTEM_COMBINED, SYSTEM_NANO
from src.newlook.lib import at_hand, version

# The name of a list in the new pages' address and figures, in the order they are shown.
LISTS = {"total_market": SYSTEM_750, "nifty_1000": SYSTEM_1000, "nifty_500": SYSTEM_500, "smaller_companies": SYSTEM_NANO}
COUNTED = {SYSTEM_500}          # a list with no month on record yet: its finished months are counted from past prices on each reading (`ledger`), nothing is stored
FIRST = ("total_market",)       # what a reader sees first when nothing stands ready
RECORD = ("track_record.json", "track_record_1000.json", "track_record_500.json", "track_record_nano.json", "record_books.json")       # what a list's book and record read besides version.LISTS
# One ranking of each list for each state of the data (half a MB each): every page ranked two lists again after a start, 4 to 9 seconds each time (S440)
_RANKED: dict[str, tuple[tuple, pd.DataFrame]] = code_reload.PERSISTENT.setdefault("newlook_ranked", {})
FROZEN = pd.Timedelta(days=45)  # a list's first month is written into its record in the days after it: a list this young needs none yet


def _has_rows(path: str | Path) -> bool:
    """Is the table here, with a line below its names?"""
    try:
        with open(path, encoding="utf-8") as f:
            return bool(f.readline()) and bool(f.readline().strip())
    except (OSError, ValueError):
        return False


def without_nse() -> bool:
    """Is one of the three files missing, or without a row, that the record's prices are made of (src/loaders/nse_prices.py, `load`)?"""
    from pyarrow import parquet

    from src.loaders import nse_prices
    try:
        closes, actions = nse_prices.closes_path(), nse_prices.DIR / "actions.parquet"
        return closes is None or not (nse_prices.DIR / "notes.json").stat().st_size or min(parquet.read_metadata(f).num_rows for f in (closes, actions)) == 0
    except (OSError, ValueError):
        return True


@dataclass
class System:
    """One list's inputs, as app.py hands them to a page, and what the site's own functions make of them."""
    system: str
    ranking: pd.DataFrame
    deep: pd.DataFrame                      # the closes the book and its record read (deep_adj_close)
    volume: pd.DataFrame | None
    benchmark: pd.Series | None             # the Nifty 500 the record is kept against
    prices: pd.DataFrame | None = None      # the closes the ranking reads: `deep` with NSE's own closes in its gaps (adj_close)

    @cached_property
    def as_of(self) -> pd.Timestamp:
        from src.ui.formats import session_of
        return session_of(self.deep)

    @cached_property
    def _bench(self) -> pd.Series | None:
        """The record's run ends where its index ends (model_record._align_benchmark_to_price_as_of). When the index's close of the day
        has not come yet, its last one stands in, so that the list's own value of the day is there; no page here prints this index."""
        b = self.benchmark
        if b is None or not len(b) or b.index[-1] >= self.as_of:
            return b
        logger.info("New look: the Nifty 500 ends on %s, the %s prices on %s.", b.index[-1].date(), self.system, self.as_of.date())
        return pd.concat([b, pd.Series([b.dropna().iloc[-1]], index=[self.as_of], name=b.name)])

    @cached_property
    def unread(self) -> str | None:
        """The file without which this list's shares and its record are not known, None when all are here. The site's own functions go on without it: with no
        record of the finished months they begin a new one a month ago, with no lists of members they buy from today's companies, with no list of
        holidays they still hold last month's shares on the last day of a month. Those are the figures of another list, so a page asks here first and
        says that the list could not be read. With no industries of the shares that left the index they stop; without NSE's own closes they work the
        months before the live ones out on other prices, and other shares are bought in them."""
        from src.core.config import TV_CLASSIFICATION_FILE
        from src.engine.systems import inception, ledger_path, membership_for
        from src.loaders import app_pack, nse_calendar
        began = inception(self.system)
        lack = "the lists of its members" if membership_for(self.system) is None else None
        try:
            kept = self._kept
        except (OSError, ValueError) as exc:        # a record cut short, or another file under its name: this list's, not the page's (S446)
            logger.warning("New look: the record of the %s list cannot be read: %s.", self.system, exc)
            lack = ledger_path(self.system).name
        else:
            if self.system not in COUNTED and not kept.get("months") and self.as_of > began.end_time + FROZEN:
                lack = ledger_path(self.system).name
        for path, here in ((nse_calendar.HOLIDAYS, len(nse_calendar._lists()[0]) > 0), (Path(TV_CLASSIFICATION_FILE), _has_rows(app_pack.resolve(TV_CLASSIFICATION_FILE)))):
            lack = lack or (None if here else path.name)
        if not lack and without_nse():
            lack = "NSE's closes, or the splits and dividends beside them, for its worked-out months"
        if lack:
            logger.warning("New look: the shares and the record of the %s list are not told: %s not here.", self.system, lack)
        return lack

    @cached_property
    def _book(self) -> tuple[pd.DataFrame, dict]:
        from src.ui.canonical_book import REQUIRED_BOOK_COLUMNS, current_book
        if self.unread:         # no shares and no record rather than those of another list, or an error on a page that does not ask `unread` (Guide, Data)
            return pd.DataFrame(columns=list(REQUIRED_BOOK_COLUMNS)), {}
        return current_book(self.deep, self._bench, self.system)

    @property
    def book(self) -> pd.DataFrame:
        return self._book[0]

    @property
    def record(self) -> dict:
        return self._book[1] or {}

    @cached_property
    def _kept(self) -> dict | None:
        """The record as its file holds it; None for a list of COUNTED whose file is not here or holds no month yet."""
        from src.engine.systems import inception, ledger_path
        from src.engine.track_record import load_ledger
        path = ledger_path(self.system)
        if self.system in COUNTED and not path.exists():
            return None
        held = load_ledger(path, inception(self.system))
        return held if held.get("months") or self.system not in COUNTED else None

    @cached_property
    def ledger(self) -> dict:
        from src.engine.systems import inception
        return self._kept if self._kept is not None else self._counted(inception(self.system))

    def _counted(self, began: pd.Period) -> dict:
        """The finished months of a list whose record has not begun, from its own curve: what the monthly freeze would write for them (S446), in memory only."""
        from src.engine import systems as engine
        from src.engine.track_record import empty_ledger, finalize_months
        run = self.record
        if run.get("equity_curve") is None:
            return empty_ledger(began)
        return finalize_months(empty_ledger(began), run["equity_curve"], run["benchmark"], fingerprint=None, as_of=self.as_of,
                               pit_from=(run.get("stats") or {}).get("pit_from"), recorded_from=engine.recorded_from(self.system))[0]

    @cached_property
    def series(self):
        """src/ui/book_series.BookSeries: the book's value each day, and the table of its holdings."""
        from src.core.config import MODEL_BOOK_CAPITAL
        from src.ui.book_series import book_series
        return in_cash(self) if self.emptied else book_series(self.book, self.record, self.ledger, self.ranking, self.deep, self._bench, MODEL_BOOK_CAPITAL)

    @cached_property
    def emptied(self) -> dict | None:
        """{"day": the close at which its last shares were sold, "sold": how many} for a list that holds none: every one was past a line and
        no share passed the filters, as at the end of October 2008. None for a list that holds shares, and for one that has not begun."""
        trades = self.record.get("tradebook")
        if len(self.book) or trades is None or not len(trades) or not self.record.get("live_meta"):
            return None
        sold = trades[trades["Action"].astype(str).str.contains("SELL")]
        day = pd.Timestamp(sold["Period Start"].max())
        return {"day": f"{day:%Y-%m-%d}", "sold": int((sold["Period Start"] == sold["Period Start"].max()).sum())}

    @cached_property
    def rules(self):
        """The rules the next check sells by (S329)."""
        from src.engine.exit_watch import rules_at
        from src.ui.sell_rules import next_check
        return rules_at(next_check(self.as_of))

    @cached_property
    def assessed(self) -> pd.DataFrame:
        from src.engine.exit_watch import assess
        return assess(self.ranking, self.book["Symbol"].tolist(), self.rules, day=self.as_of)

    @cached_property
    def plan(self):
        """The plan Actions shows: sells, buys, holds, next in line. A list in cash sells nothing; what it would buy is not planned here."""
        from src.engine.actions import Plan
        from src.engine.rebalance_calendar import next_rebalance
        from src.ui.model_plan import model_plan
        return Plan([], [], [], []) if self.emptied or self.unread else model_plan(self.book, self.record, self.ranking, self.deep, self._bench, self.system,
                          next_rebalance(self.as_of)[0], self.ledger)


def in_cash(y: System):
    """The value of a list that holds no share: its record to the sale of the last ones, then the same sum each day; no row of holdings."""
    from src.core.config import MODEL_BOOK_CAPITAL
    from src.ui.book_series import BookSeries
    from src.ui.views.portfolio_view import build_portfolio_history
    history = build_portfolio_history(y.record, MODEL_BOOK_CAPITAL, y.ledger, y.record["live_meta"])
    worth, index = history["equity_daily"], history["benchmark_daily"]
    after = y.deep.index[(y.deep.index > worth.index[-1]) & (y.deep.index <= y.as_of)]
    worth = pd.concat([worth, pd.Series(float(worth.iloc[-1]), index=after)])
    bench = None if y._bench is None else pd.to_numeric(y._bench, errors="coerce").dropna()[:y.as_of]
    if bench is not None and len(bench[:index.index[-1]]):
        index = pd.concat([index, bench.reindex(after, method="ffill") / float(bench[:index.index[-1]].iloc[-1]) * float(index.iloc[-1])])
    none = pd.DataFrame({c: pd.Series(dtype=object if c == "Symbol" else float) for c in ("Symbol", "Shares", "Weight %", "Return since Entry %", "Current Value (\u20b9)")})
    return BookSeries(equity=worth, benchmark=index, value=float(worth.iloc[-1]), holdings=0.0, table=none, history=history, prices=y.deep[:y.as_of],
                      benchmark_close=bench, as_of=y.as_of)


def prepared(ranking: pd.DataFrame, prices: pd.DataFrame, deep: pd.DataFrame, system: str) -> pd.DataFrame:
    """A published ranking as app.py makes it ready for a page: the average a holding is kept above, the one all-time
    high, and the sector the plan caps by."""
    from src.engine.actions import system_industry
    from src.engine.exit_watch import with_exit_average
    from src.engine.model_record import average_closes, nse_cap_since
    from src.loaders.closes_beside import with_highs
    from src.loaders.nse_classification import fetch_sector_map
    from src.loaders.tv_loader import load_tv_classification
    from src.ui.formats import session_of, to_session

    tv = load_tv_classification()
    ranking = ranking.copy(deep=False)
    for ours, theirs in (("TV_Sector", ""), ("TV_Industry", ranking.get("Industry", ""))):
        ranking[ours] = ranking["Symbol"].map(lambda s, c=ours: tv.get(s, {}).get(c, "")) if tv else theirs
    session = session_of(prices)
    ranking = with_highs(with_exit_average(ranking, to_session(average_closes(deep, system), session)), to_session(prices, session))
    if system in (SYSTEM_NANO, SYSTEM_COMBINED):
        since, nse = nse_cap_since(system), None
        if since is not None and len(prices) and prices.index.max() >= since:
            nse = ranking["Symbol"].astype(str).str.upper().map(fetch_sector_map())
        ranking["Industry"], ranking["TV_Sector"] = (
            system_industry(ranking["Industry"], ranking["TV_Sector"], system, nse),
            system_industry(ranking["Industry"], ranking["TV_Sector"], system))
    return ranking


def state() -> tuple:
    """A name for everything a list, its ranking, its book and its record are made from. The record's files by their state on the disk, not read: a page
    that does not name them must not open them (scripts/newlook_night.py)."""
    def at(name: str) -> tuple | None:
        try:
            s = os.stat(version.held(name))
            return s.st_size, s.st_mtime_ns, s.st_ino
        except OSError:
            return None
    return version.of("lists", ()), tuple(at(n) for n in RECORD)


def load(system: str, benchmark: pd.Series | None) -> System | None:
    """A list as app.py's load_all_data makes it, on the site's own settings: the published ranking when its contract is the
    one these prices ask for, else ranked here (a night's member change can come after the ranking), once for each state of the data.
    None without prices."""
    from src.core.config import DEFAULT_LOOKBACK_WEIGHTS
    from src.engine import pipeline
    from src.engine.corporate_actions import adjust_ohlc, load_events
    from src.loaders import extra_universe_loader as extra, ranking_store, screener_cache, shared_prices
    from src.loaders.indices_loader import fetch_indices_data
    from src.loaders.mcap_loader import fetch_market_caps
    from src.ui.views.config_view import DEFAULT_INDICES

    made_from = state()
    base = fetch_indices_data(list(DEFAULT_INDICES))      # for the smaller companies too: who is in the 750 is not ranked among them (S451)
    members = extra.system_universe(system, base, extra.extra_members(system))
    symbols = members["Symbol"].unique().tolist()
    key = pipeline.symbols_fingerprint(symbols)
    store, revision = screener_cache.configured()
    _, frames, deep, _ = shared_prices.resolved(revision, key, store, symbols)
    if frames is None or deep is None:
        return None
    events = load_events()
    moved, applied = adjust_ohlc({"adj_close": frames.adj_close, "close": frames.close}, events)
    prices, close = moved["adj_close"], moved["close"]
    pushed, any_deep = adjust_ohlc({"close": deep}, events)
    deep = pushed["close"] if any_deep else deep
    held = _RANKED.get(system)
    if held is not None and held[0] == made_from:
        return System(system, own_values(held[1].copy(deep=False), prices), deep, frames.volume, benchmark, prices)
    total = sum(DEFAULT_LOOKBACK_WEIGHTS)
    weights = tuple(w / total for w in DEFAULT_LOOKBACK_WEIGHTS)
    ranking, terms = ranking_store.fetch_snapshot(system=system)
    fits, why = (False, "none published") if ranking is None else ranking_store.matches(terms, ranking_store.ranking_terms(
        price_fingerprint=pipeline.price_fingerprint(prices), price_source=frames.source,
        price_as_of=pipeline.ranking_as_of(prices), symbols_fingerprint=key, weights=weights, universe=sorted(symbols),
        applied_actions=applied))
    metrics.note(f"newlook_list_{system}", "published" if fits else f"ranked here: {why}")      # read after a month's lock (S418, S430 row 11)
    if not fits:
        logger.info("New look: the %s list is ranked here (%s).", system, why)
        core, more = extra.split_symbols(system, members)
        caps = fetch_market_caps(list(core), force_refresh=False) if core else pd.Series(dtype=float)
        caps = pd.concat([caps, extra.system_market_caps(more)]) if more else caps
        engine = pipeline.build_engine(prices, close, close, close, frames.volume, members, caps, corporate_actions=applied)
        ranking = pipeline.rank_with_weights(engine, weights, members, caps, close)[1]
    ranking = prepared(ranking, prices, deep, system)
    if state() == made_from:            # else something new came in while it was ranked
        _RANKED[system] = (made_from, ranking.copy(deep=False))
    return System(system, own_values(ranking, prices), deep, frames.volume, benchmark, prices)


def own_values(ranking: pd.DataFrame, prices: pd.DataFrame | None) -> pd.DataFrame:
    """The list with each company's value by its own number of shares where the exchange's list has not all of them yet: the exchange's value of Granules was
    20,274 crore on 1 January 2027, on 24.78 crore shares; the company had filed 27.28 (S461). Nothing is ranked or chosen by it here: who is large enough
    for the list of smaller companies is settled before, by the exchange's value.

    The market values come in the evening's first job, the list's new numbers of shares in a later one: on the evening the exchange takes up the missing
    shares, its value has them and our copy of its list does not yet. A value that is the close times the company's own number is right as it is."""
    from src.loaders import share_counts
    if prices is None or not len(prices) or not {"Symbol", "Market Cap (Cr)"} <= set(ranking.columns):
        return ranking
    both = share_counts.beside_the_list(prices.index[-1])
    value, close = pd.to_numeric(ranking["Market Cap (Cr)"], errors="coerce"), ranking["Symbol"].map(prices.iloc[-1]).astype(float)
    own = ranking["Symbol"].map({s: n for s, (_, n) in both.items()}).astype(float)
    there = (value / close / own - 1).abs() <= share_counts.SAME
    times = (own / ranking["Symbol"].map({s: n for s, (n, _) in both.items()}).astype(float)).where(~there).fillna(1.0)
    return ranking if (times == 1).all() else ranking.assign(**{"Market Cap (Cr)": value * times})


def _whole(y: Any) -> bool:
    """Whether nothing was missing when it was asked; a list that lacked a file is read again (`unread`)."""
    return not getattr(y, "__dict__", {}).get("unread")


def _read(system: str, benchmark: pd.Series | None) -> System | None:
    """The list as the page made before this one left it, with what was worked out from it, or read now."""
    return at_hand.of(system, state, lambda: load(system, benchmark), _whole)


def all_of(site: Any, *names: str) -> dict[str, System | None]:
    """{name in the new pages: its inputs} for the three lists, or those named; the one app.py loaded is taken as it is. Of one making each list is
    loaded once, with what is made of it: the first part of a page, the page and its table of names are of the same ones (src/core/once.py)."""
    from src.core.config import DEFAULT_LOOKBACK_WEIGHTS
    from src.ui.views.config_view import DEFAULT_INDICES

    benchmark = site.benchmark()
    total = sum(DEFAULT_LOOKBACK_WEIGHTS)
    # `indices`: the reader's own, told by frame.py; the count runs in a thread of its own, where st.session_state is empty and every reader's read as the site's (S440)
    ours = tuple(round(w, 6) for w in site.weights) == tuple(round(w / total, 6) for w in DEFAULT_LOOKBACK_WEIGHTS) and \
        list(getattr(site, "indices", None) or DEFAULT_INDICES) == list(DEFAULT_INDICES)
    now = state()
    ours = ours and getattr(site, "state", None) in (None, now)       # app.py read its prices before new ones came: the list is read here
    out: dict[str, System | None] = {}
    for name, system in ((n, LISTS[n]) for n in names or LISTS):
        if system == site.system and ours and at_hand.there(system, now, _whole) is None:      # a reader's own weights or indices never reach another reader's page
            out[name] = System(system, own_values(site.ranking, getattr(site, "prices", None)), site.deep_prices, site.volume, benchmark, getattr(site, "prices", None))
            continue
        for again in (True, False):
            try:
                out[name] = once.of(("list", system), lambda system=system: _read(system, benchmark))
                break
            except Exception as exc:  # noqa: BLE001 - one list that cannot be read costs that list, not the page
                if again:           # another reader's run may just have emptied src/ for new code: the second time it is there (S427)
                    logger.info("New look: the %s list is read once more (%s: %s).", system, type(exc).__name__, exc)
                    continue
                logger.exception("New look: the %s list could not be read.", system)
                once.amiss()
                out[name] = None
    return out
