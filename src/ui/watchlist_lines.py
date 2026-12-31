"""The Watchlist's answers (S182; mock-up v1 approved by the owner, 22 Nov 2026).

What the Screener cannot say for a set of names the reader chose: where each sits
against the model book's lines, what the book does with it at the next rebalance,
why a name is not ranked, and what is due before the fill. Every figure comes from
the function that owns it on another page, so a stock reads the same everywhere:

  the qualified place      exit_watch.qualified_ranks (Screener, Actions, Dashboard),
                           through ranking_view.with_book_columns (S184)
  the next rebalance       actions_view.next_rebalance (Actions, Dashboard)
  the plan's word          model_plan.model_plan with canonical_book.current_book,
                           the one plan Actions and the Dashboard show (S154)
  results and ex-dates     actions_page._events, the check Actions row 28 runs
  renamed symbols          nse_identity.symbol_changes (NSE's symbolchange.csv)
  another system's rank    the published ranking that system's Screener serves

The lines (the top 20 bought, a holding kept to the 40th) are the record's own
configuration, never written here as numbers.

Formatting: every date, count and word the page writes goes through the `fmt_*`
helpers below, which call the site's shared formatter (src/ui/formats.py, S173).
The shared table's own cells are not formatted here.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from src.engine.extra_universe import SYSTEM_NAMES, SYSTEM_NANO, NanoWords, nano_terms
from src.ui import formats
from src.ui.sell_rules import config_at_next_check
from src.ui.sell_rules import exit_ema as _exit_ema

# ── Formatting: the shared formatter (S173, src/ui/formats.py); the words below are this page's own ──

MISSING = formats.DASH              # missing data; the page says why beside it
MINUS = formats.MINUS


def fmt_day(t) -> str:
    """20 Nov (a tight column or a sentence where the year is plain)."""
    return formats.date(pd.Timestamp(t), short=True)


def fmt_date(t) -> str:
    """20 Nov 2026."""
    return formats.date(pd.Timestamp(t))


def fmt_count(n: int, word: str, plural: str | None = None) -> str:
    """1 place, 16 places."""
    n = int(n)
    return f"{n:,} {word if n == 1 else (plural or word + 's')}"


def fmt_system(name: str) -> str:
    """A system's name in a sentence: "the Nifty 750", "> ₹2,000 Cr", "Combined"."""
    return f"the {name}" if str(name).startswith("Nifty") else str(name)


def fmt_names(names) -> str:
    """A, B and C."""
    names = [str(x) for x in names]
    if len(names) <= 1:
        return "".join(names)
    return ", ".join(names[:-1]) + " and " + names[-1]


# ── The book's lines ─────────────────────────────────────────────────────────

TOP = "top"
KEEP = "keep"
PAST = "past"
FAILS = "fails"
ORDER = (TOP, KEEP, PAST, FAILS)


@dataclass(frozen=True)
class Lines:
    buy: int        # the book buys the top `buy` qualified
    keep: int       # and keeps a holding while it is in the top `keep`
    high_gap: int   # "near the 52W high": within this many percent
    exit_ema: int = 50   # and while it closes above this average (to buy, a stock is above its 50D EMA)


def lines(cfg: dict | None = None, as_of=None) -> Lines:
    """The book's lines: `cfg`, or the rules the next check on or after `as_of` applies (S329)."""
    cfg = config_at_next_check(as_of) if cfg is None else cfg
    return Lines(int(cfg["top_n"]), int(cfg["buffer_n"]), round((1 - float(cfg["high_pct"])) * 100), _exit_ema(cfg))


def keep_rule(keep: int, high_gap: int, exit_ema: int) -> str:
    """"while it is in the top 90, not more than 20% below its 52-week high, and not below both its 200D EMA and its
    50D EMA": all three parts a holding is sold by (S351 row 16: pages named one or two). The average that
    sells is read with the buying one (exit_watch.assess): a holding is sold only below both."""
    average = "not below its 50D EMA" if exit_ema == 50 else f"not below both its {exit_ema}D EMA and its 50D EMA"
    return f"while it is in the top {keep}, not more than {high_gap}% below its 52-week high, and {average}"


