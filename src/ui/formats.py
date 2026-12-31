"""How numbers read on the site: one place for signs, rupees and percentages.

House style (pre-launch audit F5/F6, owner 7 Nov 2026):

* A minus is U+2212, never a hyphen, and a value is rounded before it is
  signed, so nothing reads "-0.0%".
* Rupees use Indian grouping (₹28,27,942; ₹1,26,433 Cr), and the sign comes
  before the rupee symbol (−₹954, not ₹-954). Index levels are not rupees and
  keep NSE's own grouping.
* Percentages carry one decimal and, where the sign is the point, a + or −.
* Every displayed figure rounds half away from zero on its decimal value
  (glossary 12, owner 23 Nov 2026): ₹892.50 → ₹893, −2.45% → −2.5%. Python's
  round() rounds half to even and 2.45 is not exact in binary, so rounding goes
  through Decimal(repr(x)); the charts' JavaScript does the same (``rnd`` in
  static/dash_charts.js and lw_chart.py), and a test holds the two together.
* Prices, moving averages and any ₹ level are whole rupees, below ₹100 too (owner,
  22 Nov 2026: "price etc, Moving averages etc should be in round numbers, return
  only with Max one decimal values like 11.1% not 11.11%", and the same day: whole
  rupees "including below ₹100"; S173). Display only: stored data, the Kite basket
  and every calculation keep their exact values. The CSV exports give two decimals
  (four for the score) through pandas' round, which does not round half up: 0.125
  gives 0.12 there (S236 F19, src/ui/export.py).

No streamlit import, so the theme, the page kit and framed tables can all use it.
"""
from __future__ import annotations

import math
from decimal import ROUND_HALF_UP, Decimal

from src.core.config import CRORE

MINUS = "−"
DASH = "–"
# The ranking Score, on the Screener and the stock page alike (S264 C06-030): at two places 8 of the 750's top 40
# shared a Score with a neighbour ranked apart (11 Dec 2026), at three 1. Decided by that count, owner to confirm.
SCORE_PLACES = 3
_NUMBER_WORDS = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten")


def number_word(n: int) -> str:
    """A small count in words, as the pages write it ("five horizons"); above ten, digits (S264 C06-031)."""
    n = int(n)
    return _NUMBER_WORDS[n] if 0 <= n < len(_NUMBER_WORDS) else str(n)


def _finite(x) -> float | None:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def _missing(x) -> bool:
    """None, NaN, NaT, pandas' NA or an infinite number: a value that is not there."""
    if x is None:
        return True
    try:
        if x != x:          # NaN and NaT are not equal to themselves
            return True
    except (TypeError, ValueError):
        # pandas' NA: `NA != NA` is NA, and its truth raises; it read "<NA>" (S264 C06-001).
        return type(x).__name__ == "NAType"
    return isinstance(x, float) and math.isinf(x)


def half_up(v: float, digits: int = 0) -> Decimal:
    """v rounded half away from zero on its decimal value: 892.5 -> 893, -2.45 -> -2.5, 0.05 -> 0.1.

    Decimal(repr(v)) reads the number as it is written (2.45, not 2.4500000000000001776...), and
    ROUND_HALF_UP is half away from zero. Display only: the value itself is never stored rounded.

    A rounding primitive for a finite number; the formatters below are the guard for a missing one (S264 C06-001:
    `fixed`, `signed`, `moved` print "–" and `reads_zero` is False for None, NaN, pd.NA or infinity)."""
    d = v if isinstance(v, Decimal) else Decimal(repr(float(v)))
    return d.quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP)


def _percent(v: float, fraction: bool):
    """v as a percent, exactly: 0.0705 gives the Decimal 7.05, where 0.0705 * 100 is 7.049999999999999."""
    return Decimal(repr(float(v))) * 100 if fraction else v


def fixed(v: float, digits: int = 1, fraction: bool = False) -> str:
    """A plain number to ``digits`` places, half away from zero, no sign added: "2.5", "−0.1".

    fraction=True takes a share (0.0705) and gives its percent figure ("7.1") without the float error
    of 0.0705 * 100. "–" for NaN or an infinite value: Decimal cannot round either, and the f-strings this
    replaced printed "nan" or "inf" there."""
    if not isinstance(v, Decimal) and _finite(v) is None:
        return DASH
    r = half_up(_percent(v, fraction), digits)
    return f"{MINUS if r < 0 else ''}{abs(r):.{digits}f}"


