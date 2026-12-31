"""One count of "price in times of a year's profit" for every page (S387; docs/archive/S387_ONE_PROFIT/README.md).

In one breath: the price of one share, over what that share earned for its owners in the last four quarters filed by the day,
in today's shares. Without other income: the same, after taking out those quarters' other income less its tax; a bank, a
lender, an insurer or a holding company as filed. A loss is "loss". Where a second fair way of counting differs by 1.5 times or
more: "not clear", and why.

    table(symbols, inputs)      one row per company: filed, without, why_filed, why_without, price, business_a_share, ...
    middle(rows)                the middle one of a list: a loss is the dearest, an unclear one keeps its first count
    site_inputs(day, prices)    what the site's own files give

The site holds no file of the number of shares on past days and none of the hour a result was filed. Until it does, `shares`
is read from NSE's market value of today and each quarter's own profit a share, and a quarter counts from the last lawful day
of filing, or the day we read it if that is earlier. tests/test_s388_dashboard.py holds how far that is from the full count.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from src.newlook.lib import profits

ROOT = Path(__file__).resolve().parents[3]
FAR = 1.5           # a second way this many times away: not clear
USUAL = 0.25        # the usual tax on a company's profit
TOP = 35            # nobody pays more than 35 in 100 on other income: a higher rate comes from losses without relief or a one-off
SPLIT = 0.9         # less than this was left after a part was split off: the year's profit is not this company's
OUTSIDE = "outside owners: whose the other income is, the file does not say"
ODD_TAX = "an odd tax or a one-off: the file does not say which"
MANY = "many new shares within the year"
WHY = {"owners": OUTSIDE, "owners_half": OUTSIDE, "tax_low": ODD_TAX, "tax_high": ODD_TAX, "usual_tax": ODD_TAX, "shares": MANY}


@dataclass
class Inputs:
    day: pd.Timestamp
    quarters: pd.DataFrame                      # profits.read()
    price: pd.Series                            # the close of `day`, in today's shares
    shares_now: pd.Series                       # in crore
    sector: pd.DataFrame                        # index symbol: Sector, Industry, Basic_Industry
    listed: dict = field(default_factory=dict)  # symbol: its first day on NSE
    steps: dict = field(default_factory=dict)   # symbol: [(ex-date, how many shares one became)], oldest first
    parted: dict = field(default_factory=dict)  # symbol: [(day a part was split off, the part of the price that was left)]
    counts: dict = field(default_factory=dict)  # symbol: [(from, shares in crore)], in the shares of that day
    filed_at: dict = field(default_factory=dict)  # (symbol, quarter end): when the exchange had the result


def _due(end: pd.Timestamp) -> pd.Timestamp:
    return end + pd.Timedelta(days=60 if end.month == 3 else 45)


def _two_ways(r) -> tuple[float, float, str | None, float]:
    """A quarter's business in two ways: other income taken out of the profit after its tax; or the business before tax less
    the usual tax. Then whether the quarter's tax is odd (a credit, or more than 35 in 100), and the tax on the other income."""
    rate = r.tax_pct if r.tax_pct == r.tax_pct else 25.0
    joint = r.net_profit - (r.pbt - rate / 100 * abs(r.pbt))        # its share in companies it does not control
    joint = joint if abs(joint) > 0.02 * abs(r.pbt) + 1.5 and abs(r.pbt) > 1 else 0.0
    odd = "credit" if (r.pbt > 0 and rate < 0) or (r.pbt <= 0 and rate < -TOP) else \
        "high" if rate > TOP or (r.pbt <= 0 and rate > 0) else None
    t = rate / 100 if r.pbt > 0 and 0 <= rate <= TOP else USUAL
    return r.net_profit - r.other_income * (1 - t), (1 - USUAL) * (r.pbt - r.other_income) + joint, odd, t


def _far(a: float, b: float) -> bool:
    return not (a > 0 and b > 0) or max(a / b, b / a) >= FAR


