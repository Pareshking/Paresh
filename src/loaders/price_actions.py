"""One list of every action the price files take out, 1997 to date: `price_actions` (S342).

It decides nothing. It puts in one form what four places have decided already, so that each step of a price has a row that names it:

    nse_index_rebuild/pre2010/actions.csv     1997 to 2009, each with its source
    data/nse_prices/notes.json                corrections: actions NSE never listed, or listed wrong
    data/reference/known_demergers.csv        demergers NSE lists as a scheme
    NSE's own list, by the one rule           nse_adjusted.action_factors' verdict on each

COLUMNS below. `close_before` (P) and `close_ex` (C) are the closes as traded before and on the session; `formula` is how the factor follows from
them and the amount (D). It is worked out from the row, not assumed: payouts before 2010 were taken out by (P-D)/P, those since by C/(C+D). `taken_out` says whether the price was divided for it; a row that was not says why in `decision`. `file` is the file
whose step it is: "early" to the first session the long file has of that company, "long" after. An action of 2008 and 2009 that both
have is one row, the long file's, with the early file's source as `source_2`.

**`unnamed` is the test**: the product of a company's rows after a day must be its adjusted close over its close as traded that day, on every
day of the file. A step no row names is listed, never guessed. scripts/build_nse_long_prices.py --price-actions writes the table.
"""
from __future__ import annotations

import re
from typing import Any

import numpy as np
import pandas as pd

from src.loaders import nse_adjusted as na
from src.loaders.nse_prices import CORRECTION_MATCH, landed_in

COLUMNS = ["ticker", "ticker_then", "ex_date", "session", "kind", "terms", "amount", "close_before", "close_ex", "per_cent", "factor", "formula", "how",
           "source_1", "source_2", "taken_out", "decision", "finding", "file"]
STEP = 0.0015                 # a price step smaller than this is the rounding of a factor written to 4 places
NEAR = pd.Timedelta(days=7)   # one action, dated in two lists
TAKEN = {"applied": "the ratio in the terms; the price moved by it",
         "date swapped": "the ratio in the terms; the price moved by it on the date with day and month exchanged",
         "small, applied": "the ratio in the terms; too small for the price to confirm",
         "demerger": "the ex-date's own fall",
         "rights": "the theoretical price after the issue over the close before",
         "large dividend": "close / (close + payout)"}
NOT_TAKEN = {"no move": "the price did not move by it", "duplicate": "the same action is taken out already", "no price": "no session around the ex-date",
             "no terms": "the list gives no issue price", "not in the money": "issued at or above the last close"}
_KIND = (("demerger", r"demerger|scheme of arrangement|software business|cement business|automobile business|IT services"),
         ("dividend", r"dividend|\bdiv\b"), ("rights", r"rights"), ("consolidation", r"consolidat|capital reduc|debenture"),
         ("split", r"split|\bspl\b"), ("bonus", r"bonus"))
_RUPEES = re.compile(r"dividends?(?: of)?(?: [\d.,]+% ?[(,]?)? ?\(?Rs\.? ?(\d+(?:\.\d+)?)", re.I)
_FINDING = re.compile(r"\bF\d{2,3}\b")


PAID_OUT, PAID_LESS = "C/(C+D)", "(P-D)/P"
RATIO, RIGHTS, OWN_FALL, GIVEN = "the ratio in the terms", "(held x P + new x S)/((held + new) x P)", "C/P", "as given"
ROUNDED = 0.0002              # actions.csv writes a factor to 4 places


def formula_of(kind: str, factor: float, before: float, after: float, amount: float) -> str:
    """How `factor` follows from the row's own figures; "as given" when none of the ways does (another basis, two payouts, a source's own)."""
    if "demerger" in kind or "scheme" in kind:
        return OWN_FALL if abs(after / before - factor) <= ROUNDED else GIVEN
    if kind != "dividend":
        return RIGHTS if kind == "rights" else RATIO if set(kind.split("+")) <= {"split", "bonus", "consolidation"} else GIVEN
    ways = {PAID_LESS: abs((before - amount) / before - factor), PAID_OUT: abs(after / (after + amount) - factor)}
    ways = {k: v for k, v in ways.items() if v <= ROUNDED}
    return min(ways, key=ways.get) if ways else GIVEN