def signed(v: float | Decimal, digits: int = 1, plus: bool = True) -> str:
    """Rounded first (half away from zero), then signed: "+2.3", "−1.9", "0.0"; "–" for NaN or infinity."""
    if not isinstance(v, Decimal) and _finite(v) is None:
        return DASH
    r = half_up(v, digits)
    sign = ("+" if plus else "") if r > 0 else MINUS if r < 0 else ""
    return f"{sign}{abs(r):.{digits}f}"


NEW_HIGH = "New high"
# The statutory share of a round trip's cost, in one sentence for the Guide and the Backtest (S264 C08-052: the
# Guide named STT and stamp duty only). With every part it is 22.2 bps at zerodha.com/charges' rates, read 4 Dec
# 2026: STT 0.1% each side 20, stamp 0.015% 1.5, NSE 0.00307% each side 0.61, SEBI ₹10 a crore 0.02, GST 18% of
# those fees 0.11; config.STATUTORY_COST_BPS rounds it to 22.
STATUTORY_CHARGES = ("STT (0.1% on the buy and on the sell), stamp duty (0.015% on the buy), and the exchange and "
                     "SEBI fees with GST on them")


def from_high(v: float) -> str:
    """How far a price is below its high, in percent: "−3.2%", and "New high" at the high itself (v >= 0).

    The Screener's word and rule (owner, 7 Nov 2026, SCREENER_REQUIREMENTS row 8), one name on every page
    (S264 C08-056 (a), glossary 14: Indices said "at high" and Actions "at the high", each within 0.05%)."""
    if _finite(v) is None:
        return DASH
    return NEW_HIGH if v >= 0 else f"{signed(v, 1, plus=False)}%"


def reads_zero(v: float, digits: int = 1, fraction: bool = False) -> bool:
    """True when v shows as 0.0 at ``digits`` places: the one test for "level" in a sentence (S203 rule 4).
    fraction=True reads v as a share (0.0004 shows as 0.0%). False for a missing value (None, NaN, pd.NA,
    infinity), which shows as "–", not 0.0 (S264 C06-001: None raised TypeError and infinity InvalidOperation)."""
    if not isinstance(v, Decimal) and _finite(v) is None:
        return False
    return half_up(abs(_percent(v, fraction)), digits) == 0


def moved(v: float, digits: int = 1, unit: str = "%", fraction: bool = False) -> str:
    """A return in a sentence, the sign in a word and the figure unsigned (S203 rule 2):
    "up 5.5%", "down 1.2%", "unchanged" when it shows as 0.0. fraction=True takes 0.055 for 5.5%.
    "–" for a missing value (S264 C06-001: NaN read "down –%", None and infinity raised)."""
    if not isinstance(v, Decimal) and _finite(v) is None:
        return DASH
    if reads_zero(v, digits, fraction):
        return "unchanged"
    return f"{'up' if v > 0 else 'down'} {fixed(abs(v), digits, fraction)}{unit}"


def indian_group(whole: int) -> str:
    """Digits in Indian grouping: 2827942 -> "28,27,942"."""
    s = str(abs(int(whole)))
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    pairs = []
    while len(head) > 2:
        pairs.insert(0, head[-2:])
        head = head[:-2]
    if head:
        pairs.insert(0, head)
    return ",".join(pairs) + "," + tail


def grouped(x, digits: int = 0) -> str:
    """A figure in Indian grouping, half away from zero, with a U+2212 minus: "1,22,000", "−954",
    "26,172.4"; "–" when missing. For rupee figures whose unit sits in the column head ("FPI net, ₹ Cr")."""
    v = _finite(x)
    if v is None:
        return DASH
    r = half_up(v, digits)
    whole = int(abs(r))
    frac = f"{abs(r) - whole:.{digits}f}"[1:] if digits else ""
    return f"{MINUS if r < 0 else ''}{indian_group(whole)}{frac}"


def crore(x, plus: bool = True) -> str:
    """A sum in crore as the glossary writes it (entry 5): "+₹1.22 lakh Cr", "−₹38,000 Cr", "₹954 Cr".

    From 1,000 Cr the figure goes to the nearest thousand, from 1 lakh Cr to two decimals of a lakh. The
    band is chosen on the rounded figure, so 99,600 reads "₹1.00 lakh Cr", not "₹1,00,000 Cr", and the sign
    is taken after rounding, so 0.3 reads "₹0 Cr", not "+₹0 Cr". "–" when missing; plus=False drops the +."""
    v = _finite(x)
    if v is None:
        return DASH
    a = Decimal(repr(abs(v)))
    if half_up(a) < 1000:
        r = half_up(a)
        body = f"{indian_group(int(r))} Cr"
    else:
        k = half_up(a / 1000) * 1000
        if k >= 100000:
            r = half_up(a / 100000, 2)
            body = f"{r:.2f} lakh Cr"
        else:
            r = k
            body = f"{indian_group(int(k))} Cr"
    sign = "" if r == 0 else MINUS if v < 0 else ("+" if plus else "")
    return f"{sign}₹{body}"


