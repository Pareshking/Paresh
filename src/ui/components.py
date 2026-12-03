"""Pieces several pages share: the header and its page menu, the Screener's signal chips, the data-freshness
items and notices, the gap count and the foot line every page ends with.
"""
from src.ui.tokens import C

import html
import re
from datetime import timedelta

import pandas as pd
import streamlit as st

from src.core.market_time import PRICES_DUE
from src.core.types import MarketRegime, RegimeData, SignalAlert
from src.engine.momentum import NEAR_HIGH_GAP_PCT
from src.core.ticks import is_tick_true
from src.ui.page_titles import PAGE_TITLES
from src.loaders.app_pack import resolve as _pack
from src.core.logger import logger



def count_above_ema(rank_df: pd.DataFrame, column: str = "Above 50 EMA") -> int:
    """Count stocks with `column` truthy, handling duplicate/unexpected columns."""
    ema_col = rank_df.get(column)
    if ema_col is None:
        return 0
    if isinstance(ema_col, pd.DataFrame):
        ema_col = ema_col.iloc[:, -1]
    if not isinstance(ema_col, pd.Series):
        ema_col = pd.Series(ema_col, index=rank_df.index)
    return int(to_bool_mask(ema_col).sum())


def to_bool_mask(values: pd.Series | None) -> pd.Series:
    """Coerce a qualification column to a real boolean mask.

    "Above 50 EMA" and "Near 52W High" carry tick marks rather than booleans.
    Under pandas 3 they land in the string dtype, where summing CONCATENATES
    instead of counting, and an empty column sums to '' -- so
    ``int(col.sum())`` raised ``ValueError: invalid literal for int() with
    base 10: ''`` and took the Screener down in production. Using the column
    directly with ``&`` is unsafe for the same reason.

    Every other consumer already coerced these with .map(); this centralises
    that rule so the two representations cannot drift apart again.
    """
    if values is None:
        return pd.Series(dtype=bool)
    return pd.Series(
        [is_tick_true(v) for v in values],
        index=values.index,
        dtype=bool,
    )


def compute_signals(rank_df: pd.DataFrame) -> list[SignalAlert]:
    """The Screener's signal chips: only what no other line on the page says.

    Regime and breadth are the market line's; the top-50 moves are the
    Screener's closing section (owner, 2026-09-27: no figure shown twice).
    """
    signals: list[SignalAlert] = []

    # Qualified count check (Safely parse boolean or string icons)
    ab_ema = (
        to_bool_mask(rank_df["Above 50 EMA"])
        if "Above 50 EMA" in rank_df.columns
        else pd.Series(True, index=rank_df.index)
    )
    nr_hi = (
        to_bool_mask(rank_df["Near 52W High"])
        if "Near 52W High" in rank_df.columns
        else pd.Series(True, index=rank_df.index)
    )
    rk_col = rank_df.get(
        "Composite Rank", rank_df.get("Rank", pd.Series(1, index=rank_df.index))
    )
    # Force native, index-aligned boolean masks. Pandas 3 / PyArrow-backed
    # columns can otherwise produce mixed-dtype logical operations at runtime.
    ab_ema = pd.Series(ab_ema, index=rank_df.index, dtype="bool")
    nr_hi = pd.Series(nr_hi, index=rank_df.index, dtype="bool")
    has_rank = pd.Series(rk_col.notna(), index=rank_df.index, dtype="bool")
    qualified = rank_df[ab_ema & nr_hi & has_rank]
    # Tied to the book's buy count: the chip's point is that the book cannot fill (S203 Q3, owner 24 Nov 2026;
    # it tested 15 and said 20).
    from src.engine.track_record import TRACK_RECORD_CONFIG
    buy = int(TRACK_RECORD_CONFIG["top_n"])
    if len(qualified) < buy:
        signals.append(
            SignalAlert(
                icon="⚠️",
                text=f"Fewer than {buy} pass both filters: the book cannot fill its {buy} places.",
                color=C.caution,
                category="risk",
            )
        )

    return signals



# What a page shows when the freshness itself cannot be read: the undated Prices item, which `data_freshness`
# already counts as stale ("an undated snapshot could be any age, which is the definition of stale"). A failed
# check read as no warning at all, so the pages looked current exactly when nothing had been checked (S264
# C06-008, C08-029, C09-042).
_UNCHECKED = {"label": "Prices", "as_of": "date unknown", "date": None, "behind": None, "stale": True}


