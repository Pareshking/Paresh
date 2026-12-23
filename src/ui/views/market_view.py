"""
The Market page (/market): are most stocks taking part, and is the market in an uptrend.

Called Breadth, at /breadth, until 21 Nov 2026; the breadth measures it draws keep
their names (src/engine/breadth.py).
"""

import pandas as pd
import streamlit as st

from src.ui import formats as _fmt

from src.engine.breadth import (
    OBSERVED_SUFFIX,
    YEAR_WINDOW,
    compute_hl_timeseries,
    compute_ma_breadth,
    get_recent_hl_events,
)
from src.core.config import SHORT_FORMS
from src.engine.pipeline import known_fingerprint, symbols_fingerprint
from src.ui import page_kit as kit
from src.ui.theme import render_saas_table
from src.engine.extra_universe import NANOCAP_250_NAME, NANOCAP_250_SHORT
from src.ui.views.market_questions_view import market_close, render_market_page_questions, size_closes


def index_members(rank_df: pd.DataFrame, index_name: str) -> list[str]:
    """Symbols tagged with exactly this index (config.SHORT_FORMS tags)."""
    if "Indices" not in rank_df.columns:
        return []
    tag = SHORT_FORMS.get(index_name, index_name).upper()
    tags = rank_df["Indices"].fillna("").astype(str).map(
        lambda v: {t.strip().upper() for t in v.split(",") if t.strip()}
    )
    return rank_df.loc[tags.map(lambda ts: tag in ts), "Symbol"].tolist()


def _by_index_rows(ph: str, adj_close: pd.DataFrame, rank_df: pd.DataFrame, ma_type: str) -> list:
    """The "Participation by index" rows: each index's share above its 50D average on the last session, as
    (name, %, "% · stocks counted", weak) rows. The engine's reading (breadth.compute_ma_breadth) on the
    index's members, so its average, warm-up and denominator are the universe chart's (S264 C09-022): a
    stock without a price and an average on the last row is not counted, not read as below."""
    rows = []
    # The Nifty 1000's other 250 last (S194 L3): tagged NANO250, present only where the system ranks them.
    for idx_name in ("NIFTY 50", "NIFTY NEXT 50", "NIFTY MIDCAP 150",
                     "NIFTY SMALLCAP 250", "NIFTY MICROCAP 250", NANOCAP_250_SHORT):
        # Exact tags, as indices_loader writes them (config.SHORT_FORMS).
        valid_syms = [s for s in index_members(rank_df, idx_name) if s in adj_close.columns]
        if not valid_syms:
            continue
        key = f"{ph}|{idx_name}|{symbols_fingerprint(valid_syms)}"
        last = compute_ma_breadth(key, adj_close[valid_syms], ("50D",), lookback=1, ma_type=ma_type)
        if last.empty or not int(last[f"50D{OBSERVED_SUFFIX}"].iloc[-1]):
            continue
        pct, n = float(last["50D"].iloc[-1]), int(last[f"50D{OBSERVED_SUFFIX}"].iloc[-1])
        rows.append((NANOCAP_250_NAME if idx_name == NANOCAP_250_SHORT else idx_name.title(), pct,
                     f"{_fmt.fixed(pct, 0)}% · {n}", pct <= 40))
    return rows


# Today's charts open on 12M (S193 H; owner, 23 Nov 2026: "12M"), with 3M and 6M as chips in each frame: a
# period is a cut of one 12-month series, so a click redraws the chart in place instead of rerunning the
# page. The Chart settings (average, periods, by index, the high/low window, % or count) still rerun it:
# each changes what is measured, not the dates shown (PAGE_DESIGN 4.1, the exception stated there).
PERIOD = {"default": "12M", "why": "lately", "chips": ["3M", "6M", "12M"]}
def _lookback(index) -> int:
    """Sessions sent for the longest chip: the last 365 days to the last session (rolling, never a calendar or
    financial year), from the session on or before the date a year back (owner, 24 Nov 2026: "365-day calendar window everywhere instead of 252")."""
    from src.engine.calendar_momentum import year_window_start
    n = len(index)
    return n - year_window_start(index, n - 1) if n else 0


