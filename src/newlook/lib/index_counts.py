"""Counts on NSE's daily index files: a price in times of profit against an index's own days, styles against the market, waits, falls, years.

`close`, `pe`, `pb`, `dy` are frames with one column per index and one row per trading day (src/ui/indices_data.py), already cut at the page's
day. Nothing here reads a file. Prices only, without dividends, unless a name says otherwise.
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

from src.engine.metrics import drawdown
from src.newlook.lib.book_figures import iso, number, to_show
from src.newlook.lib.packed import SIGNS

GROUPS_WHOLE = pd.Timestamp("2021-04-01")       # from here NSE counts the profits of whole groups; before, of the parent companies alone
BOOK_NEW = pd.Timestamp("2024-09-23")           # the last change in how NSE counts price to book
THREE_YEARS, TWO_YEARS = 740, 490               # days of trading a usual range needs
STEP, STEP_BOOK, JUMP = .10, .03, .25           # a profit that moves this much in a day; what moves with it when companies changed; a jump by a quarter


# ── names and lines ───────────────────────────────────────────────────────────

def plain_name(n: str) -> str:
    """NSE's name of an index as a reader would write it: 'NIFTY500 Value 50' -> 'Nifty 500 Value 50', 'Nifty IT' -> 'IT'."""
    if re.fullmatch(r"nifty\d*(_[a-z0-9]+)+", n):          # the site's own key, where the list of names is not here
        n = " ".join(w.upper() if w in ("it", "psu", "nbfc", "fmcg") else w.capitalize() for w in n.removesuffix("_index").split("_"))
    n = n.replace("NIFTY", "Nifty").replace("Nifty India Corporate Group Index - ", "").replace("Low-Volatility", "Low Volatility").replace(" & ", " and ")
    n = re.sub(r"\bEMERGE\b", "Emerge", n).replace("Equal-Cap Weighted", "Equal Parts")
    for a in ("50", "100", "200", "500", "1000"):
        n = re.sub(rf"^Nifty{a}(?=\s)", f"Nifty {a}", n)
    n = n.replace("Midcap150", "Midcap 150").replace("Smallcap250", "Smallcap 250").replace("MidSmallcap400", "MidSmallcap 400").replace("Nifty Healthcare Index", "Nifty Healthcare")
    return n if re.match(r"^Nifty (\d+|Total Market)( |$)", n) else re.sub(r"^Nifty ", "", n)