def unchecked_freshness(where: str) -> list[dict]:
    """The items a page uses when `data_freshness()` raised: logged, and the undated Prices item."""
    logger.warning("%s: data freshness could not be read", where, exc_info=True)
    return [dict(_UNCHECKED)]


def freshness_or_unknown(where: str = "page") -> list[dict]:
    """`data_freshness()`, or the undated Prices item, logged, when it fails."""
    try:
        return data_freshness()
    except Exception:  # noqa: BLE001 -- the freshness is a warning, never a reason to lose the page
        return unchecked_freshness(where)


def _status_pill_html() -> str:
    """Green "Prices · closes of 25 Sep", or amber naming the stale source ("Late: Prices · date unknown" when the
    dates cannot be read)."""
    items = freshness_or_unknown("Header pill")
    stale = [i for i in items if i.get("stale")]
    prices = next((i for i in items if i.get("label") == "Prices"), None)
    word = ""
    if stale:
        lead, tail = f"{stale[0]['label']} · ", str(stale[0]["as_of"])
        cls = "hdr-pill hdr-pill-warn"
        # Never colour alone (S193 J1): the "!" icon replaces the dot, and the
        # word stays on a phone, where the lead words drop.
        word = '<span class="warn-word">Late:</span> '
    elif prices is not None:
        lead, tail = "Prices · closes of ", str(prices["as_of"])
        cls = "hdr-pill"
    else:
        return ""
    # The lead words drop on a phone; the date and the colour carry it there.
    return (f'<span class="{cls}" title="{html.escape(lead + tail)}"><span class="hdr-dot" aria-hidden="true"></span>'
            f'<span>{word}<span class="hdr-pill-lead">{html.escape(lead)}</span>{html.escape(tail)}</span></span>')


# One flat list, no group headings (owner, 21 Nov 2026: "do we need such sections in
# the menu? remove them"). The menu lists every page in PAGE_TITLES' order.
# On a desktop the top bar links every page and the menu button is hidden
# (owner, 21 Nov 2026: "entire menu will be there on desktop site, mobile site
# will continue to serve hamburger menu"); the prices date sits at the right end
# of that row (S219 1, owner 23 Nov 2026: "to save space"). Below 1024 px the
# menu is the only navigation and the date stays beside it.
_QUICK_PAGES = PAGE_TITLES


# The header says what it measures (owner, 8 Nov 2026): "Nifty Total Market 2.9% above
# its 200D EMA", the index named from `regime.index_name` (S165). "Trend: up" sat above the Dashboard's "No clear trend" (four
# measures) and read as a contradiction (audit U-H1); "Bullish" before it read
# as a market call.


