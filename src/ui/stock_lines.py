"""The stock page's words and figures (S182; mock-up v2 approved by the owner, 23 Nov 2026).

Pure functions: each takes what the app already worked out (the ranking row and
the whole ranking, the qualified place from `exit_watch.qualified_ranks`, the
rank trail from `dashboard_insights.rank_trails`, the sell-rule room from
`exit_watch.assess`, the holding from Portfolio's `build_portfolio_tracker`, the
plan's check day from `actions_view.next_rebalance`, Nifty Total Market from
`benchmark_indices`) and turns it into the sentences and table rows the page
draws. No figure is typed here; every number comes from those functions, and
every one is written through the shared formatter (`src/ui/formats.py`, S173).

The view is `src/ui/views/stock_view.py`; the agreed list is
`docs/STOCK_REQUIREMENTS.md`, checked on the built page by
`scripts/check_dashboard_requirements.mjs`.
"""
from __future__ import annotations

import functools
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from src.core.config import HIGH_52W_MIN_OBSERVATIONS, MOMENTUM_MONTHS
from src.engine.backtester import EMA_MIN_PRINTS
from src.ui import formats
from src.ui import watchlist_lines as wl

PERIODS = tuple(MOMENTUM_MONTHS)   # the score's horizons, in months, from the rule (S264 C06-031)
MARKET = "Nifty Total Market"   # S165: the market the 750 is measured against, named in full (S173 rule 6)
DASH = formats.DASH
# The 52W high counts only after this many sessions (S3, owner 13 Oct), from the rule, not typed (S264 C04-042).
HIGH_SESSIONS = HIGH_52W_MIN_OBSERVATIONS
# The EMA's warm-up from the rule, not typed (S203 st.px.2, rule 9).
_EMA_MIN = int(EMA_MIN_PRINTS)


# ── Small words ──────────────────────────────────────────────────────────────

def _n_horizons() -> str:
    """The score's horizons counted in words ("five"), from PERIODS."""
    return formats.number_word(len(PERIODS))


def _horizon_months() -> str:
    """The horizons in months ("1, 3, 6, 9 and 12"), from PERIODS."""
    return ", ".join(str(m) for m in PERIODS[:-1]) + f" and {PERIODS[-1]}"


def _changed_on(changes: pd.DataFrame, old: str, new: str) -> str:
    """The day NSE changed `old` to `new` ("20 Nov 2026"), from its symbol-change list; "" when not listed."""
    hit = changes[(changes["old"] == old) & (changes["new"] == new)]
    when = hit["date"].iloc[-1] if len(hit) and pd.notna(hit["date"].iloc[-1]) else None
    return f"{when.day} {when:%b %Y}" if when is not None else ""


@functools.lru_cache(maxsize=8)
def renamed_on_nse(ranked: frozenset[str]) -> dict[str, tuple[str, str]]:
    """{new ticker: (the old ticker the ranking files it under, the day NSE changed it)} for ranked stocks NSE
    has renamed while their prices are still filed under the old ticker (nse_identity.price_tickers' second
    case; S227 read SHUKRAMED so from 1 to 6 Dec 2026). Display only."""
    from src.loaders import nse_identity as ni
    try:
        renames = ni.auto_renames(set(ranked))
        changes = ni.symbol_changes()
    except Exception:  # a missing reference file: no redirect, never an error on the page
        return {}
    return {a["new_symbol"]: (old, _changed_on(changes, old, a["new_symbol"]))
            for old, a in renames.items() if a["new_symbol"] not in ranked}


@functools.lru_cache(maxsize=8)
def renamed_from_nse(ranked: frozenset[str], since: pd.Timestamp) -> dict[str, tuple[str, str]]:
    """{old ticker: (the new ticker the ranking files it under, the day NSE changed it)} for ranked stocks NSE
    renamed on or after `since` (S227, owner 6 Dec 2026: "let's do it now only": SHUKRAPHAR is ranked as
    SHUKRAMED, and a search for the old ticker opens the stock). From NSE's dated symbol-change list only, so
    a ranked stock's tickers of years ago are not offered. Display only."""
    from src.loaders import nse_identity as ni
    try:
        changes = ni.symbol_changes()
    except Exception:  # a missing reference file: no redirect, never an error on the page
        return {}
    recent = changes[(changes["date"] >= since) & changes["new"].isin(ranked) & ~changes["old"].isin(ranked)]
    return {r.old: (r.new, _changed_on(changes, r.old, r.new)) for r in recent.itertuples()}


def rename_window() -> pd.Timestamp:
    """How far back renamed_from_nse looks: a year, as the search's recent listings do (S236 F18)."""
    from src.core.market_time import ist_today
    return pd.Timestamp(ist_today()) - pd.DateOffset(years=1)


def renamed_to(symbol: str, ranked: frozenset[str]) -> tuple[str, str, str] | None:
    """(old ticker, new ticker, the day NSE changed it) for a ticker the ranking holds under its other name,
    either way round (S227), or None."""
    key = str(symbol).upper()
    hit = renamed_on_nse(ranked).get(key)
    if hit:
        return hit[0], key, hit[1]
    hit = renamed_from_nse(ranked, rename_window()).get(key)
    return (key, hit[0], hit[1]) if hit else None


def rename_words(old: str, new: str, when: str, filed_under: str) -> str:
    """The stock page's line for a ticker NSE changed: "NSE changed the symbol from SHUKRAPHAR to SHUKRAMED on
    20 Nov 2026." It adds which ticker the ranking files it under only when that is the old one."""
    line = f"NSE changed the symbol from {old} to {new}" + (f" on {when}" if when else "")
    return line + ("." if filed_under == new else f"; the ranking files it under {old}.")


def renamed_elsewhere(symbol: str, others: dict | None) -> tuple[str, str, str, list] | None:
    """(old ticker, new ticker, the day NSE changed it, that system's hits) for a ticker that only another
    system's ranking holds, under its other name (S236: SHUKRAMED read "in none of the systems' lists" on the
    750 while the > ₹2,000 Cr list ranked it 1st as SHUKRAPHAR)."""
    pool = frozenset(str(x).upper() for f in (others or {}).values()
                     if f is not None and "Symbol" in f for x in f["Symbol"])
    hit = renamed_to(symbol, pool) if pool else None
    if not hit:
        return None
    old, new, when = hit
    hits = wl.ranks_elsewhere(new if str(symbol).upper() == old else old, others)
    return (old, new, when, hits) if hits else None


def num(v) -> float | None:
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if np.isfinite(f) else None


def tick(v) -> bool:
    return wl._tick(v)