def line(values) -> list:
    """[lowest, highest, two signs a value, the last value itself]; two blanks where there is none: a line of a picture as text (line() in the page).
    The last one stands beside the picture in figures, so it is kept whole: two signs made \u22126.9 of it where the table said \u22127.0 (S415)."""
    v = np.asarray(values, dtype=float)
    if not np.isfinite(v).any():
        return [0, 0, "  " * len(v), None]
    lo, hi = float(np.nanmin(v)), float(np.nanmax(v))
    k = (hi - lo) or 1
    out = []
    for x in v:
        n = -1 if not np.isfinite(x) else int(round((x - lo) / k * 8099))
        out.append("  " if n < 0 else SIGNS[n // 90] + SIGNS[n % 90])
    return [round(lo, 4), round(hi, 4), "".join(out), round(float(v[-1]), 6) if np.isfinite(v[-1]) else None]


def past_year(s: pd.Series, day: pd.Timestamp) -> pd.Series:
    """The closes of the year to `day`, from the last one on or before the same date a year back: the day the year's change is counted from, as for the shares
    (calendar_momentum.year_window_start). Without it a change of −11.8% stood beside −11.5% from the one-year high (1 January 2027, S415)."""
    return s[s.index[max(int(s.index.searchsorted(day - pd.DateOffset(years=1), side="right")) - 1, 0)]:day] if len(s) else s


def change(s: pd.Series, start: pd.Timestamp, end: pd.Timestamp) -> float | None:
    """Percent from the close of `start` to the close of `end`; None without either. On a special session (Sunday 8 November 2026) not every index has a
    close: then its last one of the week before stands for `start`."""
    before, b = s[start - pd.Timedelta(days=7):start].dropna(), s.get(end)
    return None if before.empty or b is None or b != b or not before.iloc[-1] else float((b / before.iloc[-1] - 1) * 100)


def a_year(s: pd.Series, start: pd.Timestamp | None, end: pd.Timestamp, years: int) -> float | None:
    """Percent a year from the close of `start` to the close of `end`, `years` years on; None for an index that was not public on `start` (S369, I1)."""
    grown = None if start is None or s.empty or s.index[0] > start else change(s, start, end)
    return None if grown is None else ((1 + grown / 100) ** (1 / years) - 1) * 100


# ── the list ──────────────────────────────────────────────────────────────────

KINDS = {"Broad market": "Size", "Strategy": "Style", "Theme": "Theme", "Sector": "Sector"}


def every(close: pd.DataFrame, pe: pd.DataFrame, pb: pd.DataFrame, dy: pd.DataFrame, names: dict, groups: dict, base: dict[int, pd.Timestamp], day: pd.Timestamp) -> list[list]:
    """key, name, kind, first day, price to profit, to book, yield, from its high of a year, 1, 3, 6, 12 months, the day of that high."""
    out = []
    for k in close.columns:
        s = close[k].dropna()
        if groups.get(k) not in KINDS or s.empty:
            continue
        first, year = s.index[0], past_year(s, day)
        moved = [number(change(s, d, day), 6) if d is not None and d >= first else None for d in base.values()]
        high = change(year, year.idxmax(), day) if first <= base[12] and len(year) else None
        out.append([k, plain_name(names.get(k, k)), KINDS[groups[k]], iso(first), *(to_show(f[k].get(day)) if k in f else None for f in (pe, pb, dy)), number(high, 6), *moved,
                    iso(year.idxmax()) if high is not None else None])
    return out


def usual(pe: pd.Series, year_ago: pd.Timestamp) -> list | None:
    """8 of 10 days since the change of April 2021, the middle day, the first day, the highest and lowest with their days, a year ago."""
    p = pe[GROUPS_WHOLE:].dropna()
    if len(p) < THREE_YEARS:
        return None
    return [number(p.quantile(.1), 4), number(p.quantile(.9), 4), number(p.median(), 4), iso(p.index[0]), number(p.max()), iso(p.idxmax()), number(p.min()), iso(p.idxmin()), number(pe.get(year_ago))]


def usual_book(pb: pd.Series) -> list | None:
    b = pb[BOOK_NEW:].dropna()
    return None if len(b) < TWO_YEARS else [number(b.quantile(.1), 6), number(b.quantile(.9), 6)]


def _day_moves(s: pd.Series) -> pd.Series:
    """The change from one figure to the next, as a logarithm, where no more than a month lies between."""
    x = np.log(s[s > 0].dropna()).diff()
    return x[x.index.to_series().diff().dt.days <= 31]


def marks(close: pd.Series, pe: pd.Series, pb: pd.Series, dy: pd.Series, since: pd.Timestamp | None) -> list | None:
    """[the last day its companies changed since `since`, how often its profit jumped by a quarter in a day since April 2021]. The profit is the
    level over its price to profit; companies changed when book value or dividends moved with it."""
    j = _day_moves(close[GROUPS_WHOLE:] / pe[GROUPS_WHOLE:])
    book, paid = (np.exp(_day_moves(x)) - 1 for x in (close / pb, close * dy))
    big = j[(j.index > since) & (j.abs() > STEP)] if since is not None else j.iloc[:0]
    days = [d for d in big.index if max(abs(book.get(d, 0) or 0), abs(paid.get(d, 0) or 0)) >= STEP_BOOK]
    n = int(((np.exp(j) - 1).abs() >= JUMP).sum())
    return [iso(days[-1]) if days else None, n] if days or n else None


def gap(close: pd.Series, pe: pd.Series, enough: int = 250) -> list | None:
    """The longest run of days with a close and no price to profit, when it is as long as a year."""
    first = pe.first_valid_index()
    if pe[GROUPS_WHOLE:].notna().sum() == 0:
        return None
    days = close.dropna()[GROUPS_WHOLE:].index
    days = days[days >= first] if first is not None else days
    none = pe.reindex(days).isna()
    run = (none != none.shift()).cumsum()[none]
    if not len(run) or run.value_counts().max() < enough:
        return None
    w = run[run == run.value_counts().idxmax()].index
    return [iso(w[0]), iso(w[-1])]


def place(pe: pd.Series, day: pd.Timestamp, month: pd.Timestamp | None, three: pd.Timestamp | None) -> list:
    """How many of 100 days since April 2021 were cheaper than `day`, a month ago and three months ago; then days cheaper and dearer today."""
    p = pe[GROUPS_WHOLE:].dropna()
    at = lambda d: None if d is None or not np.isfinite(v := float(pe.get(d, np.nan))) else int((p < v).mean() * 100 + .5)  # noqa: E731
    t = float(pe.get(day, np.nan))
    return [at(day), at(month), at(three), int((p < t).sum()), int((p > t).sum())]


# ── styles ────────────────────────────────────────────────────────────────────

STYLES = {
    "Momentum": (("nifty500_momentum_50", "nifty_500"), ("nifty200_momentum_30", "nifty_200")),
    "Quality": (("nifty500_quality_50", "nifty_500"), ("nifty200_quality_30", "nifty_200")),
    "Value": (("nifty500_value_50", "nifty_500"), ("nifty200_value_30", "nifty_200")),
    "Low volatility": (("nifty500_low_volatility_50", "nifty_500"), ("nifty100_low_volatility_30", "nifty_100")),
}
OLDER = (("Momentum", "nifty200_momentum_30", "nifty_200"), ("Quality", "nifty200_quality_30", "nifty_200"), ("Value", "nifty500_value_50", "nifty_500"),
         ("Low volatility", "nifty100_low_volatility_30", "nifty_100"), ("Alpha", "nifty100_alpha_30", "nifty_100"), ("Equal weight", "nifty50_equal_weight", "nifty_50"))


def style(close: pd.DataFrame, names: dict, market: str, days: pd.DatetimeIndex, spans: list[pd.Timestamp | None]) -> dict[str, list]:
    """Both indices of each style over the spans (one, three and twelve months): their own change, points ahead of the market and of the index each
    picks from, and the lead over the market day by day."""
    out, day, m = {}, days[-1], close[market]
    for name, pairs in STYLES.items():
        rows = []
        for k, of in pairs:
            if k not in close or close[k].dropna().empty:
                continue
            s = close[k].dropna()
            own = [None if d is None else change(s, d, day) for d in spans]
            less = lambda other, own=own: [None if a is None or (b := change(other, d, day)) is None else number(a - b, 6) for a, d in zip(own, spans)]  # noqa: E731
            lead = (s.reindex(days) / s.get(days[0], np.nan) - m.reindex(days) / m.get(days[0], np.nan)) * 100
            rows.append({"key": k, "name": plain_name(names.get(k, k)), "of": plain_name(names.get(of, of)), "first": iso(s.index[0]), "own": [number(v, 6) for v in own],
                         "vs": less(m), "par": less(close[of].dropna()), "line": line(lead.values)})
        if rows:
            out[name] = rows
    return out


def likeness(close: pd.DataFrame, market: str, start: pd.Timestamp, enough: int = 200) -> dict[str, float]:
    """How closely each index moved with the market from day to day since `start`: 1 is as one."""
    c = close.pct_change(fill_method=None)[start:].iloc[1:]
    c = c.loc[:, c.notna().sum() >= enough]
    return {k: number(v, 2) for k, v in c.corrwith(c[market]).items() if k != market} if market in c else {}


def falls(s: pd.Series, limit: float = .10) -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    """(high, low) of every fall of `limit` or more, each ended by a rise of as much; the last one may still run."""
    out, rising, high, low = [], True, s.index[0], s.index[0]
    for d, v in s.items():
        if rising:
            if v >= s[high]:
                high = d
            elif v / s[high] - 1 <= -limit:
                rising, low = False, d
        elif v <= s[low]:
            low = d
        elif v / s[low] - 1 >= limit:
            out.append((high, low))
            rising, high = True, d
    return out if rising else [*out, (high, low)]


CALM = {"Low Volatility 50": "nifty_low_volatility_50", "High Beta 50": "nifty_high_beta_50", "Momentum 30 (200)": "nifty200_momentum_30",
        "Low Volatility 30 (100)": "nifty100_low_volatility_30", "Quality 30 (200)": "nifty200_quality_30", "Alpha 50": "nifty_alpha_50", "Value 50 (500)": "nifty500_value_50"}


def fell_less(close: pd.DataFrame, against: str) -> dict[str, dict]:
    """In how many falls of a tenth or more of `against` since its own first day each style fell less."""
    b = close[against].dropna()
    seen, out = falls(b), {}
    for name, k in CALM.items():
        if k not in close or (first := close[k].first_valid_index()) is None:
            continue
        s = close[k]
        mine = [(a, e) for a, e in seen if a >= first and np.isfinite(s.get(a, np.nan)) and np.isfinite(s.get(e, np.nan))]
        out[name] = {"first": iso(first), "falls": len(mine), "fell_less": int(sum(s[e] / s[a] > b[e] / b[a] for a, e in mine))}
    return out


def behind(close: pd.DataFrame, names: dict, weeks: list[pd.Timestamp]) -> dict[str, dict]:
    """How far one index of each style stands under its own best lead over the index it picks from, by week since its first day."""
    out = {}
    for name, k, of in OLDER:
        x = (close[k] / close[of]).dropna() if k in close and of in close else pd.Series(dtype=float)
        if len(x) < 250:
            continue
        under = drawdown(x) * 100
        low = under.idxmin()
        peak = x[:low].idxmax()
        back = x[low:][x[low:] >= x[peak]]
        w = under.reindex([d for d in weeks if d >= x.index[0]])
        out[name] = {"name": plain_name(names.get(k, k)), "of": plain_name(names.get(of, of)), "first": iso(x.index[0]), "now": number(under.iloc[-1], 6), "best": iso(x.idxmax()),
                     "worst": number(under[low], 6), "peak": iso(peak), "low": iso(low), "back": iso(back.index[0]) if len(back) else None, "line": [weeks.index(w.index[0]), *line(w.values)]}
    return out


def by_year(close: pd.DataFrame) -> dict[str, dict]:
    """Points each older style index was ahead of the index it picks from, year by year from its first whole year; the running one to the last close."""
    out = {}
    for name, k, of in OLDER:
        e = close[[k, of]].dropna() if k in close and of in close else pd.DataFrame()
        if len(e):
            years = e.groupby(e.index.year).last()
            r = years.pct_change(fill_method=None).dropna()
            out[name] = {str(y): number((a - b) * 100, 6) for y, a, b in r.itertuples()}
    return out


def longest_waits(close: pd.DataFrame, names: dict, keys: list[str], against: str, day: pd.Timestamp, years: float = 5) -> dict[str, dict]:
    """Of each index with `years` of life: when its lead over `against` was largest, how far it is from it, and the longest time it was below one."""
    out = {}
    for k in keys:
        x = (close[k] / close[against]).dropna()
        if x.empty or (day - x.index[0]).days / 365.25 < years:
            continue
        best = x.idxmax()
        at = [*x[drawdown(x) == 0].index, None]
        long = max((((b or day) - a).days, b is None) for a, b in zip(at[:-1], at[1:]))
        out[k] = {"name": plain_name(names.get(k, k)), "best_lead_on": iso(best), "months_since": round((day - best).days / 30.4375), "behind_best_pct": number((x.iloc[-1] / x.max() - 1) * 100),
                  "longest_wait_months": round(long[0] / 30.4375), "longest_still_open": long[1]}
    return out


# ── the clever ones since their first day, with dividends ─────────────────────

def with_dividends(close: pd.Series, dy: pd.Series) -> pd.Series:
    """The level of an index with the dividends its published yield says, put back in as they come: an estimate, and too high for an index that picks
    what has just paid much. The yield is the past year's dividends of today's companies, those paid before they came in too: for the Value 50 of the
    500 it said 5.3% a year in 2020 to 2023, and the index was paid 2.4% (S461)."""
    s = close.dropna()
    paid = dy.reindex(s.index).ffill().fillna(0).shift(1).fillna(0) / 100
    days = pd.Series(s.index, index=s.index).diff().dt.days.fillna(0)
    return (s.pct_change().fillna(0) + paid * days / 365).add(1).cumprod()


OWN_LATE = 31           # days the exchange's own level may be behind


def own_level(own: pd.Series | None, close: pd.Series) -> pd.Series | None:
    """The exchange's own level with dividends from the first day of `close` to its last; the newest days it does not have yet move as the price did.
    None where it has none from that first day, or none of the last month: then the dividends have to be estimated."""
    s = pd.Series(dtype=float) if own is None else own.reindex(close.index).dropna()
    if s.empty or s.index[0] != close.index[0] or s.index[-1] < close.index[-1] - pd.Timedelta(days=OWN_LATE):
        return None
    late = close[s.index[-1]:]
    return pd.concat([s, late.iloc[1:] / late.iloc[0] * s.iloc[-1]])


def clever(close: pd.DataFrame, dy: pd.DataFrame, names: dict, keys: list[str], against: str, day: pd.Timestamp, file_first: pd.Timestamp, years: float = 5,
           own: pd.DataFrame | None = None) -> list[dict]:
    """The styles whose first public day is known and `years` past: a year's gain with dividends beside `against`, by price, and how many years the
    difference would need to rule out luck (19 in 20). With dividends: the exchange's own levels (`own`, one column per index), and for an index that
    it has none of, the estimate from the yield (`estimated`)."""
    own = pd.DataFrame() if own is None else own
    b, rows = close[against], []
    told = own_level(own.get(against), b.dropna())
    tb = with_dividends(b, dy[against]) if told is None else told
    for k in keys:
        s = close[k].dropna()
        if s.empty or s.index[0] <= file_first or (life := (day - s.index[0]).days / 365.25) < years or s.index[-1] != day:
            continue
        first = s.index[0]
        rate = lambda x, first=first, life=life: ((x[day] / x.asof(first)) ** (1 / life) - 1) * 100  # noqa: E731
        its = own_level(own.get(k), s)
        q = with_dividends(s, dy[k]) if its is None else its
        gap_ = (np.log(q).resample("ME").last().diff() - np.log(tb[first:]).resample("ME").last().diff()).dropna()
        mean = gap_.mean() * 12
        need = (1.96 * gap_.std(ddof=0) * 12 ** .5 / mean) ** 2 if mean else np.inf
        rows.append({"index": names.get(k, k), "key": k, "first_public_day": iso(first), "years": number(life), "with_dividends": number(rate(q)), "nifty500_with_dividends": number(rate(tb)),
                     "lead_points_a_year": number(rate(q) - rate(tb)), "price": number(rate(s)), "nifty500_price": number(rate(b)), "lead_exact": rate(q) - rate(tb), "ahead_by_price": bool(rate(s) > rate(b)), "estimated": its is None or told is None,
                     "years_needed_to_rule_out_luck": None if not need < 200 else int(round(need))})
    rows.sort(key=lambda r: -r.pop("lead_exact"))
    return rows


# ── years ─────────────────────────────────────────────────────────────────────

def best_then_next(close: pd.DataFrame, names: dict, keys: list[str], against: str, top: int = 5, first: int = 2013) -> list[dict]:
    """The `top` best of a year against `against` in that year and in the next, for every year since `first` that has a next one (it may run)."""
    level = close.groupby(close.index.year).last()
    r, out = level / level.shift(1) - 1, []
    for y in range(first, int(level.index[-1])):
        if y not in r.index or y + 1 not in r.index:
            continue
        a = r.loc[y, keys]
        a = a[a.notna() & r.loc[y + 1, keys].notna()]
        if len(a) < top:
            continue
        led = list(a.sort_values().index[-top:][::-1])
        out.append({"led": y, "indices": len(a), "five": [plain_name(names.get(k, k)) for k in led], "gain": number(a[led].mean() * 100), "market": number(r.at[y, against] * 100),
                    "next_year": number(r.loc[y + 1, led].mean() * 100), "market_next": number(r.at[y + 1, against] * 100)})
    return out


def size_years(close: pd.DataFrame, sizes, day: pd.Timestamp, first: int = 2017) -> dict[str, dict]:
    """For each size and calendar year: the change, and the deepest fall from a high to a later low inside the year, which opens at the last close
    before it, as in index_past.by_year: on the first session of a year that lost 1% the fall is 1%, not nought."""
    out = {}
    for name, k in sizes:
        s, years = (close[k].dropna() if k in close else pd.Series(dtype=float)), {}
        for y in range(first, day.year + 1):
            z, was = s[f"{y}-01-01":f"{y}-12-31"], s[:f"{y - 1}-12-31"]
            if len(z) and len(was) and was.index[-1].year == y - 1:
                years[str(y)] = [number((z.iloc[-1] / was.iloc[-1] - 1) * 100, 6), number(drawdown(pd.concat([was.iloc[-1:], z])).min() * 100, 6)]
        out[name] = years
    return out


def middle_fall(years: dict[str, dict], first: int, last: int) -> dict[str, float | None]:
    """The middle of the yearly falls from `first` to `last`; None where a year is missing."""
    want = [str(y) for y in range(first, last + 1)]
    return {n: number(float(np.median([v[y][1] for y in want])), 6) if want and all(y in v for y in want) else None for n, v in years.items()}


def ten_months(close: pd.Series, months: int = 10) -> dict | None:
    """The rule of a plain average of ten month-ends: held in the month after one that ended above it, else in nothing. Whole months only."""
    from src.engine.rebalance_calendar import closes_month
    m = close.resample("ME").last().dropna()
    if not closes_month(close.index[-1]):       # by NSE's calendar: October 2026 was over on Friday the 30th
        m = m.iloc[:-1]
    avg = m.rolling(months).mean()
    above = (m > avg)[avg.notna()]
    if len(above) < 24:
        return None
    r, was = m.pct_change(), above.shift(1)
    held = (1 + r.where(was.eq(True), 0)[above.index]).cumprod()
    held /= held.iloc[0]
    stay = m[above.index] / m[above.index[0]]
    after = pd.DataFrame({"r": r[above.index], "was": was}).dropna()
    middle_ = lambda x, on: number(x.loc[x["was"].eq(on), "r"].mean() * 100)  # noqa: E731
    deep = lambda x: number(drawdown(x).min() * 100, 0)  # noqa: E731
    late = after.index[after.index.year >= 2013]
    cut = above.index[above.index.year >= 2013]
    return {"rows": [{"month_end": iso(d), "above": bool(above[d]), "money_rule": to_show(held[d], 3), "money_stay": to_show(stay[d], 3)} for d in above.index],
            "months": len(above), "above": int(above.sum()), "of_100": number(above.mean() * 100, 0),
            "next": {"early": [middle_(after[:"2012-12-31"], True), middle_(after[:"2012-12-31"], False)], "late": [middle_(after.loc[late], True), middle_(after.loc[late], False)]},
            "fall": {"rule": deep(held), "stay": deep(stay), "rule_late": deep(held[cut]), "stay_late": deep(stay[cut])}}


def records(close: pd.DataFrame, names: dict, keys: list[str], base: pd.Timestamp) -> dict[str, dict]:
    """The indices public on `base`: the day of each one's record, its change since `base`, and how far it stands from the record."""
    out = {}
    for k in keys:
        s = close[k].dropna()
        if s.empty or s.index[0] > base or base not in s.index:
            continue
        out[k] = {"name": names.get(k, k), "record": iso(s.idxmax()), "change": number((s.iloc[-1] / s[base] - 1) * 100), "below_record": number((s.iloc[-1] / s.max() - 1) * 100)}
    return out


LISTS = 400_000         # drawn by chance for each year: ten other draws of as many say the same whole number, but for a year next to a half (2,000 said 48 to 51 of 2026)


def blind(prices: pd.DataFrame, members: dict[int, tuple[pd.Timestamp, pd.Timestamp, list[str]]], index: pd.Series, shares: int = 20, lists: int = LISTS) -> dict[str, dict]:
    """For each year: of 100 lists of `shares` members drawn by chance, equal money, held for the year, how many beat the index. The draw of a year
    is always the same: where the true share lies next to a half (75.5 in 2010), no number of draws says which whole number it is, and the page
    keeps to one of the two. A company that is gone keeps its last price."""
    from src.newlook.lib.share_past import by_chance, moved
    out = {}
    for y, (a, b, who) in members.items():
        r = moved(prices, who, a, b).to_numpy()
        i = change(index.dropna(), index.dropna()[:a].index[-1], index.dropna()[:b].index[-1]) if len(index.dropna()[:a]) else None
        if len(r) < 5 * shares or i is None:
            continue
        s = by_chance(r, shares, lists, np.random.default_rng(y))
        out[str(y)] = {"lists_ahead_of_100": int(round((s > i).mean() * 100)), "market": number(i), "middle_list": number(float(np.median(s)))}
    return out