def render_header_kpi_bar(
    regime: RegimeData,
    total_stocks: int,
    above_ema: int,
    pct_above_ema: float,
    near_high: int | None = None,
    nav_pages: list | None = None,
    active_page: object | None = None,
    show_market: bool = True,
) -> None:
    """Top bar (brand, page links, data status, and responsive menu) and market line.

    `show_market=False` leaves the market line out: the Dashboard (S149) shows
    those readings in its own sections, with their trails, so the line there
    only repeated them.

    Desktop exposes every primary page directly; the compact menu is reserved
    for narrower viewports where the full navigation no longer fits.
    """
    from src.ui import formats as _fmt     # lazily, as below: formats.foot_line imports this module
    bullish = regime.status == MarketRegime.BULLISH
    regime_cls = "mkt-up" if bullish else "mkt-down"
    dist = regime.distance_pct
    # An unknown regime must read as unknown. With no usable benchmark the
    # loader returns UNKNOWN with distance 0.0 and price 0.0, and the header
    # printed "<index> 0.0% above its 200D EMA" beside a level of "0" --
    # a wrong number stated as fact, which is worse than an error page
    # (launch slot 5, 10 Nov 2026).
    unknown = regime.status == MarketRegime.UNKNOWN or not regime.current_price
    if unknown:
        regime_cls = "mkt-flat"
        dist_text = "— no reading"
        level_text = "–"
    else:
        # Half away from zero (glossary 12), and a gap that reads 0.0 has no direction: "at its 200D EMA", not
        # "0.0% below" (S203 rule 4 by analogy; S264 C06-004). The level keeps NSE's own grouping (formats.py).
        dist_text = ("at" if _fmt.reads_zero(dist) else
                     f"{_fmt.fixed(abs(dist), 1)}% {'above' if dist > 0 else 'below'}")
        level_text = f"{int(_fmt.half_up(regime.current_price)):,}"
    pill = _status_pill_html()
    above_share = _fmt.fixed(pct_above_ema, 0)
    near_share = None if near_high is None else _fmt.fixed(near_high / total_stocks * 100 if total_stocks else 0, 0)
    index_name = html.escape(getattr(regime, "index_name", "") or "Nifty 500")
    market_html = f"""
    <div role="status" aria-label="Market status dashboard" class="mkt-snapshot" tabindex="0">
        <div class="mkt-item mkt-regime-item">
            <span class="{regime_cls} mkt-regime"><span class="mkt-dot" aria-hidden="true">●</span>{index_name} {html.escape(dist_text)}{"" if unknown else " its 200D EMA"}</span>
        </div>
        <div class="mkt-item mkt-index">
            <span class="mkt-label">{index_name}</span>
            <strong>{level_text}</strong>
        </div>
        <div class="mkt-item">
            <span class="mkt-label">Universe</span>
            <strong>{total_stocks}</strong>
        </div>
        <div class="mkt-item">
            <span class="mkt-label">Above 50D EMA</span>
            <strong>{above_ema} <em>({above_share}%)</em></strong>
        </div>
        {"" if near_high is None else f'<div class="mkt-item"><span class="mkt-label" title="Within {NEAR_HIGH_GAP_PCT:g}% of the 52-week high">Near 52W high</span><strong>{near_high} <em>({near_share}%)</em></strong></div>'}
    </div>
    """
    # The prices pill is in the menu row on every width (S219 1), so the
    # Dashboard, which has no market line, needs no row of its own for it.
    status_row = ""

    # One menu key per page. Streamlit keeps a keyed popover open across the
    # rerun its own contents trigger, and choosing a page IS such a rerun: on
    # desktop the menu stayed open over the page just chosen until the reader
    # clicked elsewhere (production QA run 570's screenshot, which is also
    # why that run could not click "Reset to defaults"). A key that changes
    # with the page makes the next page's menu a new, closed popover.
    _page_slug = re.sub(
        r"[^A-Za-z0-9_-]", "_", str(getattr(active_page, "url_path", "") or "home"))
    with st.container(key="app_header_shell", width="stretch", horizontal=True,
                      vertical_alignment="center", gap="small", wrap=False):
        # The brand is the way home: a page link to the Dashboard, so it opens
        # in place like every other page link (and clears ?stock=). Named
        # exactly "Paresh Patel", as the owner asked.
        if nav_pages:
            with st.container(key="app_brand", width="content"):
                st.page_link(nav_pages[0], label="Paresh Patel")
        else:
            st.html('<span class="hdr-title">Paresh Patel</span>', width="content")
        if nav_pages:
            # On a desktop the pages read most often sit beside the menu (owner, 7 Nov
            # 2026, four; 21 Nov, seven with Market, Indices, Sectors); the menu keeps all.
            # CSS hides this row below 1024 px, where the menu alone shows.
            with st.container(key="app_quicklinks", horizontal=True,
                              vertical_alignment="center", gap=None, width="content"):
                for _title in _QUICK_PAGES:
                    _p = next((x for x in nav_pages if getattr(x, "title", "") == _title), None)
                    if _p is None:
                        continue
                    _state = "navon" if _p is active_page else "navoff"
                    with st.container(key=f"{_state}_quick_{_title.lower()}", width="content"):
                        st.page_link(_p)
        if pill:
            # The right end of the menu row on a computer (S219 1, owner 23 Nov 2026), beside
            # the menu button on a phone.
            st.html(pill.replace('class="hdr-pill', 'class="hdr-pill-head hdr-pill', 1), width="content")
        if nav_pages:
            # The only navigation, on every screen (owner, 7 Nov: "a hamburger
            # menu only", the menu's old style). The desktop link row is gone.
            # ":material/menu:" draws the same three bars and is announced as
            # "menu"; the "☰" glyph was read as "trigram for heaven" (audit F23).
            with st.popover(
                    ":material/menu:",
                    type="tertiary",
                    help="Open navigation",
                    width=320,
                    key=f"app_nav_menu_{_page_slug}",
                ):
                    # Pages are picked by title, so a reordered page list cannot
                    # reorder the menu.
                    _by_title = {getattr(x, "title", ""): x for x in nav_pages}
                    _placed = set()
                    for _p in (_by_title[t] for t in PAGE_TITLES if t in _by_title):
                        _placed.add(id(_p))
                        _state = "navon" if _p is active_page else "navoff"
                        with st.container(key=f"{_state}_menu_{getattr(_p, 'url_path', '') or 'home'}",
                                          width="stretch"):
                            st.page_link(_p)
                    _rest = [x for x in nav_pages if id(x) not in _placed]
                    for _p in _rest:  # a page added later still shows
                        _state = "navon" if _p is active_page else "navoff"
                        with st.container(key=f"{_state}_more_{getattr(_p, 'url_path', '') or 'home'}", width="stretch"):
                            st.page_link(_p)
    # Every page draws this header, so a failed background update shows on all
    # of them, phone included (the pill above shrinks to a date there).
    notice = stale_prices_notice()
    if notice:
        st.html(f'<div class="stale-notice" role="alert"><span class="warn-word">Late:</span> {html.escape(notice)}</div>')
    pending = pending_history_notice()
    if pending:
        st.html(f'<div class="stale-notice stale-notice-info" role="status">{html.escape(pending)}</div>')
    # The skip link's target sits in the same element, so it adds no block.
    st.html((market_html if show_market else status_row) + '<span id="content" class="skip-target" tabindex="-1"></span>')