def group_of(q, ln: Lines) -> str:
    """Which of the book's lines a qualified place sits within ("Out" is NaN)."""
    if q is None or pd.isna(q):
        return FAILS
    q = int(q)
    return TOP if q <= ln.buy else KEEP if q <= ln.keep else PAST


def group_heading(key: str, ln: Lines) -> tuple[str, str]:
    """(title, what it means) of a heading row."""
    return {
        TOP: (f"Top {ln.buy} qualified", "the book buys from these"),
        KEEP: (f"{formats.ordinal(ln.buy + 1)} to {formats.ordinal(ln.keep)} qualified", "kept if held, not bought"),
        PAST: (f"Qualified, past the {formats.ordinal(ln.keep)}", "a holding here is sold"),
        FAILS: ("Fails a filter", "not bought; a holding is sold only past one of the three lines"),
    }[key]


def fail_words(above_ema: bool, near_high: bool, no_close: bool = False) -> str:
    """Why a stock has no qualified place, from its two ticks: the Watchlist's row and the sentence for a renamed
    symbol read the same (S264 C07-013: a row with both ticks missing read "fails the 52W-high filter" in one and
    "fails both filters" in the other). Both ticks passing with no place names no filter; `no_close`: ranked on its
    last print (⏸), which the record cannot hold (S309 L4)."""
    if not above_ema and not near_high:
        return "fails both filters"
    if not above_ema:
        return "fails the 50D EMA filter"
    if not near_high:
        return "fails the 52W-high filter"
    return "has no close on the day ranked" if no_close else "has no qualified place"


def place_note(q, held: bool | None, above_ema: bool, near_high: bool, ln: Lines, no_close: bool = False) -> str:
    """How far a stock is from its line, in words that repeat no column's figure. `held` None: the model book could
    not be read, so no "not held" (S309 F26)."""
    g = group_of(q, ln)
    if g == FAILS:
        return fail_words(above_ema, near_high, no_close)
    q = int(q)
    if g == TOP:
        text = (f"the {formats.ordinal(q)}, the last place the book buys" if q == ln.buy
                else f"{fmt_count(ln.buy - q, 'place')} inside the top {ln.buy}")
        return text if held or held is None else text + "; not held"
    if g == KEEP:
        return (f"the {formats.ordinal(q)}, the last place a holding is kept" if q == ln.keep
                else f"{fmt_count(q - ln.buy, 'place')} short of the top {ln.buy}")
    return f"{fmt_count(q - ln.keep, 'place')} past the {formats.ordinal(ln.keep)}"


# ── The plan ─────────────────────────────────────────────────────────────────

BUY, SELL, HOLD, NEXT = "Buy", "Sell", "Hold", "Next in line"


@dataclass
class BookPlan:
    """The model book's plan for the next rebalance, as Actions builds it."""
    as_of: pd.Timestamp
    check: pd.Timestamp
    fill: pd.Timestamp
    sells: list
    buys: list
    holds: list
    next_in_line: list
    book: list = field(default_factory=list)
    off_list: dict = field(default_factory=dict)   # sells by the list rule: {holding: why} (S198 (e) D6; S309 L14)
    ended: str = ""                                # the system ends before this book (Combined in December, S198 (e) D4)
    record_end: pd.Timestamp | None = None         # with `ended`: the record's last day, 31 Dec 2026

    def word(self, sym: str) -> str:
        """Buy, Sell, Hold or Next in line; the missing mark when the plan does nothing with it."""
        if sym in self.buys:
            return BUY
        if sym in self.sells:
            return SELL
        if sym in self.holds:
            return HOLD
        if sym in self.next_in_line:
            return NEXT
        return MISSING