def _own_business(label: str, kind) -> str | None:
    """Other income is the business of banks, lenders, insurers and holding companies; not of brokers, funds, exchanges."""
    if str(label).lower().startswith("revenue"):
        return "a lender"
    if kind is None or kind.Sector != "Financial Services":
        return None
    if kind.Industry == "Insurance":
        return "an insurer"
    return "a holding company" if kind.Basic_Industry in ("Holding Company", "Investment Company") else None


class _One:
    """The count of one company; `out` is its answer."""

    def __init__(self, symbol: str, allq: pd.DataFrame | None, x: Inputs):
        self.s, self.x = symbol, x
        self.out = dict(symbol=symbol, filed=None, without=None, why_filed=None, why_without=None, lender=None, price=None,
                        profit_a_share=None, business_a_share=None, last=None, quarter=None)
        why = self._count(allq)
        if why:
            self.out["why_filed"] = self.out["why_without"] = why

    def _steps(self, since) -> list[float]:
        return [k for d, k in self.x.steps.get(self.s, ()) if since < d <= self.x.day]

    def _file_factor(self, z: pd.DataFrame, now: float) -> float:
        """One share of the results file is how many of today's: the file gives the profit a share as it was on the day it
        was read; profit over profit a share is the count it used. The step that brings it to today's is taken, or none."""
        e = [(d, k) for d, k in self.x.steps.get(self.s, ()) if pd.Timestamp("2026-09-30") < d <= self.x.day]
        if not e:
            return 1.0
        ok = z[(z.net_profit.abs() >= 5) & z.eps.notna() & (z.eps != 0) & (np.sign(z.eps) == np.sign(z.net_profit))]
        if not len(ok) or not now > 0:
            return float(np.prod([k for d, k in e if d > z.fetched.iloc[-1]] or [1.0]))
        m, tried = now / float((ok.net_profit / ok.eps).median()), [1.0]
        for _, k in reversed(e):
            tried.append(tried[-1] * k)
        return min(tried, key=lambda k: abs(np.log(m / k)))

    def _count_on(self, day) -> float:
        held = [n for d, n in self.x.counts.get(self.s, ()) if d <= day]
        return held[-1] * float(np.prod(self._steps(day) or [1.0])) if held else np.nan

    def _count(self, allq) -> str | None:       # noqa: C901, PLR0911, PLR0912, PLR0915 - one recipe, read from top to bottom
        o, x, s, day = self.out, self.x, self.s, self.x.day
        if allq is None or allq.empty:
            return "no results in our file"
        shut = day + pd.Timedelta(hours=15, minutes=30)     # results after the close of the day do not count
        known = [x.filed_at.get((s, d)) or (min(_due(d), f) if f == f else _due(d)) for d, f in zip(allq.quarter_end, allq.fetched)]
        z = allq[[k <= shut for k in known]]
        if len(z) < 4:
            return "fewer than four quarters"
        everything, z = z, z.tail(4).copy()
        if (z.quarter_end.iloc[-1] - z.quarter_end.iloc[0]).days > 280:
            return "a quarter is missing"
        if z.quarter_end.iloc[-1] < max(d for d in pd.date_range(day - pd.Timedelta(days=240), day, freq="QE") if _due(d) < day):
            return "the last results are missing"
        if z.basis.nunique() > 1:
            return "whole group in some quarters, company alone in others"
        price = x.price.get(s, np.nan)
        if not price > 0:
            return "no price"
        o["price"] = float(price)
        o["quarter"] = str(z.quarter_end.iloc[-1].date())
        since = z.quarter_end.iloc[0] - pd.Timedelta(days=61)
        if min([k for d, k in x.parted.get(s, ()) if since < d <= day], default=1.0) < SPLIT:
            return "a part of the company was split off"
        # each quarter: profit a share in today's shares, and the shares it was earned on
        now = self._count_on(day) if x.counts else float(x.shares_now.get(s, np.nan))
        z["e"] = z.eps / self._file_factor(z, now)
        if x.counts:
            z["n"] = [np.nanmean([self._count_on(d), self._count_on(d - pd.offsets.QuarterEnd(1))])
                      if self._count_on(d) == self._count_on(d) else now for d in z.quarter_end]
        else:       # the owners' part of the last quarter says how today's count stands to the profit; the quarters before by it
            u = (z.net_profit / z.e)[(z.e.abs() > 0) & (z.net_profit * z.e > 0)]
            z["n"] = now if not len(u) or not now > 0 else np.where(
                (z.net_profit * z.e > 0) & (z.net_profit / z.e < 0.9 * u.iloc[-1]), now * (z.net_profit / z.e) / u.iloc[-1], now)
        net, before = float(z.net_profit.sum()), x.listed.get(s)
        if z.n.isna().any():        # no count of shares: the one its own profit a share was worked out on
            u = (z.net_profit / z.e)[(z.e.abs() > 0) & (z.net_profit * z.e > 0)]
            if not len(u):
                return "no count of shares"
            z["n"] = z.n.fillna(float(u.median()))

        def part(n) -> float:
            return float((z.e * n).sum() / net) if net > 0 else np.nan

        if z.e.notna().all() and part(z.n) == part(z.n) and abs(part(now) - 1) < 0.1 and \
                abs(np.log(max(part(now), 1e-9))) < abs(np.log(max(part(z.n), 1e-9))):
            z["n"] = now
        f = part(z.n)
        alone = bool((z.e * z.n - z.net_profit).abs().sum() <= 0.04 * z.net_profit.abs().sum() + 2)
        some = not alone and not 0.97 <= f <= 1.05                  # outside owners hold a part of its companies
        for i, r in z.iterrows():
            used = r.net_profit / r.e if r.e else np.nan
            if r.e != r.e or (before is not None and before > r.quarter_end and now == now and 0 < used < 0.9 * now and not some):
                if now != now:
                    return "a quarter without a profit a share"
                z.loc[i, "e"], z.loc[i, "n"] = r.net_profit / now, now
        filed = float(z.e.sum())
        o["profit_a_share"] = filed
        kind = _own_business(z.sales_label.iloc[-1], x.sector.loc[s] if s in x.sector.index else None)
        o["lender"] = kind
        core, low, high, level = self._business(z, everything)
        g = 1.0 if not some else max(f, 0.5) if net > 0 and 0 < f < 1 else 0.75
        n, e, profit = z.n.to_numpy(), z.e.to_numpy(), z.net_profit.to_numpy()

        def per(c, g=g) -> float:
            return float((e - (profit - c) * g / n).sum())

        o["last"] = dict(filed=float(e[-1]), without=float(e[-1] if kind else e[-1] - (profit[-1] - core[-1]) * g / n[-1]),
                         group=float(profit[-1]))
        if filed <= 0:
            o["why_filed"] = "loss"
        elif now == now and _far(float((e * n).sum()) / now, filed):
            o["why_filed"] = f"not clear: {MANY}"
        else:
            o["filed"] = o["price"] / filed
        if kind:
            o["without"], o["why_without"] = o["filed"], o["why_filed"]
            o["business_a_share"] = filed
            return None
        if filed > 0 and o["filed"] is None:
            o["why_without"] = o["why_filed"]
            return None
        c = per(core)
        o["business_a_share"] = c
        ways = dict(owners=per(core, 1.0), owners_half=per(core, 0.5) if some and not (net > 0 and 0 < f < 1) else c,
                    tax_low=per(low), tax_high=per(high), usual_tax=per(level),
                    shares=float((e * n).sum() / now - ((profit - core) * g).sum() / now) if now == now else c)
        whole = any(float(a).is_integer() and float(b).is_integer() for a, b in zip(profit, z.other_income))
        slack = (4 * 0.5 * (1 - USUAL) if whole else 0.03) * g / float(np.mean(n))
        if c <= 0:
            o["why_without"] = "loss without other income" if filed > 0 else "loss"
            if c > -slack:
                o["why_without"] = "not clear: hardly any profit or loss"
            elif filed > 0 and max(ways.values()) > 0.1 * filed:
                o["why_without"] = "not clear: " + WHY[max(ways, key=ways.get)]
            return None
        if c < max(3 * slack, 0.1 * filed):
            o["why_without"] = "not clear: hardly any profit is left"
        elif _far(min(c, *ways.values()), max(c, *ways.values())):
            o["why_without"] = "not clear: " + WHY[max(ways, key=lambda k: abs(np.log(max(ways[k], 1e-9) / c)))]
        else:
            o["without"] = o["price"] / c
        return None

    @staticmethod
    def _business(z: pd.DataFrame, everything: pd.DataFrame) -> tuple[np.ndarray, ...]:
        """Each quarter's profit without other income, its second way when that one is as near, and the usual-tax way."""
        ways = {d: _two_ways(r) for d, r in zip(everything.quarter_end, everything.itertuples())}
        rate = everything.tax_pct[everything.pbt > 0]
        always = len(rate) >= 6 and (rate > TOP).mean() > 0.6       # losing parts that bring no tax back: no accident
        calm = [a for a, _, odd, _ in ways.values() if not odd]
        usual = float(np.median(calm)) if len(calm) >= 3 else None
        year = (z.tax_pct.fillna(25) / 100 * z.pbt.abs()).sum() / z.pbt.sum() * 100 if z.pbt.sum() > 0 else None
        even = year is not None and 0 <= year <= TOP                # odd quarters that even out over the year stand as they are
        rows = []
        for r in z.itertuples():
            a, b, odd, _ = ways[r.quarter_end]
            core = other = a
            if not even and (odd == "credit" or (odd == "high" and not always)):
                y = ways.get(profits.year_before(r.quarter_end))
                y = y[0] if y and not y[2] else None                # the same quarter a year before, for a seasonal business
                if usual is None:
                    core, other = b, a
                else:
                    core, other = (b, a) if abs(b - usual) <= abs(a - usual) else (a, b)
                    if abs(other - usual) >= 2 * abs(core - usual) and (y is None or abs(core - y) <= abs(other - y)):
                        other = core
            rows.append((core, min(core, other), max(core, other), b if even and not always else core))
        return tuple(np.array(c, dtype=float) for c in zip(*rows))