def no_close(row) -> bool:
    """Ranked on its last print: no close on the ranking's session (⏸ in Data Gap). The record cannot hold it, so it
    has no qualified place (exit_watch.no_close, S309 L4)."""
    from src.engine.momentum import CARRIED_MARK
    return CARRIED_MARK in str(row.get("Data Gap") or "")


def short_name(name, symbol: str) -> str:
    """The company without "Limited" / "Ltd." (as Portfolio and the Watchlist write it)."""
    text = str(name or "").strip()
    if not text or text.lower() == "nan":
        return symbol
    for tail in (" Limited", " Ltd.", " Ltd"):
        text = text.removesuffix(tail)
    return text


def market_cap(v: float | None) -> str:
    """The market cap in the stock's opening sentence, exact to the crore: ₹29,944 Cr (owner, 24 Nov 2026:
    "Exact ₹29,944 Cr"); ₹1.22 lakh Cr from a lakh crore, glossary 5's form for the largest. The form is chosen
    on the rounded figure, so ₹99,999.6 Cr reads "₹1.00 lakh Cr", not "₹1,00,000 Cr" (S264 C08-037)."""
    if formats._finite(v) is None:
        return "–"
    return formats.crore(v, plus=False) if formats.half_up(abs(float(v))) >= 100000 else f"{formats.inr(v)} Cr"


@dataclass(frozen=True)
class Universe:
    """How the page names the ranked list: "Rank of 750", "12th of 750"."""
    short: str          # UNIVERSE_SHORT: "750", "1000", "> ₹2,000 Cr list", "combined universe"
    n: int              # stocks ranked

    @property
    def numeric(self) -> bool:
        return self.short.isdigit()

    @property
    def rank_label(self) -> str:
        return f"Rank of {self.short}" if self.numeric else f"Rank in the {self.short}"

    @property
    def of(self) -> str:
        return f"of {self.short}" if self.numeric else f"of the {self.n:,} in the {self.short}"

    @property
    def the(self) -> str:
        """'the 750', 'the > ₹2,000 Cr list' (the typical stock is the median of ...)."""
        return f"the {self.short}"


def universe(system: str, n: int) -> Universe:
    from src.engine.extra_universe import UNIVERSE_SHORT
    return Universe(UNIVERSE_SHORT.get(system, str(n)), int(n))


def filters_state(row) -> str:
    a, h = tick(row.get("Above 50 EMA")), tick(row.get("Near 52W High"))
    # S203 st.head.1: one filter is named, the tiles already say which it fails.
    return ("passes both filters" if a and h else "fails both filters" if not a and not h
            else "passes only the 50D EMA filter" if a else "passes only the 52-week-high filter")


def failed_filters(row, sentence: bool = False) -> str:
    """'the 52W-high filter' in a tile; 'the 52-week-high filter' in a sentence (glossary 14)."""
    a, h = tick(row.get("Above 50 EMA")), tick(row.get("Near 52W High"))
    hw = "52-week" if sentence else "52W"
    # A recent listing has no 52W high to be near: say so, not that it is far below one (S193 E).
    young = (not h and num(row.get("% High")) is None and str(row.get("Short History") or "") == "Yes")
    why = f", too new to have a {hw} high (none before {HIGH_SESSIONS} sessions)" if young else ""
    return ("both filters" + why if not a and not h else "the 50D EMA filter" if not a
            else f"the {hw}-high filter" + why if not h else "")


# ── Head ─────────────────────────────────────────────────────────────────────

def kicker(row, index_names: dict) -> list[str]:
    """Stock · SANSERA · Auto · Smallcap 250."""
    from src.ui.industry_names import short_industry
    parts = ["Stock", str(row["Symbol"])]
    ind = short_industry(row.get("Industry"))
    if ind:
        parts.append(ind)
    for t in [t.strip().upper() for t in str(row.get("Indices") or "").split(",") if t.strip()]:
        if t in index_names:
            parts.append(index_names[t])
    return parts


def title(row, uni: Universe, held: bool | None) -> str:
    """'Sansera Engineering is 12th of 750, passes both filters and is in the model book.' `held` None: the model
    book could not be read, so the title says nothing of it (S309 F26: it read "is not in the model book")."""
    name = short_name(row.get("Company Name"), str(row["Symbol"]))
    if held is None:
        return f"{name} is {formats.ordinal(int(row['Rank']))} {uni.of} and {filters_state(row)}."
    book = "is in the model book" if held else "is not in the model book"
    return f"{name} is {formats.ordinal(int(row['Rank']))} {uni.of}, {filters_state(row)} and {book}."


def lede(row, as_of: pd.Timestamp, market12: float | None, late: bool = False, old=None) -> str:
    """The close and its date, the year against the market, the market cap. `old`: the date of the close a ⏸ stock
    is priced at, when the ranking's session has none for it (formats.old_closes; S309 F27, U10-03: it read "at the
    30 Dec close")."""
    close = formats.price(row.get("CMP"))
    high_day = pd.to_datetime(str(row.get("52W High Date") or "")[:10], errors="coerce")
    new_high = pd.notna(high_day) and high_day.normalize() == pd.Timestamp(as_of).normalize()
    # S203 st.head.2: the sign in a word, not "+0.8%" in a sentence (rule 2); "over 12 months".
    if old is not None:
        parts = [f"{close} at its {formats.date(old)} close; it has no close on {formats.date(as_of)}."]
    else:
        parts = [f"{close} at the {formats.date(as_of)} close" + (", a new 52-week closing high." if new_high else ".")]
    r12 = num(row.get("12M Return"))
    if r12 is not None:
        line = formats.moved(r12, fraction=True)    # exact ×100: 0.0705 reads 7.1%, as the returns table (S264 C06-030)
        line = line[0].upper() + line[1:] + " over 12 months"
        if late:   # S148, S203 st.ret.3: said, not left out
            line += f"; {MARKET}’s {formats.date(as_of, short=True)} close is not in yet"
        elif market12 is not None:
            m = formats.moved(market12, fraction=True)
            line += (f", against an unchanged {MARKET}" if m == "unchanged" else f", against {m} for {MARKET}")
        parts.append(line + ".")
    mc = num(row.get("Market Cap (Cr)"))
    if mc is not None:
        parts.append(f"Market cap {market_cap(mc)}.")
    return " ".join(parts)


@dataclass(frozen=True)
class Tile:
    label: str
    value: str
    sub: str