def _usual_200(past: pd.DataFrame | None) -> tuple[float, float, pd.Timestamp] | None:
    """The middle half of the members-of-the-day 200D EMA share over its whole record (S237 G3: the usual range
    behind today's line, as Market's first breadth chart). No band until the record covers a full 365 days (owner,
    24 Nov 2026: "365-day calendar window everywhere"; S264 C09-025: it counted 250 rows)."""
    if past is None or "above_200" not in past:
        return None
    s = pd.to_numeric(past["above_200"], errors="coerce").dropna()
    if s.empty or pd.Timestamp(s.index[0]) > pd.Timestamp(s.index[-1]) - pd.DateOffset(years=1):
        return None
    return float(s.quantile(.25)), float(s.quantile(.75)), pd.Timestamp(s.index[0])


def _participation_chart(pct: pd.DataFrame, ma_type: str, pit: dict[str, pd.Series] | None = None,
                         usual: tuple[float, float, pd.Timestamp] | None = None) -> None:
    """Share of stocks above each average, over time, with the 40% and 60% lines (the site's chart kit).
    Each line counts the members of each date, leavers included (point-in-time history, S263 C-F6), when that
    history covers the window; otherwise today's ranked stocks, said in the label."""
    from src.ui import dash_charts as dc
    order = sorted(pct.columns, key=lambda c: int(str(c).rstrip("D")))
    from src.ui.tokens import LINE_CYCLE
    series = []
    for i, c in enumerate(order):
        s, who = pct[c], "today’s stocks"
        if pit and c in pit and pit[c].reindex(pct.index).notna().all():
            s, who = pit[c].reindex(pct.index), "members of each date"
        series.append({"name": f"{c} {ma_type}, {who}",
                       "values": [None if pd.isna(v) else round(float(v), 1) for v in s.to_numpy()],
                       "color": LINE_CYCLE[i % len(LINE_CYCLE)][0], "dash": LINE_CYCLE[i % len(LINE_CYCLE)][1]})
    bands = ([{"from": round(usual[0], 1), "to": round(usual[1], 1), "color": "fill"}]
             if usual and ma_type == "EMA" and "200D" in pct.columns else [])
    dc.render("lines", {"dates": [f"{d:%Y-%m-%d}" for d in pct.index], "yfmt": "pct", "yrange": [0, 100], "range": PERIOD,
                        "levels": [{"v": 60, "label": "60% broad", "color": "up"}, {"v": 40, "label": "40% narrow", "color": "down"}],
                        "bands": bands, "series": series}, label="Share of stocks above each average")
    if bands:
        kit.caption(f"Shaded: the usual range of the 200D EMA share, the middle half of days since {usual[2]:%b %Y}, "
                    f"{_fmt.fixed(usual[0], 0)}% to {_fmt.fixed(usual[1], 0)}%.")


def _highs_lows_chart(hl_df: pd.DataFrame, is_pct: bool) -> None:
    """New highs up, new lows down from zero, one bar per session (the site's chart kit)."""
    from src.ui import dash_charts as dc
    h_col, l_col = ("% New Highs", "% New Lows") if is_pct else ("New Highs", "New Lows")
    # A day with no count is missing, not "no new highs": None draws no bar and reads "–" (S264 C09-024).
    highs = pd.to_numeric(hl_df[h_col], errors="coerce")
    lows = pd.to_numeric(hl_df[l_col], errors="coerce")
    one = lambda v: None if pd.isna(v) else float(_fmt.half_up(float(v), 1))   # noqa: E731   half up (glossary 12)
    dc.render("bars", {"values": [one(v) for v in highs], "labels": [f"{d:%-d %b}" for d in hl_df.index],
                       "dates": [f"{d:%Y-%m-%d}" for d in hl_df.index], "range": PERIOD,
                       "full": [f"{d:%-d %b %Y}" for d in hl_df.index], "unit": "new highs" + (" (% of stocks)" if is_pct else ""),
                       "dp": 1 if is_pct else 0, "xn": 6, "height": 260, "color2": "--down",
                       "also": [["new lows" + (" (% of stocks)" if is_pct else ""), None if pd.isna(v) else -one(v)] for v in lows]},
              label="New highs against new lows each session")