def signal_chips_html(signals: list[SignalAlert]) -> str:
    """The Screener's signal chips, for its title row ("" when there are none)."""
    chips = "".join(
        f'<span class="sig-chip{" cau" if s.color == C.caution else ""}" style="color:{s.color};background:{s.color}14;'
        f'border-color:{s.color}2E;font-size:var(--fs-15)">{html.escape(str(s.text))}</span>'
        for s in signals
    )
    return (f'<div class="sig-row" role="status" aria-label="Signals today">{chips}</div>'
            if chips else "")


# Sources whose age is worth stating, and how many trading days each may fall
# behind before it is called stale. Market caps publish only after
# the close, so being one trading day behind is their normal state, not a fault.
# (date fact, label, tolerance in trading days, "source is loaded" fact)
#
# The fourth entry matters. A source whose date is unknown used to be dropped
# from the ribbon entirely, so "Market caps" simply vanished when the committed
# snapshot predated AsOf stamping -- the reader saw a clean bar and had no way
# to tell a source was being used undated. If the loader says it loaded
# something, it gets a chip, dated or not.
_FRESHNESS_SOURCES: list[tuple[str, str, int, str | None]] = [
    ("price_as_of", "Prices", 1, "price_path"),
    ("mcap_as_of", "Market caps", 1, "mcap_path"),
    ("ath_as_of", "All-time highs", 3, "ath_path"),
]


