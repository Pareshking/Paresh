"""The Screener page: one ranking table for desktop and phone, and the stock route."""


import hashlib
import html
import re
import time

import pandas as pd
import streamlit as st

from src.ui import formats as _fmt

from src.ui.widget_state import mirror_key, put, remember
from src.ui.system_param import keep_system_only, stock_href

from src.core.config import SHORT_FORMS
from src.core.logger import logger
from src.core.market_time import ist_now
from src.ui.components import (
    compute_signals,
    data_freshness,
    unchecked_freshness,
    signal_chips_html,
    to_bool_mask,
)
from src.ui import page_kit as kit
from src.ui import watchlist_lines as wl
from src.ui.industry_names import short_industry
from src.ui.views.stock_view import render_stock_view
from src.engine.breadth import new_extreme_counts
from src.engine.calendar_momentum import rank_history_position
from src.ui.screener_table import (BEST_MIX_RANK, _SYSTEM_TAGS, INDEX_NAMES, column_count,
                                   render_screener_table)

# Stored in session state by `rank_density_mode`, so these strings are an
# on-disk contract, not labels -- see the format_func in the density control.
# All three draw the one table in src/ui/screener_table.py; they differ only
# in which columns they show.
_DENSITY_OPTIONS = ["Executive (11)", "Core (17)", "Full Quant (35)"]
# Full Quant is the default on desktop and phone (owner, 7 Nov); the phone
# keeps every column and scrolls sideways.
_DEFAULT_DENSITY = _DENSITY_OPTIONS[2]

# "Big movers": rank moved this many places in a month, up or down. 15 caught
# 630 of 750 (the median stock moves ~58 places a month); 150 is about the
# biggest sixth (owner, 13 Oct).
BIG_MOVE_PLACES = 150




# The Screener's filters also live in the address (audit F35). A stock link is
# a plain anchor, so opening a stock reloads the app in a new session and the
# session's state is gone; the browser's Back returns to the address the
# filters were written to, and they are read back from it.
_PRESET_CODES = {"All Universe": "all", "Top 50 Qualified": "top50q",
                 "Top 50 Not Qualified": "top50nq", "Passed Filters": "pass",
                 "Momentum Movers": "movers", "High Volume": "volume", "Best Mix": "bestmix"}
_DENSITY_CODES = {"Executive (11)": "exec", "Core (17)": "core", "Full Quant (35)": "full"}
_URL_KEYS = {"rank_quick_pills": "view", "rank_index_filter": "idx",
             "rank_only_passing": "pass", "rank_density_mode": "cols"}


def _from_url(key: str):
    raw = st.query_params.get(_URL_KEYS[key])
    if raw is None:
        return None
    raw = str(raw)
    if key == "rank_quick_pills":
        return next((k for k, c in _PRESET_CODES.items() if c == raw), None)
    if key == "rank_density_mode":
        return next((k for k, c in _DENSITY_CODES.items() if c == raw), None)
    if key == "rank_index_filter":
        return [t for t in raw.split(",") if t]
    if key == "rank_only_passing":
        return raw == "1"
    return None


def _to_url(key: str, value) -> str | None:
    """The address form of a filter, or None for its default (left out)."""
    if key == "rank_quick_pills":
        return None if value in (None, "All Universe") else _PRESET_CODES.get(value)
    if key == "rank_density_mode":
        return None if value in (None, _DEFAULT_DENSITY) else _DENSITY_CODES.get(value)
    if key == "rank_index_filter":
        return ",".join(value) if value else None
    if key == "rank_only_passing":
        return "1" if value else None
    return None


def _sync_url(values: dict) -> None:
    """Write changed filters to the address; one write per change, since each
    write is a browser history entry."""
    for key, value in values.items():
        name, want = _URL_KEYS[key], _to_url(key, value)
        have = st.query_params.get(name)
        if want != (None if have is None else str(have)):
            if want is None:
                del st.query_params[name]
            else:
                st.query_params[name] = want


def _kept(key: str, default, options: list | None = None):
    """A Screener filter's value: the widget's, else the address's, else its
    session mirror, else the default. A stored value no longer among the
    options falls back to the default."""
    if key in st.session_state:
        value = st.session_state[key]
    else:
        from_url = _from_url(key)
        value = from_url if from_url is not None else st.session_state.get(mirror_key(key), default)
    if options is not None and value is not None and value not in options:
        return default
    return value

# NSE's 22 groups (the ranking's "Industry" column) read "sector"; "industry" is kept for TradingView's split (glossary 2).
_SEARCH_KINDS = {"[STOCK] ": "", "[INDEX] ": "index", "[INDUSTRY] ": "sector",
                 "[MACRO] ": "macro sector", "[NSE_INDUSTRY] ": "industry", "[BASIC_INDUSTRY] ": "basic industry",
                 "[SECTOR] ": "TradingView sector", "[TV_INDUSTRY] ": "TradingView industry"}
# NSE's levels in the search (S226), each read from its column of the display copy app.py passes
# (src/loaders/nse_classification.with_nse_levels). TradingView's two options are offered only
# when the copy carries none of NSE's levels: the classification file is short of 90% of the stocks.
NSE_SEARCH = {"[MACRO] ": "NSE_Macro", "[NSE_INDUSTRY] ": "NSE_Industry", "[BASIC_INDUSTRY] ": "NSE_Basic_Industry"}


def nse_search_options(rank_df: pd.DataFrame) -> list[str]:
    """The search's NSE level options, macro sector first; [] when the frame carries none."""
    out: list[str] = []
    for tag, col in NSE_SEARCH.items():
        if col in rank_df.columns:
            out += sorted(f"{tag}{v}" for v in rank_df[col].dropna().unique()
                          if str(v).strip() and str(v) != "Unclassified")
    return out


def search_filter(view: pd.DataFrame, value: str) -> pd.DataFrame | None:
    """`view` cut to an NSE level option; None for any other kind of option."""
    for tag, col in NSE_SEARCH.items():
        if value.startswith(tag):
            want = value[len(tag):].strip().upper()
            return view[view.get(col, pd.Series("", index=view.index)).astype(str).str.upper() == want]
    return None


@st.cache_data(ttl=3600, show_spinner=False)
def _new_listings() -> dict:
    from src.loaders import nse_identity
    return nse_identity.recent_listings(pd.Timestamp(ist_now().date()) - pd.DateOffset(years=1))


def search_label(value: str) -> str:
    """What the search list shows for an option (audit F36). The value keeps its
    bracketed kind, which the handlers read; the reader sees "LAURUSLABS ·
    Healthcare" and "Healthcare · sector", not "[STOCK]" or "[INDUSTRY]"."""
    for tag, kind in _SEARCH_KINDS.items():
        if value.startswith(tag):
            rest = value[len(tag):]
            if not kind:
                sym, _, ind = rest.partition(" — ")
                ind = ind.strip()
                return sym if ind in ("", "nan", "<NA>", "None") else f"{sym} · {ind}"
            return f"{rest} · {kind}"
    return value

def _frame_key(df: pd.DataFrame) -> str:
    """Content fingerprint of a display frame: shape, columns and every cell.

    Deliberately NOT a fingerprint of the filter settings that produced the
    frame. Keying on the controls means any input they miss -- a new price
    row, a weight change, a column added upstream -- serves a cached answer
    for a table that has moved on, and a stale export is the one failure here
    nobody would notice: the numbers look plausible and nothing says they are
    yesterday's. Hashing the cells cannot miss such a change.
    """
    try:
        digest = hashlib.md5(
            pd.util.hash_pandas_object(df, index=True).values.tobytes()
        ).hexdigest()
        return f"{df.shape[0]}x{df.shape[1]}_{digest}_{','.join(map(str, df.columns))}"
    except Exception:
        # Un-fingerprintable means un-cacheable: a key that never repeats
        # recomputes rather than risking a wrong hit.
        return f"nokey_{id(df)}_{time.time()}"