# The high/low windows the picker offers, the year read as the last 365 days, rolling (breadth.YEAR_WINDOW; S264 C09-025).
# The sentences call the year "52W" (the approved S237 preview) and the picker "52-week" (GLOSSARY entry 14's word for
# sentences): two words, the owner's to make one (S264 C09-025, in TODO S264's owner list).
HL_WINDOWS = (52, 126, YEAR_WINDOW)
_WINDOW_WORD = {52: "52-day", 126: "126-day", YEAR_WINDOW: "52W"}
_PICKER_WORD = {52: "52-day", 126: "126-day", YEAR_WINDOW: "52-week"}
_YEAR_WORD = _WINDOW_WORD[YEAR_WINDOW]


def _b(cls: str, text: str) -> str:
    return f'<b class="{cls}">{text}</b>'


def today_sentence(breadth_df: pd.DataFrame, hl_df: pd.DataFrame, window: int = YEAR_WINDOW, ma_type: str = "EMA") -> str:
    """The answer under "Today's charts" (S237 G6, as the other sections): the last session's shares above the first two
    averages chosen, and the day's new highs and lows; colour on the high and low counts only (G2)."""
    if breadth_df is None or breadth_df.empty:
        return ""
    day = pd.Timestamp(breadth_df.index[-1])
    last = breadth_df.iloc[-1]
    cols = sorted((c for c in breadth_df.columns if not str(c).endswith(OBSERVED_SUFFIX) and pd.notna(last[c])),
                  key=lambda c: int(str(c).rstrip("D")))[:2]
    if not cols:
        return ""
    txt = f"On {day:%-d %b}, {_fmt.fixed(last[cols[0]], 0)}% of the stocks are above their {cols[0]} {ma_type}"
    if len(cols) > 1:
        txt += f" and {_fmt.fixed(last[cols[1]], 0)}% above their {cols[1]}"
    if hl_df is not None and not hl_df.empty and {"New Highs", "New Lows"} <= set(hl_df.columns):
        h, lo = int(hl_df["New Highs"].iloc[-1]), int(hl_df["New Lows"].iloc[-1])
        txt += (f"; {_b('dh-up', str(h))} made a new {_WINDOW_WORD.get(window, _YEAR_WORD)} high and "
                f"{_b('dh-down', str(lo))} a new low")
    return txt + "."


def highs_lows_note(hl_df: pd.DataFrame, window: int = YEAR_WINDOW) -> str:
    """The 12 months' extremes, labelled (S237 G3: a bar chart with its highest days named)."""
    if hl_df is None or hl_df.empty or "New Highs" not in hl_df:
        return ""
    h, lo = pd.to_numeric(hl_df["New Highs"], errors="coerce"), pd.to_numeric(hl_df["New Lows"], errors="coerce")
    w = _WINDOW_WORD.get(window, _YEAR_WORD)
    return (f"Most new {w} highs in the period: {int(h.max())} on {h.idxmax():%-d %b %Y}; most new lows: {int(lo.max())} on "
            f"{lo.idxmax():%-d %b %Y}.")