def data_freshness() -> list[dict]:
    """Age of each data source, judged in trading days.

    Read from the startup telemetry the loaders already record, so the twelve
    views that render the footer need no extra arguments and cannot disagree
    with each other about how old the data is.

    Trading days, not calendar days: a Monday showing Friday's market caps is
    current, and a festival cluster must not read as an outage.
    """
    from datetime import date as _date

    from src.core import startup_metrics as _metrics
    from src.core.market_time import ist_today, trading_days_behind
    from src.ui import formats as _fmt     # lazily: formats imports this module

    facts = _metrics.snapshot().get("facts", {})
    items: list[dict] = []
    for key, label, tolerance, presence_key in _FRESHNESS_SOURCES:
        raw = facts.get(key)
        if not raw:
            # No date. If the loader reported using this source anyway, say so
            # rather than omitting the row -- an undated snapshot could be any
            # age, which is the definition of stale.
            presence = str(facts.get(presence_key) or "").strip() if presence_key else ""
            if key == "ath_as_of" and presence in {"absent", "unreadable", "malformed"}:
                # The snapshot is missing, so the engine fell back to the high
                # water mark of the two-year window. That is NOT an all-time
                # high, and the column should not be read as one.
                items.append({
                    "label": label,
                    "as_of": "2y window, not all-time",
                    "date": None,
                    "behind": None,
                    "stale": True,
                    "source": presence,
                })
            elif presence and presence not in {"absent", "unreadable", "malformed"}:
                items.append({
                    "label": label,
                    "as_of": "date unknown",
                    "date": None,
                    "behind": None,
                    "stale": True,
                    "source": presence,
                })
            continue
        try:
            as_of = _date.fromisoformat(str(raw)[:10])
        except ValueError:
            continue
        behind = trading_days_behind(as_of)
        # None means older than the horizon entirely, which is stale by any
        # reading. Anything within tolerance is simply the publication lag.
        stale = behind is None or behind > tolerance
        items.append({
            "label": label,
            "as_of": _fmt.date(as_of, short=True),
            # The date itself, for callers that need a different format or the
            # year. Re-parsing "28 Aug" to get it back is how a second, subtly
            # different notion of the as-of date gets born.
            "date": as_of,
            "behind": behind,
            # behind == 0 means "the most recent TRADING day", which on a
            # weekend or a holiday is not today. The ribbon needs to tell those
            # apart: printing "21 Aug - today" on a Sunday reads as a bug in
            # the pipeline, and a freshness indicator that raises a false alarm
            # is failing at the one job it has.
            "is_today": as_of == ist_today(),
            "stale": stale,
            "source": facts.get(presence_key) if presence_key else None,
        })

    # Coverage on the priced row, and the session held back behind it.
    #
    # The ranking stops at the newest session the vendor has finished, so the
    # frame can visibly reach a later date than the table is labelled with. On
    # 2026-09-18 that was 17 Sep in the frame against 16 Sep on the table, and
    # with only the date shown it reads as the pipeline being a day stale --
    # or, worse, as the table silently describing 17 Sep. Naming both, with
    # the coverage that decided it, is the difference between a deliberate
    # wait and an apparent fault.
    prices = next((i for i in items if i["label"] == "Prices"), None)
    if prices is not None:
        prices["coverage"] = str(facts.get("price_coverage") or "").strip() or None

    # WHICH source produced the ranking, and on what the 52-week high is
    # measured. Not a detail: on screener data the high is taken from CLOSES
    # because no intraday high exists in that feed, which moves the
    # near-the-high gate (measured when it was "within 5% of the 52-week high":
    # from 22 names to 50 on the live universe; it is within NEAR_HIGH_GAP_PCT
    # now). A reader comparing this screener against a chart elsewhere has
    # to be able to see why the two disagree.
    source = str(facts.get("price_source") or "").strip()
    if source:
        # Which history produced the table, under its display name. The reader
        # needs this to make sense of the 52-week-high chip below and of the
        # ATR columns being present or absent -- those follow from the source,
        # and without it they look arbitrary.
        from src.loaders.price_source import display_name

        items.append({
            "label": "Ranked from",
            "as_of": display_name(source),
            "date": None,
            "behind": 0,
            "is_today": False,
            "stale": False,
            "phrase": "",
            "source": source,
        })
    if source and prices is not None:
        prices["source"] = source
        basis = str(facts.get("price_high_basis") or "").strip()
        if basis:
            prices["high_basis"] = basis

    deferred_day = str(facts.get("price_deferred_as_of") or "").strip()
    if deferred_day:
        try:
            _d = _date.fromisoformat(deferred_day[:10])
        except ValueError:
            _d = None
        if _d is not None:
            cov = str(facts.get("price_deferred_coverage") or "").strip()
            items.append({
                "label": "Latest session",
                "as_of": _fmt.date(_d, short=True),
                "date": _d,
                "behind": 0,
                "is_today": _d == ist_today(),
                # Not a fault and must not render as one. The vendor publishes
                # an Indian session over roughly a day and a half; waiting for
                # it is the correct behaviour, and an amber chip here would
                # train the reader to ignore the ones that do mean something.
                "stale": False,
                "coverage": cov or None,
                "phrase": " · still publishing",
                "source": "deferred",
            })

    # Prices are judged against the session they should hold by now, not by a
    # flat one-day allowance: on Saturday 10 Oct the 9 Oct sync had failed and
    # 8 Oct read as current all day. A session held back while Screener is
    # still publishing it is waiting, not missing.
    if prices is not None and prices.get("date") is not None:
        from src.core.market_time import last_due_session

        due = last_due_session()
        held = next((i["date"] for i in items if i.get("source") == "deferred"), None)
        if due is not None:
            missing = prices["date"] < due and not (held is not None and held >= due)
            prices["stale"] = missing
            prices["due"] = due if missing else None
    return items