def tiles(row, uni: Universe, q: int | None, n_qualified: int, as_of: pd.Timestamp, ln: wl.Lines,
          holding: Holding | None, old=None) -> list[Tile]:
    """Close, rank, place among the qualified, and (when held) the book's return since entry. `old`: as `lede`."""
    r1 = num(row.get("1M Return"))
    out = [Tile(f"Last close, {wl.fmt_day(old)}" if old is not None else f"Close, {wl.fmt_day(as_of)}",
                formats.price(row.get("CMP")), f"{formats.pct(r1)} over 1M" if r1 is not None else "")]
    r3 = num(row.get("Rank (-3M)"))
    out.append(Tile(uni.rank_label, str(int(row["Rank"])),
                    f"{int(r3)} three months ago" if r3 is not None else "not ranked three months ago"))
    if q is not None:
        out.append(Tile("Place among the qualified", f"{formats.ordinal(q)} of {n_qualified:,}",
                        f"the book buys the top {ln.buy}"))
    else:
        failed = failed_filters(row)
        out.append(Tile("Place among the qualified", "Out",
                        f"no close on {wl.fmt_day(as_of)}" if not failed and no_close(row) else f"fails {failed}"))
    if holding is not None and holding.ret is not None:
        sub = f"since {formats.date(holding.entry)}" if holding.entry is not None else "since its first buy"
        if holding.weight is not None:
            sub += f", {formats.fixed(holding.weight, 1)}% of the book"
        out.append(Tile("In the model book", formats.pct(holding.ret, fraction=False), sub))
    return out


# ── 1. Rank ──────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class Trail:
    dates: list            # 3M ago, 1M ago, now (sessions)
    ranks: list            # rank of the universe at each (None: not ranked)
    places: list           # place among the qualified at each (None: "Out")


TRAIL_MONTHS = (6, 3, 2, 1)   # the ranking's RANK_HISTORY_MONTHS; 6M and 2M restored S239 (owner, 28 Nov 2026)


def trail(row, dates: list, past_places: list, q_now: int | None) -> Trail:
    """The ranking's own Rank (-6M) to Rank (-1M), read on the session on or before the date
    (`rank_history_position`, Screener decision A), and the qualified place from the
    Dashboard's rank trail (`rank_trails`, through `ranking_view.qualified_trail`). `dates` and
    `past_places` run oldest first and end before now: 6, 3, 2 and 1 months back (S239 item 5)."""
    cols = [f"Rank (-{m}M)" for m in TRAIL_MONTHS]
    ranks = [num(row.get(c)) for c in cols] + [num(row.get("Rank"))]
    places = [num(p) for p in list(past_places)[:len(cols)]] + [q_now]
    return Trail(list(dates), [None if r is None else int(r) for r in ranks],
                 [None if p is None else int(p) for p in places])


def place_text(p) -> str:
    return "Out" if p is None else formats.ordinal(int(p))


def rank_heading(row, uni: Universe, q: int | None, n_qualified: int, ln: wl.Lines,
                 as_of=None, kept: bool = False) -> tuple[str, str, str]:
    """(plain, coloured, plain) parts of the heading: '12th of the 290 that pass both filters, '
    + 'inside the book's buy line' + '.' (S203 st.rank.1: ordinals in figures, rule 8). A ⏸ stock that passes both
    filters on its last print has no place either: 'it has no close on 30 Dec' (S309 L4). `kept`: the count holds a holding
    that no longer passes both but stays by the sell rules, so it is not said to pass them (S329)."""
    if q is None:
        failed = failed_filters(row, sentence=True)
        why = (f"it has no close on {formats.date(as_of, short=True) if as_of is not None else 'the day ranked'}"
               if not failed and no_close(row) else f"it fails {failed}")
        return (f"{formats.ordinal(int(row['Rank']))} {uni.of}, but ", why,
                f", so it is not among the {n_qualified:,} the book picks from.")
    where = ("inside the book’s buy line" if q <= ln.buy else
             "between the book’s buy and keep lines" if q <= ln.keep else "past the book’s keep line")
    of = "the book ranks" if kept else "that pass both filters"
    return f"{formats.ordinal(q)} of the {n_qualified:,} {of}, ", where, "."


def rank_note(row, uni: Universe, ln: wl.Lines) -> str:
    score, hz = num(row.get("Score")), num(row.get("Horizons Scored"))
    text = ("A past rank is how today’s rule ranks the stock on that day, read on the last session on or before "
            f"the date. The qualified are the stocks that pass both filters; the book buys the top {ln.buy} of them "
            f"and keeps a holding {wl.keep_rule(ln.keep, ln.high_gap, ln.exit_ema)}."
            + ("" if ln.exit_ema == 50 else " A holding it keeps has a place even when it is no longer one to buy."))
    if score is not None:
        scored = (f"with all {_n_horizons()} horizons scored" if hz is not None and hz >= len(PERIODS) else
                  f"with {int(hz)} of the {_n_horizons()} horizons scored" if hz is not None else "")
        text += f" Its score is {formats.signed(score, formats.SCORE_PLACES, plus=False)}" + (f", {scored}." if scored else ".")
    return text


def trail_points(places: list, keep: int, buy: int) -> list[float | None]:
    """y of each point on a 170-px-high drawing: the buy line (place `buy`) at 52, the keep line at 110;
    an "Out" sits at the bottom."""
    out = []
    for p in places:
        if p is None:
            out.append(150.0)
        else:
            out.append(round(max(10.0, min(140.0, 52 + (min(int(p), keep + 10) - buy) * 58 / max(keep - buy, 1))), 1))
    return out


# ── 2. Filters and sell rules ────────────────────────────────────────────────

@dataclass(frozen=True)
class Rule:
    name: str
    kind: str
    line: str
    fall: str
    today: str
    ok: bool


@dataclass(frozen=True)
class Ladder:
    low: float | None
    low_date: pd.Timestamp | None
    line: float | None
    ema: float | None
    high: float | None
    high_date: pd.Timestamp | None
    close: float | None

    def x(self, v) -> float:
        if v is None or self.low is None or self.high is None or self.high <= self.low:
            return 0.0
        return round(max(0.0, min(100.0, (v - self.low) / (self.high - self.low) * 100)), 1)


def ema_level(row, span: int = 50) -> float | None:
    cmp_v, e = num(row.get("CMP")), num(row.get(f"% {span} EMA"))
    return None if cmp_v is None or e is None else cmp_v / (1 + e / 100)