@st.cache_data(show_spinner=False, ttl=3600)
def _rankings_csv(view_key: str, _export_df: pd.DataFrame) -> bytes:
    """Serialise the export once per distinct table, not once per rerun.

    st.download_button needs its bytes up front, so the whole frame was written
    to CSV on EVERY rerun -- every filter click, sort change and density toggle
    -- whether or not anyone ever pressed the button. Measured at ~40ms for 750
    rows x 47 columns, against ~7ms to hash the frame and find out it has not
    changed.
    """
    from src.ui.export import csv_bytes
    return csv_bytes(_export_df)   # percent, two decimals (S236 F19)


DISPLAY_COLS = [
    "Rank",
    "Symbol",
    "Industry",
    "Indices",
    "Rank Δ 1M",
    "Rank Δ 3M",
    "CMP",
    "1M Return",
    "1M Sharpe",
    "3M Return",
    "3M Sharpe",
    "6M Return",
    "6M Sharpe",
    "9M Return",
    "9M Sharpe",
    "12M Return",
    "12M Sharpe",
    "% High",
    "52W High Date",
    "% ATH",
    "Max DD 1M",
    "Max DD 3M",
    "Max DD 6M",
    "Max DD 9M",
    "Max DD 12M",
    "% 50 EMA",
    "% 200 EMA",
    "Volume",
    "Market Cap (Cr)",
    "Above 50 EMA",
    "Above 200 EMA",
    "Near 52W High",
    "At ATH",
    "ATH",
    "Short History",
    # How many of the five calendar horizons produced a score. The composite
    # renormalises over whatever is available, so a 2-of-5 name is ranked on
    # the same scale as a 5-of-5 one -- this is the only column that says so.
    "Horizons Scored",
    "FFill %",
    "Data Gap",
]


def export_columns(view: pd.DataFrame) -> list[str]:
    """Every column the ranking carries, the on-screen ones first.

    DISPLAY_COLS is a screen-layout decision; the CSV must also carry Score
    and the other columns behind the rank, or the file cannot be audited.
    """
    active = [c for c in DISPLAY_COLS if c in view.columns]
    return active + [c for c in view.columns if c not in active]