def kind_of(words: str) -> str:
    """Every kind the words name, joined by +; "other" when they name none."""
    hit = [k for k, pattern in _KIND if re.search(pattern, words, re.I)]
    return "+".join(sorted(hit)) or "other"


def _finding(*texts: object) -> str:
    return " ".join(sorted({f for t in texts if isinstance(t, str) for f in _FINDING.findall(t)}))


def early_rows(actions: pd.DataFrame, prices: pd.DataFrame, key: dict[str, str], repeats: dict[str, str] | None = None) -> pd.DataFrame:
    """actions.csv in COLUMNS. `prices`: company, date, close, factor of nse_early_full.parquet; `key`: ticker -> company;
    `repeats`: a ticker of then -> today's, where the long file holds the company under both (its `detail`).

    A demerger that stayed locked at its daily limit is taken out on each of those days (build_prices.locked_moves): those rows are
    read from the file's own factor, one a day."""
    by = {c: g.set_index("date").sort_index() for c, g in prices.groupby("company", observed=True)}
    out = []
    for r in actions.itertuples(index=False):
        company, own = key[r.ticker], by.get(key[r.ticker])
        words, note = str(r.action), r.note if isinstance(r.note, str) else ""
        paid = _RUPEES.search(words)
        row = dict(ticker=company, ticker_then=r.ticker, ex_date=r.date, session=r.date, kind=kind_of(words), terms=words, factor=float(r.factor),
                   amount=float(paid.group(1)) if paid else np.nan, how=f"as decided in actions.csv{': ' + note if note else ''}",
                   source_1=r.source, source_2="", taken_out=True, decision="taken out", finding=_finding(r.source, note), file="early", close_before=np.nan, close_ex=np.nan)
        out.append(row)
        if own is None:
            continue
        before, after = own[own.index < r.date], own[own.index >= r.date]
        if len(before):
            row["close_before"] = float(before["close"].iloc[-1])
        if len(after):
            row["close_ex"] = float(after["close"].iloc[0])
        if "demerger" in words.lower():
            step = after["factor"].shift(1) / after["factor"]
            named = {a.date for a in actions.itertuples(index=False) if key[a.ticker] == company}
            for day in step.index[(step - 1).abs() > na.STEP_TOL]:
                if day in named or (day - r.date).days > 60:
                    break
                out.append({**row, "session": day, "factor": float(step[day]), "amount": np.nan, "close_before": float(own["close"].shift(1)[day]), "close_ex": float(own["close"][day]),
                            "how": "still locked at its daily limit after the demerger: that day's own fall"})
    d = pd.DataFrame(out)
    d["session"] = d["session"].astype("datetime64[ns]")
    d["session"] = [_first_session(by.get(c), s) for c, s in zip(d["ticker"], d["session"], strict=True)]
    d["formula"] = [formula_of(*x) for x in zip(d["kind"], d["factor"], d["close_before"], d["close_ex"], d["amount"], strict=True)]
    return d.assign(ticker=[landed_in(repeats or {}, c) for c in d["ticker"]])


def _first_session(own: pd.DataFrame | None, day: pd.Timestamp) -> pd.Timestamp:
    if own is None or not (own.index >= day).any():
        return day
    return pd.Timestamp(own.index[own.index >= day][0])