def table(symbols, x: Inputs) -> pd.DataFrame:
    """The count for each symbol, as a table indexed by symbol."""
    want = list(dict.fromkeys(symbols))
    by = {s: g.reset_index(drop=True) for s, g in x.quarters[x.quarters["symbol"].isin(want)].groupby("symbol")}
    return pd.DataFrame([_One(s, by.get(s), x).out for s in want]).set_index("symbol")


def first_count(rows: pd.DataFrame) -> pd.Series:
    """For the middle of a list: a loss is the dearest (infinite); one that is not clear keeps its first count."""
    why = rows["why_without"].astype(str)
    business = pd.to_numeric(rows["business_a_share"], errors="coerce")
    out = pd.to_numeric(rows["without"], errors="coerce")
    out = out.where(~why.str.startswith("not clear"), pd.to_numeric(rows["price"], errors="coerce") / business.where(business > 0))
    return out.where(~why.str.startswith("loss"), np.inf)


def middle(rows: pd.DataFrame) -> float | None:
    v = first_count(rows).dropna()
    return float(v.median()) if len(v) else None


def split_steps(day: pd.Timestamp, root: Path = ROOT) -> dict:
    """Splits, free shares and consolidations as NSE announced them: {symbol: [(ex-date, how many shares one became)]}."""
    out: dict[str, dict] = {}
    acts = pd.read_parquet(root / "data" / "nse_prices" / "actions.parquet")
    acts["ex_date"] = pd.to_datetime(acts["ex_date"])
    acts = acts[acts["kind"].isin(["split", "bonus", "consolidation"]) & acts["price_factor"].notna()]
    for (s, d), g in acts.drop_duplicates(["symbol", "ex_date", "kind"]).groupby(["symbol", "ex_date"]):
        out.setdefault(s, {})[d] = float(1 / g["price_factor"].prod())
    from src.loaders import app_pack
    log = json.loads(Path(app_pack.resolve(root / "data" / "corporate_actions_log.json")).read_text(encoding="utf-8"))
    for r in log.get("announced", {}).get("rows", []):
        d = pd.Timestamp(r["ex_date"])
        if set(r["kinds"]) <= {"split", "bonus", "consolidation"} and r.get("status") == "ok" and r.get("factor") and \
                not any(abs((d - k).days) < 6 for k in out.get(r["symbol"], ())):
            out.setdefault(r["symbol"], {})[d] = 1 / r["factor"]
    return {s: sorted((d, k) for d, k in v.items() if d <= day) for s, v in out.items()}


