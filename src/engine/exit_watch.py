"""How close each holding is to the rules that sell it.

The strategy sells a holding at a rebalance when any of three rules breaks
(backtester._exit_reason, in the order they bind):

1. it ranks past the buffer -- counted among the stocks that pass BOTH
   filters, the same `full_ranked` the backtest selects from, not the
   Screener's overall rank;
2. it closes below its exit average: the 50D EMA up to the December 2026 book,
   the 200D EMA from the January 2027 one (track_record.live_config). A holding
   below the 200D but above the 50D EMA still passes the buying rule, so it is
   kept: selling it would be buying it back;
3. it closes more than 20% below its 52-week high.

From the January 2027 book a holding between the two averages is kept, so it
takes a place in the count of rule 1 although it could not be bought there
(`qualified_ranks` with `held`), as the backtest ranks it.

This module reads today's ranking table and says, for each holding, how much
room is left on each rule. It changes nothing and predicts nothing: a rule
broken today sells only if it is still broken at the next rebalance.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from src.core.config import HIGH_52W_MIN_OBSERVATIONS
from src.core.ticks import is_tick_true
from src.ui.formats import fixed as _fixed   # half away from zero (glossary 12); formats has no streamlit import
from src.ui.formats import ordinal

# A holding is flagged "watch" inside these margins.
WATCH_RANK_PLACES = 9      # within 9 places of the buffer
WATCH_EMA_CUSHION = 0.03   # price within 3% of its exit average
WATCH_HIGH_CUSHION = 0.05  # price within 5% of the -20% line

SELL, WATCH, CLEAR, UNKNOWN = "sell", "watch", "clear", "unknown"
STATUS_LABEL = {
    SELL: "Sold if unchanged",
    WATCH: "Watch",
    CLEAR: "Clear",
    UNKNOWN: "Not ranked",
}


BUY_EMA = 50   # the buying rule's average, whose two columns every ranking carries


@dataclass(frozen=True)
class Rules:
    buffer_n: int = 40
    high_pct: float = 0.80
    exit_ema: int = BUY_EMA


def rules_of(cfg) -> Rules:
    """The three selling rules of a record's configuration (track_record.live_config or a shadow's)."""
    return Rules(buffer_n=int(cfg["buffer_n"]), high_pct=float(cfg["high_pct"]),
                 exit_ema=int(cfg.get("exit_ema_period") or cfg["ema_period"]))


def rules_at(check) -> Rules:
    """The rules a holding is judged by at the `check` close: the next check's, for a page that says what it will do."""
    from src.engine.track_record import live_config_at
    return rules_of(live_config_at(check))


def with_exit_average(rank_df: pd.DataFrame, prices: pd.DataFrame, span: int = 200) -> pd.DataFrame:
    """`rank_df` with "Above 200 EMA" and "% 200 EMA" beside the 50-day pair the ranking is published with. The average is
    the record's (backtester: ewm(span), at least EMA_MIN_PRINTS closes) on `prices` to the ranking's session, against
    the ranking's own CMP; only its last row is worked out, 5 ms in place of 200, because this runs on every page load. Added where the pages load the ranking, so the published table and its history do not change.
    A frame that has them is returned as it is."""
    above, pct = f"Above {span} EMA", f"% {span} EMA"
    if above in rank_df.columns or rank_df.empty:
        return rank_df
    from src.engine.backtester import EMA_MIN_PRINTS
    names = pd.Index(rank_df["Symbol"].astype(str))
    px = pd.DataFrame(prices)
    # Every session of the frame counts, as it does for the record: a session none of these stocks has a close on still ages the older closes.
    px = px.loc[:, px.columns.astype(str).isin(names)]
    x = px.to_numpy(dtype=float)
    there, w = np.isfinite(x), (1 - 2 / (span + 1)) ** np.arange(len(x) - 1, -1, -1.0)
    ema = pd.Series(np.where(there.sum(0) >= EMA_MIN_PRINTS, w @ np.where(there, x, 0.0) / np.maximum(w @ there, 1e-300), np.nan),
                    index=px.columns.astype(str)).groupby(level=0).first().reindex(names)
    cmp_ = pd.to_numeric(rank_df["CMP"], errors="coerce").to_numpy(dtype=float)
    e = ema.to_numpy(dtype=float)
    known = np.isfinite(e) & np.isfinite(cmp_) & (e > 0)
    return rank_df.assign(**{above: np.where(known, cmp_ > e, False), pct: np.where(known, (cmp_ / np.where(known, e, 1.0) - 1) * 100, np.nan)})