def is_checked(plan) -> bool:
    """The check evening (S284): the plan's prices end on the check day, so the list is set until the fill. A plan
    without `as_of` (a caller's stand-in) reads as before the check."""
    as_of = getattr(plan, "as_of", None)
    return as_of is not None and pd.Timestamp(as_of).normalize() == pd.Timestamp(plan.check).normalize()


def book_plan(rank_df: pd.DataFrame, prices: pd.DataFrame | None, benchmark_close, system: str) -> BookPlan | None:
    """The plan Actions and the Dashboard show: the same book (`current_book`), the
    same check day (`next_rebalance` on the ranking's session, `formats.session_of`, as
    Actions reads it) and the same function (`model_plan`), on the same prices. None
    when there is no book.

    The ranking's session, not the frame's last row: a session the ranking holds back
    dated the plan a day ahead and called it final, "buys ... at the 31 Dec fill", where
    Actions said "would buy" (S309 L13; S264 C08-006 fixed Actions only)."""
    if prices is None or prices.empty:
        return None
    from src.engine.systems import last_month
    from src.ui.canonical_book import current_book
    from src.ui.model_plan import model_plan
    from src.ui.views.actions_view import next_rebalance

    as_of = pd.Timestamp(formats.session_of(prices))
    check, fill = next_rebalance(as_of)
    book, record = current_book(prices, benchmark_close, system)
    if book is None or book.empty:
        return None
    plan = model_plan(book, record, rank_df, prices, benchmark_close, system, check)
    ended = str(getattr(plan, "ended", "") or "")
    last = last_month(system) if ended else None
    return BookPlan(as_of=as_of, check=check, fill=fill, sells=list(plan.sells), buys=list(plan.buys),
                    holds=list(plan.holds), next_in_line=list(plan.next_in_line),
                    book=book["Symbol"].astype(str).tolist(), off_list=dict(getattr(plan, "off_list", {}) or {}),
                    ended=ended, record_end=None if last is None else last.end_time.normalize())


def ended_first(ended: str) -> str:
    """The first sentence of a plan's `ended` line: "Combined ends with December 2026, so there is no rebalance on
    30 Dec." (systems.no_rebalance_line)."""
    return ended.split(". ", 1)[0].rstrip(".") + "." if ended else ""


def sold_off_list(why: str, check, fill, checked: bool) -> str:
    """A holding off the list its next book is ranked on is sold whatever its rank (model_plan.off_list_sells,
    S198 (e) D6), as Actions and the Dashboard say: "The model book holds it and sells it at the 31 Dec fill: it is in
    the Nifty 1000, so off the Ultra Nano Cap from 1 Jan 2027." Before the check, "would sell ... at the 30 Dec
    check", as every plan sentence (S203 wl.head.2). S309 L14: the Watchlist and the stock page did not say it."""
    if checked:
        return f"The model book holds it and sells it at the {fmt_day(fill)} fill: it is {why}."
    return f"The model book holds it and would sell it at the {fmt_day(check)} check: it is {why}."


def off_list_reasons(plan, syms) -> str:
    """'A and B are in the Nifty 1000, so off the Ultra Nano Cap from 1 Jan 2027.' for the plan's off-list sales among
    `syms`, one sentence per reason; "" when there is none."""
    off = getattr(plan, "off_list", None) or {}
    by_why: dict[str, list] = {}
    for s in syms:
        if s in off and s in plan.sells:
            by_why.setdefault(str(off[s]), []).append(s)
    return " ".join(f"{fmt_names(names)} {'is' if len(names) == 1 else 'are'} {why}." for why, names in by_why.items())


def held_words(sym: str, plan) -> str:
    """The book's side of a listed stock the ranking does not rank (the Watchlist's Not ranked rows, S309 L14): sold
    off the list, held with no rule to check, or "" when the book does not hold it."""
    if plan is None or sym not in set(plan.book):
        return ""
    if getattr(plan, "ended", ""):
        return "The model book holds it."
    why = (getattr(plan, "off_list", None) or {}).get(sym)
    if why:
        return sold_off_list(why, plan.check, plan.fill, is_checked(plan))
    return "The model book holds it. No sell rule can be checked: the stock is not ranked today."


