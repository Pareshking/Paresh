import hashlib
import re
import time
from html import escape as _esc

import numpy as np
import pandas as pd
import streamlit as st

from pathlib import Path

from src.ui.tokens import FONTS, css_root, resolve, serif_face_css
from src.ui import formats as _fmt



# The serif's @font-face rules, read once from static/fonts.css (see
# tokens.serif_face_css for why they are inline rather than imported).
_SERIF_FACES = serif_face_css(
    (Path(__file__).resolve().parents[2] / "static" / "fonts.css").read_text(encoding="utf-8"))


# Never colour alone (S193 J1, owner 23 Nov 2026; GOV.UK warning text, USWDS
# alert): every caution-coloured text or box carries a "!" in a circle. The
# glyph is CSS generated content with empty alternative text ("!" / ""), so a
# screen reader does not read it; notices and boxes also start with a word
# ("Warning:", "Late:"), written by the code that draws them. Framed
# documents (the sortable tables) take the same rule from WARN_ICON_CSS.
WARN_ICON_SELECTORS = (
    ".stale-notice:not(.stale-notice-info)", ".pg-note", ".bt-warn", ".badge-yellow", ".hdr-pill-warn .hdr-dot",
    ".dh-watch", ".cau", ".mkt-strip .ms-v.warn",
)
WARN_ICON_CSS = (
    ", ".join(f"{sel}::before" for sel in WARN_ICON_SELECTORS)
    + ' { content: "!"; content: "!" / ""; display: inline-flex; align-items: center; justify-content: center;'
    " width: 1.2em; height: 1.2em; margin-right: 0.35em; border-radius: 50%; flex: none;"
    " background: var(--c-caution); color: var(--c-white); font-family: var(--font-ui);"
    " font-size: 0.78em; font-weight: 700; line-height: 1; font-style: normal; vertical-align: 0.12em; }"
    # the pill's dot becomes the icon itself
    " .hdr-pill-warn .hdr-dot { width: auto !important; height: auto !important; background: none !important; }"
    " .hdr-pill-warn .hdr-dot::before { margin-right: 0; font-size: 0.9em; }"
    " .warn-word { font-weight: 700; }"
)


def inject_custom_css() -> None:
    """The page's CSS. Colours and fonts come from src/ui/tokens.py."""
    # st.html, not st.markdown (19 Nov 2026): a markdown element waits for
    # Streamlit's Markdown renderer, about 440 KB of script fetched on first
    # use, so on a slow phone these rules arrived seconds after the st.html
    # headline and the page was drawn twice, unstyled and then styled. A
    # style-only st.html goes to Streamlit's event container, so it adds no
    # block at the top of the page either. The theme's variables come first so
    # every rule below can read them, then the serif's @font-face rules.
    st.html(f"<style>{css_root()}\n{_SERIF_FACES}\n{WARN_ICON_CSS}</style>" + _PAGE_CSS)
    # The skip link (audit F27) is the one visible-on-focus element; it keeps
    # the markdown block it always had.
    st.markdown('<a class="skip-link" href="#content">Skip to content</a>', unsafe_allow_html=True)


# The page stylesheet (S138 I6: moved out of this file, byte for byte). Read once at import;
# colours and sizes in it are var(--…) from src/ui/tokens.py, which css_root() defines.
_PAGE_CSS = (Path(__file__).with_name("page.css")).read_text(encoding="utf-8")


def _spark_window_key(sub_prices: pd.DataFrame) -> str:
    """Fingerprint the 60-session window the sparklines are drawn from.

    Same shape as src/engine/pipeline.frame_memo_key and for the same
    reason: within a trading day the window's last date and shape do not
    change, only the numbers in the final row do, so hashing that row is what
    makes an intraday refresh miss the cache instead of serving this morning's
    lines under this afternoon's prices. Everything before the last row is
    settled history, and a change there moves the shape or the date anyway.
    """
    try:
        last = pd.to_numeric(sub_prices.iloc[-1], errors="coerce").to_numpy(dtype="float64")
        digest = hashlib.md5(last.tobytes()).hexdigest()[:12]
        return f"{sub_prices.index[-1]}_{sub_prices.shape[0]}x{sub_prices.shape[1]}_{digest}"
    except Exception:
        # Un-fingerprintable means un-cacheable: return a value that never
        # repeats, so the map is recomputed rather than wrongly reused.
        return f"nokey_{id(sub_prices)}_{time.time()}"


