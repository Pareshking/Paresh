"""What a page says of one share, for many shares at once: how far it stands from its high and since when, how it moves and trades on a usual
day, what it earned. The Screener and the stock page read these, so the two print the same figure.

`px`: the site's closes, one column a share, to the day of the page; `rupees`: ₹ crore traded, close times shares traded.
"""
from __future__ import annotations

import re
from functools import lru_cache

import numpy as np
import pandas as pd

from src.core.config import CRORE
from src.core.logger import logger
from src.engine import metrics
from src.loaders import share_counts
from src.newlook.lib import price_to_profit, profits
from src.newlook.lib.book_figures import iso, to_show

NEAR = .001                 # a new high or low: a close within this part of the highest or lowest of a year
LATELY = 20                 # sessions in which a new high or low is news; also those of "traded a day"
TELL = 25                   # from this part of the year's profit, in %, other income is said beside it, and what it was (S363)
ENOUGH = 100                # changes a share needs before an ordinary day is said of it
HARDLY = 100                # ₹ crore of sales in a year: below it, what is kept of them says nothing
SIGNS = "".join(chr(i) for i in range(35, 127) if chr(i) != "\\")      # heights of a small line, lowest to highest
SIZES = (("N50", "Nifty 50"), ("NN50", "Next 50"), ("MID150", "Midcap 150"), ("SMALL250", "Smallcap 250"), ("MICRO250", "Microcap 250"))
OUTSIDE = "Outside the 750"
PLAIN = {price_to_profit.OUTSIDE: "outside owners hold a part of it, and its results do not say who gets the other income",
         price_to_profit.WHOSE_ONCE: "outside owners hold a part of it, and its results do not say who bore its one-offs",
         price_to_profit.ODD_TAX: "an odd tax or a one-off, and its results do not say which", price_to_profit.MANY: "many new shares came within the year",
         "hardly any profit is left": "hardly any profit is left", "hardly any profit or loss": "hardly any profit is left"}


def worth_on(day: pd.Timestamp) -> dict[str, str] | None:
    """{share: the day its company's value is of}, of those that are not of `day` itself, "" for the newest of all; None when the night's file of values is not
    here: the values are then those of the last list, of no day we could name."""
    from src.newlook.lib import version
    try:
        on = pd.read_csv(version.held("nse_market_caps.csv"), usecols=["Symbol", "AsOf"], dtype=str).dropna().drop_duplicates("Symbol").set_index("Symbol")["AsOf"].str[:10]
        newest = on.max() if len(on) else None
    except (OSError, ValueError) as exc:
        newest = None
        logger.warning("New look: nse_market_caps.csv could not be read (%s): the companies' values are those of the last list.", type(exc).__name__)
    if newest is None:
        return None
    return {**on[on < iso(day)].to_dict(), **({"": newest} if newest < iso(day) else {})}


def num(v, digits: int = 1) -> float | int | None:
    """A figure as the pages write it: rounded, a whole number without its nought, None for what is missing."""
    if v is None or pd.isna(v) or not np.isfinite(float(v)):
        return None
    v = to_show(v, digits) if digits >= 4 else round(float(v), digits) + 0.0
    return int(v) if v == int(v) else v


def shown(v, digits: int = 1) -> float | int | None:
    """num() for a figure the page also shows with fewer decimals, as 150 for 150.46: a hair off the border of that rounding (book_figures.to_show)."""
    v = to_show(None if v is None else float(v), digits)
    return None if v is None else int(v) if v == int(v) else v


# ── prices ────────────────────────────────────────────────────────────────────

def size_of(indices: str) -> str:
    """The exchange's own size index a share stands in."""
    have = set(re.split(r"[^A-Z0-9]+", str(indices)))
    return next((name for tag, name in SIZES if tag in have), OUTSIDE)