def _exit_flag(rank_df: pd.DataFrame, rules: Rules) -> pd.Series:
    """Whether each stock is above the average a holding is kept on. A ranking without that column has not been through
    `with_exit_average`; read as "below", it would sell the whole book, so it stops here."""
    col = f"Above {rules.exit_ema} EMA"
    if rules.exit_ema != BUY_EMA and col not in rank_df.columns:
        raise KeyError(f'the ranking has no "{col}": pass it through exit_watch.with_exit_average first')
    return _flag(rank_df.get(col), rank_df.index)


def _flag(series: pd.Series | None, index) -> pd.Series:
    if series is None:
        return pd.Series(False, index=index)
    return series.map(is_tick_true).astype(bool)


def no_close(rank_df: pd.DataFrame) -> pd.Series:
    """True for a stock ranked on its last print because the ranking's session has no close for it (⏸ in Data Gap,
    pipeline.carried_symbols). The record's filters read that session's own close, which a missing one passes neither
    (backtester: `_p > _ema` and `_p >= _hi * high_pct` on NaN), so the record neither buys nor keeps such a stock
    (S309 L4)."""
    from src.engine.momentum import CARRIED_MARK
    col = rank_df.get("Data Gap")
    if col is None:
        return pd.Series(False, index=rank_df.index)
    return col.astype(str).str.contains(CARRIED_MARK, regex=False)


def no_close_reason(day=None) -> str:
    """Why the record cannot hold a ⏸ stock, a phrase that reads after "it is", as the sell reasons do (S203 cm.rule.3)."""
    when = f"on {pd.Timestamp(day).day} {pd.Timestamp(day):%b}" if day is not None else "on the day ranked"
    return f"without a close {when}, so the record cannot hold it"


def qualified_ranks(rank_df: pd.DataFrame, held=(), rules: Rules | None = None) -> pd.Series:
    """Position among the stocks that pass both filters, best first (1-based). A stock with no close on the ranking's
    session (⏸) takes no place: the record's filters fail it, so the plan, the Screener's buy and keep lines, the stock
    page and the Watchlist count only what the record can buy (S309 L4).

    With `held` and `rules`, a holding above its exit average takes its place too, though it could not be bought: the
    count the record keeps and sells on from the January 2027 book. Without them, the stocks that can be bought."""
    ema = _flag(rank_df.get("Above 50 EMA"), rank_df.index)
    if rules is not None and rules.exit_ema != BUY_EMA and len(held := set(held)):
        ema = ema | (_exit_flag(rank_df, rules) & rank_df["Symbol"].isin(held))
    near = _flag(rank_df.get("Near 52W High"), rank_df.index)
    passing = rank_df[ema & near & ~no_close(rank_df)].copy()
    passing["_r"] = pd.to_numeric(passing.get("Rank"), errors="coerce")
    passing = passing.sort_values("_r", na_position="last")
    return pd.Series(range(1, len(passing) + 1), index=passing["Symbol"].to_numpy())


HIGH_SESSIONS = HIGH_52W_MIN_OBSERVATIONS   # closes the 52W high needs, from the rule (S264 C04-042)