def ladder(row, closes: pd.Series | None, high_pct: float, exit_ema: int = 50) -> Ladder:
    """52W low (the last 365 days of closes, rolling, as the 52W high is), the −20% line, the average a holding is sold
    below (200D from the January 2027 book, S329), 52W high."""
    low = low_date = None
    if closes is not None:
        from src.engine.calendar_momentum import year_window_start
        s = pd.to_numeric(closes, errors="coerce").dropna()
        s = s.iloc[year_window_start(s.index, len(s) - 1):] if len(s) else s
        if not s.empty:
            low, low_date = float(s.min()), pd.Timestamp(s.idxmin())
    hi = num(row.get("52W High"))
    hd = pd.to_datetime(str(row.get("52W High Date") or "")[:10], errors="coerce")
    return Ladder(low, low_date, None if hi is None else hi * high_pct, ema_level(row, exit_ema), hi,
                  None if pd.isna(hd) else hd, num(row.get("CMP")))


def rules(row, a: dict | None, q: int | None, ln: wl.Lines, high_pct: float) -> list[Rule]:
    """Each sell rule's line, the fall that reaches it (`exit_watch.assess`'s cushions) and today."""
    a = a or {}
    ema_pct, hi_pct = num(row.get("% 50 EMA")), num(row.get("% High"))
    ema_ok, hi_ok = tick(row.get("Above 50 EMA")), tick(row.get("Near 52W High"))
    ema_c, hi_c, room = num(a.get("EMA cushion")), num(a.get("High cushion")), num(a.get("Rank room"))
    avg = ln.exit_ema
    gap = round((1 - high_pct) * 100)
    hi_level = num(row.get("52W High"))

    def fall(c, ok, have=True, none="Not yet"):
        # A line the stock does not have yet is not a line it is below (S193 E: MILKYMIST, 70 sessions).
        if not ok:
            return "Below it" if have else none
        return DASH if c is None else formats.pct(c, signed_=False)

    short = str(row.get("Short History") or "") == "Yes"
    if ema_pct is None:
        e_today = DASH
    else:
        e_today = f"{formats.pct(ema_pct, fraction=False)} {'above' if ema_pct >= 0 else 'below'}"
    if hi_pct is None:
        h_today = f"None before {HIGH_SESSIONS} sessions" if short else DASH
    elif abs(hi_pct) < 0.05:
        h_today = "At the high"
    else:
        h_today = f"{formats.pct(hi_pct, fraction=False)} from it"
    if avg == 50:
        averages = [Rule("Above its 50D EMA", "filter and sell rule", formats.price(ema_level(row)),
                         fall(ema_c, ema_ok, ema_pct is not None, DASH), e_today, ema_ok)]
    else:
        # Bought above one average and sold below another (S329): two lines, each saying what it does.
        x_pct, x_ok = num(row.get(f"% {avg} EMA")), tick(row.get(f"Above {avg} EMA"))
        buy_c = None if ema_pct is None else 1 - 1 / (1 + ema_pct / 100)
        x_today = DASH if x_pct is None else f"{formats.pct(x_pct, fraction=False)} {'above' if x_pct >= 0 else 'below'}"
        kept = bool(ema_ok) and not x_ok and x_pct is not None      # it still passes the buying rule, so it is not sold
        averages = [Rule("Above its 50D EMA", "filter to buy", formats.price(ema_level(row)),
                         fall(buy_c, ema_ok, ema_pct is not None, DASH), e_today, ema_ok),
                    Rule(f"Above its {avg}D EMA", "sell rule once it is below its 50D EMA too" if kept else "sell rule",
                         formats.price(ema_level(row, avg)), fall(ema_c, x_ok, x_pct is not None, DASH), x_today, x_ok)]
    return [
        *averages,
        Rule(f"Within {gap}% of its 52W high", "filter and sell rule",
             formats.price(None if hi_level is None else hi_level * high_pct),
             fall(hi_c, hi_ok, hi_pct is not None, "No 52W high yet" if short else DASH), h_today, hi_ok),
        Rule(f"In the top {ln.keep} of the qualified", "sell rule", formats.ordinal(ln.keep),
             ("Out" if q is None else wl.fmt_count(int(room), "place") if room is not None and room >= 0 else "Past it"),
             place_text(q), q is not None and q <= ln.keep),
    ]


def rules_heading(a: dict | None, check: pd.Timestamp | None, high_pct: float,
                  held: bool = True, checked_fill: pd.Timestamp | None = None, off_list: str = "",
                  ended: str = "", exit_ema: int = 50) -> tuple[str, str]:
    """(coloured, plain) halves: 'Clear of all three sell rules' + '; a 10.7% fall would reach the nearest, its 50D EMA.'
    On the check evening (`checked_fill`, S284) today's close was the check, so a sale is final: no "if today's
    price holds".

    S309 L14: `off_list`, why a holding off the list its next book is ranked on is sold whatever its rules say
    (model_plan.off_list_sells, as Actions and the Dashboard read it); `ended`, the plan's line when the system makes
    no rebalance at `check` (Combined in December, S198 (e) D4), so a stock past a rule is not "sold at the check"."""
    from src.engine.exit_watch import CLEAR, SELL, WATCH
    a = a or {}
    status = a.get("status")
    when = f"the {wl.fmt_day(check)} check" if check is not None else "the next check"
    if off_list and held:
        if checked_fill is not None:
            return "It is sold", f" at the {wl.fmt_day(checked_fill)} close: it is {off_list}."
        return "It would be sold", f" at {when}: it is {off_list}."
    if ended and status == SELL:
        return "It is past a sell rule", f": it is {a.get('why') or 'past a rule'}. {wl.ended_first(ended)}"
    if status == SELL and checked_fill is not None:
        return ("It is sold" if held else "It would be sold if held",
                f" at the {wl.fmt_day(checked_fill)} close: at the {wl.fmt_day(check)} check it was {a.get('why') or 'past a rule'}.")
    if status == SELL:
        # S203 st.rule.1: "A holding would be sold" was said of stocks the book does not hold.
        return ("It would be sold" if held else "It would be sold if held",
                f" at {when} if today's price holds: it is {a.get('why') or 'past a rule'}.")
    if status == WATCH:
        return "It is close to a sell rule", f": it {a.get('why')}."
    if status == CLEAR:
        options = [(num(a.get("EMA cushion")), f"its {a.get('EMA line') or f'{exit_ema}D EMA'}"),
                   (num(a.get("High cushion")), f"the −{round((1 - high_pct) * 100)}% line")]
        options = [o for o in options if o[0] is not None]
        if options:
            c, what = min(options)
            return ("Clear of all three sell rules",
                    f"; a {formats.pct(c, signed_=False)} fall would reach the nearest, {what}.")
        return "Clear of all three sell rules", "."
    return "", "No sell rule can be checked: the stock is not ranked today."