# ── The grouped table ────────────────────────────────────────────────────────

def _tick(v) -> bool:
    from src.core.ticks import is_tick_true
    return bool(is_tick_true(v))


# Index tags the ranking stores for the systems beyond the 750, in the words the
# page uses for them (PAGE_DESIGN §2: no internal names). The shared table maps
# only the 750's five tags (screener_table.INDEX_NAMES).
SYSTEM_TAGS = NanoWords({"NANO": None, "NANO250": "Nifty 1000"}, "tag", "NANO")   # NANO by its list's rule (S198 (e))


def grouped(view: pd.DataFrame, plan: BookPlan | None, ln: Lines) -> tuple[pd.DataFrame, list]:
    """The reader's ranked stocks in the book's lines, each group in rank order,
    with a "Place Note" and a "Plan" word per row, and the heading rows
    [(first symbol, title, count, what it means)] the shared table draws."""
    v = view.copy()

    def col(name, default):
        return v[name] if name in v.columns else pd.Series(default, index=v.index)

    qcol = pd.to_numeric(col("Qualified Rank", float("nan")), errors="coerce")
    v["_g"] = [group_of(q, ln) for q in qcol]
    # A missing tick column is a failed filter, as qualified_ranks reads it (S264 C07-013: it defaulted to a pass).
    from src.engine.momentum import CARRIED_MARK
    v["Place Note"] = [place_note(q, None if h is None or (isinstance(h, float) and pd.isna(h)) else bool(h),
                                  _tick(a), _tick(n), ln, no_close=CARRIED_MARK in str(g or ""))
                       for q, h, a, n, g in zip(qcol, col("Held", False), col("Above 50 EMA", False),
                                                col("Near 52W High", False), col("Data Gap", ""))]
    v["Plan"] = [plan.word(str(s)) if plan is not None else MISSING for s in v["Symbol"]]
    # The index cell shows the first tag; the systems' own tags get their names here.
    v["Index Name"] = [SYSTEM_TAGS.get(str(x).split(",")[0].strip(), "") for x in col("Indices", "")]
    v["_o"] = v["_g"].map({k: i for i, k in enumerate(ORDER)})
    v = v.sort_values(["_o", "Rank"], kind="stable")
    heads = []
    for key in ORDER:
        part = v[v["_g"] == key]
        if len(part):
            title, meaning = group_heading(key, ln)
            heads.append((str(part["Symbol"].iloc[0]), title, len(part), meaning))
    return v.drop(columns=["_g", "_o"]), heads


# ── The words at the top ─────────────────────────────────────────────────────