def lakh(x) -> str:
    """A rupee sum in lakh below a crore, in crore from it, as Actions writes trade sums (owner, 22 Nov 2026:
    "₹34,05,000" was "completely opposite"): "₹34.1 lakh", "₹1.25 Cr", "−₹2.0 lakh".

    The band is chosen on the rounded figure, so ₹99,96,000 reads "₹1.00 Cr", not "₹100.0 lakh", and the sign
    comes before the ₹ after rounding (S264 C08-004). "–" when missing."""
    v = _finite(x)
    if v is None:
        return DASH
    a = Decimal(repr(abs(v)))
    r = half_up(a / 100000, 1)
    if r < 100:
        body = f"{r:.1f} lakh"
    else:
        r = half_up(a / Decimal(int(CRORE)), 2)
        body = f"{r:.2f} Cr"
    return f"{MINUS if v < 0 and r != 0 else ''}₹{body}"


def inr(x, decimals: int = 0, plus: bool = False) -> str:
    """₹ amount in Indian grouping: "₹28,27,942", "−₹954", "₹2,340.00"."""
    v = _finite(x)
    if v is None:
        return DASH
    r = half_up(v, decimals)
    whole = int(abs(r))
    frac = f"{abs(r) - whole:.{decimals}f}"[1:] if decimals else ""
    sign = MINUS if r < 0 else ("+" if plus and r > 0 else "")
    return f"{sign}₹{indian_group(whole)}{frac}"


def price(x, plus: bool = False) -> str:
    """A price or price level for display: "₹2,906", "₹70" (whole rupees, Indian grouping, at any
    level: S173, owner 22 Nov 2026). Display only."""
    v = _finite(x)
    if v is None:
        return DASH
    return inr(v, 0, plus=plus)


def pts(x, digits: int = 1, fraction: bool = True) -> str:
    """A difference between two returns, in percentage points: 0.083 -> "+8.3 pts".

    Alpha is the strategy's return less the index's, so "+8.3%" would read as
    8.3% OF the index's return (owner, 8 Nov 2026: points, S97 d).
    """
    v = _finite(x)
    if v is None:
        return DASH
    return f"{signed(_percent(v, fraction), digits)} pts"


def ordinal(n) -> str:
    """1st, 2nd, 3rd, 11th, 21st, 697th. A place is a whole number already; a percentile is rounded half up first,
    like every other figure (glossary 12): 79.5 -> "80th". One rule for every page (S264 C09-031: five copies,
    two of them rounding half to even and two truncating). "–" when missing (S264 C08-038: the Dashboard's split
    table reads a percentile that can be blank)."""
    if _finite(n) is None:
        return DASH
    k = int(half_up(n))
    return f"{k}{'th' if 10 <= k % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(k % 10, 'th')}"


def tone(x) -> str:
    """The colour class of a signed figure: "dh-up" above zero, "dh-down" below, "" at zero or when missing.
    One rule for every page (S264 C08-012: Portfolio's treated NaN, the Dashboard's did not)."""
    v = _finite(x)
    return "" if v is None else "dh-up" if v > 0 else "dh-down" if v < 0 else ""


def pct(x, signed_: bool = True, digits: int = 1, fraction: bool = True) -> str:
    """A return as a percentage: 0.023 -> "+2.3%" (fraction=False takes 2.3)."""
    v = _finite(x)
    if v is None:
        return DASH
    return f"{signed(_percent(v, fraction), digits, plus=signed_)}%"


def date(x, short: bool = False) -> str:
    """A date for display: "20 Nov 2026", or "20 Nov" in a tight column (S173 rule 3). Text that is not a date
    is returned as it is, so a table can pass every cell through. A missing date (None, NaN, NaT) or an
    infinite number reads "–" (S193 E), never "None" or "nan"."""
    import re
    from datetime import date as _date

    if _missing(x):
        return DASH
    if hasattr(x, "strftime"):
        d = x
    else:
        m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})(?:[ T]00:00:00)?", str(x).strip())
        if not m:
            return str(x)
        d = _date(int(m[1]), int(m[2]), int(m[3]))
    return f"{d.day} {d.strftime('%b')}" + ("" if short else f" {d.year}")


# A stock's size, as the glossary writes it (glossary 3, owner 23 Nov 2026); the data keeps "Large", "Mid", ...
SIZE_NAMES = {"Large": "Large Cap", "Mid": "Mid Cap", "Small": "Small Cap", "Micro": "Micro Cap"}