def no_high_reason(short_history, sessions: int | None = None) -> str:
    """Why a stock has no 52W high to be within 20% of: a missing value is not a failed rule (S193 E;
    MILKYMIST, listed 70 sessions before, was told it was "more than 20% below its 52-week high")."""
    if str(short_history or "") == "Yes":
        n = f": {int(sessions)} of {HIGH_SESSIONS} sessions" if sessions is not None else ""
        return f"too new to have a 52-week high{n}"
    return "without a 52-week high to read today"


def assess(rank_df: pd.DataFrame, symbols: list[str], rules: Rules = Rules(),
           sessions: dict[str, int] | None = None, day=None, book=None, no_close_of=()) -> pd.DataFrame:
    """One row per holding with its room on each rule and a status. `sessions`: closes in each
    stock's 52-week window, to say how far a recent listing is from having a 52W high.

    Cushions are fractions of today's price: how far it can fall before it
    crosses that line, with the line held where it is today. A negative
    cushion means the rule is already broken. Symbols not in the ranking come
    back with status "unknown": no rule can be checked for them.

    A stock with no close on the ranking's session (⏸, `day`) is sold, as the record sells it (S309 L4). `no_close_of`: the
    holdings without one that the ranking has no row for either (actions.Plan.no_close).

    `symbols` are read as holdings: each counts in the places of rule 1 where the keep rules pass it. `book`: the other
    stocks held with them, for a caller that asks about one of a book.
    """
    by_sym = rank_df.drop_duplicates("Symbol").set_index("Symbol")
    qrank = qualified_ranks(rank_df, held={*symbols, *(book or ())}, rules=rules)
    ema_ok = _exit_flag(by_sym, rules)
    buy_ok = _flag(by_sym.get("Above 50 EMA"), by_sym.index)
    near_ok = _flag(by_sym.get("Near 52W High"), by_sym.index)
    unpriced = set(by_sym.index[no_close(by_sym).to_numpy()]) if "Data Gap" in by_sym.columns else set()
    rows = []
    for sym in symbols:
        if sym not in by_sym.index:
            rows.append({"Symbol": sym, "status": SELL, "why": no_close_reason(day)} if sym in no_close_of else
                        {"Symbol": sym, "status": UNKNOWN, "why": "not in the ranked universe"})
            continue
        r = by_sym.loc[sym]
        # A holding above the buying rule's average passes the record's filters whatever its exit average says (backtester:
        # `valid | keep`), so it is sold only below both, and below the exit average alone its line is the 50D EMA.
        e_ok = bool(ema_ok.get(sym, False))
        span = BUY_EMA if not e_ok and bool(buy_ok.get(sym, False)) else rules.exit_ema
        e_ok, line = e_ok or span != rules.exit_ema, f"{span}D EMA"
        ema_pct = pd.to_numeric(r.get(f"% {span} EMA"), errors="coerce")
        hi_pct = pd.to_numeric(r.get("% High"), errors="coerce")
        # "% 50 EMA" (or 200) is price vs EMA in percent (+2.4 = 2.4% above); the fall
        # that reaches the EMA is 1 - EMA/price.
        ema_c = np.nan if pd.isna(ema_pct) else 1 - 1 / (1 + ema_pct / 100)
        # "% High" is price vs the 52-week high in percent (-5 = 5% below);
        # the fall that reaches high_pct of the high is 1 - high_pct*high/price.
        hi_c = np.nan if pd.isna(hi_pct) else 1 - rules.high_pct / (1 + hi_pct / 100)
        q = qrank.get(sym)
        room = None if q is None else rules.buffer_n - int(q)
        n_ok = bool(near_ok.get(sym, False))

        broken, close = [], []
        if sym in unpriced:
            broken.append(no_close_reason(day))
        if not e_ok:
            broken.append(f"{_fixed(abs(ema_pct))}% below its {line}" if pd.notna(ema_pct)
                          else f"below its {line}")
        if not n_ok:
            broken.append(f"more than {(1 - rules.high_pct):.0%} below its 52-week high" if pd.notna(hi_pct)
                          else no_high_reason(r.get("Short History"), (sessions or {}).get(sym)))
        if e_ok and n_ok and room is not None and room < 0:
            # A phrase that reads after "it is", as the other two (S203 cm.rule.3: "it is ranks #45").
            broken.append(f"{ordinal(q)} among the qualified, past the top {rules.buffer_n}")
        if broken:
            status, why = SELL, "; ".join(broken)
        else:
            if room is not None and room <= WATCH_RANK_PLACES:
                # A verb phrase, the room left inside the kept places (S203 cm.rule.4: "it #38 · 2 places
                # from the buffer" had no verb, and "from the buffer" read as the distance to it).
                close.append(f"is {ordinal(q)} among the qualified, the last place kept" if room == 0 else
                             f"is {ordinal(q)} among the qualified, {room} place{'s' if room != 1 else ''} "
                             f"inside the top {rules.buffer_n}")
            if pd.notna(ema_c) and ema_c < WATCH_EMA_CUSHION:
                # The fall that reaches the EMA, the same figure as the cushion
                # beside it (it read "2.9% above" next to "2.8% cushion"; F8).
                close.append(f"can fall {_fixed(ema_c * 100)}% before it reaches its {line}")
            if pd.notna(hi_c) and hi_c < WATCH_HIGH_CUSHION:
                # "the −20% line" alone did not say of what (S203 cm.rule.5).
                close.append(f"can fall {_fixed(hi_c * 100)}% before it reaches the −{(1 - rules.high_pct):.0%} line "
                             "from its 52-week high")
            status, why = (WATCH, "; ".join(close)) if close else (CLEAR, "")
        rows.append({
            "Symbol": sym, "Industry": r.get("Industry"), "Rank": r.get("Rank"),
            "Qualified rank": q, "Rank room": room,
            "vs 50 EMA %": pd.to_numeric(r.get("% 50 EMA"), errors="coerce"), "EMA %": ema_pct, "EMA cushion": ema_c, "EMA line": line, "EMA ok": e_ok,
            "vs 52W high %": hi_pct, "High cushion": hi_c, "High ok": n_ok,
            "status": status, "why": why,
        })
    out = pd.DataFrame(rows)
    if out.empty:
        return out
    order = {SELL: 0, WATCH: 1, CLEAR: 2, UNKNOWN: 3}
    tight = out.apply(_tightness, axis=1, rules=rules)
    return (out.assign(_o=out["status"].map(order), _t=tight)
               .sort_values(["_o", "_t"]).drop(columns=["_o", "_t"]).reset_index(drop=True))