# ── Percentage units ────────────────────────────────────────────────────────
# Two conventions meet in these tables. Some columns carry a FRACTION (0.0734
# means +7.34%); others carry a value already multiplied by 100 (7.34 means
# +7.34%). The renderer used to tell them apart by magnitude -- "<= 1.0, so it
# must be a fraction" -- and magnitude cannot recover a unit. It failed on
# precisely the rows that matter most:
#
#   Return % = 1.31 on a stock that gained 131%  ->  printed "+1.3%"
#   Max DD 3M = -0.8, an 0.8% drawdown           ->  printed "-80.0%"
#
# so a multibagger read as a rounding error, and the blotter's entry and exit
# prices refused to reconcile with the return beside them. The unit is a
# property of the column, so it is declared per column here. Any percentage
# column that is not declared now fails loudly instead of guessing from its
# magnitude.
FRACTION_PERCENT_COLUMNS: frozenset[str] = frozenset({
    # Backtest — trades, periods and stats
    "RETURN %", "MTD %", "STRATEGY NET", "BENCHMARK", "ALPHA VS BENCHMARK",
    "TOTAL RETURN", "GROSS RETURN", "NET RETURN", "ALPHA", "OUTPERFORM",
    "CAGR", "ANN RETURN", "WIN RATE", "MAX DRAWDOWN", "MAX DD",
    "6M NET RETURN", "6M ALPHA",
    "% OF 52W HIGH START", "% OF 52W HIGH END",
    # Shares of a group (sector cards) and a corporate-action move (close / previous - 1).
    "EMA %", "NEAR %", "PASS %", "MOVE %",
})

SCALED_PERCENT_COLUMNS: frozenset[str] = frozenset({
    # Already multiplied by 100 at source
    "TURNOVER", "TURNOVER %", "COST DRAG %", "WEIGHT %",
    "% HIGH", "% ATH", "% 50 EMA", "% 200 EMA", "% 20 EMA", "% 52W HIGH",
    "PERSISTENCE", "FFILL %",
    "DEL %", "DEL% 20D AVG", "DEL% PREV20D",
    "DAY CHG %", "PRICE_CHG_%", "P&L %", "DAY P&L %", "TARGET WEIGHT %", "WEIGHT DRIFT %",
    "RETURN SINCE ENTRY %",
    # The backtest's live book stores the entry weight x 100 (backtester: w * 100);
    # undeclared, it raised on the Backtest page's current book (7 Oct 2026).
    "ENTRY WEIGHT %",
    # exit_watch copies "% 50 EMA" and "% High", already x 100.
    "VS 50 EMA %", "VS 52W HIGH %",
})

# Window-parameterised families, so adding a horizon to MOMENTUM_WINDOWS does
# not silently reintroduce the guess for that column.
_FRACTION_PATTERNS = (re.compile(r"^\d+M RETURN$"),)
_SCALED_PATTERNS = (re.compile(r"^MAX DD \d+M$"),)


def percent_unit(column: object) -> str | None:
    """"fraction", "scaled", or None when the column has not declared a unit."""
    name = str(column).strip().upper()
    if name in FRACTION_PERCENT_COLUMNS or any(
        p.match(name) for p in _FRACTION_PATTERNS
    ):
        return "fraction"
    if name in SCALED_PERCENT_COLUMNS or any(p.match(name) for p in _SCALED_PATTERNS):
        return "scaled"
    return None


# Per-share prices are quoted to the paisa. Rounding them to the rupee -- which
# is what "two decimals only below 100" did to every stock above 100 rupees --
# means an entry of 157.65 and an exit of 168.40 print as 158 and 168, and the
# +6.8% beside them looks wrong because, at the precision shown, it is.
_PER_SHARE_PRICE_KEYS = ("CMP", "PRICE", "ENTRY", "EXIT")
_AGGREGATE_MONEY_KEYS = ("VALUE", "CAPITAL", "MCAP", "P&L", "DAY P&L")


_PCT_TEXT = re.compile(r"[+−-]?\d[\d,]*(?:\.\d+)?%")


def _is_pct_text_column(col: pd.Series) -> bool:
    """A text column holding only percentages (and dashes): it reads as figures."""
    if pd.api.types.is_numeric_dtype(col):
        return False
    vals = [str(v).strip() for v in col.dropna() if str(v).strip() not in ("", "–", "-")]
    return bool(vals) and all(_PCT_TEXT.fullmatch(v) for v in vals)


# A wrapped prose cell's width (em of the 13.5 px table font, TYPE "13") and its note's (12 px), and about how many
# characters a line of each holds: they size the frame, which cannot grow with its rows (st.iframe takes a fixed height).
_WRAP_EM, _WRAP_CHARS = 22, 43
# A body row's height, as the stylesheet draws it and the frame is sized by (S264 C07-007: the frame counted 44 px
# a row after F44 made rows 40, and left 4 px of blank space a row under each table).
_ROW_PX = 40
_NOTE_EM, _NOTE_CHARS = 22, 42
# A phone's line under another column's cell (`narrow_under`), and a phone's note under a name: narrow, so a table's
# first two columns keep to a 412 px screen (S273: the longest file name is 217 px, its note was 254).
_NARROW_EM, _NARROW_NOTE_EM, _NARROW_CHARS = 8.5, 18, 16
# A state in a table whose prose wraps wraps too, so the last column stays in an 871 px box (S273: "3 sessions late,
# behind its rule" ran the Files table 21 px past it on a desktop screen).
_STATE_EM = 10