def size(key) -> str:
    """A size for display: "Small" -> "Small Cap"; "Nano Cap" and anything else unchanged."""
    return SIZE_NAMES.get(str(key), str(key))


def month_tile(as_of, lower: bool = False) -> str:
    """The month figure's label: "Month so far · Dec" while the month is open, "Whole month · Dec" from its last
    session's close, when the figure is the whole month's (S284 (c): the 31 Dec evening read "so far" for a December
    whose book had been sold). `lower`: for use after a comma ("The book, month so far · Dec")."""
    import pandas as pd
    from src.engine.rebalance_calendar import closes_month
    words = "Whole month" if closes_month(as_of) else "Month so far"
    return f"{words.lower() if lower else words} · {pd.Timestamp(as_of):%b}"


def since(start, capital: bool = True) -> str:
    """The start of a system's record, as the glossary writes it (glossary 7): "Since 1 Jan 2026"
    ("since 1 Jan 2026" inside a sentence, capital=False)."""
    return f"{'Since' if capital else 'since'} {date(start)}"


PTS_NOTE = "pts = percentage points: 12% − 8% = 4 pts."   # where a reader first meets pts on a page (glossary 4)


PRICES_SOURCE = "NSE"   # the exchange the closes are from; the vendor is not named on a page (owner, 20-21 Nov 2026: "Let's not show source")


BACKUP_NOTE = " (the backup copy: R2 could not be reached)"


def _from_backup() -> bool:
    """True when R2 was configured but did not serve a published file (src/loaders/app_source.UNREACHED)."""
    try:
        from src.loaders import app_source
    except Exception:  # noqa: BLE001 - a footer never fails a page
        return False
    return app_source.unreachable()


def data_to(as_of, source: str = PRICES_SOURCE) -> str:
    """A page's footer line: "Data to 20 Nov 2026 · NSE" (S173 rule 7); "Data from NSE" when the date is
    missing, never "Data to None" (S193 E). When R2 could not be reached the line says the data is the
    backup copy (owner, 22 Nov 2026, S174 "1 a")."""
    line = f"Data from {source}" if _missing(as_of) else f"Data to {date(as_of)} · {source}"
    return line + (BACKUP_NOTE if _from_backup() else "")


def data_to_html(as_of, source: str = PRICES_SOURCE) -> str:
    """`data_to`, escaped for HTML, with the date in red when the backup copy is more than one trading day
    old (owner, 22 Nov 2026)."""
    import html as _html

    text = _html.escape(data_to(as_of, source))
    if _missing(as_of) or not _from_backup():
        return text
    try:
        import pandas as pd

        from src.core.market_time import trading_days_behind
        behind = trading_days_behind(pd.Timestamp(as_of).date())
    except Exception:  # noqa: BLE001
        behind = None
    if behind is not None and behind <= 1:
        return text
    d = _html.escape(date(as_of))
    return text.replace(d, f'<span class="dh-down" style="color:var(--c-down)">{d}</span>', 1)


def ranked_counts(rank_df) -> str:
    """The ranked pages' counts, one sentence for every page (S203 cm.foot.1, S264 C09-023): "1,000 stocks ranked;
    0 with a price gap, 1 with a short history." Counts grouped and in numerals, as the S237 previews of Market,
    Sectors and the Screener (approved 28 Nov 2026) print them; Actions' "none with" went to this on 4 Dec 2026."""
    from src.ui.components import gap_count     # lazily: components imports streamlit, this module does not

    n = 0 if rank_df is None else len(rank_df)
    gaps = gap_count(rank_df) if rank_df is not None else 0
    short = short_history_count(rank_df)
    old = carried_count(rank_df)
    # Ranked on an earlier close (⏸): said only when there is one, so the approved sentence reads as it did on
    # every other day (S272, owner 4 Dec 2026: "Mark + count").
    old_part = f"{old:,} on an old close, " if old else ""
    return (f"{n:,} stock{'' if n == 1 else 's'} ranked; {gaps:,} with a price gap, {old_part}"
            f"{short:,} with a short history.")


def short_history_count(rank_df) -> int:
    """Stocks scored on fewer than all the score's periods, or with too few closes for a 52-week high. The count asked
    only the second and read 0 where 17 of the 750 were scored on three or four of five (S351 row 17)."""
    from src.core.config import MOMENTUM_MONTHS

    if rank_df is None or not len(rank_df):
        return 0
    short = rank_df.index == None   # noqa: E711  all False, the frame's length
    if rank_df.get("Short History") is not None:
        short = short | (rank_df["Short History"] == "Yes").to_numpy()
    if rank_df.get("Horizons Scored") is not None:
        short = short | (rank_df["Horizons Scored"] < len(MOMENTUM_MONTHS)).to_numpy()
    return int(short.sum())