def title(table: pd.DataFrame, n_saved: int, plan: BookPlan | None, ln: Lines, listed=None) -> str:
    """The page's answer: how many of my names the book would buy from, and what it sells.

    Returns HTML: the verdict phrases in up/down colour, at most two (S219 2, owner 23 Nov
    2026). "None of your 1 stock is in …" read wrong; one stock reads "Your 1 stock is not in …".

    `listed`: every symbol on the list, ranked or not, so a holding the ranking leaves out (off the list its next
    book is ranked on) is counted as held and sold (S309 L14)."""
    from src.ui.page_kit import verdict
    q = table.get("Qualified Rank", pd.Series(dtype=float))
    top = int(sum(group_of(x, ln) == TOP for x in q))
    line = f"the top {ln.buy} qualified"
    if top == 0:
        head = ("Your 1 stock is " + verdict(f"not in {line}", False) if n_saved == 1 else
                "Both of your stocks are " + verdict(f"outside {line}", False) if n_saved == 2 else
                f"All {n_saved} of your stocks are " + verdict(f"outside {line}", False))
    elif top == n_saved:
        head = ("Your 1 stock is " if n_saved == 1 else "Both of your stocks are " if n_saved == 2
                else f"All {n_saved} of your stocks are ") + verdict(f"in {line}", True)
    else:
        head = f"{top} of your {n_saved} stocks {'is' if top == 1 else 'are'} " + verdict(f"in {line}", True)
    if plan is None:
        return head + "."
    syms = set(table["Symbol"].astype(str)) | {str(s) for s in (listed or ())}
    held = [s for s in plan.book if s in syms]
    sold = [s for s in plan.sells if s in syms]
    when = fmt_day(plan.check)
    if not held:
        return head + "."
    if getattr(plan, "ended", ""):   # Combined in December: no 30 Dec rebalance (S198 (e) D4; S309 L14)
        it = ("it" if n_saved == 1 else f"one of them, {held[0]},") if len(held) == 1 else f"{len(held)} of them"
        end = getattr(plan, "record_end", None)
        return f"{head}. The book holds {it} until its record ends" + (f" on {fmt_day(end)}." if end is not None else ".")
    # The book's side as its own sentence, at the check, not "sold on 30 Nov": sales fill the next session
    # (S203 wl.head.1, dash.brief.2's form).
    at = f"at the {when} check"
    if is_checked(plan):   # S284: the check is in, so the book's side is said as done, at the fill
        return f"{head}. {_checked_tail(held, sold, n_saved, fmt_day(plan.fill))}"
    if len(held) == 1:
        it = "it," if n_saved == 1 else f"one of them, {held[0]},"
        tail = (f"The book holds {it} and would keep it {at}." if not sold else
                f"The book holds {it} and " + verdict("would sell it", False) + f" {at}.")
    else:
        tail = (f"The book holds {len(held)} of them; none would be sold {at}." if not sold else
                f"The book holds {len(held)} of them; " + verdict(f"{len(sold)} would be sold", False) + f" {at}.")
    return f"{head}. {tail}"


def _checked_tail(held: list, sold: list, n_saved: int, fill: str) -> str:
    """The title's book sentence once the check is in (S284): what the book does at the fill, without "would"."""
    from src.ui.page_kit import verdict
    at = f"at the {fill} fill"
    if len(held) == 1:
        it = "it," if n_saved == 1 else f"one of them, {held[0]},"
        return (f"The book holds {it} and keeps it {at}." if not sold else
                f"The book holds {it} and " + verdict("sells it", False) + f" {at}.")
    return (f"The book holds {len(held)} of them; none is sold {at}." if not sold else
            f"The book holds {len(held)} of them; " + verdict(f"{len(sold)} {'is' if len(sold) == 1 else 'are'} sold", False)
            + f" {at}.")


def plan_sentence(table: pd.DataFrame, plan: BookPlan | None, listed=None) -> str:
    """'If today's prices hold, the model book would buy X and sell Y at the 30 Nov check. Z is next in line.'

    "Would" and "at the check" (S203 wl.head.2, dash.brief.2's form): the trades fill the next session.
    `listed`: as `title`; a sale off the list says why (S309 L14). A plan whose system ends before the book says
    that instead (Combined in December, S198 (e) D4)."""
    if plan is None:
        return "The model book's plan for the next rebalance is not available just now."
    if getattr(plan, "ended", ""):
        return str(plan.ended)
    syms = list(dict.fromkeys(list(table["Symbol"].astype(str)) + [str(s) for s in (listed or ())]))
    buys = [s for s in syms if s in plan.buys]
    sells = [s for s in syms if s in plan.sells]
    nxt = [s for s in syms if s in plan.next_in_line]
    why = off_list_reasons(plan, sells)
    if is_checked(plan):   # S284: ranked at the check's close, so the trades are set until the fill
        acts = ([f"buys {fmt_names(buys)}"] if buys else []) + ([f"sells {fmt_names(sells)}"] if sells else [])
        at = f"at the {fmt_day(plan.fill)} fill, ranked at the {fmt_day(plan.check)} close"
        text = (f"The model book {' and '.join(acts)} {at}." if acts else
                f"The model book does not trade any of your stocks {at}.")
        if why:
            text += f" {why}"
        if nxt:
            text += f" {fmt_names(nxt)} {'is' if len(nxt) == 1 else 'are'} ranked next, not bought."
        return text
    at = f"at the {fmt_day(plan.check)} check"
    acts = ([f"buy {fmt_names(buys)}"] if buys else []) + ([f"sell {fmt_names(sells)}"] if sells else [])
    text = (f"If today's prices hold, the model book would {' and '.join(acts)} {at}." if acts else
            f"If today's prices hold, the model book would not trade any of your stocks {at}.")
    if why:
        text += f" {why}"
    if nxt:
        text += f" {fmt_names(nxt)} {'is' if len(nxt) == 1 else 'are'} next in line."
    return text