def render_ranking_view(
    rank_df: pd.DataFrame,
    adj_close: pd.DataFrame,
    high_prices: pd.DataFrame | None = None,
    low_prices: pd.DataFrame | None = None,
    volume_data: pd.DataFrame | None = None,
    open_prices: pd.DataFrame | None = None,
    regime=None,
    footnote=None,
    book_symbols=(),
    history_prices: pd.DataFrame | None = None,
    members=(),
    other_rankings=None,
    system: str | None = None,
) -> None:
    """The Screener: market strip, search and presets, the ranking table, and
    this month's top-50 moves. ?stock=SYMBOL opens that stock's page instead.

    footnote, if given, is called after the top-50 moves: Nano Cap and
    Combined say there what is ranked and what is too new to rank.

    book_symbols None: the model book could not be read (app._screener_book); the
    key says so, and no stock is marked Held (S309 F26).
    """
    # ── Stock detail route ───────────────────────────────────────────────────
    # ?stock=SYMBOL opens the detail page instead of the screener. A query
    # parameter rather than session state on purpose: it survives a refresh,
    # it can be shared or bookmarked, and it is the only mechanism a link
    # inside the hand-built HTML table can reach -- those cells cannot call
    # back into Python.
    # Reduced to the characters an NSE ticker can hold (M&M, BAJAJ-AUTO): the
    # value is whatever the URL says, and it is echoed back on a miss.
    requested = re.sub(
        r"[^A-Z0-9&._-]", "", str(st.query_params.get("stock") or "").strip().upper()
    )[:32]
    if requested:
        # Mark the symbol shown, for the brand-link case below. Until S236 F16
        # (14 Dec 2026) this also wrote ?stock= back once per symbol, so that
        # paresh.streamlit.app's address bar followed a link that loads only
        # the app's frame. Streamlit Cloud's page answered that write with a
        # second history entry, and Back needed two presses. The address bar
        # now follows the frame through src/ui/host_history.py, so only a
        # value the URL spells differently (lower case, stray characters) is
        # written back, in its clean form.
        if st.session_state.get("_stock_url_synced") != requested:
            if st.query_params.get("stock") != requested:
                st.query_params["stock"] = requested
            st.session_state["_stock_url_synced"] = requested

        def _back() -> None:
            if st.button("← Back to screener", key="stock_page_back"):
                st.session_state.pop("_stock_url_synced", None)
                keep_system_only()
                st.rerun()

        # The tab names the stock, not "Screener" (pre-launch audit, WCAG 2.4.2).
        st.set_page_config(page_title=f"{requested} · Paresh Patel")
        render_stock_view(
            requested,
            rank_df,
            adj_close,
            high_prices=high_prices,
            low_prices=low_prices,
            volume_data=volume_data,
            open_prices=open_prices,
            on_back=_back,
            book_symbols=book_symbols,
            history_prices=history_prices,
            members=members,
            other_rankings=other_rankings,
        )
        return

    # Arrived back from a stock page without the Back button -- the brand
    # link, say. The session has dropped ?stock=, but a link to the page you
    # are already on does not update the address bar, which still named the
    # stock: a refresh would have reopened it. Writing the parameters is what
    # updates the address bar, exactly as the Back button's clear() does.
    if st.session_state.pop("_stock_url_synced", None):
        keep_system_only()

    # Every figure and date below ends on the ranking's session, the header's (S193 E): a newer session the ranking
    # holds back read "ranked at the 30 Dec close" over the 29 Dec ranking, with the 1M dates a session late
    # (S309 L13). The stock page above cuts its own figures and keeps the whole frame for the book's record.
    _session = _fmt.session_of(adj_close)
    adj_close = _fmt.to_session(adj_close, _session)
    history_prices = _fmt.to_session(history_prices, _session)

    # Build dynamic predictive search suggestions.
    #
    # The Indices column stores SHORT FORMS -- "N50", "NN50", "MID150",
    # "SMALL250", "MICRO250" -- because indices_loader writes
    # SHORT_FORMS.get(name, name). The option list used to add the long names
    # ("NIFTY 50", "NIFTY MIDCAP 150", and a "NIFTY 500" the app does not even
    # load as a constituent index) on top of the tags, and the filter matched
    # by substring. On the real 750-symbol universe that gave 11 options of
    # which 6 returned an empty screener.
    #
    # So: one option per tag ACTUALLY present, labelled with the index's real
    # name, and the tag carried alongside for an exact match. The systems' own
    # lists are not NSE indices and are left out: they read "NANO" and "NANO250",
    # names no page uses (S311, audit U10-07).
    tag_to_name = {short: long for long, short in SHORT_FORMS.items() if short}
    present_tags: set[str] = set()
    if "Indices" in rank_df.columns:
        for item in rank_df["Indices"].dropna():
            for sub in str(item).split(","):
                if sub.strip():
                    present_tags.add(sub.strip())

    idx_label_to_tag = {
        f"[INDEX] {tag_to_name.get(tag, tag)}": tag for tag in present_tags - _SYSTEM_TAGS
    }
    idx_opts = sorted(idx_label_to_tag)
    ind_opts = (
        sorted(
            [
                f"[INDUSTRY] {i}"
                for i in rank_df["Industry"].dropna().unique()
                if str(i).strip()
            ]
        )
        if "Industry" in rank_df.columns
        else []
    )
    nse_opts = nse_search_options(rank_df)
    sec_opts = [] if nse_opts else sorted(
        [
            f"[SECTOR] {s}"
            for s in rank_df.get("TV_Sector", pd.Series()).dropna().unique()
            if str(s).strip()
        ]
    )
    tv_ind_opts = [] if nse_opts else sorted(
        [
            f"[TV_INDUSTRY] {i}"
            for i in rank_df.get("TV_Industry", pd.Series()).dropna().unique()
            if str(i).strip()
        ]
    )
    # Built with pandas string concatenation rather than a row loop. This list
    # is rebuilt on every rerun of the screener -- the whole universe, sorted,
    # before any filter narrows it -- and iterrows() made that ~32ms against
    # ~1ms here.
    #
    # It zips two column arrays rather than concatenating two string Series,
    # because the f-string's handling of missing values is not reproducible
    # with .astype(str): on an object column that leaves NaN as NaN, and the
    # concatenation then propagates it, so a stock with no Industry dropped out
    # of the dropdown as a bare NaN instead of reading "SYMBOL — nan". Feeding
    # the raw values back through an f-string keeps every rendering -- "nan",
    # "<NA>", numbers, text -- exactly as it was.
    _by_rank = rank_df.sort_values("Rank")
    _symbols = _by_rank["Symbol"].to_numpy()
    _industries = (
        _by_rank["Industry"].to_numpy()
        if "Industry" in _by_rank.columns
        else [""] * len(_by_rank)
    )
    stock_opts = [
        f"[STOCK] {sym} — {ind}" for sym, ind in zip(_symbols, _industries)
    ]

    # A stock NSE renamed is found under its other ticker too (S227): the new one while the ranking files it
    # under the old, the old one for a year once it files it under the new (SHUKRAPHAR, owner 6 Dec 2026).
    from src.ui import stock_lines as _sl
    _ind = dict(zip(_symbols, _industries))
    _ranked = frozenset(map(str, _symbols))
    stock_opts += [f"[STOCK] {new} — {_ind.get(old, '')}"
                   for new, (old, _d) in _sl.renamed_on_nse(_ranked).items()]
    stock_opts += [f"[STOCK] {old} — {_ind.get(new, '')}"
                   for old, (new, _d) in _sl.renamed_from_nse(_ranked, _sl.rename_window()).items()]
    # A stock NSE listed in the last year and the ranking does not hold yet opens its page, which says it is too
    # new to rank (S236 F18: HEGRAPHITE, listed 27 Nov, gave "No results").
    stock_opts += [f"[STOCK] {sym} — listed {day:%-d %b %Y}" for sym, day in _new_listings().items()
                   if sym not in _ind]
    search_options = stock_opts + idx_opts + ind_opts + nse_opts + sec_opts + tv_ind_opts

    # ── Page header ──────────────────────────────────────────────────────────

    n_total = len(rank_df)
    # The title answers the reader's first question (which lead, and can the
    # book buy them?); "Screener" is the kicker (PAGE_DESIGN §2a, 21 Nov 2026).
    c_export = kit.page_head(screener_title(rank_df, adj_close), screener_lede(rank_df, adj_close, screener_universe(system)),
                             actions=True, kicker="Screener")
    chips = signal_chips_html(compute_signals(rank_df))
    if chips:
        st.html(chips)

    # No tile strip: regime and breadth are the market line's, the pass count
    # is the "Pass both filters" button's, the top-50 moves the closing
    # section's (owner, 2026-09-27: no figure shown twice on a page).

    # ── Search, presets, sort and columns ────────────────────────────────────
    passes = (to_bool_mask(rank_df.get("Above 50 EMA"))
              & to_bool_mask(rank_df.get("Near 52W High")))
    preset_counts = {
        "All Universe": n_total,
        "Top 50 Qualified": int(((rank_df["Rank"] <= 50) & passes).sum()),
        "Top 50 Not Qualified": int(((rank_df["Rank"] <= 50) & ~passes).sum()),
        "Passed Filters": int(passes.sum()),
        "Momentum Movers": int((rank_df["Rank Δ 1M"].abs() >= BIG_MOVE_PLACES).sum())
        if "Rank Δ 1M" in rank_df.columns else 0,
        "High Volume": int((rank_df.get("Volume", pd.Series("", index=rank_df.index)) == "High").sum()),
        # No count: it is worked out only once chosen (S329), so the page costs nothing more without it.
        "Best Mix": None,
    }
    preset_names = {
        "All Universe": "All", "Top 50 Qualified": "Top 50 qualified",
        "Top 50 Not Qualified": "Top 50 not qualified",
        "Passed Filters": "Pass both filters", "Momentum Movers": "Big movers",
        "High Volume": "Volume spike", "Best Mix": "Best mix",
    }

    def _open_searched_stock() -> None:
        # Choosing a stock opens its page, like every other stock link, so the
        # search box is how you get to any stock by name.
        val = str(st.session_state.get("rank_search_predictive") or "")
        if val.startswith("[STOCK] "):
            st.query_params["stock"] = val.replace("[STOCK] ", "").split(" — ")[0].strip()
            st.session_state["rank_search_predictive"] = None

    # ?ind=<NSE industry> opens the Screener searched to that industry: the stock
    # page's "All 49 Auto stocks on the Screener" link (S182, STOCK_REQUIREMENTS
    # row 37). Once per value, so the reader can clear the search afterwards.
    want_ind = str(st.query_params.get("ind") or "").strip()
    if want_ind and st.session_state.get("_scr_ind_from_url") != want_ind:
        st.session_state["_scr_ind_from_url"] = want_ind
        if f"[INDUSTRY] {want_ind}" in search_options:
            st.session_state["rank_search_predictive"] = f"[INDUSTRY] {want_ind}"

    with st.container(key="scr_toolbar", horizontal=True, vertical_alignment="center",
                      gap="small"):
        selected_search = st.selectbox(
            "Search stock, sector or index",
            options=search_options,
            index=None,
            placeholder="Search stock, sector or index",
            key="rank_search_predictive",
            label_visibility="collapsed",
            format_func=search_label,
            on_change=_open_searched_stock,
            width=240,
        )
        filt = st.pills(
            "Presets",
            list(preset_counts),
            default=_kept("rank_quick_pills", "All Universe", list(preset_counts)),
            format_func=lambda o: preset_names[o] + ("" if preset_counts[o] is None else f" {preset_counts[o]}"),
            key="rank_quick_pills",
            label_visibility="collapsed",
            width="content",
        )
        with st.popover("Filters & columns", icon=":material/tune:", width="content"), \
                st.container(key="scr_filters"):
            # On a phone theme.py pins this panel to the bottom of the screen
            # as a sheet; on a desktop it is an ordinary dropdown.
            # Largest companies first, in the names the table uses.
            _order = ["N50", "NN50", "MID150", "SMALL250", "MICRO250", "NANO250", "NANO"]   # S194 L3: our two groups last
            index_names = {
                tag: INDEX_NAMES.get(tag, tag_to_name.get(tag, tag))
                for tag in sorted(present_tags, key=lambda t: (_order.index(t) if t in _order else 99, t))
            }
            index_pick = st.pills(
                "Index",
                list(index_names),
                selection_mode="multi",
                default=[t for t in (_kept("rank_index_filter", []) or []) if t in index_names],
                format_func=lambda t: index_names.get(t, t),
                key="rank_index_filter",
            )
            only_passing = st.toggle("Only stocks that pass both filters",
                                     value=bool(_kept("rank_only_passing", False)),
                                     key="rank_only_passing")
            # No "Sort by" here: the column headers are the one sort (owner,
            # 7 Nov). A second, server-side sort disagreed with the headers
            # after a click, and the export followed it rather than the screen.

            # The option VALUES are fixed strings: they are what session state
            # stores, and a stored value that vanishes from the list on the
            # next run is a crash, not a relabel. Only the TEXT is computed,
            # from the table that will actually be drawn.
            def _density_label(option: str) -> str:
                n = column_count(option, rank_df.columns)
                return f"{option.split(' (')[0]} ({n})"

            density_mode = st.segmented_control(
                "Columns",
                _DENSITY_OPTIONS,
                default=_kept("rank_density_mode", _DEFAULT_DENSITY, list(_DENSITY_OPTIONS)),
                format_func=_density_label,
                key="rank_density_mode",
            )
            st.caption("Click a column header to sort the table.")
            st.button("Reset", key="rank_filters_reset", type="tertiary",
                      on_click=_reset_screener_filters)
    # Mirrors that outlive the widgets, so the filters are still set after a
    # visit to a stock page and Back (audit F35): Streamlit drops a widget's
    # state on any run that does not draw it, and the stock page does not.
    _filters = {"rank_quick_pills": filt, "rank_index_filter": index_pick,
                "rank_only_passing": only_passing, "rank_density_mode": density_mode}
    for _k, _v in _filters.items():
        remember(_k, _v)
    _sync_url(_filters)
    if not density_mode:
        density_mode = _DEFAULT_DENSITY
    # The key to the marks (S87 item 9), in short lines, two columns on a wide
    # screen (PAGE_DESIGN §2a: it was one 1,240 px line).
    st.html(_KEY_HTML.format(when=_trail_words(adj_close), **{
        **_key_numbers(adj_close), "held_note": BOOK_UNREAD_NOTE if book_symbols is None else ""}))

    view = with_book_columns(rank_df, book_symbols,
                             history_prices if history_prices is not None else adj_close)
    # Sessions at a new 52-week high in the last month and three: a stock that
    # keeps making them is strong.
    # Keyed on the cells, not the last date and the columns: an intraday refresh or a restatement kept that key
    # and served the old counts (S264 C09-040; market_view.py says the same of its breadth).
    from src.engine.pipeline import known_fingerprint
    _nh = _new_high_counts(known_fingerprint(adj_close), adj_close)
    view["New Highs 1M"] = view["Symbol"].map(_nh["1M"]).fillna(0).astype(int)
    view["New Highs 3M"] = view["Symbol"].map(_nh["3M"]).fillna(0).astype(int)
    if selected_search and str(selected_search).strip():
        s_val = str(selected_search).strip()
        nse_cut = search_filter(view, s_val)
        if nse_cut is not None:
            view = nse_cut
        elif s_val.startswith("[INDUSTRY] "):
            target_ind = s_val.replace("[INDUSTRY] ", "").strip()
            view = view[view["Industry"].str.upper() == target_ind.upper()]
        elif s_val.startswith("[SECTOR] "):
            target_sec = s_val.replace("[SECTOR] ", "").strip()
            view = view[
                view.get("TV_Sector", pd.Series("", index=view.index)).str.upper()
                == target_sec.upper()
            ]
        elif s_val.startswith("[TV_INDUSTRY] "):
            target_tv_ind = s_val.replace("[TV_INDUSTRY] ", "").strip()
            view = view[
                view.get("TV_Industry", pd.Series("", index=view.index)).str.upper()
                == target_tv_ind.upper()
            ]
        elif s_val.startswith("[INDEX] "):
            # Exact tag membership, not a substring. "NN50" CONTAINS "N50", so
            # substring matching returned all 100 Nifty 50 + Nifty Next 50
            # names for a filter labelled Nifty 50.
            target_tag = idx_label_to_tag.get(
                s_val, s_val.replace("[INDEX] ", "").strip()
            ).upper()
            view = view[
                view["Indices"]
                .fillna("")
                .astype(str)
                .apply(lambda v: target_tag in [t.strip().upper() for t in v.split(",")])
            ]
        # A [STOCK] choice never filters: _open_searched_stock has already sent
        # the reader to that stock's page. There is no free-text branch either:
        # st.selectbox only returns an option it was given, and every option
        # carries one of the prefixes above.

    if filt == "Top 50 Qualified":
        view = view[
            (view["Rank"] <= 50)
            & to_bool_mask(view.get("Above 50 EMA"))
            & to_bool_mask(view.get("Near 52W High"))
        ]
    elif filt == "Top 50 Not Qualified":
        view = view[
            (view["Rank"] <= 50)
            & ~(to_bool_mask(view.get("Above 50 EMA"))
                & to_bool_mask(view.get("Near 52W High")))
        ]
    elif filt == "Passed Filters":
        view = view[
            to_bool_mask(view.get("Above 50 EMA"))
            & to_bool_mask(view.get("Near 52W High"))
        ]
    elif filt == "Momentum Movers":
        if "Rank Δ 1M" in view.columns:
            view = view[view["Rank Δ 1M"].abs() >= BIG_MOVE_PLACES].sort_values(
                "Rank Δ 1M", ascending=False
            )
    elif filt == "High Volume":
        view = view[view.get("Volume", "") == "High"]
    elif filt == "Best Mix":
        mix = best_mix_now(adj_close, rank_df, system)
        view = with_best_mix(view, mix)
        if mix.why:
            kit.note(*best_mix_note(mix, adj_close, system), kind="warning")
        else:
            kit.note(*best_mix_note(mix, adj_close, system), kind="info")

    if index_pick:
        wanted = {t.upper() for t in index_pick}
        view = view[
            view["Indices"].fillna("").astype(str)
            .apply(lambda v: bool(wanted & {t.strip().upper() for t in v.split(",")}))
        ]
    if only_passing:
        view = view[
            to_bool_mask(view.get("Above 50 EMA")) & to_bool_mask(view.get("Near 52W High"))
        ]

    # Rows arrive in rank order, except Big movers, which lists the biggest
    # rank changes first, and Best mix, in its own order; the table's header arrow says which.
    movers = filt == "Momentum Movers" and "Rank Δ 1M" in view.columns
    mixed = filt == "Best Mix"
    if mixed:
        view = view.sort_values(BEST_MIX_RANK, kind="stable")
    elif not movers:
        view = view.sort_values("Rank", kind="stable")
    render_screener_table(view, adj_close, density_mode,
                          sort_key="d1m" if movers else "bm" if mixed else "rank", sort_desc=movers, page_rows=50)
    from src.ui.screener_table import SINCE_LISTING_MARK, has_since_listing
    if has_since_listing(view):
        st.caption(f"{SINCE_LISTING_MARK} Max DD since listing: the stock has fewer months of prices than the window.")

    # Export EVERY column the ranking carries, not just the ones on screen.
    # DISPLAY_COLS is a screen-layout decision -- it drops Score, the raw
    # composite the whole ranking is sorted by, along with Composite Rank,
    # Rank (-1M)/(-3M), 52W High, Persistence and Exp Rank. Anyone
    # exporting to a spreadsheet wants the underlying numbers, and silently
    # withholding the score behind the rank makes the file impossible to audit.
    # Display order first so the familiar columns lead, then the rest.
    export_cols = export_columns(view)
    export_df = view[export_cols]
    c_export.download_button(
        "Export CSV",
        _rankings_csv(_frame_key(export_df), export_df),
        f"nse_momentum_rankings_{ist_now():%Y%m%d}.csv",
        "text/csv",
        key="dl_rank_csv",
        icon=":material/download:",
        help=f"The {len(view)} stocks shown, with all {len(export_cols)} ranking "
             f"columns, including the ones not in the table. Rows are in "
             f"{'best-mix' if mixed else 'rank-change' if movers else 'rank'} order: a column header you "
             f"click re-sorts the table on screen, not the file.",
        width="stretch",
    )

    render_top50_changes(rank_df, adj_close, held=set(book_symbols or ()))
    if footnote is not None:
        footnote()
    st.html(data_line(rank_df, adj_close))