_TD = re.compile(r"^(<td[^>]*>)(.*)(</td>)$", re.S)


def _narrow_hide(cell: str) -> str:
    """A heading or cell whose column hides on a phone, where its content shows under another column's (S273)."""
    return re.sub(r'^<(t[dh]) class="', r'<\1 class="narrow-hide ', cell, count=1)


def _with_narrow_line(cell: str, under: str) -> str:
    """`cell` with `under` (another cell) as a line beneath it, shown on a phone only (S273). The cell's own value
    goes in `cell-main`, the line the sort reads, so a date still sorts as a date with the line under it."""
    head, inner, tail = _TD.match(cell).groups()
    if 'class="cell-main"' not in inner:
        inner = f'<div class="cell-main">{inner}</div>'
    return f'{head}{inner}<div class="cell-narrow">{_TD.match(under).group(2)}</div>{tail}'


def _tall_rows_height(df: pd.DataFrame, wrap: tuple[str, ...], note_under: dict[str, str],
                      narrow_under: dict[str, str] | None = None) -> int:
    """Every row in view for a table whose prose wraps: each row's lines, counted generously (a frame too short
    hides rows behind a scroll with no bar; one too tall only leaves a margin under the last row). A phone's line
    under a cell (`narrow_under`) counts with the cell's own line, so a short row still fits it (S273)."""
    import math
    total = 48
    for row in df.to_dict("records"):
        lines = [math.ceil(len(str(row.get(c, ""))) / _WRAP_CHARS) * 19 for c in wrap]
        lines += [19 + math.ceil((len(n) + 2 + len(str(row.get(n, "")))) / _NOTE_CHARS) * 16 for n in note_under.values()]
        lines += [19 + math.ceil(len(str(row.get(u, ""))) / _NARROW_CHARS) * 16 for u in (narrow_under or {}).values()]
        total += max([20] + lines) + 22
    return total


def _header_cell(col, series: pd.Series) -> str:
    """A column heading, aligned as its cells are: counts and states centred, names left, figures right."""
    c_str = str(col).upper()
    if any(
        w in c_str
        for w in [
            "RANK",
            "DELTA",
            "Δ",
            "GAP",
            "STATUS",
            "STOCKS",
            "COUNT",
            "HOLDINGS",
            "TRADES",
            "IN ALL TOP",
            "QUADRANT",
            "ACTION",
        ]
    ):
        return f'<th class="th-center">{_esc(str(col))}</th>'
    elif any(
        w in c_str
        for w in [
            "SYMBOL",
            "INDUSTRY",
            "SECTOR",
            "STRATEGY",
            "TAXONOMY",
            "DESCRIPTION",
            "NAME",
            "COMPANY",
            "PERIOD",
            "MODEL",
            "OBJECTIVE",
            "REGIME",
            "WINDOW",
            "REASON",
            "MONTH",
        ]
    ):
        return f'<th class="th-left">{_esc(str(col))}</th>'
    elif _is_pct_text_column(series):
        return f'<th class="th-right">{_esc(str(col))}</th>'
    elif not pd.api.types.is_numeric_dtype(series):
        # A text column's cells sit left (the generic cell below), so its
        # heading does too; it sat right over left-aligned text (F44).
        return f'<th class="th-left">{_esc(str(col))}</th>'
    else:
        return f'<th class="th-right">{_esc(str(col))}</th>'