def unranked_book_line(held: bool | None, off_list: str, check, fill, checked: bool, ended: str = "") -> str:
    """The book's side on the page of a stock the ranking does not rank (S309 L14: a December Nano holding off the
    January list is sold at the 31 Dec fill, and the page said nothing of the book). "" when the book does not hold
    it, or could not be read: the page then makes no claim about the book."""
    if not held:
        return ""
    if off_list and not ended:
        return wl.sold_off_list(off_list, check, fill, checked)
    if ended:
        return "The model book holds it."
    return "The model book holds it. No sell rule can be checked: the stock is not ranked today."


@dataclass(frozen=True)
class Holding:
    shares: int | None
    weight: float | None          # % of the book, Portfolio's Weight column
    entry: pd.Timestamp | None
    entry_price: float | None
    ret: float | None             # % since entry, Portfolio's Return since Entry %


def holding_from_table(table: pd.DataFrame | None, sym: str) -> Holding | None:
    """The stock's row of Portfolio's own table (`build_portfolio_tracker`, through `book_series`)."""
    if table is None or table.empty or "Symbol" not in table.columns:
        return None
    hit = table[table["Symbol"].astype(str) == sym]
    if hit.empty:
        return None
    r = hit.iloc[0]
    sh = num(r.get("Shares"))
    entry = pd.to_datetime(r.get("Entry Date"), errors="coerce")
    return Holding(None if sh is None else int(sh), num(r.get("Weight %")), None if pd.isna(entry) else entry,
                   num(r.get("Entry Price")), num(r.get("Return since Entry %")))


def holding_sentence(held: bool | None, h: Holding | None) -> tuple[str, str]:
    """(bold lead, rest): 'The model book holds it:' + ' 165 shares, 5.4% of the book, ...'. `held` None: the book
    could not be read (S309 F26)."""
    if held is None:
        return "The model book could not be read just now.", ""
    if not held:
        return "The model book does not hold it.", ""
    if h is None:
        return "The model book holds it.", ""
    bits = []
    if h.shares is not None:
        bits.append(wl.fmt_count(h.shares, "share"))
    if h.weight is not None:
        bits.append(f"{formats.fixed(h.weight, 1)}% of the book")
    if h.entry is not None:
        bits.append(f"first bought on {formats.date(h.entry)}"
                    + (f" at {formats.price(h.entry_price)}" if h.entry_price is not None else ""))
    if h.ret is not None:
        bits.append(f"{formats.moved(h.ret)} since")   # S203 st.rule.3: the sign in a word (rule 2)
    return "The model book holds it:", (" " + ", ".join(bits) + ".") if bits else ""


def calendar_sentence(check: pd.Timestamp | None, events: list, last_results: pd.Timestamp | None,
                      fill: pd.Timestamp | None = None, checked: bool = False, ended: str = "") -> str:
    """The check day, and what is announced before the fill (the calendar Actions reads, row 28). S203 st.rule.4
    (owner, 24 Nov 2026: "Read to the fill"): the window runs to the fill, as on Actions, and the none case is
    Actions' own sentence (`mw.no_events`), so the check is never called the fill.

    S284 (b): "once a month, next at the {day} close", not "at the month-end close": from the January 2027 book the
    check is the month's second-last session (S245). `checked`: the data's last session is the check day, so the
    check is in and only the fill is ahead (S284 (a)). The check is named by its date, not "today": on the fill
    day, before its close, the data still ends at the check and readers are placing orders (S245).

    `events` is None when the calendar could not be read: the sentence says so, never "no board meeting"
    (S264 C09-034, S289 item 39). `ended`: the system makes no rebalance at `check` (Combined in December,
    S198 (e) D4), so the sentence says that, not "next at the 30 Dec close" (S309 L14)."""
    from src.ui import missing_words as mw
    if ended and check is not None:
        first, until = wl.ended_first(ended), fill if fill is not None else check
        if events is None:
            return f"{first} {mw.events_unread()}"
        if events:
            said = [f"{what} on {wl.fmt_day(d)}" for d, _sym, _role, what in events]
            return f"{first} Announced before {wl.fmt_day(until)}: {wl.fmt_names(said)}."
        return f"{first} {mw.no_events('it', until=until)}"
    if check is None:
        return "The rules are checked once a month." + ("" if events is not None else " " + mw.events_unread())
    if events is None:
        when = (f"The rules were checked at the {formats.date(check)} close" if checked
                else f"The rules are checked once a month, next at the {formats.date(check)} close")
        return when + ". " + mw.events_unread()
    when = (f"The rules were checked at the {formats.date(check)} close" if checked
            else f"The rules are checked once a month, next at the {formats.date(check)} close")
    if fill is None:   # no fill day known: the window is the check, said as such
        text = when + "; "
        if events:
            said = [f"{what} on {wl.fmt_day(d)}" for d, _sym, _role, what in events]
            return text + f"board meetings and ex-dates announced before then: {wl.fmt_names(said)}."
        text += "no board meeting is announced before then"
        if last_results is not None:
            text += f" (its last results meeting was on {wl.fmt_day(last_results)})"
        return text + "."
    text = when + ". "
    if events:
        said = [f"{what} on {wl.fmt_day(d)}" for d, _sym, _role, what in events]
        return text + f"Announced before the {wl.fmt_day(fill)} fill: {wl.fmt_names(said)}."
    none = mw.no_events("it", fill)
    if last_results is not None:
        none = none[:-1] + f" (its last results meeting was on {wl.fmt_day(last_results)})."
    return text + none


def highs_note(row) -> str:
    text = ("Highs and lows are closing prices over the last 12 months, as the ranking uses them, so they can "
            "differ from an intraday high quoted elsewhere.")
    ath, hi = num(row.get("ATH")), num(row.get("52W High"))
    if ath is None:
        return text
    if hi is not None and round(ath) == round(hi):
        return text + f" The all-time high is the same close, {formats.price(ath)}."
    d = pd.to_datetime(str(row.get("ATH Date") or "")[:10], errors="coerce")
    return text + (f" The all-time closing high is {formats.price(ath)}"
                   + (f", on {formats.date(d)}" if pd.notna(d) else "") + high_doubt(row) + ".")


def high_doubt(row) -> str:
    """Why the all-time high is not certain, as the one count says it (closes_beside.carried, S368); empty when it is."""
    why = str(row.get("ATH Source") or "").partition(":")[2]
    if why == "step":
        return ", by our own measure of a demerger, rights issue or large payout since"
    return f"; our closes begin in {pd.Timestamp(why):%B %Y}, and it may have stood higher before" if why else ""


# ── 3. Returns and falls ─────────────────────────────────────────────────────