def long_rows(detail: dict[str, Any], actions: pd.DataFrame, notes: dict[str, Any], demergers: pd.DataFrame, columns) -> pd.DataFrame:
    """The long file's verdicts and corrections in COLUMNS. `detail`: nse_prices.adjusted_close's; `actions`: NSE's, each under
    the ticker that traded that day; `columns`: the companies of the file."""
    raw, landed, grid = detail["raw"], detail["landed"], detail["factors"]
    keep = set(columns)
    a = actions.assign(date=pd.to_datetime(actions["ex_date"], errors="coerce").astype("datetime64[ns]")).dropna(subset=["date"])
    words: dict[tuple, str] = {}
    for (symbol, day), texts in a.groupby(["symbol", "date"])["purpose"]:
        words[symbol, day] = "; ".join(dict.fromkeys(str(t) for t in texts if isinstance(t, str)))
    paid = {(r.symbol, r.date): r.amount for r in na._dividends(actions).itertuples(index=False)}
    known = {(r.symbol, r.ex_date): (r.ratio, r.source) for r in demergers.itertuples(index=False)}
    index = pd.DatetimeIndex(raw.index).as_unit("ns")
    out = []

    def add(symbol, then, ex, day, kind, factor, **more) -> dict:
        own = raw[symbol].set_axis(index).dropna()
        before = own[own.index < day] if pd.notna(day) else own.iloc[:0]
        out.append({"ticker": symbol, "ticker_then": then, "ex_date": ex, "session": day, "kind": kind, "factor": factor, "amount": np.nan,
                    "close_before": float(before.iloc[-1]) if len(before) else np.nan,
                    "close_ex": float(own.get(day, np.nan)) if pd.notna(day) else np.nan, "formula": GIVEN, "source_2": "", "finding": "", "file": "long", **more})
        return out[-1]

    for v in detail["verdicts"].itertuples(index=False):
        symbol, ex = landed_in(landed, v.symbol), pd.Timestamp(v.date)
        if symbol not in keep:
            continue
        day = pd.Timestamp(v.session) if pd.notna(v.session) else pd.NaT
        took = v.verdict in TAKEN
        factor = float(v.move if v.verdict == "demerger" else v.bc_factor)
        ratio, source = known.get((v.symbol, ex), known.get((symbol, ex), ("", ""))) if v.verdict == "demerger" else ("", "")
        terms = words.get((v.symbol, ex), "") + (f" [{ratio}]" if isinstance(ratio, str) and ratio else "")
        row = add(symbol, v.symbol, ex, day, v.kind, factor, terms=terms, taken_out=took, how=TAKEN.get(v.verdict, ""), source_1="NSE's list of actions",
                  source_2=source, decision="taken out" if took else f"not taken out: {NOT_TAKEN.get(v.verdict, v.verdict)}", finding=_finding(source))
        if v.kind == "dividend":
            row["amount"] = paid.get((v.symbol, ex), np.nan)
        row["formula"] = formula_of(str(v.kind), factor, row["close_before"], row["close_ex"], row["amount"]) if took else ""
        if v.verdict == "demerger" and pd.notna(v.until):
            own = raw[symbol].set_axis(index).dropna()
            for when in own.index[(own.index > day) & (own.index <= pd.Timestamp(v.until))]:
                add(symbol, v.symbol, ex, when, v.kind, float(own[when] / own[own.index < when].iloc[-1]), terms=terms, taken_out=True, formula=OWN_FALL, source_1="NSE's list of actions",
                    source_2=source, how="still at its daily limit after the demerger: that day's own move", decision="taken out", finding=_finding(source))
    table = pd.DataFrame(out)
    # A correction that disagreed with what the list gave took its place (nse_prices.uncovered): the grid holds 1 there.
    at = {d: i for i, d in enumerate(index)}
    values = {c: grid[c].to_numpy(dtype=float) for c in set(table["ticker"]) if c in grid.columns}
    gone = [bool(t) and s in values and pd.notna(d) and values[s][at[d]] == 1.0 and abs(f - 1) > 1e-9
            for s, d, t, f in zip(table["ticker"], table["session"], table["taken_out"], table["factor"], strict=True)]
    table.loc[gone, ["taken_out", "decision"]] = [False, "not taken out: a correction in notes.json stands in its place"]
    used = {(c["symbol"], c["before"]) for c in detail["corrections"]}
    out = []
    for c in notes.get("corrections") or []:
        day, then = pd.Timestamp(c["before"]), c["symbol"]
        symbol = landed_in({**{o: n["new_symbol"] if isinstance(n, dict) else n for o, n in (notes.get("renames") or {}).items()}, **landed}, then)
        if symbol not in keep:
            continue
        if (symbol, c["before"]) in used:
            add(symbol, then, day, day, kind_of(c["evidence"]), float(c["factor"]), terms="", taken_out=True, how="the correction's own factor",
                source_1=c["evidence"], decision="taken out", finding=_finding(c["evidence"]))
        else:                  # NSE's list has it by now: its evidence is that row's second source
            same = table[(table["ticker"] == symbol) & table["taken_out"] & ((table["session"] - day).abs() <= pd.Timedelta(days=3))]
            table.loc[same.index, "source_2"] = c["evidence"]
    return pd.concat([table, pd.DataFrame(out)], ignore_index=True)