def _body_cell(col, val, row: dict, note_under: dict[str, str], wrap: tuple[str, ...], pct_text_cols: set) -> str:
    """One body cell: its alignment, tone and format from the column's name and the value's type (S264 C07-007).

    The value branches test (int, np.integer) and (float, np.floating): a frame that is all numbers hands
    numpy scalars to the row dicts, so keep those numpy arms."""
    if col in note_under:
        note = row.get(note_under[col])
        return (f'<td class="td-left"><div class="cell-main">{_esc(str(val))}</div>'
                f'<div class="cell-note">{_esc(note_under[col])}: {_esc(str(note))}</div></td>'
                if note not in (None, "") else f'<td class="td-left">{_esc(str(val))}</td>')
    if col in wrap and isinstance(val, str):
        return f'<td class="td-left td-wrap"><div>{_esc(val)}</div></td>'
    c_str = str(col).upper()

    if pd.isna(val) or val is None or str(val).strip() in ("", "nan", "None"):
        return '<td class="td-center text-muted">–</td>'
    if col in pct_text_cols and str(val).strip() in ("–", "-"):
        return '<td class="td-right text-muted">–</td>'

    # Special column formatting
    if "SYMBOL" in c_str:
        return (
            f'<td class="td-left"><span class="stock-ticker">{_esc(str(val))}</span></td>'
        )
    elif "QUADRANT" in c_str:
        q_val = str(val).capitalize()
        q_badge = {
            "Leading": "badge-green",
            "Weakening": "badge-yellow",
            "Lagging": "badge-red",
            "Improving": "badge-blue",
        }.get(q_val, "badge-neutral")
        return (
            f'<td class="td-center"><span class="badge-pill {q_badge}">{_esc(q_val)}</span></td>'
        )
    elif "STATUS" in c_str:
        status_str = str(val).strip()
        # A file behind its rule is stale data, the caution colour's one use (tokens.py; owner, 23 Nov 2026).
        status_class = (
            "badge-green" if status_str.upper() in {"HELD", "OPEN", "ACTIVE"}
            else ("badge-red" if status_str.upper() in {"CLOSED", "SOLD"}
                  else ("badge-yellow" if "BEHIND" in status_str.upper() else "badge-neutral"))
        )
        return (
            f'<td class="td-center"><span class="badge-pill {status_class}">{_esc(status_str)}</span></td>'
        )
    elif "ACTION" in c_str:
        # Every Action column is a record of trades, so it says what
        # happened: Bought / Sold / Held (owner, 12 Oct 2026). Plans
        # (the Actions page, filters) say Buy / Sell / Hold. The
        # engine's own codes ("🟢 BUY (Entry)", "⚪ HELD") are unchanged.
        act_str = str(val).upper()
        if "BUY" in act_str or "BOUGHT" in act_str:
            return (
                '<td class="td-center"><span class="badge-pill badge-green">Bought</span></td>'
            )
        elif "SELL" in act_str or "SOLD" in act_str:
            return (
                '<td class="td-center"><span class="badge-pill badge-red">Sold</span></td>'
            )
        elif any(w in act_str for w in ("HOLD", "HELD", "RETAINED")):
            return (
                '<td class="td-center"><span class="badge-pill badge-neutral">Held</span></td>'
            )
        else:
            return (
                f'<td class="td-center"><span class="badge-pill badge-neutral">{_esc(str(val))}</span></td>'
            )
    elif isinstance(val, (int, np.integer)) and not isinstance(val, bool):
        if any(w in c_str for w in ["DELTA", "Δ"]):
            clr = (
                "badge-green"
                if val > 0
                else ("badge-red" if val < 0 else "badge-neutral")
            )
            symbol = "▲" if val > 0 else ("▼" if val < 0 else "–")
            return (
                f'<td class="td-center"><span class="badge-pill {clr}">{symbol} {abs(int(val))}</span></td>'
            )
        elif any(
            w in c_str
            for w in ["RANK", "STOCKS", "COUNT", "HOLDINGS", "TRADES"]
        ):
            return (
                f'<td class="td-center"><strong>{int(val)}</strong></td>'
            )
        else:
            return f'<td class="td-right">{int(val):,}</td>'
    elif isinstance(val, (float, np.floating)):
        if any(w in c_str for w in ["DELTA", "Δ"]):
            # Rounded half away from zero first, and the arrow from the rounded figure (glossary 12,
            # S264 C07-006): 0.4 is "– 0", not "▲ 0", and 2.5 is 3, not 2.
            r = _fmt.half_up(val)
            clr = "badge-green" if r > 0 else ("badge-red" if r < 0 else "badge-neutral")
            symbol = "▲" if r > 0 else ("▼" if r < 0 else "–")
            return (
                f'<td class="td-center"><span class="badge-pill {clr}">{symbol} {abs(int(r))}</span></td>'
            )
        elif any(
            w in c_str
            for w in ["RANK", "STOCKS", "COUNT", "HOLDINGS", "TRADES"]
        ):
            return (
                f'<td class="td-center"><strong>{_fmt.fixed(val, 0)}</strong></td>'
            )
        # Whole-number counts that arrive as float (a NaN anywhere in
        # the column makes pandas store it that way): "3.00 buys" and
        # "42.00 days" read as measurements, not counts.
        elif any(w in c_str for w in ["BUYS", "SELLS", "(DAYS)", "SHARES"]) and float(val).is_integer():
            return f'<td class="td-right">{int(val):,}</td>'
        # 1. Returns & Alphas & Monthly returns (e.g. M-1, M-2, Strategy Net, Benchmark)
        elif (
            any(
                w in c_str
                for w in [
                    "RETURN",
                    "RET",
                    "P&L %",
                    "MTD",
                    "ALPHA",
                    "CAGR",
                    "DAY CHG",
                    "NET",
                    "BENCHMARK",
                ]
            )
            or c_str.startswith("M-")
            or "MONTH" in c_str
        ):
            clr = (
                "ret-pos"
                if val > 0
                else ("ret-neg" if val < 0 else "text-muted")
            )
            unit = percent_unit(col)
            if unit is None:
                raise ValueError(
                    f"Undeclared percentage unit for column {col!r}; "
                    "add it to FRACTION_PERCENT_COLUMNS or SCALED_PERCENT_COLUMNS."
                )
            as_fraction = unit == "fraction"
            return (
                f'<td class="td-right {clr}"><strong>{_fmt.pct(val, fraction=as_fraction)}</strong></td>'
            )
        # 2. Percentages (e.g. Del %, Win Rate, Turnover %, Cost Drag %, Weight %)
        elif any(
            w in c_str
            for w in [
                "%",
                "DD",
                "DRAWDOWN",
                "WIN RATE",
                "TURNOVER",
                "DEL",
                "DRAG",
                "FFILL",
                "HIGH",
                "EMA",
                "WEIGHT",
            ]
        ):
            clr = (
                "ret-neg"
                if any(w in c_str for w in ["DD", "DRAWDOWN", "DRAG"])
                else ""
            )
            unit = percent_unit(col)
            if unit is None:
                raise ValueError(
                    f"Undeclared percentage unit for column {col!r}; "
                    "add it to FRACTION_PERCENT_COLUMNS or SCALED_PERCENT_COLUMNS."
                )
            as_fraction = unit == "fraction"
            # A level or a share (weight, turnover, % of the 52W high)
            # takes no "+"; a change or a distance (drift, vs EMA) does.
            # A minus always shows (audit F11/F64: "+5.0%" weights).
            signed_ = any(w in c_str for w in ("DRIFT", "EMA", "VS ", "ALPHA", "CHG", "Δ"))
            return (f'<td class="td-right {clr}">'
                    f'{_fmt.pct(val, signed_=signed_, fraction=as_fraction)}</td>')
        # 3. Currency / Prices (e.g. CMP, Entry Price, Exit Price, Value, Capital)
        elif any(
            w in c_str for w in _PER_SHARE_PRICE_KEYS + _AGGREGATE_MONEY_KEYS
        ):
            if any(w in c_str for w in _PER_SHARE_PRICE_KEYS):
                return (
                    f'<td class="td-right">{_fmt.price(val)}</td>'
                )
            else:
                return (
                    f'<td class="td-right">{_fmt.inr(val)}</td>'
                )
        # 4. Multipliers & Ratios (e.g. Sharpe, Sortino, Calmar, Beta, Surge, Multiplier, Profit Factor, RS_Ratio, RS_Momentum)
        elif any(
            w in c_str
            for w in [
                "SHARPE",
                "SORTINO",
                "CALMAR",
                                        "RATIO",
                "BETA",
                "SURGE",
                "MULTIPLIER",
                "FACTOR",
                "PERSISTENCE",
                "RS_RATIO",
                "RS_MOMENTUM",
            ]
        ):
            # Ratios keep the two places they had; the rounding is half up with a true minus (S264 C07-006).
            if any(w in c_str for w in ["SURGE", "MULTIPLIER", "FACTOR"]):
                return (
                    f'<td class="td-right td-sharpe">{_fmt.fixed(val, 2)}×</td>'
                )
            else:
                return (
                    f'<td class="td-right td-sharpe">{_fmt.fixed(val, 2)}</td>'
                )
        # 5. Any other figure: two places, half up, with a true minus
        else:
            return f'<td class="td-right">{_fmt.fixed(val, 2)}</td>'
    elif any(w in c_str for w in ["INDUSTRY", "SECTOR"]):
        return f'<td class="td-left td-sector">{_esc(str(val))}</td>'
    elif isinstance(val, bool):
        return (
            f'<td class="td-center">{"Yes" if val else "No"}</td>'
        )
    elif isinstance(val, str) and _PCT_TEXT.fullmatch(val.strip()):
        # A percentage formatted upstream ("+3.4%", "−1.2%"): a figure,
        # so right-aligned and toned by its sign like any other return.
        t = val.strip()
        tone = "ret-pos" if t.startswith("+") else "ret-neg" if t.startswith(("−", "-")) else ""
        return f'<td class="td-right {tone}">{_esc(t)}</td>'
    else:
        return f'<td class="td-left">{_esc(str(val))}</td>'