@dataclass(frozen=True)
class Window:
    months: int
    start: pd.Timestamp | None
    ret: float | None             # fraction
    market: float | None          # fraction, Nifty Total Market over the same sessions
    typical: float | None         # fraction, median of the universe
    fall: float | None            # percent, negative (Max DD)
    typical_fall: float | None    # percent
    sharpe: float | None
    place: int | None             # rank by return among the universe

    @property
    def lead(self) -> float | None:
        return None if self.ret is None or self.market is None else self.ret - self.market


def window_start(index: pd.DatetimeIndex, months: int) -> pd.Timestamp | None:
    """The last session on or before the same date `months` back (`calendar_start_positions`,
    the rule every return on the site uses since S211)."""
    from src.engine.calendar_momentum import calendar_start_positions
    idx = pd.DatetimeIndex(index)
    if idx.empty:
        return None
    pos = int(calendar_start_positions(idx, months)[-1])
    return idx[pos] if 0 <= pos < len(idx) - 1 else None


def market_return(market: pd.Series | None, start: pd.Timestamp | None, end: pd.Timestamp) -> float | None:
    """The market over the stock's own sessions: its close on the window's first session
    (the last on or before it, when the index has none that day) to the page's session (S182 d)."""
    from src.engine.dashboard_insights import value_at
    if market is None or start is None:
        return None
    a, b = value_at(market, start), value_at(market, end)
    return None if a is None or b is None or a == 0 else b / a - 1


def windows(row, rank_df: pd.DataFrame, index: pd.DatetimeIndex, market: pd.Series | None) -> list[Window]:
    end = pd.DatetimeIndex(index)[-1] if len(index) else None
    out = []
    for m in PERIODS:
        ret = num(row.get(f"{m}M Return"))
        vals = pd.to_numeric(rank_df.get(f"{m}M Return"), errors="coerce").dropna() if f"{m}M Return" in rank_df else pd.Series(dtype=float)
        falls = pd.to_numeric(rank_df.get(f"Max DD {m}M"), errors="coerce").dropna() if f"Max DD {m}M" in rank_df else pd.Series(dtype=float)
        start = window_start(index, m) if end is not None else None
        out.append(Window(
            m, start, ret, market_return(market, start, end) if end is not None else None,
            float(vals.median()) if len(vals) else None, num(row.get(f"Max DD {m}M")),
            float(falls.median()) if len(falls) else None, num(row.get(f"{m}M Sharpe")),
            None if ret is None or not len(vals) else int((vals > ret).sum()) + 1))
    return out


STEPS = (1, 2, 5, 10, 25, 50)   # % of return per line; the smallest that keeps a row within MAX_LINES
MAX_LINES = 60


@dataclass(frozen=True)
class Bar:
    n: int                 # lines in the track
    zero: int              # lines left of the zero line
    start: int             # first filled line
    filled: int            # filled lines
    part: float            # height of the partly filled line (0-1)
    part_at: int | None    # where the partly filled line sits
    market: float | None   # the market's mark, in lines from the left


def line_step(ws: list[Window]) -> int:
    """One scale for every row: the smallest step that keeps the longest bar within MAX_LINES."""
    hi = max([abs(w.ret) * 100 for w in ws if w.ret is not None]
             + [abs(w.market) * 100 for w in ws if w.market is not None] + [1.0])
    neg = max([-w.ret * 100 for w in ws if w.ret is not None and w.ret < 0]
              + [-w.market * 100 for w in ws if w.market is not None and w.market < 0] + [0.0])
    pos = max([w.ret * 100 for w in ws if w.ret is not None and w.ret > 0]
              + [w.market * 100 for w in ws if w.market is not None and w.market > 0] + [0.0])
    for s in STEPS:
        if (np.ceil(neg / s) + np.ceil(pos / s)) <= MAX_LINES:
            return s
    return int(np.ceil(hi / MAX_LINES / 50) * 50)


def bars(ws: list[Window], step: int) -> list[Bar]:
    """Line bars on one scale (PAGE_DESIGN §4.2): a gain fills right of the zero line, a fall left;
    the last line fills part of its height; the market is a small triangle."""
    neg = max([-w.ret * 100 for w in ws if w.ret is not None and w.ret < 0]
              + [-w.market * 100 for w in ws if w.market is not None and w.market < 0] + [0.0])
    pos = max([w.ret * 100 for w in ws if w.ret is not None and w.ret > 0]
              + [w.market * 100 for w in ws if w.market is not None and w.market > 0] + [0.0])
    zero = int(np.ceil(neg / step))
    n = max(zero + int(np.ceil(pos / step)) + 1, 2)
    out = []
    for w in ws:
        v = 0.0 if w.ret is None else w.ret * 100 / step
        whole, part = int(abs(v)), abs(v) - int(abs(v))
        if v >= 0:
            start, part_at = zero, zero + whole
        else:
            start, part_at = zero - whole, zero - whole - 1
        mk = None if w.market is None else round(zero + w.market * 100 / step, 2)
        out.append(Bar(n, zero, start, whole, round(part, 2), part_at if part > 0.005 else None, mk))
    return out


def returns_heading(ws: list[Window]) -> tuple[str, str, str]:
    """('', 'Ahead of Nifty Total Market on 3 of 5 windows', '; its max drawdown over 12 months was 17.0%.').

    The lede states the 12-month return; the heading leads with what the table shows beside it (S203 Q5,
    owner 24 Nov 2026: no figure twice, the lede keeps the 12M return)."""
    both = [x for x in ws if x.ret is not None and x.market is not None]
    w = next((x for x in ws if x.months == 12 and x.fall is not None), None) or next(
        (x for x in reversed(ws) if x.fall is not None), None)
    dd = (f"its max drawdown over {w.months} months was {formats.pct(abs(w.fall), signed_=False, fraction=False)}."
          if w is not None else "")
    if not both:
        return ((dd[0].upper() + dd[1:]) if dd else "No return to show for this stock yet."), "", ""
    k = sum(x.ret > x.market for x in both)
    return "", f"Ahead of {MARKET} on {k} of {len(both)} window{'s' if len(both) != 1 else ''}", ("; " + dd if dd else ".")


def returns_tone(ws: list[Window]) -> str:
    """Up when the stock is ahead on most windows it can be compared on."""
    both = [x for x in ws if x.ret is not None and x.market is not None]
    return "up" if both and 2 * sum(x.ret > x.market for x in both) > len(both) else "down"