def merge(early: pd.DataFrame, long: pd.DataFrame, first_long: dict[str, pd.Timestamp]) -> pd.DataFrame:
    """One row an action. `first_long`: the first session the long file has of each company.

    To that session an early price is scaled by the early file's actions; every later one is the long file's own."""
    drop, long = [], long.copy()
    start = early["ticker"].map(first_long)
    for i in early.index[start.notna() & (early["session"] > start)]:
        r = early.loc[i]
        near = long[(long["ticker"] == r["ticker"]) & long["taken_out"] & ((long["session"] - r["session"]).abs() <= NEAR)]
        near = near[(np.log(near["factor"] / r["factor"]).abs() < CORRECTION_MATCH)] if len(near) != 1 else near
        if len(near):
            drop.append(i)
            j = near.index[0]
            long.at[j, "source_2"] = "; ".join(x for x in (long.at[j, "source_2"], r["source_1"]) if x)
            long.at[j, "finding"] = _finding(long.at[j, "finding"], r["finding"])
        else:                  # the ratio of the two files says whether it was also in the long one, under another date
            early.loc[i, ["taken_out", "decision"]] = [False, "not taken out here: the long file holds this day"]
    out = pd.concat([early.drop(index=drop), long], ignore_index=True)
    out["per_cent"] = (100 * out["amount"] / out["close_before"]).round(3)
    return out.sort_values(["ticker", "session", "file"], kind="stable", ignore_index=True).reindex(columns=COLUMNS)


def unnamed(table: pd.DataFrame, adjusted: pd.DataFrame, traded: pd.DataFrame, repeats: dict[str, str] | None = None) -> pd.DataFrame:
    """The steps of the file no row of `table` gives: company, session, the file's step there and the rows' product. Empty when all are named.

    `adjusted` over `traded` (the closes as printed, 0 where there is none) is the file's own factor on each day."""
    took = {c: g for c, g in table[table["taken_out"]].groupby("ticker")}
    out = []
    for c in adjusted.columns:
        own = pd.DataFrame({"a": adjusted[c], "t": traded[c]}).dropna()
        if own.empty:
            continue
        f = (own["a"] / own["t"]).to_numpy(dtype=float)
        days = own.index.to_numpy()
        g = took.get((repeats or {}).get(c, c))
        want = np.ones(len(days))
        if g is not None:
            for day, factor in zip(g["session"].to_numpy(), g["factor"], strict=True):
                want[days < day] *= factor
        off = f / want                                # one number throughout when every step has its row
        step = off[:-1] / off[1:]
        for i in np.nonzero(np.abs(step - 1) > STEP)[0]:
            out.append((c, pd.Timestamp(days[i + 1]), f[i] / f[i + 1], want[i] / want[i + 1], f[i] / f[i + 1] / (want[i] / want[i + 1])))
        if abs(off[-1] - 1) > STEP:                   # the newest day must be the price as traded
            out.append((c, pd.Timestamp(days[-1]), f[-1], want[-1], off[-1]))
    return pd.DataFrame(out, columns=["ticker", "session", "step_in_the_file", "step_in_the_rows", "left_over"])