def events_sentence(ev: pd.DataFrame, window: int = YEAR_WINDOW) -> str:
    """A count above the list (S237: the list's answer first): stocks, then how often, since a stock can make several."""
    e = ev["Event"].astype(str).str.lower()
    sym = ev["Symbol"] if "Symbol" in ev else pd.Series(range(len(ev)), index=ev.index)
    hi, lo = e.str.contains("high"), e.str.contains("low")
    hs, ls = int(sym[hi].nunique()), int(sym[lo].nunique())
    w = _WINDOW_WORD.get(window, _YEAR_WORD)
    return (f"In the last 20 sessions, {_b('dh-up', str(hs))} {'stock' if hs == 1 else 'stocks'} made a new {w} high "
            f"and {_b('dh-down', str(ls))} a new low ({int(hi.sum())} and {int(lo.sum())} times; a stock can make several).")


def render_market_view(rank_df: pd.DataFrame, adj_close: pd.DataFrame,
                        history_prices: pd.DataFrame | None = None,
                        benchmark_close: pd.Series | None = None, system: str | None = None) -> None:
    """Two questions first (owner, 7 Nov: tipsheet's question pages as the
    model): are most stocks taking part, and is the market in an uptrend; each
    with its verdict, evidence, what changed and what would change it. Then
    today's charts and the stocks making new highs and lows."""
    # The title answers both questions (render_market_page_questions); index closes from the Dashboard's file (S154).
    from src.engine.extra_universe import SYSTEM_750
    if system is None:
        from src.ui import system_param
        system = system_param.current()
    # Every figure ends on the ranking's session, the header's and the footer's (S193 E): a newer session the ranking
    # holds back read "Market · end of day, 31 Dec" over "Data to 30 Dec", its counts taken over whichever stocks had
    # a close in it (S309 L13). Sectors cuts the same way.
    session = _fmt.session_of(adj_close)
    adj_close = _fmt.to_session(adj_close, session)
    history_prices = _fmt.to_session(history_prices, session)
    # The 750's members-of-the-day breadth history is joined only under the 750 (S194 L4, 23 Nov 2026).
    pit_ok = system == SYSTEM_750
    # The trend is read against Nifty Total Market, joined to the Nifty 500 before its launch on 14 Oct 2021
    # (S165; owner-approved 21 Nov 2026), so its ranges keep their long history. The earlier index is the
    # whole stored series (app.py passes five years, which ends before the join is needed).
    # data/benchmarks.csv has one reader, benchmark_store, behind the pack (S264 C02-001); price_loader caches this
    # call for an hour. The direct read of the committed file that followed an empty answer here
    # (index_levels.nse_benchmarks) went: it read the same file without the pack, so it could only disagree with it.
    from src.loaders.price_loader import fetch_benchmark_history
    earlier = fetch_benchmark_history(period="max")
    if earlier is None or not len(earlier):
        earlier = benchmark_close if benchmark_close is not None and len(benchmark_close) else None
    market, name = market_close(earlier)
    from src.engine.extra_universe import UNIVERSE_SHORT
    render_market_page_questions(rank_df, history_prices if history_prices is not None else adj_close,
                             market, size_closes(), pit_ok, UNIVERSE_SHORT.get(system, "750"), name)

    with st.container(key="br_chart_head", horizontal=True, vertical_alignment="center", gap="small"):
        st.html('<h2 id="q-charts" class="br-charts-h">Today\'s charts</h2>', width="stretch")
        with st.popover("Chart settings", icon=":material/tune:"):
            ma_type = st.segmented_control("Average", ["EMA", "SMA"], default="EMA",
                                           key="br_ma_type") or "EMA"
            sel_mas = st.multiselect("Periods", ["10D", "20D", "50D", "100D", "200D"],
                                     default=["50D", "200D"], key="br_sel_mas")
            bview = st.segmented_control("Participation by", ["Universe", "By Index"],
                                         default="Universe", key="br_bview") or "Universe"
            hl_window = st.segmented_control(
                "New high / low means", list(HL_WINDOWS), default=YEAR_WINDOW, required=True,
                format_func=_PICKER_WORD.__getitem__,
                key="hl_win_sel",
            ) or YEAR_WINDOW
            hl_disp = st.segmented_control("Show highs and lows as", ["% of Universe", "Stock Count"],
                                           default="% of Universe", key="hl_fmt_radio") or "% of Universe"

    if not sel_mas:
        kit.empty("Pick at least one EMA or SMA", "under Chart settings.")
        return

    # Whole-history fingerprint, not last date + shape (an intraday refresh
    # or a restatement kept the old key and served stale breadth).
    ph = known_fingerprint(adj_close)  # computed once in app.py's loader (S208)
    lookback = _lookback(adj_close.index)
    breadth_df = compute_ma_breadth(
        ph, adj_close, tuple(sel_mas), lookback=lookback, ma_type=ma_type
    )
    hl_df = compute_hl_timeseries(ph, adj_close, window=hl_window, lookback=lookback)

    # The figure tiles that sat here repeated the evidence table above. One sentence answers the charts (S237 G6).
    st.html(f'<p class="br-charts-a">{today_sentence(breadth_df, hl_df, hl_window, ma_type)}</p>')

    if not breadth_df.empty:
        if bview == "Universe":
            with kit.card("Participation", "br_part", f"above each {ma_type}"):
                # Percentage series only; the companion count columns are
                # metadata for the readings, not lines on the chart.
                _pct_cols = [c for c in breadth_df.columns if not c.endswith(OBSERVED_SUFFIX)]
                from src.engine import pit_breadth
                past = pit_breadth.load("total_market") if pit_ok else None
                pit = {}
                if past is not None:
                    # Every period and average on the members of each day (S263 C-F6): history to its last date,
                    # today's count after it. The 50D and 200D EMA keep the file's first two columns.
                    for c in _pct_cols:
                        col = f"{ma_type.lower()}_{c[:-1]}"
                        if col not in past and ma_type == "EMA" and c in ("50D", "200D"):
                            col = f"above_{c[:-1]}"
                        if col in past:
                            pit[c] = pit_breadth.splice(breadth_df[c], past, col)
                _participation_chart(breadth_df[_pct_cols], ma_type, pit, _usual_200(past))
        else:
            rows = _by_index_rows(ph, adj_close, rank_df, ma_type)
            with kit.card("Participation by index", "br_idx", f"above 50D {ma_type}"):
                if rows:
                    st.html(kit.bar_list(rows, scale=100))
                else:
                    kit.caption("No index tags on the ranked stocks.")

    from src.engine import pit_breadth
    hl_past = pit_breadth.load("total_market") if pit_ok else None
    hl_df = pit_breadth.splice_highs_lows(hl_df, hl_past, hl_window)
    if not hl_df.empty:
        with kit.card("New highs against new lows", "br_hl"):
            _highs_lows_chart(hl_df, is_pct=hl_disp == "% of Universe")
            kit.caption(highs_lows_note(hl_df, hl_window))

        hl_events_df = get_recent_hl_events(adj_close, rank_df, window=hl_window, lookback=20)
        with kit.card("Stocks making new highs and lows", "br_events", "last 20 sessions"):
            if hl_events_df.empty:
                kit.caption("No stock made a new high or low in the last 20 sessions.")
            else:
                st.html(f'<p class="br-charts-a" style="font-size:var(--fs-15)">{events_sentence(hl_events_df, hl_window)}</p>')
                ev_sel = st.segmented_control(
                    "Filter Events", ["All", "Highs", "Lows"], default="All",
                    key="hl_ev_filter", label_visibility="collapsed",
                ) or "All"
                disp = hl_events_df
                if ev_sel == "Highs":
                    disp = hl_events_df[hl_events_df["Event"].str.contains("high", case=False)]
                elif ev_sel == "Lows":
                    disp = hl_events_df[hl_events_df["Event"].str.contains("low", case=False)]
                render_saas_table(disp.rename(columns={"Industry": "Sector"}), max_height=420)   # glossary 2

    # Data date and counts, no sources (owner, 20-21 Nov 2026).
    st.html(f'<p class="qp-note" style="margin-top:18px">{_fmt.foot_line_html(rank_df, session)}</p>')