def parted_off(day: pd.Timestamp, closes: pd.DataFrame | None, root: Path = ROOT) -> dict:
    """Parts split off within the last 14 months: NSE names the day; how much of the price was left is the step between the
    adjusted closes (`closes`) and NSE's printed ones. {symbol: [(day, part left)]}; 0 where it cannot be read."""
    from src.loaders import nse_prices

    acts = pd.read_parquet(root / "data" / "nse_prices" / "actions.parquet", columns=["symbol", "kind", "ex_date"])
    acts = acts[(acts["kind"] == "demerger") & (acts["ex_date"] > day - pd.Timedelta(days=430)) & (acts["ex_date"] <= day)]
    path, out = nse_prices.closes_path(), {}
    have = [] if closes is None or path is None else [s for s in acts["symbol"].unique() if s in closes.columns]
    printed = pd.read_parquet(path) if have else pd.DataFrame()
    for s, d in acts[["symbol", "ex_date"]].drop_duplicates().itertuples(index=False):
        k = (closes[s] / printed[s]).dropna() if s in have and s in printed.columns else None
        a, b = (None, None) if k is None else (k[:d - pd.Timedelta(days=1)], k[d:])
        out.setdefault(s, []).append((d, float(a.iloc[-1] / b.iloc[0]) if k is not None and len(a) and len(b) else 0.0))
    return out