def _saas_css(table_h: int) -> str:
    """The table's stylesheet; `table_h` caps the scroll box.

    One table style (audit F44), as the Screener's: no box, a rule above, the header on white under a darker rule,
    40 px rows on hairlines, a state as a coloured word rather than a filled pill, weights 500 and 600. The F44
    overrides were merged into the rules they overrode (S264 C07-007), so each property is set once."""
    return f"""<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
    background: transparent;
    font-family: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    color: var(--c-ink);
    -webkit-font-smoothing: antialiased;
    padding: 2px;
}}
.saas-table-wrapper {{
    width: 100%;
    max-height: {table_h}px;
    overflow: auto;
    border: 0;
    border-top: 1px solid var(--c-rule_strong);
    background: transparent;
    scrollbar-width: none !important;
    -ms-overflow-style: none !important;
    -webkit-overflow-scrolling: touch;
    overscroll-behavior-x: contain;
    touch-action: pan-x pan-y;
}}
.saas-table-wrapper::-webkit-scrollbar,
body::-webkit-scrollbar,
*::-webkit-scrollbar {{
    width: 0px !important;
    height: 0px !important;
    display: none !important;
    background: transparent !important;
}}
.saas-table {{
    width: max-content;
    min-width: 100%;
    border-collapse: separate;
    border-spacing: 0;
    font-family: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    font-size: var(--fs-13);
    color: var(--c-ink);
    white-space: nowrap;
}}
.saas-table thead tr th {{
    position: sticky;
    top: 0;
    z-index: 10;
    background: var(--c-white);
    color: var(--c-muted);
    font-family: 'IBM Plex Sans', sans-serif;
    font-size: var(--fs-12);
    font-weight: 500;
    height: 36px;
    padding: 0 10px;
    border-bottom: 1px solid var(--c-rule_strong);
    cursor: pointer;
    user-select: none;
    transition: color 0.15s ease;
}}
.saas-table thead tr th:hover {{ color: var(--c-ink); }}
.saas-table thead tr th.th-left {{ text-align: left; }}
.saas-table thead tr th.th-center {{ text-align: center; }}
.saas-table thead tr th.th-right {{ text-align: right; }}
.sort-indicator {{
    display: inline-block;
    margin-left: 4px;
    font-size: var(--fs-12);
    color: var(--c-ink);
    vertical-align: middle;
}}
.saas-table tbody tr.screener-row:hover td {{
    background-color: var(--c-subtle) !important;
}}
.saas-table td {{
    height: {_ROW_PX}px;
    padding: 0 10px;
    vertical-align: middle;
    font-family: 'IBM Plex Sans', sans-serif;
    font-size: var(--fs-13);
    border-bottom: 1px solid var(--c-rule);
}}
.saas-table th:first-child, .saas-table td:first-child {{ padding-left: 0; }}
.saas-table td.td-left {{ text-align: left; }}
.saas-table-wrapper.tall td {{ height: auto; padding-top: 11px; padding-bottom: 11px; vertical-align: top; }}
.saas-table td .cell-note {{ white-space: normal; max-width: {_NOTE_EM}em; margin-top: 3px; font-size: var(--fs-12);
    line-height: 1.35; color: var(--c-muted); }}
.saas-table td.td-wrap > div {{ white-space: normal; max-width: {_WRAP_EM}em; line-height: 1.45; }}
.saas-table-wrapper.tall td .badge-pill {{ white-space: normal; max-width: {_STATE_EM}em; line-height: 1.35; }}
.saas-table td.td-center {{ text-align: center; }}
.saas-table td.td-right {{ text-align: right; font-family: 'IBM Plex Mono', ui-monospace, monospace; font-variant-numeric: tabular-nums; }}
.saas-table td.td-sector {{
    font-family: 'IBM Plex Sans', sans-serif;
    color: var(--c-text_2);
    max-width: 180px;
    overflow: hidden;
    text-overflow: ellipsis;
}}
.saas-table td .cell-narrow {{ display: none; }}
/* After the cells' own padding, so a phone's 8 px applies to cells as to headings (S264 C07-007: the cells kept
   10 px, as this block sat before the rule it narrowed, and headings stood 2 px off the figures under them). */
@media (max-width: 640px) {{
    .saas-table thead tr th {{ padding: 0 8px; }}
    .saas-table td {{ padding: 0 8px; }}
    .saas-table th:first-child,
    .saas-table td:first-child {{
        position: sticky;
        left: 0;
        z-index: 12;
        background: var(--c-white);
        box-shadow: 6px 0 8px -8px rgba(14, 23, 38, 0.35);
    }}
    /* S273: a column whose content shows under another's cell hides on a phone (PAGE_DESIGN §3, owner 20 Nov). */
    .saas-table .narrow-hide {{ display: none; }}
    .saas-table td .cell-note {{ max-width: {_NARROW_NOTE_EM}em; }}
    .saas-table td .cell-narrow {{ display: block; white-space: normal; max-width: {_NARROW_EM}em; margin-top: 3px;
        font-size: var(--fs-12); line-height: 1.35; text-align: left; }}
}}
.stock-ticker {{
    font-family: 'IBM Plex Sans', sans-serif;
    font-weight: 600;
    font-size: var(--fs-13);
    color: var(--c-ink);
}}
.badge-pill {{
    display: inline-block;
    font-family: 'IBM Plex Sans', sans-serif;
    font-size: var(--fs-12);
    font-weight: 600;
}}
.badge-green {{ color: var(--c-up); }}
.badge-yellow {{ color: var(--c-caution); }}
.badge-red {{ color: var(--c-down_dark); }}
.badge-blue {{ color: var(--c-up_dark); }}
.badge-neutral {{ color: var(--c-muted); }}
.ret-pos {{ color: var(--c-up); font-weight: 600; }}
.ret-neg {{ color: var(--c-down_dark); font-weight: 600; }}
.td-sharpe {{ color: var(--c-up); font-weight: 600; }}
.text-muted {{ color: var(--c-muted); }}
{WARN_ICON_CSS}
</style>"""