# The three rules are put on one scale to order the holds: a full rank buffer
# (40 places) counts as a 20% fall, the same scale the Actions page draws its
# rank bar on. PVRINOX, 24 places inside the buffer (= 12.0%), therefore sorts
# ahead of LAURUSLABS at a 12.6% EMA cushion (6 Nov), which read as out of
# order while the page said "clear of all three" for both (owner, 7 Nov).
RANK_SCALE = 0.20


def _rooms(row, rules: Rules) -> list[tuple[float, str, str]]:
    """(room on the common scale, rule, room as the reader sees it) per rule."""
    out = []
    room = row.get("Rank room")
    if room is not None and pd.notna(room):
        out.append((float(room) / rules.buffer_n * RANK_SCALE, "rank buffer",
                    f"{int(room)} places"))
    for col, rule in (("EMA cushion", row.get("EMA line") or f"{rules.exit_ema}D EMA"),
                      ("High cushion", f"−{(1 - rules.high_pct):.0%} line")):
        v = row.get(col)
        if v is not None and pd.notna(v):
            out.append((float(v), rule, f"{_fixed(float(v) * 100)}%"))   # rounded as the "why" text (S264 C04-042)
    return out


def nearest_rule(row, rules: Rules = Rules()) -> str:
    """The rule with the least room, and that room: "rank buffer · 24 places"."""
    rooms = _rooms(row, rules)
    if not rooms:
        return ""
    _, rule, room = min(rooms, key=lambda t: t[0])
    return f"{rule} · {room}"


