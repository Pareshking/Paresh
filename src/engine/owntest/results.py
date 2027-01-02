"""What the page shows of one run: the growth, the falls, the trades with the rule behind each, what came after every sale (S388).

    from src.engine.owntest.files import panel, level       # the page keeps one Panel a list between runs
    test = settings.read("1~shares_30~stop_15")                 # CannotRun: the reason stands in the message
    got = results.own_run(panel(test.rules.list), test, level("nifty_500"))

`own_run` gives plain numbers and lists, ready for JSON. `beat(part)` is called now and then while it counts and may raise to stop it.
Percentages are rounded to what the page prints; a figure that cannot be had is None, never 0.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.engine.metrics import drawdown
from src.engine.owntest import account as ac
from src.engine.owntest.counts import four, sig
from src.engine.owntest.panel import Panel
from src.engine.owntest.settings import Test

AFTER = (21, 42, 63)            # sessions: one, two and three months after a sale
STILL_TRADES = 5                # a share's price counts for a day when it traded within so many sessions before it
INDEX_COST = 0.003              # an index fund bought once and sold once: what a purchase with its sale costs since 2010


def pct(x, k: int = 4):
    """A figure as it is sent, None for one that is not there: with four decimals, for the page rounds it once, when it shows it."""
    return None if x is None or not np.isfinite(x) else four(x) if k == 4 else round(float(x), k) + 0.0


def a_year(line: pd.Series) -> float:
    """% a year from the first day to the last."""
    years = (line.index[-1] - line.index[0]).days / 365.25
    return 100 * (float(line.iloc[-1] / line.iloc[0]) ** (1 / years) - 1)


def a_year_months(m: pd.Series) -> float:
    """% a year of whole months, from their log returns."""
    return 100 * (np.exp(12 * float(m.mean())) - 1) if len(m) else np.nan


def below(line: pd.Series) -> pd.Series:
    """How far under its highest close so far each day stands, %."""
    return 100 * drawdown(line)


def fall(line: pd.Series) -> dict:
    """The deepest fall by daily closes: how deep, from which day, its lowest day, and the day the old high was back (None: not yet)."""
    d = below(line)
    low = d.idxmin()
    peak = line[:low].idxmax()
    back = line[low:][line[low:] >= line[peak]]
    return dict(pct=pct(d.min()), peak=day(peak), low=day(low), back=day(back.index[0]) if len(back) else None)


def day(d) -> str:
    return str(pd.Timestamp(d).date())


def monthly(line: pd.Series) -> pd.Series:
    """Log return a month, the first counted from the first fill (monte_carlo_rules.monthly)."""
    x = np.log(line).resample("ME").last()
    x = x[x.index >= line.index[0].normalize()]
    first = pd.Series([np.log(line.iloc[0])], index=[line.index[0] - pd.offsets.MonthBegin(1)])
    d = pd.concat([first, x]).diff().dropna()
    d.index = d.index.to_period("M")
    return d.iloc[1:] if line.index[0].day > 15 else d          # the last days of the month the first order filled in are no month


def beside(level: pd.Series, line: pd.Series) -> pd.Series:
    """An index on the days of a run."""
    return level.reindex(level.index.union(line.index)).ffill().reindex(line.index)


def index_after_tax(growth, rate: float = 0.13, cost: float = INDEX_COST):
    """What one rupee is worth after an index is bought once, sold and taxed; `growth` is its close over its first one."""
    g = growth * (1 - cost / 2) / (1 + cost / 2)
    return g - rate * np.maximum(g - 1, 0)


def calendar_years(m: pd.Series, x: pd.Series) -> list[list]:
    """[year, months in it, the rules %, the index %]."""
    f = lambda v: pct(100 * (np.exp(v.sum()) - 1))
    return [[int(y), len(v), f(v), f(x[v.index])] for y, v in m.groupby(m.index.year)]


# ── the trades ────────────────────────────────────────────────────────────────

def moves_after(p: Panel, last: int, at: int, shares, sessions: int, trades: bool = False) -> float | None:
    """The average move of `shares` over the sessions after row `at`, %; None past the last day, and with `trades` for a share that has none any more."""
    t = at + sessions
    if not len(shares) or t > last:
        return None
    js = np.array(shares, int)
    if trades and not p.traded[max(t - STILL_TRADES, 0):t + 1, js].any():
        return None
    return 100 * float(np.mean(p.ff[t, js] / p.ff[at, js] - 1))


def after_sales(p: Panel, a: ac.Account, level: pd.Series) -> list[dict]:
    """Every sale: its rule, and what the share, the shares bought in its place and the index did 1, 2 and 3 months after."""
    last, ix = int(p.dates.searchsorted(a.line.index[-1])), beside(level, pd.Series(1.0, index=p.dates)).to_numpy()
    out = []
    for x in a.trades:
        if x.sold is None:
            continue
        out.append(dict(share=p.cols[x.share], sold=day(p.dates[x.sold]), why=x.why, result=pct(100 * x.result),
                        after=[pct(moves_after(p, last, x.sold, (x.share,), h, trades=True)) for h in AFTER],
                        instead=[pct(moves_after(p, last, x.sold, x.instead, h)) for h in AFTER],
                        index=[pct(100 * (ix[x.sold + h] / ix[x.sold] - 1)) if x.sold + h <= last else None for h in AFTER]))
    return out


def by_rule(sales: list[dict]) -> list[list]:
    """[rule, sales, [the share 1, 2, 3 months after], [the shares bought instead], [the index]]: the same sales on all three sides."""
    groups: dict[str, list[dict]] = {"all": sales}
    for s in sales:
        groups.setdefault(s["why"], []).append(s)
    out = []
    for why, v in groups.items():
        row = [why, len(v), [], [], []]
        for h in range(len(AFTER)):
            both = [s for s in v if s["after"][h] is not None and s["instead"][h] is not None]
            for k, name in enumerate(("after", "instead", "index")):
                row[2 + k].append(pct(np.mean([s[name][h] for s in both])) if both else None)
        out.append(row)
    return sorted(out, key=lambda r: (r[0] != "all", -r[1]))


def trade_rows(p: Panel, a: ac.Account, lag: int = 1) -> list[list]:
    """[share, bought, sold, result %, place bought at, % under its high, why sold, place sold at, sessions its purchase and its sale
    waited, what the purchase waited for, part of the account %], newest first; what is still held comes first."""
    rows = []
    for x in a.trades:
        late = max(x.bought - x.asked - lag, 0), 0 if x.sold is None else max(x.sold - x.sale_asked - lag, 0)
        rows.append([p.cols[x.share], day(p.dates[x.bought]), None if x.sold is None else day(p.dates[x.sold]), pct(100 * x.result), x.place, pct(100 * x.below_high),
                     x.why, x.sold_place or None, *late, x.waited_for or None, pct(100 * x.size)])
    return sorted(rows, key=lambda r: (r[2] or "9999", r[1]), reverse=True)


def single_sales(p: Panel, sold: list, top: int = 3) -> dict | None:
    """What single sales made, of those that are over, before costs and tax: the average of those with a gain and of those with a loss, how long each was held
    (calendar days, the middle one), the average gain without the single best one (Unitech's +4,966% alone adds 7 points to 1,447 sales), the gain for every rupee lost (each sale counts with the part of the account it was bought for), the best and the worst:
    [share, %, bought, sold]. A sale at the price of its purchase is neither (S434; on the page of before, S239 item 8, and not in a reader's own result)."""
    if not sold:
        return None
    made, part = np.array([t.result for t in sold]), np.array([t.size for t in sold])
    days, up, down = np.array([(p.dates[t.sold] - p.dates[t.bought]).days for t in sold]), made > 0, made < 0
    lost = -float((made * part)[down].sum())
    of = lambda pick, f, v, by=1: pct(by * f(v[pick])) if pick.any() else None
    order = np.argsort(made, kind="stable")
    row = lambda i: [p.cols[sold[i].share], pct(100 * made[i]), day(p.dates[sold[i].bought]), day(p.dates[sold[i].sold])]
    return dict(n=len(sold), ups=int(up.sum()), downs=int(down.sum()), up=of(up, np.mean, made, 100), down=of(down, np.mean, made, 100), up_days=of(up, np.median, days), down_days=of(down, np.median, days),
                up_less=pct(100 * float((made[up].sum() - made.max()) / (up.sum() - 1))) if up.sum() > 1 else None,     # without the one that made most
                per_lost=pct(float((made * part)[up].sum()) / lost, 2) if lost > 0 else None,
                best=[row(i) for i in order[::-1] if made[i] > 0][:top], worst=[row(i) for i in order if made[i] < 0][:top])


def waits(a: ac.Account) -> dict:
    """The orders a price limit held up."""
    kinds = [w[0] for w in a.waits]
    late = [w[3] - w[2] - 1 for w in a.waits if w[0] == "sale"]
    return dict(known=a.locks, sales=kinds.count("sale"), purchases=kinds.count("purchase"), for_money=kinds.count("money"), dropped=kinds.count("purchase dropped"),
                no_money=kinds.count("no money"), never_sold_by_the_next_review=kinds.count("sale not made"), longest_sale=max(late, default=0))


# ── one run ───────────────────────────────────────────────────────────────────

def own_run(p: Panel, test: Test, level: pd.Series, *, end=None, beat=None, rows: bool = True, lines: bool = False) -> dict:
    """One test, counted. `level`: the index beside it. `rows`: every trade as well (about 100 bytes each). `lines`: the daily closes of both under "line" and "index",
    for owntest/measures, and the run itself under "account"; those three are no JSON."""
    r = test.rules
    tell = None if beat is None else (lambda part: beat(part / (2 if r.amount else 1)))
    p.beat = None if tell is None else (lambda: tell(0.0))      # the scoring of 6,900 reviews comes before the first of them is traded
    try:
        a = ac.run(p, r, end=end, beat=tell, books=lines)
    finally:
        p.beat = None
    taxed = a.taxed
    if r.amount:        # whole shares: what the tax takes is not there to buy a share with, so its line is a run of its own
        taxed = ac.run(p, r, end=end, after_tax_money=True, beat=None if beat is None else (lambda part: beat(.5 + part / 2))).taxed
    line, ix = a.line, beside(level, a.line)
    m, x = monthly(line), monthly(ix)
    years = calendar_years(m, x)
    full = [y for y in years if y[1] == 12]
    sold = [t for t in a.trades if t.sold is not None]
    span = (line.index[-1] - line.index[0]).days / 365.25
    sales = after_sales(p, a, level)
    part = lambda s, lo, hi: pct(a_year_months(s[lo:hi])) if len(s[lo:hi]) >= 12 else None
    out = dict(
        test=test.text, key=test.key, idle=list(test.idle), first=day(line.index[0]), last=day(line.index[-1]), months=len(m), revision=getattr(p, "revision", None),
        a_year=pct(a_year(line)), after_tax=pct(a_year(taxed)), index_a_year=pct(a_year(ix)),
        index_after_tax=pct(100 * (float(index_after_tax(ix.iloc[-1] / ix.iloc[0], r.tax_long)) ** (1 / span) - 1)),
        fall=fall(line), index_fall=fall(ix), before_2010=part(m, None, "2009-12"), since_2010=part(m, "2010-01", None),
        index_before_2010=part(x, None, "2009-12"), index_since_2010=part(x, "2010-01", None),
        lakh=pct(line.iloc[-1] / line.iloc[0], 4), lakh_after_tax=pct(taxed.iloc[-1] / taxed.iloc[0], 4), index_lakh=pct(ix.iloc[-1] / ix.iloc[0], 4),
        years=years, years_ahead=[sum(y[2] > y[3] for y in full), len(full)],
        month_ends=[1.0, *(sig(v, 7) for v in np.exp(m.cumsum()))], index_month_ends=[1.0, *(sig(v, 7) for v in np.exp(x.cumsum()))],      # the change of one month is read from two of them
        bought=len(a.trades), sold=len(sold), sold_a_year=pct(len(sold) / span), won=pct(100 * np.mean([t.result > 0 for t in sold]), 0) if sold else None,
        middle_result=pct(100 * np.median([t.result for t in sold])) if sold else None,
        days_held=pct(np.median([(p.dates[t.sold] - p.dates[t.bought]).days for t in sold]), 0) if sold else None,
        single=single_sales(p, sold),
        shares_held=pct(a.many.mean()), fewest_held=int(a.many.min()), cash=pct(100 * a.cash.mean()), waits=waits(a),       # on an average day, not at the reviews: a stop leaves cash between them
        why={k: sum(t.why == k for t in sold) for k in ac.WHY if any(t.why == k for t in sold)}, after_a_sale=by_rule(sales))
    if r.amount:
        out["amount"] = dict(start=r.amount, end=pct(r.amount * line.iloc[-1], 0), end_after_tax=pct(r.amount * taxed.iloc[-1], 0), too_dear=a.whole.get("too_dear", 0))
    if rows:
        out["trades"] = trade_rows(p, a, p.lag(r))
    if lines:
        out |= dict(line=line, index=ix, account=a)
    return out