def pending_history_notice(path=None) -> str:
    """One line naming the index members Screener has no history for yet ("" when none).

    Written by the nightly Screener sync (``data/screener_pending_history.json``),
    which also fails its run while the list is non-empty.
    """
    import json
    from datetime import date as _date
    from pathlib import Path

    from src.ui import formats as _fmt     # lazily: formats imports this module

    target = Path(path) if path else Path(__file__).resolve().parents[2] / "data" / "screener_pending_history.json"
    try:
        pending = json.loads(Path(_pack(target)).read_text(encoding="utf-8")).get("symbols") or {}
    except (OSError, ValueError, AttributeError):
        return ""
    if not pending:
        return ""
    parts = []
    for sym, since in sorted(pending.items()):
        try:
            parts.append(f"{sym} (since {_fmt.date(_date.fromisoformat(str(since)), short=True)})")
        except ValueError:
            parts.append(str(sym))
    return "No price history for new index member" + ("s " if len(parts) > 1 else " ") + ", ".join(parts)


def stale_prices_notice() -> str:
    """One line naming the session the prices lack, or "" when they are current."""
    from src.ui import formats as _fmt     # lazily: formats imports this module

    try:
        prices = next((i for i in data_freshness() if i.get("label") == "Prices"), None)
    except Exception:  # noqa: BLE001 -- the header pill says "date unknown" in this case (freshness_or_unknown)
        logger.warning("Stale-prices notice: data freshness could not be read", exc_info=True)
        return ""
    if not prices or not prices.get("stale") or prices.get("date") is None:
        return ""
    have = _fmt.date(prices["date"], short=True)
    due = prices.get("due")
    if due is None:
        return f"Prices stop at {have} and are behind. A background price update has failed or is late."
    return (f"Prices stop at {have}; {_fmt.date(due, short=True)}'s closes were due by "
            f"{_fmt.date(due + timedelta(days=1), short=True)}, {PRICES_DUE:%H:%M} IST. "
            "The nightly price update has failed or is late, so rankings use the older prices.")


def age_phrase(item: dict) -> str:
    """How old a source is, in words. The one place that decides.

    Used by the date in the header and by Configuration's data-health table,
    which must agree: they are two renderings of one fact, and when the foot
    ribbon and the header disagreed the header was the one people believed.
    """
    from src.core.market_time import session_is_complete

    # An item may state its own age in words. "Latest session" is the case:
    # it is not behind anything, it is ahead and still arriving, and every
    # phrase below would misdescribe that.
    # `is not None`, not truthiness: an item may deliberately want NO phrase.
    # "Ranked from: screener" needs no age suffix, and an empty string that
    # fell through to the age logic read as "Ranked from: screener - latest
    # session", which describes nothing.
    override = item.get("phrase")
    if override is not None:
        return str(override)

    behind = item.get("behind")
    if behind is None:
        return " · stale"
    if behind <= 0:
        if not item.get("is_today"):
            return " · latest session"
        # Today's row exists from the first trade of the day. Until the session
        # settles it is a running quote, not a close, and saying plainly
        # "today" invites the reader to treat a 09:20 print as the day's
        # result.
        day = item.get("date")
        if day is not None and not session_is_complete(day):
            return " · today, session open"
        return " · today"
    if behind == 1:
        return " · 1 trading day behind"
    return f" · {behind} trading days behind"


def gap_count(rank_df: pd.DataFrame) -> int:
    """Stocks flagged 🔴 (gap-filled > GAP_FLAG_PCT, 10%, src/engine/momentum.py) in the Data Gap column.

    Contains, not equals: the cell can carry more than one mark -- a stock
    ranked on its last print appends CARRIED_MARK -- and eleven views used to
    count with ``== "🔴"``, which silently dropped exactly those rows.
    """
    col = rank_df.get("Data Gap") if rank_df is not None else None
    if col is None:
        return 0
    return int(col.astype(str).str.contains("🔴", regex=False).sum())


def render_data_quality_footer(as_of=None) -> None:
    """The foot line every page ends with: "Data to <date> · NSE" when `as_of` is
    given (S173 rule 7), and the copyright.

    A page with its own foot line passes no date. The Screener draws its own
    data line (ranking_view.data_line); the gap, short-history and data-source
    line that once sat here, and the freshness ribbon above it, had no caller
    after the owner kept that line for the Screener only (8 Nov 2026), and went
    on 2 Dec 2026 (S264 C06-006).
    """
    from src.ui import formats as _fmt
    when = (f'<span style="color: var(--c-muted);">{_fmt.data_to_html(as_of)}</span>'
            if as_of is not None else "")
    st.html('<div style="display: flex; padding: 6px 0 24px; font-family: var(--font-ui); font-size: var(--fs-12);">'
            f'{when}<span style="margin-left: auto; color: var(--c-text_2);">© Paresh Patel</span></div>')