# The click-to-sort script: blanks sink, dates sort as dates, the house minus reads as a minus.
_SORT_SCRIPT = """<script>
document.addEventListener('DOMContentLoaded', function() {
    const table = document.querySelector('.saas-table');
    if (!table) return;
    const thList = table.querySelectorAll('thead tr th');
    const tbody = table.querySelector('tbody');
    // S264 C07-001. The house minus (U+2212, formats.MINUS) is not a minus to parseFloat: "−3.0" read NaN and every
    // pair with a negative cell fell to text order. A date ("28 Oct 2026", "28 Oct", ISO) sorts as a date, not as
    // the number 28.
    const minus = t => t.replace(/−/g, '-');
    const MONS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    // S322 G12: the date a cell leads with ("1 Dec 2026 · 98%") and a month ("Oct 2026") sort as dates too.
    const asDate = shown => {
        const t = shown.split(' · ')[0];
        const mon = /^([A-Z][a-z]{2}) (\\d{4})$/.exec(t);
        if (mon && MONS.includes(mon[1])) return (+mon[2]) * 10000 + (MONS.indexOf(mon[1]) + 1) * 100;
        let m = /^(\\d{1,2}) ([A-Z][a-z]{2})(?: (\\d{4}))?$/.exec(t);
        if (m && MONS.includes(m[2])) return (+(m[3] || 0)) * 10000 + (MONS.indexOf(m[2]) + 1) * 100 + (+m[1]);
        m = /^(\\d{4})-(\\d{2})-(\\d{2})(?:[ T][\\d:.]+)?$/.exec(t);
        return m ? (+m[1]) * 10000 + (+m[2]) * 100 + (+m[3]) : null;
    };

    thList.forEach((th, colIdx) => {
        let currentDir = 'none';

        th.addEventListener('click', function() {
            currentDir = (currentDir === 'asc') ? 'desc' : 'asc';

            thList.forEach(otherTh => {
                const icon = otherTh.querySelector('.sort-indicator');
                if (icon) icon.remove();
                if (otherTh !== th) otherTh.removeAttribute('data-sort-dir');
            });

            th.setAttribute('data-sort-dir', currentDir);
            const ind = document.createElement('span');
            ind.className = 'sort-indicator';
            ind.textContent = currentDir === 'asc' ? ' ▲' : ' ▼';
            th.appendChild(ind);

            const rows = Array.from(tbody.querySelectorAll('tr.screener-row'));
            rows.sort((rowA, rowB) => {
                const cellA = rowA.children[colIdx];
                const cellB = rowB.children[colIdx];
                if (!cellA || !cellB) return 0;

                // A cell's own value, not the note or the phone's line under it (S273).
                const main = c => (c.querySelector('.cell-main') || c).innerText.trim();
                let txtA = main(cellA);
                let txtB = main(cellB);

                // Blanks sink to the bottom in both directions. Two blanks
                // compare EQUAL: returning 1 for both orders made the
                // comparator inconsistent, and the browser's sort may then
                // scramble the rows.
                const blankA = (txtA === '–' || txtA === '');
                const blankB = (txtB === '–' || txtB === '');
                if (blankA || blankB) return (blankA === blankB) ? 0 : (blankA ? 1 : -1);

                // A figure sorts by its stored value, not by the rounded text shown (S322 G12).
                const kept = c => c.getAttribute ? c.getAttribute('data-v') : null;
                const keptA = kept(cellA), keptB = kept(cellB);
                if (keptA !== null && keptB !== null) {
                    return currentDir === 'asc' ? (keptA - keptB) : (keptB - keptA);
                }

                const dateA = asDate(txtA), dateB = asDate(txtB);
                if (dateA !== null && dateB !== null) {
                    return currentDir === 'asc' ? (dateA - dateB) : (dateB - dateA);
                }

                // "– 0" is the level cell: its en dash is stripped with the arrows (the em dash stripped before is in no cell).
                if (txtA.startsWith('▲') || txtA.startsWith('▼') || txtA.startsWith('–')) {
                    let numA = parseFloat(txtA.replace(/[▲▼–—\\s]/g, '')) * (txtA.startsWith('▼') ? -1 : 1);
                    let numB = parseFloat(txtB.replace(/[▲▼–—\\s]/g, '')) * (txtB.startsWith('▼') ? -1 : 1);
                    if (!isNaN(numA) && !isNaN(numB)) {
                        return currentDir === 'asc' ? (numA - numB) : (numB - numA);
                    }
                }

                let cleanA = minus(txtA.replace(/[₹,×%+#]/g, '')).trim();
                let cleanB = minus(txtB.replace(/[₹,×%+#]/g, '')).trim();
                let valA = parseFloat(cleanA);
                let valB = parseFloat(cleanB);

                if (!isNaN(valA) && !isNaN(valB) && cleanA !== '' && cleanB !== '') {
                    return currentDir === 'asc' ? (valA - valB) : (valB - valA);
                }

                return currentDir === 'asc' ? txtA.localeCompare(txtB) : txtB.localeCompare(txtA);
            });

            rows.forEach(r => tbody.appendChild(r));
        });
    });
});
</script>"""