def site_inputs(day, prices: pd.Series, closes: pd.DataFrame | None = None, root: Path = ROOT) -> Inputs:
    """The count's inputs from the files the site holds. `prices`: each share's close of `day`, in today's shares;
    `closes`: the adjusted daily closes, for parts split off."""
    from src.core.config import REPO_MCAP_FILE
    from src.loaders import app_pack

    caps = pd.read_csv(app_pack.resolve(REPO_MCAP_FILE)).drop_duplicates("Symbol").set_index("Symbol")["MarketCap"]
    kinds = pd.read_csv(root / "data" / "reference" / "nse_classification.csv").drop_duplicates("Symbol").set_index("Symbol")
    eq = pd.read_csv(root / "data" / "reference" / "nse" / "equity_l.csv", skipinitialspace=True)
    listed = dict(zip(eq["SYMBOL"], pd.to_datetime(eq["DATE OF LISTING"], format="%d-%b-%Y", errors="coerce")))
    prices = pd.to_numeric(prices, errors="coerce")
    return Inputs(day=pd.Timestamp(day), quarters=profits.read(root / "data" / "reference" / "screener_quarters.csv"),
                  price=prices, shares_now=caps.reindex(prices.index) / prices / 1e7, sector=kinds,
                  listed={s: d for s, d in listed.items() if d == d}, steps=split_steps(pd.Timestamp(day), root), parted=parted_off(pd.Timestamp(day), closes, root))