def lines_heading(table: pd.DataFrame, plan: BookPlan | None, ln: Lines) -> str:
    """The section's finding: the buys among my names, and the nearest name below the line, as two
    sentences (S203 wl.lines.2; a count is a figure, "1 place", rule 8)."""
    syms = list(table["Symbol"].astype(str))
    q = dict(zip(syms, table.get("Qualified Rank", pd.Series([None] * len(syms)))))
    if plan is None:
        first = ""
    else:
        buys = [s for s in syms if s in plan.buys]
        first = ("None of your stocks is a buy." if not buys else
                 f"{buys[0]} is the one buy." if len(buys) == 1 else f"{fmt_names(buys)} are the buys.")
    below = sorted(((int(v), s) for s, v in q.items() if v is not None and not pd.isna(v) and int(v) > ln.buy))
    second = ""
    if below:
        v, s = below[0]
        gap = v - ln.buy
        second = f"{s} is the nearest below the buy line, {fmt_count(gap, 'place')} short of the top {ln.buy}."
    parts = [p for p in (first, second) if p]
    if not parts:
        return "None of your stocks is qualified: each fails a filter."
    return " ".join(parts)


# ── Not ranked ───────────────────────────────────────────────────────────────

RENAMED, ELSEWHERE, TOO_NEW, LISTED, UNKNOWN = "renamed", "elsewhere", "too new", "listed", "unknown"


@dataclass(frozen=True)
class Unranked:
    symbol: str
    kind: str
    why: str
    where: str
    replace_with: str = ""          # a renamed symbol's new ticker, when it is ranked here
    system: str = ""                # the other system it is ranked in
    link_label: str = ""


def _ranked_words(sym: str, rank_df: pd.DataFrame, universe: str, ln: Lines) -> str:
    """'TMPV ranks 697th of the 750 and fails both filters.'"""
    from src.engine.exit_watch import qualified_ranks
    from src.engine.momentum import CARRIED_MARK
    row = rank_df[rank_df["Symbol"] == sym].iloc[0]
    q = qualified_ranks(rank_df).get(sym)
    if q is None or pd.isna(q):
        tail = fail_words(_tick(row.get("Above 50 EMA")), _tick(row.get("Near 52W High")),
                          CARRIED_MARK in str(row.get("Data Gap") or ""))
    else:
        tail = f"is {formats.ordinal(int(q))} among the qualified"
    return f"{sym} ranks {formats.ordinal(int(row['Rank']))} of the {len(rank_df):,} and {tail}."


def ranks_elsewhere(symbol: str, others: dict | None) -> list[tuple[str, int, int]]:
    """[(system name, rank, ranked count)] for every other system that ranks `symbol`, in
    `others`' order (owner, 23 Nov 2026: the chosen system's rank first, then the others')."""
    out = []
    for name, frame in (others or {}).items():
        if frame is None or "Symbol" not in frame or "Rank" not in frame:
            continue
        hit = frame.loc[frame["Symbol"].astype(str) == str(symbol), "Rank"]
        if len(hit):
            out.append((str(name), int(hit.iloc[0]), len(frame)))
    return out


def ranks_elsewhere_words(hits: list[tuple[str, int, int]]) -> str:
    """'12th of 750 in the Nifty 750 and 17th of 1,000 in the Nifty 1000'."""
    parts = [f"{formats.ordinal(r)} of {n:,} in {fmt_system(name)}" for name, r, n in hits]
    if len(parts) < 2:
        return "".join(parts)
    return ", ".join(parts[:-1]) + " and " + parts[-1]