def new_ones(px: pd.DataFrame, sessions: int = LATELY) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(days of new one-year highs, of new one-year lows) in the last `sessions`, True or False: the test of the site's own table of them."""
    from src.engine.breadth import YEAR_WINDOW, _rolling_extremes, extremes_warmup
    high, low = _rolling_extremes(px, YEAR_WINDOW, extremes_warmup(YEAR_WINDOW), tail=sessions)
    p = px.tail(sessions)
    return p >= high.tail(sessions) - p * NEAR, p <= low.tail(sessions) + p * NEAR


def last_day(flags: pd.DataFrame) -> dict[str, str | None]:
    """The last day each column is True."""
    on = flags.to_numpy(dtype=bool)
    if not len(on):
        return dict.fromkeys(flags.columns)
    last = len(on) - 1 - on[::-1].argmax(axis=0)
    return {s: iso(flags.index[i]) if any_ else None for s, i, any_ in zip(flags.columns, last, on.any(axis=0))}


def since_first(p: pd.Series) -> str:
    """Of a share too young for a one-year high: "h" and "l" when it stood at its highest or lowest since its first price in the last twenty sessions."""
    p = p.dropna()
    late = p.index[-LATELY:]
    return ("h" if (metrics.drawdown(p) >= -NEAR)[late].any() else "") + ("l" if (p <= p.cummin() * (1 + NEAR))[late].any() else "")


def ordinary_day(px: pd.DataFrame) -> pd.Series:
    """The middle size of a day's move over the last 250 sessions, in %; a day without a close is no day on which the price stood still."""
    px = px.tail(253)
    move = px.ffill(limit=2).pct_change(fill_method=None).where(px.notna()).tail(250).abs()
    return (move.median() * 100).where(move.notna().sum() >= ENOUGH)


def rupees_traded(px: pd.DataFrame, volume: pd.DataFrame | None) -> pd.DataFrame:
    """₹ crore of each share that changed hands, day by day; no column where the site has no volume."""
    if volume is None:
        return pd.DataFrame(index=px.index)
    have = [s for s in px.columns if s in volume.columns]
    days = px.index.intersection(volume.index[volume.notna().any(axis=1)])          # a session is one for the market: a halted share asked for alone has none of its own
    return volume[have].reindex(days) * px.loc[days, have] / CRORE