def returns_note(as_of: pd.Timestamp, uni: Universe) -> str:
    return ("Price returns, without dividends. Each window runs from the last session on or before the same date "
            f"back to {wl.fmt_day(as_of)}; {MARKET} over the same sessions. Lead is the stock’s return "
            f"less {MARKET}’s, in points ({formats.PTS_NOTE[:-1]}). The typical stock is the median of {uni.the}. Max drawdown "
            "is the deepest fall from a peak inside the window. Sharpe is the window’s return over its volatility, as the ranking "
            f"scores it, not annualised. Rank by return is its place among {uni.the} on that window’s return alone.")


# ── 4. Price ─────────────────────────────────────────────────────────────────

def sessions_above(close: pd.Series, ema: pd.Series, last: int = 60) -> tuple[int, int]:
    """(sessions closed above the 50D EMA, sessions with an EMA) over the last `last`."""
    both = pd.DataFrame({"c": close, "e": ema}).dropna().tail(last)
    return int((both["c"] > both["e"]).sum()), len(both)


def rs_words(rs_end: float | None) -> str:
    """The stock against Nifty Total Market over 12 months, from RS (100 at the start): 'has almost tripled'."""
    if rs_end is None:
        return ""
    r = rs_end / 100
    if r >= 1.9:
        n = int(round(r))
        if abs(r - n) > 0.25:   # nearer a half than a whole: 2.5 times read "has almost tripled" (S351 row 15)
            whole = int(r)
            if abs(r - whole - 0.5) < 0.05:
                word = {2: "two", 3: "three", 4: "four"}.get(whole, str(whole))
                return f"has grown {word} and a half times"
            return f"has grown {r:.1f} times"
        verb = {2: "doubled", 3: "tripled", 4: "quadrupled"}.get(n)
        if verb is None:
            return f"has grown {r:.1f} times"
        return f"has {'almost ' if r < n else 'more than ' if r > n + 0.05 else ''}{verb}"
    pct = (r - 1) * 100
    # A ratio, not a gap in points (glossary 4): "its relative strength fell 11.8%", not "11.8% behind" (S193 B).
    return f"its relative strength {'rose' if pct >= 0 else 'fell'} {formats.pct(abs(pct), signed_=False, fraction=False)}"


def price_heading(above: int, of: int, rs_end: float | None) -> tuple[str, str, str]:
    """('Above its 50D EMA on 57 of the last 60 sessions; ', 'against Nifty Total Market it has almost tripled', ' over 12 months.')"""
    a = f"Above its 50D EMA on {above} of the last {of} sessions" if of else "Too few sessions for a 50D EMA yet"
    words = rs_words(rs_end)
    if not words:
        return a + ".", "", ""
    return a + "; ", f"against {MARKET} it {words}" if words.startswith("has") else f"against {MARKET} {words}", " over 12 months."


def price_note(row=None, chart_ema: float | None = None, avg: int = 200) -> str:
    """The chart's note. The sell rule's 200D EMA is read on the track record's closes and the chart's line on the page's own
    (F75), so where a reader could see the difference (half a percent, the other side of the price, or no line yet) both levels
    are printed; `avg` is the average the next check sells below."""
    own, cmp_ = (None, None) if row is None else (ema_level(row, avg), num(row.get("CMP")))
    drawn = num(chart_ema)
    if avg != 200:
        rule = ""
    elif own is None:
        rule = "; the sell rule’s own is read on the closes the track record uses, so the two can differ"
    elif drawn is None:
        rule = f"; the sell rule’s own, on the closes the track record uses, is at {formats.price(own)}"
    elif abs(drawn / own - 1) > 0.005 or (cmp_ is not None and (cmp_ > drawn) != (cmp_ > own)):
        gap = abs(own / drawn - 1)
        rule = (f"; the sell rule’s own, on the closes the track record uses, is {formats.pct(gap, signed_=False, digits=1 if gap >= 0.001 else 2)} "
                f"{'below' if own < drawn else 'above'} this line, at {formats.price(own)}")
    else:
        rule = "; the sell rule’s own, on the closes the track record uses, is within 0.5% of it"
    return (f"Three panes: price with its 50D EMA, the one the ranking reads (none before {_EMA_MIN} sessions), and its "
            f"200D EMA, the line Market’s breadth counts stocks above (none before 160 sessions{rule}); volume, the "
            "shares traded each session (taller bars on busier days, blue when the close rose); and RS, the stock’s "
            f"price over {MARKET}’s, set to 100 at the start of the range: above 100 it has gained more than {MARKET} "
            "since then. Prices are adjusted for corporate actions.")


PRICE_NOTE = price_note()


# ── 5. Industry ──────────────────────────────────────────────────────────────

PEERS_SHOWN = 8


def peers(full: pd.DataFrame, row) -> tuple[pd.DataFrame, pd.DataFrame]:
    """The sector's eight best-ranked, this stock always among them, and the whole sector."""
    ind = row.get("Industry")
    if not ind or "Industry" not in full.columns:
        return full.iloc[0:0], full.iloc[0:0]
    in_ind = full[full["Industry"] == ind].sort_values("Rank")
    shown = in_ind.head(PEERS_SHOWN)
    sym = str(row["Symbol"])
    if sym not in set(shown["Symbol"].astype(str)):
        shown = pd.concat([shown.head(PEERS_SHOWN - 1), in_ind[in_ind["Symbol"].astype(str) == sym]])
    return shown, in_ind


def industry_heading(row, in_ind: pd.DataFrame) -> str:
    from src.ui.industry_names import short_industry
    sym = str(row["Symbol"])
    order = list(in_ind["Symbol"].astype(str))
    pos = order.index(sym) + 1 if sym in order else None
    q = pd.to_numeric(in_ind.get("Qualified Rank"), errors="coerce").notna().sum() if "Qualified Rank" in in_ind else 0
    ind = short_industry(row.get("Industry"))
    # S203 st.ind.1: the ordinal in figures (rule 8); counts as figures, "none" for 0 (rule 11).
    head = (f"{formats.ordinal(pos)} of the {len(in_ind):,} {ind} stocks" if pos else f"{len(in_ind):,} {ind} stocks")
    k = int(q)
    return f"{head}; {'none' if k == 0 else f'{k:,}'} of them pass{'es' if k <= 1 else ''} both filters."


def from_high(r, as_of: pd.Timestamp) -> str:
    hd = pd.to_datetime(str(r.get("52W High Date") or "")[:10], errors="coerce")
    if pd.notna(hd) and hd.normalize() == pd.Timestamp(as_of).normalize():
        return "New high"
    v = num(r.get("% High"))
    return DASH if v is None else formats.pct(v, fraction=False)


# ── 6. Data ──────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class Action:
    kind: str
    terms: str
    ex: pd.Timestamp
    factor: float | None