# The 1000's unranked members are mostly not new: their history is still being collected (S175). The Screener's
# system note gives the same reason (sc.sys.1), so one stock reads the same on both pages (S203 wl.nr.1).
SYSTEM_1000_NAME = "Nifty 1000"
_SMALL = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}


def too_new_words(universe: str) -> tuple[str, str]:
    """(why, where) for a member of the list that is not ranked yet; the months from the engine's own minimum."""
    from src.engine.backtester import SESSIONS_PER_MONTH
    from src.engine.momentum import MIN_OBSERVATIONS
    months = max(1, round(int(MIN_OBSERVATIONS) / SESSIONS_PER_MONTH))   # 63 sessions: about three months
    need = f"It needs about {_SMALL.get(months, str(months))} months of prices."
    if str(universe) == SYSTEM_1000_NAME:
        return f"In {fmt_system(universe)}, but not ranked yet: its history is being collected.", need
    return f"In {fmt_system(universe)}, but too new to rank.", need


def not_ranked(symbols: list, rank_df: pd.DataFrame, *, universe: str, members=(),
               changes: pd.DataFrame | None = None, listed=(), others: dict | None = None,
               ln: Lines | None = None) -> list[Unranked]:
    """Why each of `symbols` missing from the ranking is missing, and where it is.

    In order: NSE renamed it (its chain in `changes`, unless the typed symbol is
    listed today); another system ranks it (`others`: {system name: ranking}, only
    rankings of the same session); this system's list has it but it is too new to
    rank; NSE lists it but no system does; or it is not a known symbol."""
    ln = ln or lines()
    ranked = set(rank_df["Symbol"].astype(str))
    members = {str(m) for m in members}
    listed = {str(s) for s in listed}
    step = {}
    dates = {}
    if changes is not None and len(changes):
        for o, n, d in zip(changes["old"], changes["new"], changes["date"]):
            step[str(o)] = str(n)
            dates[str(o)] = d
    out = []
    for sym in symbols:
        if sym in ranked:
            continue
        new, seen, last = sym, set(), sym
        while new in step and new not in seen and sym not in listed:
            seen.add(new)
            last, new = new, step[new]
        if new != sym:
            # The date of the step to the ticker named, not of the first rename (S264 C07-012).
            when = dates.get(last)
            name = ""
            if new in ranked and "Company Name" in rank_df.columns:
                nm = str(rank_df.loc[rank_df["Symbol"] == new, "Company Name"].iloc[0] or "").strip()
                for tail in (" Limited", " Ltd.", " Ltd"):
                    nm = nm.removesuffix(tail)
                name = f" ({nm})" if nm and nm != "nan" else ""
            why = (f"NSE changed the symbol to {new}{name}"
                   + (f" on {fmt_date(when)}." if when is not None and not pd.isna(when) else "."))
            there = next(((nm, f) for nm, f in (others or {}).items()
                          if f is not None and new in set(f["Symbol"].astype(str))), None)
            if new in ranked:
                where = _ranked_words(new, rank_df, universe, ln)
            elif there is not None:
                r = int(there[1].loc[there[1]["Symbol"].astype(str) == new, "Rank"].iloc[0])
                where = (f"{new} is not in {fmt_system(universe)}; it ranks {formats.ordinal(r)} of "
                         f"{len(there[1]):,} in {fmt_system(there[0])}.")
            else:
                where = f"{new} is not ranked in {fmt_system(universe)} either."
            out.append(Unranked(sym, RENAMED, why, where, replace_with=new if new in ranked else ""))
            continue
        hits = ranks_elsewhere(sym, others)
        if hits:
            name = hits[0][0]
            # The list is every stock above its floor OUTSIDE the 750, from the January 2027 book outside the Nifty
            # 1000 (docs/THREE_SYSTEMS.md, S198 (e)): a ₹18 lakh Cr 750 stock read "Not a member of > ₹2,000 Cr
            # list" with no reason (S193 B).
            the = fmt_system(universe)
            the = the if the.startswith("the ") else f"the {the}"
            outside = nano_terms()["outside"]
            left_out = {"Nifty 750"} if outside == "Nifty 750" else {"Nifty 750", outside}
            why = (f" It leaves out the {outside}’s stocks." if str(universe) == SYSTEM_NAMES[SYSTEM_NANO]
                   and any(str(h[0]) in left_out for h in hits) else "")
            out.append(Unranked(sym, ELSEWHERE, f"Not a member of {the}.{why}",
                                f"Ranks {ranks_elsewhere_words(hits)}.", system=name,
                                link_label=f"See it in {fmt_system(name)}"))
            continue
        if sym in members:
            out.append(Unranked(sym, TOO_NEW, *too_new_words(universe)))
            continue
        if sym in listed:
            out.append(Unranked(sym, LISTED, "Listed on NSE, but in none of the systems' lists.", MISSING))
            continue
        out.append(Unranked(sym, UNKNOWN, "Not a symbol NSE lists today.", MISSING))
    return out