def _reset_screener_filters() -> None:
    # Assigned in this callback, not popped: a popped key left the browser on the old choice (widget_state.put).
    for key, value in (("rank_index_filter", []), ("rank_only_passing", False),
                       ("rank_density_mode", _DEFAULT_DENSITY), ("rank_quick_pills", "All Universe")):
        put(key, value)
        if _URL_KEYS[key] in st.query_params:
            del st.query_params[_URL_KEYS[key]]
    st.session_state.pop("scr_show_all", None)


# ── Best mix (S329) ──────────────────────────────────────────────────────────

@st.cache_data(show_spinner=False, ttl=3600, max_entries=8)
def _best_mix(key: str, system: str, _close: pd.DataFrame, _rank_df: pd.DataFrame, _no_buy: dict | None):
    from src.engine import best_mix
    from src.engine.model_record import record_cap
    # The industries the record's cap reads, so the list is the one the practice book would take.
    return best_mix.pick(_close, _rank_df, _no_buy, record_cap(_close.columns, system)[0])


def best_mix_now(adj_close: pd.DataFrame, rank_df: pd.DataFrame, system: str | None = None):
    """The best mix's list at the ranking's close (engine/best_mix.pick), once per price state and list.

    Keyed on what it reads: the prices, the Nifty 100's dated list and the two filters. The score and rank columns are
    left out of the key as they are left out of the list: a reader's own weights move neither."""
    from src.core.disk_memo import value_fingerprint
    from src.engine.best_mix import BOOK, RANKING_READS, BestMix
    from src.engine.extra_universe import SYSTEM_750
    from src.engine.index_universe import index_history
    from src.engine.pipeline import known_fingerprint
    try:
        no_buy = index_history(BOOK.config["no_buy_index"])
        filters = rank_df[[c for c in RANKING_READS if c in rank_df.columns]]
        key = f"{known_fingerprint(adj_close)}_{value_fingerprint(no_buy)[:16]}_{_frame_key(filters.sort_values('Symbol'))}"
        return _best_mix(key, system or SYSTEM_750, adj_close, rank_df, no_buy)
    except Exception:  # noqa: BLE001 -- the list is one preset; the page and its other presets stand without it
        logger.warning("Screener: the best mix could not be worked out", exc_info=True)
        return BestMix(why="failed")