def least_room(row, rules: Rules = Rules()) -> float | None:
    """The least room on any rule on the common scale (a fraction of price)."""
    rooms = _rooms(row, rules)
    return min(t[0] for t in rooms) if rooms else None


def _tightness(row, rules: Rules) -> float:
    """The smallest room left on any rule, on one scale, for sorting."""
    rooms = _rooms(row, rules)
    return min(t[0] for t in rooms) if rooms else 9.0


HOLDINGS_MAX = 200
_HOLDING = (r"\s*([A-Za-z0-9&._-]{1,20})\s*(?:[@:\s]\s*₹?\s*([0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?))?\s*$")


def _holding_parts(text: str) -> list[str]:
    import re
    return [p for p in re.split(r"[,;\n]+", str(text or "")) if p.strip()]


def parse_holdings(text: str) -> list[tuple[str, float | None]]:
    """Symbols with an optional buy price: "HFCL 126.5, QUESS@340, TCS". A price in exponent form
    ("1.23457e+06") is read too: the holdings store wrote prices of ₹10 lakh and more that way, and the
    holding was then dropped (S264 C06-016). An entry that does not read is skipped; `unread_holdings` names it."""
    import re

    out: list[tuple[str, float | None]] = []
    seen = set()
    for part in _holding_parts(text):
        m = re.match(_HOLDING, part)
        if not m:
            continue
        sym = m.group(1).upper()
        if sym in seen:
            continue
        seen.add(sym)
        out.append((sym, float(m.group(2)) if m.group(2) else None))
    return out[:HOLDINGS_MAX]


def unread_holdings(text: str) -> tuple[list[str], int]:
    """The entries `parse_holdings` skips, as typed, and how many readable ones fall past the 200 kept
    (S264 C06-016, S289 item 39: a skipped entry is named, as GOV.UK's and NN/g's error-message guidance asks)."""
    import re

    bad = [p.strip() for p in _holding_parts(text) if not re.match(_HOLDING, p)]
    return bad, max(0, len(_readable_symbols(text)) - HOLDINGS_MAX)


def _readable_symbols(text: str) -> list[str]:
    """Every distinct symbol that reads, before the 200 cap."""
    import re

    seen: list[str] = []
    for part in _holding_parts(text):
        m = re.match(_HOLDING, part)
        if m and m.group(1).upper() not in seen:
            seen.append(m.group(1).upper())
    return seen


def holdings_from_kite_csv(frame: pd.DataFrame) -> list[tuple[str, float | None]]:
    """Kite Console's holdings export: Instrument, Qty., Avg. cost, ..."""
    cols = {c.strip().lower().rstrip("."): c for c in frame.columns}
    sym_col = cols.get("instrument") or cols.get("symbol") or cols.get("tradingsymbol")
    if sym_col is None:
        raise ValueError("no Instrument or Symbol column")
    cost_col = cols.get("avg. cost") or cols.get("avg cost") or cols.get("average price")
    from src.loaders.nse_adjusted import SERIES_RANK

    out = []
    for _, r in frame.iterrows():
        sym = str(r[sym_col]).strip().upper()
        # Kite adds the series to some instruments (QUESS-BE); only that suffix goes. Eight NSE
        # symbols hold a hyphen of their own (BAJAJ-AUTO, NAM-INDIA), which the old split on the
        # first hyphen cut to another name (S264 C04-041).
        base, _, series = sym.rpartition("-")
        if base and series in SERIES_RANK:
            sym = base
        if not sym or sym == "NAN":
            continue
        cost = pd.to_numeric(r[cost_col], errors="coerce") if cost_col else np.nan
        out.append((sym, None if pd.isna(cost) else float(cost)))
    return out