def usual_day(rupees: pd.DataFrame, sessions: int = LATELY) -> pd.Series:
    """₹ crore on a usual day: the middle of the last twenty sessions (book_figures.traded_a_day, for all shares)."""
    r = rupees.tail(sessions)
    return r.median().where(r.notna().sum() >= sessions // 2)


def quietest(rupees: pd.DataFrame, day: pd.Timestamp) -> dict[str, tuple[float, bool]]:
    """{share: (₹ crore on the middle day of its quietest twenty sessions in a row within the last twelve months, whether it is younger than that)}.
    A session without a trade counts as nought."""
    year = rupees[day - pd.DateOffset(years=1) + pd.Timedelta(days=1):]
    if year.empty:
        return {}
    traded = rupees.notna().to_numpy()
    first = rupees.index[traded.argmax(axis=0)]
    began = year.index.to_numpy()[:, None] >= first.to_numpy()[None, :]           # nothing is counted of the days before its first
    low = year.fillna(0).where(began).rolling(LATELY).median().min()
    return {s: (float(v), bool(f > year.index[0] + pd.Timedelta(days=5))) for s, v, f, any_ in zip(year.columns, low, first, traded.any(axis=0)) if any_ and v == v}


def small_line(px: pd.DataFrame, every: int = 4) -> tuple[dict[str, tuple[str, float]], list[str]]:
    """({share: (its year as a row of signs, one for every fourth session, its highest close always among them; the lowest in % of the highest)},
    [first day, last day])."""
    at = sorted(set(range(len(px) - 1, -1, -every)))
    filled, out = px.ffill(limit=5).to_numpy(float), {}
    for i, s in enumerate(px.columns):
        c = filled[:, i]
        if not np.isfinite(c).any():
            continue
        hi, lo = float(np.nanmax(c)), float(np.nanmin(c))
        v, top = c[at].copy(), int(np.nanargmax(c))
        v[min(range(len(at)), key=lambda j, top=top: abs(at[j] - top))] = hi
        wide = hi - lo or 1.0
        out[s] = "".join(" " if not np.isfinite(x) else SIGNS[int(round((x - lo) / wide * (len(SIGNS) - 1)))] for x in v), num(lo / hi * 100)
    return out, [iso(px.index[at[0]]), iso(px.index[at[-1]])]


# ── what it earned ────────────────────────────────────────────────────────────

def _grew(now, was) -> float | None:
    return None if any(v is None or v != v for v in (now, was)) or now <= 0 or was <= 0 else (now / was - 1) * 100


def earned(symbols: list[str], q: pd.DataFrame, end: pd.Timestamp, inputs: price_to_profit.Inputs, finance: set[str]) -> dict[str, dict]:
    """{share: what its results say}: growth of sales, of profit without other income and of profit a share, the quarter to `end` on the same one a year
    before, and why there is none; what it kept of its sales; its price in times of a year's profit, by the site's one count; in how many of the last
    eight quarters it earned more than a year before; how much of the year's profit is other income."""
    q = q[q["symbol"].isin(symbols)].copy()
    q = price_to_profit.with_parts(q, inputs)
    q["net"] = q["f_net"].fillna(q["net_profit"]) if "f_net" in q else q["net_profit"]
    q["lender"] = profits.as_reported(q)
    if end is None:                 # no quarter is known: the file of results is not here (profits.read says so in the log)
        end = was = pd.NaT
        ends = []
    else:
        was = profits.year_before(end)
        ends = [end - pd.offsets.QuarterEnd(k) for k in range(12)][::-1]
    q = q.drop_duplicates(["symbol", "quarter_end"], keep="last")
    by: dict[str, dict] = {}            # plain rows: a table for each of 1,200 companies, asked cell by cell, took most of the Screener's time
    for r in q.itertuples(index=False):
        by.setdefault(r.symbol, {})[r.quarter_end] = r
    lines, asked = q.groupby("symbol").indices, q[["quarter_end", *(c for c in q if c in LINES)]].set_index("quarter_end")
    times = price_to_profit.table(symbols, inputs).to_dict("index")
    apart = price_to_profit.growth_a_share(symbols, inputs)
    out = {}
    for s in symbols:
        g, t = by.get(s, {}), times[s]
        newest = next(reversed(g.values()), None)
        at = lambda c, d, g=g: float(v) if (r := g.get(d)) is not None and (v := getattr(r, c)) is not None and v == v else None  # noqa: E731
        way = lambda a, b, at=at: "core" if at("told", a) and at("told", b) else "ours"  # noqa: E731 - two quarters by one way of counting
        n1, n0, e1, e0 = (at(c, d) for c in ("net_profit", "eps") for d in (end, was))
        (x1, x0), exact = (at(way(end, was), d) for d in (end, was)), bool(at("exact", end) and at("exact", was))
        small = x0 is not None and 0 <= x0 < profits.SMALL and not exact         # whole crores give no per cent of it (S364); nought is no loss
        lender = bool(newest.lender) if newest is not None else False
        growth = None if small else _grew(x1, x0)
        b = {"lender": lender, "sales": shown(_grew(at("sales", end), at("sales", was))), "profit": shown(growth), "exact": {"sales": _grew(at("sales", end), at("sales", was)), "profit": growth},
             "grp": newest is not None and str(newest.basis).lower().startswith("consol"),
             "profit_why": None if growth is not None else "not here yet" if not ends else "no result yet" if x1 is None else "no result a year ago" if x0 is None else "loss now" if x1 <= 0 else "loss a year ago" if x0 < 0 else "too small"}
        # the profit as filed, where it tells the other way round
        b["np1"] = b["np0"] = None
        if None not in (n1, n0, x1, x0) and not lender and ((growth > 0) != (n1 > n0) if growth is not None else (x1 <= 0 < n1) or (x0 < 0 < n0)):
            b["np1"], b["np0"] = shown(n1), shown(n0)
        b |= _a_share(growth, *(at("net", d) for d in (end, was)), e1, e0, x1, x0, apart.get(s), t, inputs, s, was, end, small)
        if b["share"] is not None and not lender:
            two = (e0, e1) if isinstance(t["lender"], str) else _of_the_business(s, [g[d] for d in sorted(g)], t, inputs, was, end)       # an insurer's or a holding company's stands as filed
            b["share"], b["share_why"] = (shown((two[1] / two[0] - 1) * 100), None) if two and min(two) > 0 else (None, None if not two else "loss now" if two[1] <= 0 else "loss a year ago")
            if b["bore"] and two:
                b["bore"][2:] = [round(two[1], 4), round(two[0], 4)]
        b |= _kept_of_sales(g, ends, s in finance)
        v = [tuple(at(way(ends[i], ends[i - 4]), ends[j]) for j in (i, i - 4)) for i in range(4, len(ends))]
        b["q8"] = None if not v or any(x is None for pair in v for x in pair) else sum(x > 0 and x > y for x, y in v)
        b |= _in_times(t) | {"tq": t["quarter"] if isinstance(t["quarter"], str) else None}         # the newest quarter a year's profit is counted to
        b["other_was"] = None
        if (b["other"] or 0) >= TELL:
            whole = asked.iloc[lines[s]]
            b["other_was"] = ODD if not lender and odd_taxes(whole, ends[-4:]) else KIND.get(what_it_was(whole, ends[-4:]))
        four = [at("net_profit", d) for d in ends[-4:]]
        b["one_quarter"] = bool(four and None not in four and sum(four) > 0 and max(four) > .5 * sum(four))
        out[s] = b
    return out


KIND = {"once": "mostly a one-time gain", "gone": "mostly from a business sold or split off", "paper": "mostly a gain on paper: what it holds rose in price",
        "invest": "mostly interest and investments"}


LINES = ("tax_pct", "told", "w_rate", "f_net", "f_once", "f_gone", "f_other", "f_interest", "f_dividend", "f_paper")       # what odd_taxes and what_it_was read
ODD = "part of it an unusual tax, for which 25 of 100 is counted"


def odd_taxes(g: pd.DataFrame, ends: list[pd.Timestamp]) -> int:
    """In how many of the quarters `ends` the tax was under 0 or over 60 of 100: the one profit rule counts the usual 25 for them, so what it leaves out
    of the profit is then not other income alone (Patanjali, Ambuja Cements)."""
    z = g.reindex(ends)
    rate = z["tax_pct"] / 100
    if "w_rate" in z:
        rate = z["w_rate"].where(z["told"].eq(True) & z["w_rate"].notna(), rate)
    return int((rate.notna() & ~rate.between(*profits.SOUND)).sum())


@lru_cache(maxsize=64)
def _flow(end: pd.Timestamp) -> list[pd.Timestamp]:
    """The quarters a cash flow printed for `end` tells of: the year's four in March, the half year's two in September."""
    return [end - pd.offsets.QuarterEnd(k) for k in range(4 if end.month == 3 else 2)]


def what_it_was(g: pd.DataFrame, ends: list[pd.Timestamp]) -> str | None:
    """What most of the other income of the four quarters `ends` was, a key of KIND; None where the filings do not tell. A one-off and a business sold
    stand on their own lines. Of the rest the cash flow of each half year and year says what was interest, dividends and a gain in price; the quarters
    take the parts of the span they lie in. Where those add to more than the line itself they are a broker's or a lender's own business, and say nothing."""
    f = g[g["told"]] if "f_net" in g else g.iloc[:0]
    if not set(ends) <= set(f.index):
        return None
    parts = ("once", "gone", "other", "interest", "dividend", "paper")
    held = {d: dict(zip(parts, r)) for d, r in zip(f.index, f[[f"f_{k}" for k in parts]].to_numpy("float64").tolist())}
    of = lambda k, days: sum(v for d in days if (v := held[d][k]) == v)  # noqa: E731
    sums = {k: of(k, ends) for k in ("once", "gone", "other")}
    all_, paper, earned_ = sum(v for v in sums.values() if v > 0), 0.0, 0.0
    if all_ <= 0:
        return None
    done: set[pd.Timestamp] = set()
    for end in sorted((d for d in held if d.month in (3, 9)), reverse=True):        # from the newest back, no quarter twice
        span = _flow(end)
        here = [d for d in span if d in ends and d not in done]
        if not here or any(d not in held for d in span) or all(held[end][k] != held[end][k] for k in parts[3:]):
            continue
        line, interest, dividend, gain = of("other", span), *(of(k, [end]) for k in parts[3:])
        if line <= 0 or interest + dividend + max(gain, 0) > 1.2 * line:
            continue
        mine = of("other", here) / line
        paper, earned_, done = paper + max(gain, 0) * mine, earned_ + (interest + dividend) * mine, done | set(here)
    for k in ("once", "gone"):
        if sums[k] >= .5 * all_:
            return k
    return "paper" if paper >= .5 * all_ else "invest" if paper + earned_ >= .5 * all_ else None


def _of_the_business(s: str, rows: list, t: dict, inputs: price_to_profit.Inputs, was, end) -> tuple[float, float] | None:
    """What the business earned for one share in the quarter to `was` and in the one to `end`, by the count the stock page draws."""
    last = t["last"] if isinstance(t["last"], dict) else {}
    rows = rows[-price_to_profit.LAST:]
    pairs = price_to_profit.each_quarters_share(s, rows, inputs, last.get("factor", 1.0), price_to_profit.UNREAD in f"{t['why_filed']}")
    return price_to_profit.growth_of(dict(zip([r.quarter_end for r in rows], pairs, strict=True)), end, was)


def _a_share(growth, n1, n0, e1, e0, x1, x0, apart, t, inputs, s, was, end, small: bool = False) -> dict:
    """The same growth for each share, without other income: lower than the profit's where new shares were issued. `small`: the profit has no per cent, so
    a share has none; how many more shares there are is told all the same."""
    out = {"share": None, "share_why": None, "bore": None, "more": None}
    if growth is None and apart is None and not small or e1 is None or e0 is None:
        return out
    if e1 <= 0 or e0 <= 0:
        return out | {"share_why": "loss now" if e1 <= 0 else "loss a year ago" if e0 < 0 else None}
    listed = inputs.listed.get(s)
    # how many more shares, by the numbers held (S389); of a company listed since, the number before was of another make
    held = None if listed is not None and listed > was else share_counts.more(getattr(inputs, "counts", {}).get(s), end, was, inputs.steps.get(s, ()))
    if apart is not None:
        out["share"], out["more"], last = shown(apart), held, t["last"]
        if n1 is not None and n1 <= 0 and isinstance(last, dict):       # the group lost, a share earned: outside owners bore the loss
            out["bore"] = [shown(n1), round(last["filed"], 4), round(last["without"], 4), round(last["without"] / (1 + apart / 100), 4)]
        return out
    if not n1 or not n0 or n1 <= 0 or n0 <= 0:
        return out
    count = (n1 / e1) / (n0 / e0)               # how many shares the profit is divided by, on a year ago
    if count < .7 or (listed is not None and listed > was and abs(count - 1) > .3):
        return out | {"share_why": "not comparable"}
    # no numbers held: only where no outside owner holds a part, or his part would be counted as shares
    alone = abs((n1 / e1) / inputs.shares_now.get(s, np.nan) - 1) < .03
    return out | {"share": None if small else shown(((x1 / x0) / count - 1) * 100), "more": held if held is not None else (count - 1) * 100 if alone else None}


def _kept_of_sales(g: dict, ends: list, finance: bool) -> dict:
    """`g`: {end of a quarter: its row}. What is left as profit of ₹100 sold, over four quarters and the four before, other income counted; not said of finance. `kbx`: the year before
    without a one-time gain, where one quarter made over half of its profit and other income stood far above its usual level."""
    out = {"keeps": None, "keeps_before": None, "kbx": None, "tiny": None}
    if not g or finance:
        return out

    def four(ends_) -> dict[str, np.ndarray] | None:
        rows = [g.get(d) for d in ends_]
        if None in rows:
            return None
        z = {c: np.array([getattr(r, c) for r in rows], dtype=float) for c in ("net_profit", "sales", "other_income")}
        return None if np.isnan(z["net_profit"]).any() or np.isnan(z["sales"]).any() or not z["sales"].sum() > 0 else z
    now, then = four(ends[-4:]), four(ends[-8:-4])
    if now is not None:
        out["keeps"], out["tiny"] = num(now["net_profit"].sum() / now["sales"].sum() * 100), bool(now["sales"].sum() < HARDLY) or None
    if then is not None:
        year, sold, other = then["net_profit"].sum(), then["sales"].sum(), then["other_income"]
        out["keeps_before"] = num(year / sold * 100)
        if not np.isnan(other).any() and year > 0:
            gain = float(other.max() - np.median(other))
            if then["net_profit"].max() > .5 * year and gain > .25 * year:
                out["kbx"] = num((year - gain) / sold * 100)
    return out


def _in_times(t: dict) -> dict:
    """The site's one count of price to profit in the page's words."""
    text = lambda c: t[c] if isinstance(t[c], str) else None  # noqa: E731 - pandas gives a missing word as NaN
    filed, without, owner = text("why_filed"), text("why_without") or "", text("lender")
    known = filed is None or filed == "loss"
    unclear = PLAIN.get(without.removeprefix("not clear: "), without.removeprefix("not clear: ")) if without.startswith("not clear") and known else None
    kind = {"a lender": "lender"}.get(owner, "invests") if owner else None
    a, b = t["profit_a_share"], t["business_a_share"]
    other = round((1 - b / a) * 100) if a is not None and b is not None and a == a and b == b and a > 0 and unclear is None and kind is None and (filed is None) else None
    return {"times": shown(t["filed"]), "timesx": shown(t["without"]) if kind is None else None, "times_kind": kind, "times_wo": unclear,
            "times_why": None if filed is None else "not clear: " + PLAIN.get(filed[11:], filed[11:]) if str(filed).startswith("not clear") else filed,
            "loss_without_other": without == "loss without other income", "other": other}


def flags(b: dict, *, place_from: int | None = None, listed: str | None = None, split_off: float | None = None, delivery: bool = False, full: bool = True) -> list[str]:
    """Why one of a share's figures is to be read with care, in the words the pages' scripts know."""
    out = []
    if full:
        if b["one_quarter"] and b["times"] is not None:
            out.append("one quarter made over half of the year's profit")
        if b["more"] is not None and b["more"] > 10:
            out.append(f"{b['more']:.0f}% more shares in a year")
        if b["other"] is not None and b["other"] > 50:
            out.append(f"{b['other']}% of the year's profit is other income")
        if b["times_why"] == "loss":
            out.append("a loss over the last four quarters")
        if b["times_why"] in ("fewer than four quarters", "a quarter is missing", "the last results are missing", "no results in our file"):
            out.append("fewer than four quarters filed")
        if b["loss_without_other"]:
            out.append("without other income it made a loss")
        if b["times_wo"]:
            out.append("without other income its times of profit are not clear")
        if str(b["times_why"]).startswith("not clear"):
            out.append("its times of profit are not clear")
        if split_off is not None:
            out.append(("small " if split_off >= price_to_profit.SPLIT else "") + "part split off within the year")
    if place_from is not None and place_from < 5:
        out.append(f"place from {place_from} of 5 periods")
    if delivery:
        out.append("every trade must be delivered")
    if listed:
        out.append(listed)
    return out