def _with_stored_value(cell: str, val) -> str:
    """A figure's cell carrying the number itself, which the click-to-sort reads (S322 G12)."""
    if isinstance(val, (bool, np.bool_)) or not isinstance(val, (int, float, np.integer, np.floating)) or not np.isfinite(val):
        return cell
    return cell.replace("<td ", f'<td data-v="{float(val)!r}" ', 1)


def render_saas_table(
    df: pd.DataFrame,
    max_height: int | None = None,
    *,
    wrap: tuple[str, ...] = (),
    note_under: dict[str, str] | None = None,
    narrow_under: dict[str, str] | None = None,
) -> None:
    """Render a borderless table (Configuration and Market use it).

    wrap: prose columns whose text wraps at about 22 em instead of widening the table past its box.
    note_under: {label column: note column}: the note column shows as a muted line under the label ("Read by:
    Dashboard, Portfolio"), not as a column of its own (PAGE_DESIGN §3: "a note under the name in small muted
    text"). With either, the frame is sized to show every row.
    narrow_under: {column: column}: on a phone the second column's cell shows as a line under the first's and its
    own column hides; on a wider screen nothing changes (S273: a 412 px screen never reached Configuration's
    Status column)."""
    note_under = dict(note_under or {})
    notes = set(note_under.values())
    narrow_under = dict(narrow_under or {})
    narrow_hidden = set(narrow_under.values())
    if df.empty:
        # A filter with no match reads as a plain line with the way out, never st.info (S193 E, R4).
        from src.ui import page_kit as kit
        from src.ui import missing_words as mw
        kit.empty(mw.NO_ROWS, mw.NO_ROWS_WAY_OUT)
        return

    n_rows = len(df)
    tall = bool(wrap or note_under)
    if max_height is None:
        table_h = _tall_rows_height(df, wrap, note_under, narrow_under) if tall else min(600, n_rows * _ROW_PX + 48)
    else:
        table_h = max_height

    headers_html = [_narrow_hide(_header_cell(col, df[col])) if col in narrow_hidden else _header_cell(col, df[col])
                    for col in df.columns if col not in notes]

    tall_class = "tall" if tall else ""
    rows_html = []
    pct_text_cols = {c for c in df.columns if _is_pct_text_column(df[c])}
    # Plain dicts rather than iterrows(): a Series per row is ~3.4x the cost over a large frame. An all-number frame
    # hands numpy scalars to the dicts, which _body_cell's numpy arms take.
    for row in df.to_dict("records"):
        cells_html = []
        for col in df.columns:
            if col in notes:
                continue
            cell = _body_cell(col, row[col], row, note_under, wrap, pct_text_cols)
            cell = _with_stored_value(cell, row[col])
            if col in narrow_hidden:
                cell = _narrow_hide(cell)
            if col in narrow_under:
                under = narrow_under[col]
                cell = _with_narrow_line(cell, _body_cell(under, row[under], row, note_under, wrap, pct_text_cols))
            cells_html.append(cell)
        rows_html.append(f'<tr class="screener-row">{"".join(cells_html)}</tr>')

    saas_page_html = f"""<!DOCTYPE html>
<html lang="en"><title>Table</title>
<head>
<meta charset="utf-8">
<link href="{FONTS["font_css"]}" rel="stylesheet">
{_saas_css(table_h)}
</head>
<body>
<div class="saas-table-wrapper {tall_class}">
    <table class="saas-table">
        <thead>
            <tr>{"".join(headers_html)}</tr>
        </thead>
        <tbody>
            {"".join(rows_html)}
        </tbody>
    </table>
</div>
{_SORT_SCRIPT}
</body>
</html>"""
    st.iframe(resolve(saas_page_html), height=table_h + 10)