def not_ranked_heading(rows: list[Unranked], universe: str) -> str:
    """'2 of your symbols are not in the Nifty 750: 1 was renamed, 1 is in > ₹2,000 Cr.' (a count is a figure, rule 11)"""
    n = len(rows)
    parts = []
    for kind, say in ((RENAMED, "renamed"), (TOO_NEW, "too new to rank"), (LISTED, "in no system's list"),
                      (UNKNOWN, "not a known symbol")):
        k = sum(r.kind == kind for r in rows)
        if k:
            verb = ("was" if k == 1 else "were") if kind == RENAMED else ("is" if k == 1 else "are")
            parts.append(f"{k} {verb} {say}")
    for name in dict.fromkeys(r.system for r in rows if r.kind == ELSEWHERE):
        k = sum(r.system == name for r in rows)
        parts.append(f"{k} {'is' if k == 1 else 'are'} in {fmt_system(name)}")
    head = (f"1 of your symbols is not in {fmt_system(universe)}" if n == 1
            else f"{n} of your symbols are not in {fmt_system(universe)}")
    return head + (": " + ", ".join(parts) if parts else "") + "."


# ── Before the fill ──────────────────────────────────────────────────────────

def fill_heading(events: list, fill: pd.Timestamp, board_missing: bool = False) -> str:
    when = f"the {fmt_day(fill)} fill"
    if not events:
        from src.ui.missing_words import no_events
        return no_events("your stocks", fill, board_missing=board_missing)   # Actions' sentence (S193 E, R5)
    names = list(dict.fromkeys(str(e[1]) for e in events))
    k = len(events)
    what = "board meeting or ex-date is" if k == 1 else "board meetings or ex-dates are"
    return f"{k:,} {what} announced before {when}, for {fmt_names(names)}."     # S203 wl.fill.1: a verb


def reported_sentence(reported: pd.DataFrame | None, n_ranked: int) -> str:
    """When the listed stocks last held a results meeting (the last two months)."""
    if reported is None or not len(reported) or not n_ranked:
        return ""
    r = reported.sort_values("date")
    first, last = r.iloc[0], r.iloc[-1]
    span = (f"on {fmt_day(first['date'])} ({first['symbol']})" if len(r) == 1 else
            f"between {fmt_day(first['date'])} ({first['symbol']}) and {fmt_day(last['date'])} ({last['symbol']})")
    if n_ranked == 1:
        return f"{first['symbol']} held its last results meeting on {fmt_day(first['date'])}."
    if len(r) == n_ranked:
        return f"Every ranked stock on your list held its last results meeting {span}."
    if len(r) == 1:
        return f"1 of the {n_ranked} ranked stocks on your list held its last results meeting {span}."
    return f"{len(r)} of the {n_ranked} ranked stocks on your list held their last results meetings {span}."