def with_best_mix(view: pd.DataFrame, mix) -> pd.DataFrame:
    """The picks among `view`'s rows, with their place by the best mix."""
    out = view[view["Symbol"].isin(mix.bought)].copy()
    out[BEST_MIX_RANK] = pd.to_numeric(out["Symbol"].map(mix.rank), errors="coerce")
    return out


def best_mix_note(mix, adj_close: pd.DataFrame, system: str | None = None) -> tuple[str, str]:
    """What the list is, before the table: a practice rule, not the site's ranking."""
    from src.engine.best_mix import BOOK
    from src.engine.extra_universe import SYSTEM_750
    if not mix.bought:
        return ("No best-mix list at this close.",
                "No stock passes its rules." if not mix.why else
                "It leaves out the Nifty 100's stocks, and the list could not be worked out just now. "
                "The other presets are not affected.")
    n = len(mix.bought)
    text = (f"{'This 1 stock' if n == 1 else f'These {n} stocks'} would be bought at the "
            f"{_day(_fmt.session_of(adj_close))} close with nothing held: the site's own score as it stood 5 sessions "
            f"earlier, with the Nifty 100's stocks left out. Recorded from {BOOK.inception.strftime('%B %Y')}")
    text += "." if (system or SYSTEM_750) == SYSTEM_750 else ", on the Nifty 750 only."
    return "Best mix is a practice rule, not the site's ranking.", text


@st.cache_data(show_spinner=False, ttl=3600)
def _new_high_counts(key: str, _prices: pd.DataFrame) -> pd.DataFrame:
    return new_extreme_counts(_prices)["high"]


def top50_changes(rank_df: pd.DataFrame):
    """Stocks that entered and left the top 50 in the last calendar month, by rank.

    "Rank (-1M)" is the rank on the last session on or before the same date a
    month back (`rank_history_position`), the date every page's rank trail uses.
    """
    if "Rank (-1M)" not in rank_df.columns:
        return None, None
    prev = pd.to_numeric(rank_df["Rank (-1M)"], errors="coerce")
    now = pd.to_numeric(rank_df["Rank"], errors="coerce")
    # A stock with no rank a month ago (new listing, new member) was not in the top 50 then
    # either: `prev > 50` dropped it (S193 B5: 19 entered where 22 did, 20 Nov, the list).
    entered = rank_df[(now <= 50) & ~(prev <= 50)].sort_values("Rank")
    left = rank_df[~(now <= 50) & (prev <= 50)].sort_values("Rank")
    return entered, left