def carried_count(rank_df) -> int:
    """Stocks the ranking priced at an earlier close because the day has none for them (⏸ in Data Gap)."""
    from src.engine.momentum import CARRIED_MARK

    col = rank_df.get("Data Gap") if rank_df is not None else None
    return 0 if col is None else int(col.astype(str).str.contains(CARRIED_MARK, regex=False).sum())


def old_closes(prices, symbols, day) -> dict:
    """{symbol: the date of the close used} for each of `symbols` with no close on `day` in `prices`: the
    ranking and the record both price such a stock at its last close before it (pipeline.carry_last_prints,
    backtester._fill_price). A symbol with no close at all on or before `day` is left out (S272)."""
    import pandas as pd

    if prices is None or day is None or not len(getattr(prices, "index", ())):
        return {}
    day = pd.Timestamp(day)
    upto = prices.loc[:day]
    if upto.empty:
        return {}
    out = {}
    for s in dict.fromkeys(str(x) for x in symbols):
        if s not in upto.columns:
            continue
        col = upto[s]
        last = col.last_valid_index()
        if last is not None and pd.Timestamp(last) < day:
            out[s] = pd.Timestamp(last)
    return out


def old_close_title(day, used) -> str:
    """The ⏸ mark's words: "No close on 3 Dec 2026; priced at its 30 Nov 2026 close."."""
    return f"No close on {date(day)}; priced at its {date(used)} close."


def old_close_mark(day, used) -> str:
    """The Screener's ⏸, beside a stock priced at an earlier close; its words on hover and for a screen reader
    (S272, owner 4 Dec 2026: "Mark + count")."""
    import html as _html
    from src.engine.momentum import CARRIED_MARK

    t = _html.escape(old_close_title(day, used))
    return f'<span class="old-close dh-watch" role="img" aria-label="{t}" title="{t}">{CARRIED_MARK}</span>'


def foot_line(rank_df, as_of) -> str:
    """The ranked pages' footer: "Data to 20 Nov 2026 · NSE. 750 stocks ranked; 3 with a price gap, 1 with a
    short history." (`data_to`, then `ranked_counts`)."""
    return f"{data_to(as_of)}. {ranked_counts(rank_df)}"


def foot_line_html(rank_df, as_of) -> str:
    """`foot_line` for HTML: the date as `data_to_html` writes it (in red when the backup copy is old)."""
    import html as _html

    return f"{data_to_html(as_of)}. {_html.escape(ranked_counts(rank_df))}"


def closes_not_in(names, day) -> str:
    """The one sentence for indices without a close for the page's session (S148, S193 E):
    "NSE's 20 Nov closes for Nifty 50 and Nifty Bank are not in yet." "" when none."""
    names = [str(n) for n in names if n]
    if not names:
        return ""
    if len(names) > 4:      # a list that long is not read: the count, the rows say which
        return f"NSE’s {date(day, short=True)} closes for {len(names)} of these indices are not in yet."
    who = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]
    return f"NSE’s {date(day, short=True)} {'close' if len(names) == 1 else 'closes'} for {who} {'is' if len(names) == 1 else 'are'} not in yet."


def session_of(prices) -> object:
    """The session a page's figures and footer end on: the ranking's session, the date the header pill
    shows (S193 E). A newer session the vendor is still publishing is held back by the ranking, so the
    frame's last row can be a session ahead of the header; None for an empty frame."""
    if prices is None or not len(getattr(prices, "index", ())):
        return None
    import pandas as pd
    from src.engine.pipeline import ranking_as_of

    day = ranking_as_of(prices) if getattr(prices, "ndim", 1) == 2 else ""
    return pd.Timestamp(day) if day else pd.Timestamp(prices.index[-1])


def to_session(frame, session):
    """`frame` up to `session`, the ranking's (`session_of`): a session the ranking holds back is in no figure a page
    dates by the header's session (S193 E; S309 L13: Market read "end of day, 31 Dec" over "Data to 30 Dec", the
    Screener "ranked at the 30 Dec close" over the 29 Dec ranking). The very frame when nothing follows `session`, so
    the fingerprint app.py remembered for it still serves (pipeline.known_fingerprint)."""
    if frame is None or session is None or not len(getattr(frame, "index", ())):
        return frame
    import pandas as pd

    session = pd.Timestamp(session)
    return frame if pd.Timestamp(frame.index[-1]) <= session else frame.loc[:session]