# The kinds the page names: those that rescale the history before them. The two-year store's action list also
# carries dividends and schemes since 4 Dec 2026 (S264 C02-024: the adjuster's basis is named once); an ordinary
# dividend rescales nothing, so naming it as "prices before it are rescaled" was false (S277).
NAMED_KINDS = ("split", "bonus", "consolidation", "rights", "demerger")


def named_actions(actions: pd.DataFrame | None) -> pd.DataFrame | None:
    """The rows of NSE's action list whose kind the page names (NAMED_KINDS)."""
    if actions is None or "kind" not in actions.columns:
        return actions
    return actions[actions["kind"].astype(str).isin(NAMED_KINDS)]


def nse_actions(actions: pd.DataFrame | None, sym: str, as_of: pd.Timestamp | None = None) -> list[Action]:
    """The stock's splits, bonuses, consolidations, rights issues and demergers in NSE's own action list
    (`data/nse_prices/actions.parquet` and the announced list), one per action (the EQ row before the BE one).
    Dividends are left out, and so is an ex-date after `as_of`: no price has been rescaled for it yet."""
    actions = named_actions(actions)
    if actions is None or actions.empty or "symbol" not in actions.columns:
        return []
    a = actions[actions["symbol"].astype(str) == sym].copy()
    if as_of is not None:
        a = a[pd.to_datetime(a["ex_date"], errors="coerce") <= pd.Timestamp(as_of)]
    if a.empty:
        return []
    a["_s"] = (a.get("series", pd.Series("EQ", index=a.index)).astype(str) != "EQ").astype(int)
    a = a.sort_values(["ex_date", "_s"]).drop_duplicates(["kind", "ex_date"], keep="first")
    out = []
    for _, r in a.iterrows():
        terms = " ".join(str(r.get("purpose") or "").split())
        out.append(Action(str(r.get("kind") or "action"), terms, pd.Timestamp(r["ex_date"]),
                          num(r.get("price_factor"))))
    return out


def action_line(a: Action) -> str:
    """'Split, ex 3 Jul 2026: Face Value Split (Sub-Division) - From Rs 10/- To Rs 2/-; prices before it × 0.2.'"""
    kind = {"split": "Split", "bonus": "Bonus", "rights": "Rights issue", "demerger": "Demerger"}.get(a.kind, a.kind.title())
    text = f"{kind}, ex {formats.date(a.ex)}"
    if a.terms:
        text += f": {a.terms}"
    if a.factor is not None:
        text += f"; prices before it are scaled by {a.factor:g}"
    return text


@dataclass
class DataChecks:
    items: list = field(default_factory=list)   # (ok, text)
    actions: list = field(default_factory=list)
    since: str = ""                              # " since October 2024": where NSE's lists start

    @property
    def to_read(self) -> int:
        return sum(1 for ok, _ in self.items if not ok)


# NSE's action list could not be read: said, never ticked as "no split" (S309 F26; S264 C09-034's rule).
ACTIONS_UNREAD = "NSE’s list of splits, bonuses, rights issues and demergers could not be read just now"


def data_checks(row, as_of: pd.Timestamp, actions: list[Action] | None,
                actions_from: pd.Timestamp | None) -> DataChecks:
    from src.engine.momentum import CARRIED_MARK
    gap = str(row.get("Data Gap") or "")
    ffill = num(row.get("FFill %"))
    short = str(row.get("Short History") or "No") == "Yes"
    hz = num(row.get("Horizons Scored"))
    items = []
    if ffill is None:
        # Not measured is not "none carried forward" (S264 C06-031).
        items.append((False, "Carried-forward closes in the last 12 months not checked"))
        if "🔴" in gap:
            items.append((False, "A data gap in the last 12 months"))
    elif ffill <= 0 and "🔴" not in gap:
        items.append((True, "A close on every session of the last 12 months; none carried forward"))
    else:
        if ffill > 0:
            items.append((ffill <= 10, f"{formats.pct(ffill, signed_=False, fraction=False)} of the last 12 months’ "
                                       "sessions carry the previous close"))
        if "🔴" in gap:
            items.append((False, "A data gap in the last 12 months"))
    items.append((not short, f"At least {HIGH_SESSIONS} sessions of prices, so the 52-week high counts" if not short else
                  f"Fewer than {HIGH_SESSIONS} sessions of prices, so the 52W-high filter cannot pass yet"))
    if hz is not None and hz >= len(PERIODS):
        items.append((True, f"Ranked on all {_n_horizons()} horizons ({_horizon_months()} months)"))
    elif hz is not None:
        items.append((False, f"Ranked on {int(hz)} of the {_n_horizons()} horizons; the score is spread over those it has"))
    carried = CARRIED_MARK in gap
    items.append((not carried, f"The price is the last print, not the {wl.fmt_day(as_of)} close" if carried else
                  f"The price is the {wl.fmt_day(as_of)} close, the ranking’s own day"))
    since = f" since {actions_from:%B %Y}" if actions_from is not None else ""
    if actions is None:
        items.append((False, ACTIONS_UNREAD))
    elif not actions:
        items.append((True, f"No split, bonus, rights issue or demerger in NSE’s lists{since}"))
    src = str(row.get("ATH Source") or "")
    items.append((src == "snapshot" or src.startswith("counted"), "All-time closing high over every close we hold since 1997, NSE’s and BSE’s" + high_doubt(row)
                  if src.startswith("counted")
                  else "All-time closing high over the full price history we hold, its weekly years filled with NSE’s daily closes"
                  if src == "snapshot"
                  else "High from a two-year window, not all-time"))
    return DataChecks(items, list(actions or []), since)


def data_heading(dc: DataChecks) -> str:
    if dc.to_read == 0 and not dc.actions:
        return ("Nothing to correct: a full year of prices with no gaps, and no split, bonus or rights issue to "
                "adjust for.")
    # S203 st.data.2: two sentences, not one with two semicolons.
    parts = []
    if dc.actions:
        last = dc.actions[-1]
        kind = {"rights": "rights issue"}.get(last.kind, last.kind)
        # The lists start in Oct 2024; an older action (RELIANCE's 2023 demerger) is in the history but not counted here (S193 B).
        parts.append(f"{wl.fmt_count(len(dc.actions), 'corporate action')} in NSE’s lists{dc.since}, the latest a {kind} "
                     f"ex {formats.date(last.ex)}; prices before it are rescaled.")
    if dc.to_read:
        parts.append(f"{wl.fmt_count(dc.to_read, 'check')} to read below.")
    return " ".join(parts)


def foot(as_of) -> str:
    return f"{formats.data_to(as_of)}."