def biggest_jumps(rank_df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """The n stocks that climbed most places in the last calendar month."""
    if "Rank (-1M)" not in rank_df.columns:
        return rank_df.iloc[0:0]
    prev = pd.to_numeric(rank_df["Rank (-1M)"], errors="coerce")
    now = pd.to_numeric(rank_df["Rank"], errors="coerce")
    gain = (prev - now)
    out = rank_df.assign(Places_gained=gain, Rank_last_month=prev)[gain > 0]
    return out.sort_values("Places_gained", ascending=False).head(n)


NOT_RANKED_REASON = "under 3 months of prices"
NOT_RANKED_REASON_1000 = "under 3 months of prices with us; their history is being collected"


def not_ranked_reason(system: str | None = None) -> str:
    """Why a member is not ranked, one reason per system (S203 sc.sys.1): the Nifty 1000's unranked stocks are
    mostly not new, their history is still being collected (S175); elsewhere they are too new."""
    from src.engine.extra_universe import SYSTEM_1000
    return NOT_RANKED_REASON_1000 if system == SYSTEM_1000 else NOT_RANKED_REASON


def system_note(system_name: str, ranked, members, *, nano: bool,
                reason: str = NOT_RANKED_REASON, prices=None) -> tuple[str, str]:
    """The Screener's footnote for the systems beyond the 750: what is ranked, and the stocks not ranked yet
    (owner, 27 Sep 2026), with their reason (`not_ranked_reason`). S203 sc.sys.1: "2 of the Nifty 1000's 3
    stocks are ranked, as one list." + "1 is not ranked yet: {reason}. C." Every name is listed, no "and
    more" (PAGE_DESIGN §2; S189 item 6)."""
    ranked_set = {str(x) for x in ranked}
    members = {str(x) for x in members}
    unranked = sorted(members - ranked_set)
    # An index takes the possessive ("the Nifty 1000's 3 stocks"); a list does not ("the > ₹2,000 Cr's" read badly).
    # The footnote uses the January name already (owner, 24 Nov 2026: "Ultra Nano Cap now"); until S198's switch the
    # list is still > ₹2,000 Cr outside the 750, so the bracket says so, naming the switch's month from its one constant.
    # From the first Ultra Nano Cap list the system carries that name and the bracket goes (S198 (e)).
    from src.engine.extra_universe import NANO_TERMS
    from src.engine.ultra_nano import SWITCH_BOOK
    today, ultra = NANO_TERMS[""], NANO_TERMS["ultra_nano"]
    lists = {today["name"]: f"the {ultra['short']} ({today['name']} until {SWITCH_BOOK:%B})",
             ultra["name"]: f"the {ultra['short']}", "Combined": "the combined universe"}
    m = len(members)
    stocks = "stock" if m == 1 else "stocks"
    whose = (f"of the {m:,} {stocks} in {lists[system_name]}" if system_name in lists
             else f"of the {system_name}'s {m:,} {stocks}")
    head = (f"{len(ranked_set):,} {whose} {'is' if len(ranked_set) == 1 else 'are'} ranked, "
            + ("among themselves." if nano else "as one list."))
    # A member with years of prices and no close on the ranking's session is not too new: it is named with its last
    # close (S309 F23, as the header's line, site_notice.no_recent_close).
    from src.ui.site_notice import last_close_names, no_recent_close
    stale = no_recent_close(unranked, prices)
    new = [s for s in unranked if s not in stale]
    k, j = len(new), len(stale)
    body = (f"{k:,} {'is' if k == 1 else 'are'} not ranked yet: {reason}. " + ", ".join(new) + ".") if k else ""
    if j:
        body += (" " if body else "") + (f"{j:,} {'has' if j == 1 else 'have'} no recent close, so "
                                         f"{'it is' if j == 1 else 'they are'} not ranked: "
                                         + ", ".join(last_close_names(stale)) + ".")
    return head, body


def month_ago(adj_close: pd.DataFrame | None, months: int = 1) -> pd.Timestamp | None:
    """The session a rank N months ago is read on (the engine's own rule)."""
    if adj_close is None or len(adj_close.index) == 0:
        return None
    idx = pd.DatetimeIndex(adj_close.index)
    pos = rank_history_position(idx, months)
    return idx[pos] if pos >= 0 else None


def _day(ts: pd.Timestamp | None) -> str:
    return "" if ts is None else f"{ts.day} {ts:%b}"


def _trail_words(adj_close: pd.DataFrame | None) -> str:
    d3, d1 = month_ago(adj_close, 3), month_ago(adj_close, 1)
    return f"on {_day(d3)} and {_day(d1)}" if d3 is not None and d1 is not None else "3 months and a month ago"


def _movers_heading(adj_close: pd.DataFrame | None) -> str:
    """ "What moved since 19 Oct": the session the 1M rank change counts from."""
    d = month_ago(adj_close, 1)
    return "What moved in the last month" if d is None else f"What moved since {_day(d)}"


def _passes(df: pd.DataFrame) -> pd.Series:
    return to_bool_mask(df.get("Above 50 EMA")) & to_bool_mask(df.get("Near 52W High"))


def _top_n(as_of=None) -> tuple[int, int]:
    from src.ui.sell_rules import config_at_next_check
    cfg = config_at_next_check(as_of)
    return int(cfg["top_n"]), int(cfg["buffer_n"])


def screener_title(rank_df: pd.DataFrame, adj_close: pd.DataFrame | None = None) -> str:
    """The answer to "which stocks lead, and which pass the filters?" (S203 sc.head.1): "49 of the top 50 pass
    both filters. 23 of them were not in the top 50 on 19 Oct." Not "can be bought": the book buys only the top
    {buy} qualified. The date is the session the 1M rank is read on (`month_ago`), as in the movers section."""
    if rank_df is None or rank_df.empty or "Rank" not in rank_df.columns:
        return "No stock is ranked yet."
    now = pd.to_numeric(rank_df["Rank"], errors="coerce")
    top = rank_df[now <= 50]
    n_top = len(top)
    if not n_top:
        return "No stock is ranked yet."
    n_q = int(_passes(top).sum())
    if n_q == 0:
        head = f"None of the top {n_top} passes both filters."
    elif n_q == n_top:
        head = f"All of the top {n_top} pass both filters."
    else:
        head = f"{n_q} of the top {n_top} {'passes' if n_q == 1 else 'pass'} both filters."
    prev = pd.to_numeric(top.get("Rank (-1M)"), errors="coerce") if "Rank (-1M)" in top.columns else None
    if prev is None or prev.isna().all():
        return head
    new = int((~(prev <= 50)).sum())     # no rank a month ago counts as outside (S193 B5)
    d1 = month_ago(adj_close, 1)
    when = f"on {_day(d1)}" if d1 is not None else "a month ago"     # not the running month (glossary 9)
    if new == 0:
        return f"{head} All of them were in the top {n_top} {when}."
    return f"{head} {new} of them {'was' if new == 1 else 'were'} not in the top {n_top} {when}."


def screener_lede(rank_df: pd.DataFrame, adj_close: pd.DataFrame | None, universe: str = "750") -> str:
    """S203 sc.head.2: the list named ({uni}), the book's two numbers from the rules (rule 9)."""
    # The ranking's session, not the frame's last row (S309 L13).
    when = "" if adj_close is None or not len(adj_close.index) else f" at the {_fmt.session_of(adj_close):%-d %b} close"
    buy, keep = _top_n(None if adj_close is None or not len(adj_close.index) else _fmt.session_of(adj_close))
    n = len(rank_df)
    # The list's name is dropped where it only repeats the count (owner, 28 Nov 2026: "Drop the repeat"; it read "The 750
    # ranked stocks of the 750"); a list named in words, or a count short of the list's number, keeps it.
    who = (f"The {n:,} stocks, ranked by momentum" if universe.isdigit() and int(universe) == n
           else f"The {n:,} stocks of the {universe}, ranked by momentum")
    ln = wl.lines(as_of=None if adj_close is None or not len(adj_close.index) else _fmt.session_of(adj_close))
    return f"{who}{when}. The book buys the top {buy} qualified and keeps a holding {wl.keep_rule(keep, ln.high_gap, ln.exit_ema)}."


def screener_universe(system: str | None = None) -> str:
    """{uni} for the served system: "750", "1000", "> ₹2,000 Cr list". The Nifty 1000 without NSE's list on disk
    ranks the 750 (app.py `_ranked_list`), and the lede then names the 750. app.py passes the system it served, which
    after a failed load is the 750 while the address keeps the chosen one (S310 F14); None reads the address."""
    from src.engine.extra_universe import SYSTEM_750, SYSTEM_1000, UNIVERSE_SHORT
    from src.ui import system_param
    system = system or system_param.current()
    if system == SYSTEM_1000:
        try:
            from src.loaders import extra_universe_loader as extra_loader
            if extra_loader.extra_members(SYSTEM_1000).empty:
                return UNIVERSE_SHORT[SYSTEM_750]
        except Exception:  # noqa: BLE001 -- the name only; the page draws either way
            logger.warning("Screener: the Nifty 1000 list could not be read for the lede", exc_info=True)
    return UNIVERSE_SHORT.get(system, "750")


# Two columns of short lines on a wide screen, one on a phone. No tag-shaped
# text in the CSS (PAGE_DESIGN §6: a comment holding one drops the block).
_KEY_BODY = (
    "<p><b>Qualified:</b> above the 50D EMA and within {gap} of the 52-week high. The qualified place is the "
    "stock's place among them, the number Actions and the Dashboard use; “Out” means it fails a filter, "
    "and the filter columns show ✗ and by how much, or it has no close that day (⏸ under Price gap).</p>"
    "<p><b>Rank before:</b> the rank among the ranked stocks {when}, the dates the Dashboard's rank trail "
    "uses. Past figures are grey; a click on a column heading sorts every stock.</p>"
    "<p><b>Held:</b> in the model book.{held_note} The book buys the top {buy} qualified and keeps a holding {rule}; "
    "a holding the book keeps has a qualified "
    "place even when it is no longer one to buy. In rank order the two rows where those places fall are named.</p>"
    "<p><b>Big movers:</b> rank moved {big} places or more {since}. <b>Volume spike:</b> today's volume "
    "{spike} times its {vwin}-day average or more.</p>"
)


# The Held line of the key when the model book could not be read (S309 F26: the marks vanished under a key that
# defines them, as if the book held none of the stocks).
BOOK_UNREAD_NOTE = " The model book could not be read just now, so no stock is marked."


def _key_numbers(adj_close: pd.DataFrame | None = None) -> dict:
    """The key's numbers from the rules themselves, not typed (S203 rule 9); "since 19 Oct", the session the
    1M rank change counts from (sc.key.1), or "in a month" without the prices."""
    d1 = month_ago(adj_close, 1)
    from src.engine.momentum import VOLUME_SPIKE, VOLUME_WINDOW
    from src.ui.sell_rules import config_at_next_check, exit_ema
    cfg = config_at_next_check(None if adj_close is None or not len(adj_close.index) else _fmt.session_of(adj_close))
    return {"gap": f"{1 - cfg['high_pct']:.0%}", "buy": cfg["top_n"], "keep": cfg["buffer_n"], "exit": exit_ema(cfg),
            "rule": wl.keep_rule(cfg["buffer_n"], round((1 - cfg["high_pct"]) * 100), exit_ema(cfg)),
            "big": BIG_MOVE_PLACES, "spike": f"{VOLUME_SPIKE:g}", "vwin": VOLUME_WINDOW,
            "since": "in a month" if d1 is None else f"since {_day(d1)}", "held_note": ""}


# In plain sight on a wide screen, folded on a phone (PAGE_DESIGN §2a; S189 item 3: at 390 px the key pushed
# the first stock row to about 1,080 px, below the first screen).
_KEY_HTML = (
    "<style>.scr-key{{columns:2;column-gap:40px;font-size:var(--fs-13);color:var(--c-text_2);margin:4px 0 0}}"
    ".scr-key p{{margin:0 0 6px;break-inside:avoid;max-width:80ch;line-height:1.5}}"
    ".scr-key b{{color:var(--c-ink);font-weight:600}}"
    ".scr-key-narrow{{display:none;font-size:var(--fs-13);color:var(--c-text_2)}}"
    ".scr-key-narrow summary{{cursor:pointer;color:var(--c-ink);font-weight:600;padding:6px 0}}"
    "@media (max-width:900px){{.scr-key{{columns:1}}.scr-key-wide{{display:none}}.scr-key-narrow{{display:block}}}}</style>"
    '<div class="scr-key scr-key-wide">' + _KEY_BODY + "</div>"
    '<details class="scr-key-narrow"><summary>How to read the table</summary><div class="scr-key">' + _KEY_BODY
    + "</div></details>"
)


@st.cache_data(show_spinner=False, ttl=3600)
def _qualified_trail(key: str, _prices: pd.DataFrame, symbols: tuple) -> dict:
    from src.engine import dashboard_insights as di
    # 6, 3, 2 and 1 months back: the Screener reads 3M and 1M, the stock page all four (S239 item 5).
    _, trails = di.rank_trails(_prices, [s for s in symbols if s in _prices.columns], when=di.long_trail_dates)
    keys = ("6m", "3m", "2m", "1m")
    return {k: {s: r[i] for s, r in trails.items() if r[i] is not None} for i, k in enumerate(keys)}


def with_book_columns(rank_df: pd.DataFrame, book_symbols=(),
                      history_prices: pd.DataFrame | None = None) -> pd.DataFrame:
    """A copy of the ranking with the columns the Screener table reads beside
    the rank: "Qualified Rank", the qualified place 6M, 3M, 2M and 1M ago
    ("Qualified (-6M)" and so on), and "Held".

    S87 (owner, 7 Nov): the place among the qualified (the list the book buys
    from, as on Actions) and the model book's holdings, marked "Held". The trail
    is the Dashboard's rank trail, from its own function, so one stock reads the
    same on every page (S154; Screener decision A, 21 Nov 2026).

    Worked out over the WHOLE ranking, then cut by the caller. The Watchlist and
    the stock page's peers drew the same table from the bare ranking, so every
    row read "Out" and nothing was "Held" (S184, 22 Nov 2026); a place worked out
    on a cut list would be the place within the cut, not among the qualified.
    """
    from src.engine.exit_watch import qualified_ranks, rules_at
    from src.ui.sell_rules import next_check
    view = rank_df.copy()
    # The holdings count under the rules the next check applies, as the plan counts them (S329).
    day = None if history_prices is None or history_prices.empty else _fmt.session_of(history_prices)
    view["Qualified Rank"] = view["Symbol"].map(qualified_ranks(rank_df, held=tuple(book_symbols or ()), rules=rules_at(next_check(day))))
    trail = qualified_trail(history_prices, rank_df)
    if trail is not None:
        for m in ("6", "3", "2", "1"):
            view[f"Qualified (-{m}M)"] = view["Symbol"].map(trail[f"{m}m"])
    # None: the model book could not be read, so "Held" is unknown on every row, not False (S309 F26).
    view["Held"] = None if book_symbols is None else view["Symbol"].isin(set(book_symbols))
    return view


def qualified_trail(prices: pd.DataFrame | None, rank_df: pd.DataFrame) -> dict | None:
    """{"6m": {symbol: place}, "3m": ..., "2m": ..., "1m": ...}: the Dashboard's rank trail
    for every ranked stock (`dashboard_insights.rank_trails`, S154). None when it cannot
    be worked out; the Screener then leaves its two trail columns (3M and 1M) out."""
    if prices is None or prices.empty or rank_df is None or rank_df.empty:
        return None
    try:
        from src.engine.pipeline import known_fingerprint
        syms = tuple(str(x) for x in rank_df["Symbol"])
        return _qualified_trail(f"{known_fingerprint(prices)}_{hash(syms)}", prices, syms)
    except Exception:  # noqa: BLE001 -- a failure costs the two columns, never the Screener
        logger.warning("Screener: the qualified-place trail could not be worked out", exc_info=True)
        return None


def behind_phrase(item: dict) -> str:
    """One clause per stale source, in words for each state (S193 E: the line read "Market caps are to date
    unknown; All-time highs are to 2y window, not all-time")."""
    label, as_of = str(item.get("label") or "The data"), str(item.get("as_of") or "")
    if "2y window" in as_of:
        return f"{label} are not in, so the highs shown are the last two years’"
    if not as_of or as_of == "date unknown":
        return f"{label} carry no date, so they may be old"
    return f"{label} are to {as_of}"


def data_line(rank_df: pd.DataFrame, adj_close: pd.DataFrame | None) -> str:
    """The data date and the counts; no source named (owner, 20 Nov 2026). A
    dataset that is behind is said, in the caution colour, by what it is."""
    when = "" if adj_close is None or not len(adj_close.index) else f"{_fmt.data_to(_fmt.session_of(adj_close))}. "
    line = f"{when}{_fmt.ranked_counts(rank_df)}"     # one sentence for every page (S264 C09-023)
    # A failed check reads "Prices carry no date, so they may be old", not as current (S264 C09-042).
    behind = []
    try:
        items = data_freshness() or []
    except Exception:  # noqa: BLE001 -- a warning line, never a reason to lose the Screener
        items = unchecked_freshness("Screener data line")
    for item in items:
        label = str(item.get("label") or "")
        if item.get("stale") and "ranked from" not in label.lower():
            behind.append(html.escape(behind_phrase(item)))
    extra = (' <span class="cau" style="color:var(--c-caution)"><span class="warn-word">Late:</span> ' + "; ".join(behind) + ".</span>") if behind else ""
    return f'<p class="qp-note" style="margin-top:28px">{html.escape(line)}{extra}</p>'


_MOVERS_CSS = (
    "<style>.mv-sec{border-top:1px solid var(--c-rule_strong);margin-top:40px;padding-top:22px}"
    ".mv-kick{margin:0 0 6px;font-size:var(--fs-12);font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--c-muted)}"
    ".mv-sec h2.mv-h{font-family:var(--font-serif)!important;font-weight:400!important;font-size:var(--fs-30)!important;"
    "line-height:1.2!important;margin:0 0 6px!important;max-width:36ch;letter-spacing:-0.3px!important}"
    ".mv-h .up{color:var(--c-up)}.mv-h .down{color:var(--c-down)}"
    ".mv-note{font-size:var(--fs-13);color:var(--c-muted);margin:0;max-width:80ch}"
    ".mv-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:40px;margin-top:22px;align-items:start}"
    ".mv-card h3{font-size:var(--fs-15)!important;font-weight:600!important;margin:0!important;font-family:var(--font-ui)!important}"
    ".mv-card h3 span{font-family:var(--font-mono);font-weight:500;color:var(--c-muted);margin-left:4px}"
    ".mv-card p{font-size:var(--fs-12);color:var(--c-muted);margin:2px 0 8px}"
    ".mv-wrap{overflow-x:auto}"
    "table.mv-t{border-collapse:collapse;width:100%;font-size:var(--fs-13);border-top:1.5px solid var(--c-ink)}"
    ".mv-t th{font-size:var(--fs-12);font-weight:600;color:var(--c-muted);padding:8px;border-bottom:1px solid var(--c-rule_strong);"
    "text-align:right;white-space:nowrap}"
    ".mv-t th.l,.mv-t td.l{text-align:left}"
    ".mv-t td{padding:6px 8px;border-bottom:1px solid var(--c-rule);text-align:right;white-space:nowrap;"
    "font-family:var(--font-mono);font-variant-numeric:tabular-nums}"
    ".mv-t td.l{font-family:var(--font-ui)}"
    ".mv-t td.l a{font-family:var(--font-mono);font-weight:600;color:var(--c-ink);text-decoration:none}"
    ".mv-t td.l a:hover{text-decoration:underline}"
    ".mv-t td.l small{display:block;font-size:var(--fs-12);color:var(--c-muted)}"
    ".mv-t .past{color:var(--c-faint)}.mv-t .now{font-weight:600}"
    ".mv-t .pos{color:var(--c-up)}.mv-t .neg{color:var(--c-down)}"
    ".mv-held{font-size:var(--fs-12);font-family:var(--font-ui);font-weight:600;border:1px solid var(--c-ink);"
    "padding:0 4px;margin-left:6px;border-radius:4px}"
    ".mv-card{min-width:0}"
    "@media (max-width:900px){.mv-grid{grid-template-columns:minmax(0,1fr);gap:28px}.mv-sec h2.mv-h{font-size:var(--fs-24)!important}}</style>"
)


def jumps_caption(k: int) -> str:
    """S203 sc.mv.4: the count is the rows' own, not "ten" printed over fewer; "1 to 5" only when a second table
    follows. "Anywhere in the ranking" stays (S189 item 2: the climbs land outside the top 50)."""
    if k == 0:
        return "No stock climbed since the date a month back."
    return (f"The {k} that climbed most places anywhere in the ranking" + (", 1 to 5." if k > 5 else "."))


def render_top50_changes(rank_df: pd.DataFrame, adj_close: pd.DataFrame | None = None,
                         held: set | None = None) -> None:
    """What moved in the month: the biggest climbs, the stocks that entered the
    top 50 and those that left it, every row shown (PAGE_DESIGN §2: no "View
    all"), headed by the finding (Screener redesign, 21 Nov 2026)."""
    entered, left = top50_changes(rank_df)
    if entered is None:
        return
    jumps = biggest_jumps(rank_df)
    held = held or set()
    d1 = month_ago(adj_close, 1)
    was_head = f"Rank {_day(d1)}" if d1 is not None else "Rank 1M ago"

    def esc(value) -> str:
        return html.escape(str(value))

    def ret(row) -> tuple[str, str]:
        v = pd.to_numeric(pd.Series([row.get("1M Return")]), errors="coerce").iloc[0]
        if pd.isna(v):
            return "–", ""
        # formats.pct, as the ranking table's 1M column above (S264 C09-039: round(v * 100, 1) read 0.1235 as
        # +12.3% here and +12.4% there); the tone follows the figure shown, none when it reads 0.0%.
        txt = _fmt.pct(float(v))
        return txt, ("pos" if txt.startswith("+") else "neg" if txt.startswith(_fmt.MINUS) else "")

    def table(title: str, note: str, rows, count: int | None = None) -> str:
        body = []
        for row in rows:
            now = int(row["Rank"])
            prev = pd.to_numeric(pd.Series([row.get("Rank (-1M)")]), errors="coerce").iloc[0]
            was = "–" if pd.isna(prev) else str(int(prev))
            moved = None if pd.isna(prev) else int(prev) - now
            mv = "–" if moved is None else (f"+{moved}" if moved > 0 else f"−{abs(moved)}" if moved < 0 else "0")
            mcls = "" if not moved else ("pos" if moved > 0 else "neg")
            r_txt, r_cls = ret(row)
            sym = str(row["Symbol"])
            tag = '<span class="mv-held">Held</span>' if sym in held else ""
            body.append(
                f'<tr><td class="l"><a href="{stock_href(sym)}" target="_self">{esc(sym)}</a>{tag}'
                f'<small>{esc(short_industry(row.get("Industry")))}</small></td>'
                f'<td class="past">{was}</td><td class="now">{now}</td>'
                f'<td class="{mcls}">{mv}</td><td class="{r_cls}">{esc(r_txt)}</td></tr>')
        n = len(body) if count is None else count
        cnt = f"<span>{n}</span>" if n >= 0 else ""
        return (f'<div class="mv-card"><h3>{esc(title)}{cnt}</h3><p>{esc(note)}</p>'
                '<div class="mv-wrap"><table class="mv-t"><thead><tr><th class="l">Stock</th>'
                f'<th>{esc(was_head)}</th><th>Now</th><th>Places</th><th>1M return</th></tr></thead>'
                f'<tbody>{"".join(body)}</tbody></table></div></div>')

    jr = jumps.to_dict("records")
    n_in, n_out = len(entered), len(left)
    # S203 sc.mv.2 (owner, 24 Nov 2026: "…furthest into it"): two sentences, the date named, ordinals; the
    # example is the biggest climb INTO the top 50, the section's subject: the ten biggest jumps land anywhere in
    # the ranking (S189 item 2, 24 Nov 2026: all ten at #118 to #376 that day).
    since = f" since {_day(d1)}" if d1 is not None else ""
    if n_in == 0:
        first = f'<span class="up">No stock entered the top 50</span>{since}'
        first += ' and <span class="down">none left</span>' if n_out == 0 else \
            f' and <span class="down">{n_out} left</span>'
    else:
        first = (f'<span class="up">{n_in} stock{"s" if n_in != 1 else ""} entered the top 50</span>{since} and '
                 + ('<span class="down">as many left</span>' if n_out == n_in else f'<span class="down">{n_out} left</span>'))
    finding = first + "."
    climbs = biggest_jumps(entered, n=len(entered)) if entered is not None and len(entered) else entered
    if climbs is not None and len(climbs):
        rows = climbs.to_dict("records")
        k = int(rows[0]["Places_gained"])
        tied = [r for r in rows if int(r["Places_gained"]) == k]
        if len(tied) > 1:
            names = [esc(r["Symbol"]) for r in tied]
            who = ", ".join(names[:-1]) + " and " + names[-1]
            finding += f" {who} climbed furthest into it, {k} places each."
        else:
            j = rows[0]
            finding += (f" {esc(j['Symbol'])} climbed furthest into it, {k} place{'s' if k != 1 else ''}, "
                        f"from {_fmt.ordinal(int(j['Rank_last_month']))} to {_fmt.ordinal(int(j['Rank']))}.")
    when = (f"Ranks among the ranked stocks on {_day(d1)}, the last session on or before the same date a month "
            "back, against today. Every row shown.") if d1 is not None else "Every row shown."
    # One footnote for the "–" in the rank-a-month-ago and places columns (S193 E, R1).
    import itertools
    from src.ui import missing_words as mw
    unranked = any(pd.isna(pd.to_numeric(pd.Series([r.get("Rank (-1M)")]), errors="coerce").iloc[0])
                   for r in itertools.chain(jr, entered.to_dict("records"), left.to_dict("records")))
    if unranked:
        when += " " + mw.column_note(f"{was_head} and Places", mw.stock_too_new() + ", not ranked on that date")
    jumps_html = (table("Biggest jumps", jumps_caption(len(jr)), jr[:5], len(jr))
                  + (table("Biggest jumps, 6 to 10", "\u00a0", jr[5:], -1) if len(jr) > 5 else ""))
    st.html(
        _MOVERS_CSS
        + f'<div class="mv-sec" id="t50-movement"><p class="mv-kick">{esc(_movers_heading(adj_close))}</p>'
        f'<h2 class="mv-h">{finding}</h2><p class="mv-note">{esc(when)}</p>'
        f'<div class="mv-grid">{jumps_html}</div>'
        '<div class="mv-grid">'
        + table("Entered the top 50", f"In the top 50 now, not on {_day(d1) or 'the date a month back'}.",
                entered.to_dict("records"))
        + table("Left the top 50", f"In the top 50 on {_day(d1) or 'the date a month back'}, not now.",
                left.to_dict("records"))
        + "</div></div>"
    )
