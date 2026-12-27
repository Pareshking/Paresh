"""Settings, entry and exit rules under Monte Carlo, and what of the result is luck (S337). Read-only research.

The plan, written before any variant was run: docs/archive/S337_MONTE_CARLO_PLAN_2026-12-26.md. First `monte_carlo_prep.py` writes DIR.

    python scripts/research/monte_carlo_rules.py base DIR                 # the live rule against the engine's figures
    python scripts/research/monte_carlo_rules.py runs DIR [PART PARTS]    # every variant, five review days, costs once and twice
    python scripts/research/monte_carlo_rules.py luck DIR [PART PARTS]    # random portfolios, random exits, other days, rank noise
    python scripts/research/monte_carlo_rules.py report DIR               # the tables

The account is the live Backtest's: decided on one close, filled at the next, no tax, idle cash earns nothing, the period's costs.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.engine.metrics import max_drawdown  # noqa: E402

LIVE = {"n": 20, "keep": 90, "w": (.1, .3, .3, .2, .1), "z": "z", "buy_ema": 50, "buy_in": .20, "sell_ema": 200, "sell_in": .20}
COSTS = (("1998-01-01", 300.), ("2001-01-01", 120.), ("2004-10-01", 100.), ("2010-01-01", 30.))
FIVE = (0, 3, 6, 9, 12)
SCORES = {"1": (1, 0, 0, 0, 0), "3": (0, 1, 0, 0, 0), "6": (0, 0, 1, 0, 0), "9": (0, 0, 0, 1, 0), "12": (0, 0, 0, 0, 1), "1-3": (.5, .5, 0, 0, 0),
          "3-6": (0, .5, .5, 0, 0), "3-6-9": (0, .25, .5, .25, 0), "6-12": (0, 0, .5, 0, .5), "all equal": (.2, .2, .2, .2, .2), "live": LIVE["w"]}
COUNTS = (5, 10, 15, 20, 25, 30, 40)
SKIP_SAME = {"TATAMTRDVR", "TATAMOTORS", "TMPV"}


def sized(n: int) -> dict:
    """The live rule with n stocks: the place kept to in proportion."""
    return {"n": n, "keep": round(4.5 * n)}


def variants() -> dict[str, dict]:
    """name -> what differs from LIVE. "a: b" puts it in family a."""
    v: dict[str, dict] = {}
    for n in COUNTS:
        if n != 20:
            v[f"stocks: {n}"] = sized(n)
    for k in (20, 30, 40, 60, 120, 180, 999):
        v[f"keep to place: {k}"] = {"keep": k}
    for s, w in SCORES.items():
        if s != "live":
            v[f"months: {s}"] = {"w": w}
    v |= {"months: live, last 5 days left out": {"z": "z5"}, "months: 12, last month left out": {"w": SCORES["12"], "z": "z21"}, "score: not divided by volatility": {"z": "zr"}}
    for n in COUNTS:
        for s, w in SCORES.items():
            if n != 20 and s != "live":
                v[f"grid: {n} stocks, months {s}"] = {**sized(n), "w": w}
    for e in (0, 20, 100, 200):
        v[f"buy: above {e}-day" if e else "buy: no average needed"] = {"buy_ema": e}
    for x in (.05, .10, .30, .99):
        v[f"buy: within {x:.0%} of high" if x < .9 else "buy: any distance from high"] = {"buy_in": x}
    v |= {"buy: none while index below 200-day": {"market": True}, "buy: half now, half next review": {"stagger": True}, "buy: only if in first places twice": {"confirm": True},
          "buy: only if 50-day above 200-day": {"cross": True}, "buy: not over 50% above 200-day": {"stretch": .5}, "buy: not the most volatile fifth": {"calm": .8},
          "buy: not up over 30% in a month": {"hot": .3}}
    for e in (0, 50, 100, 150, 250):
        v[f"sell: below {e}-day" if e else "sell: no average"] = {"sell_ema": e}
    for x in (.15, .30, .99):
        v[f"sell: {x:.0%} below high" if x < .9 else "sell: any distance from high"] = {"sell_in": x}
    v |= {"sell: stop 15% below cost": {"stop": .15}, "sell: stop 25% below cost": {"stop": .25}, "sell: trailing stop 20%": {"trail": .20}, "sell: trailing stop 30%": {"trail": .30},
          "sell: trailing stop 2.5 x own monthly volatility": {"vtrail": 2.5}, "sell: day after close below 200-day": {"daily200": True},
          "sell: no gain after 6 months": {"loser": 6}, "sell: after 12 months, whatever": {"age": 12}, "sell: half once doubled": {"half": 1.0},
          "sell: all while index below 200-day": {"out": True}}
    v |= {"size: by inverse volatility": {"inv": True}, "size: equal every month": {"equal": True}, "size: less in rough markets (20% a year)": {"target": .20},
          "review: every 2 months": {"every": 2}, "review: every 3 months": {"every": 3}}
    return v


class Data:
    def __init__(self, folder: Path):
        b = np.load(folder / "base.npz")
        self.ff, self.raw, self.sec, self.sig, self.end, self.bench, self.up = b["ff"], b["raw"], b["sec"], b["sig"], int(b["end"]), b["bench"], b["up"]
        self.dates, self.cols, self.folder = pd.DatetimeIndex(b["dates"]), b["cols"], folder
        self.same = np.isin(self.cols, list(SKIP_SAME))
        self.cost = np.zeros(len(self.dates))
        for d, x in COSTS:
            self.cost[self.dates >= d] = x / 1e4
        self.month = self.dates.month.to_numpy()
        self.days: dict[int, dict] = {}
        r = np.diff(np.log(self.ff), axis=0, prepend=np.nan)
        self.ret = np.where(np.isfinite(r), r, 0.0)
        self.e200 = None

    def day(self, k: int) -> dict:
        if k not in self.days:
            self.days[k] = dict(np.load(self.folder / f"day{k}.npz"))
        return self.days[k]


D: Data


def score(q: dict, v: dict) -> np.ndarray:
    z, w = q[v["z"]], np.array(v["w"], float)
    ok = np.isfinite(z)
    have = (ok * w[:, None, None]).sum(0)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(have > 0, (np.where(ok, z, 0) * w[:, None, None]).sum(0) / have, np.nan)


def simulate(change: dict | None = None, *, k: int = 0, times: float = 1.0, first: int = 0, rng=None, order=None, drop: float = 0.0, noise: float = 0.0,
             counts: tuple | None = None, facts: dict | None = None, miss: float = 0.0) -> pd.Series:
    """The daily line of one account from its first fill. `order` "random": eligible shares in a random order and held ones let go with chance `drop`;
    `counts` (sales a review, stop-sales a day): that many holdings, at random, are sold instead of those the rules name."""
    v = {**LIVE, **(change or {})}
    q, n = D.day(k), v["n"]
    s_all = q.setdefault(("s", v["z"], v["w"]), score(q, v)) if ("s", v["z"], v["w"]) not in q else q["s", v["z"], v["w"]]
    slot, slots, cap = 1 / n, int(.4 * n + 1e-9), max(.15, 2.5 / n)
    at, ff = q["at"], D.ff
    book: dict[int, float] = {}           # units
    paid, born, half, took, again = {}, {}, set(), set(), set()
    cash, base, last_first = 1.0, 1.0, set()
    line = np.full(D.end + 1, np.nan)
    sold_n, stop_n, turn, names, invested = [], {}, [], [], []
    trades: list = []
    reviews = range(first, len(at))

    def leave(j, t):
        u = book.pop(j)
        trades.append((j, born[j], t, ff[t, j] / paid[j] - 1))
        for x in (paid, born):
            x.pop(j, None)
        half.discard(j)
        took.discard(j)
        return u * ff[t, j]

    for m in reviews:
        i, t = int(at[m]), int(at[m]) + 1
        stop_t = int(at[m + 1]) + 1 if m + 1 < len(at) else D.end
        if t >= D.end:
            break
        acct = cash + sum(u * ff[t, j] for j, u in book.items())
        if (m - first) % v.get("every", 1) == 0:
            p, s = q["p"][m], s_all[m]
            e = lambda x, m=m: q[f"ema{x}"][m]     # noqa: E731
            with np.errstate(invalid="ignore", divide="ignore"):
                high = q["high"][m]
                good = q["mem"][m] & np.isfinite(s) & (p > 0)
                ok = good & (p >= high * (1 - v["buy_in"]))
                if v["buy_ema"]:
                    ok &= p > e(v["buy_ema"])
                stay = good & (p >= high * (1 - v["sell_in"]))
                if v["sell_ema"]:
                    stay &= p > e(v["sell_ema"])
                old_ok = ok.copy()            # a holding that passes the buying rule stays, whatever the gates say
                ok = ok & q["gate"][m]
                if v.get("cross"):
                    ok &= e(50) > e(200)
                if v.get("stretch"):
                    ok &= p <= e(200) * (1 + v["stretch"])
                if v.get("hot"):
                    ok &= q["r21"][m] <= v["hot"]
                if v.get("calm"):
                    ok &= q["vol"][m] <= np.nanquantile(np.where(q["mem"][m], q["vol"][m], np.nan), v["calm"])
                if v.get("market") and not D.up[i]:
                    ok &= False
                if v.get("bar"):              # shares never bought, chosen with hindsight
                    ok[list(v["bar"])] = False
            if miss:
                ok &= rng.random(len(ok)) >= miss
            held = np.zeros(len(p), bool)
            held[list(book)] = True
            able = ok | (held & (stay | old_ok))
            if v["sell_in"] < v["buy_in"]:    # a sale nearer the high than the purchase: the sale rule decides
                able &= ~held | stay
            if v.get("loser"):
                for j in book:
                    if i - born[j] >= 21 * v["loser"] and p[j] <= paid[j]:
                        able[j] = False
            if v.get("age"):
                for j in book:
                    if i - born[j] >= 21 * v["age"] - 5:
                        able[j] = False
            if v.get("out") and not D.up[i]:
                able[:] = False
            for j in again:
                able[j] = False
            again = set()
            key = s if order is None else rng.random(len(s))
            if noise:
                key = key + rng.normal(0, noise, len(s))
            rank = np.argsort(-np.where(able, key, -np.inf), kind="stable")[: able.sum()]
            place = {int(j): r for r, j in enumerate(rank)}
            sectors: dict[int, int] = {}
            tata = False

            def fits(j, sectors=sectors):
                nonlocal tata
                g = D.sec[j]
                if sectors.get(g, 0) >= slots or (D.same[j] and tata):
                    return False
                sectors[g] = sectors.get(g, 0) + 1
                tata |= bool(D.same[j])
                return True
            now = sorted(book, key=lambda j: place.get(j, 10 ** 6))
            if order is None and counts is None:
                kept = [j for j in now if place.get(j, 10 ** 6) < v["keep"] and fits(j)][:n]
            elif counts is not None:
                c = counts[0][m] if m < len(counts[0]) else 0
                live = [int(x) for x in rng.permutation(np.array(list(book), int))]
                kept = [j for j in live[c:] if fits(j)][:n]
            else:
                kept = [j for j in now if j in place and rng.random() >= drop and fits(j)][:n]
            gone = [j for j in book if j not in kept]
            sold_n.append(len(gone))
            room = n - len(kept)
            top = {int(j) for j in rank[:n]}
            new = []
            for j in rank:
                j = int(j)
                if len(new) >= room:
                    break
                if j in kept or (counts is not None and (j in gone or not ok[j])) or (order is not None and j in gone) or (v.get("confirm") and j not in last_first and m > first) or not fits(j):
                    continue
                new.append(j)
            last_first = top
            before = {j: u * ff[t, j] / acct for j, u in book.items()}
            reset = any(D.month[int(x)] in (3, 9) for x in at[max(m - v.get("every", 1) + 1, 0): m + 1]) or v.get("equal") or m == first
            names_now = kept + new
            w = {}
            if reset:
                base = acct
            if v.get("inv") and names_now:
                x = np.array([1 / max(q["vol"][m][j], .005) if np.isfinite(q["vol"][m][j]) else np.nan for j in names_now])
                x = np.where(np.isfinite(x), x, np.nanmedian(x)) if np.isfinite(x).any() else np.ones(len(x))
                x = np.minimum(x / x.sum() * min(1, len(x) * slot), 2 * slot)
                goal = dict(zip(names_now, x))
            else:
                goal = dict.fromkeys(names_now, min(1 / max(len(names_now), 1), max(slot, .05)) if reset else slot)      # the site's cap of 5% a share
            if reset:
                w = dict(goal)
                half.clear()
                if v.get("stagger") and m > first:
                    for j in new:
                        w[j] /= 2
                        half.add(j)
            else:
                w = {j: min(before[j], cap) for j in kept}
                by: dict[int, float] = {}
                for j, x in w.items():
                    by[D.sec[j]] = by.get(D.sec[j], 0) + x
                for j in w:
                    if by[D.sec[j]] > .4:
                        w[j] *= .4 / by[D.sec[j]]
                free = max(1 - sum(w.values()), 0)
                asks = {j: goal[j] * base / acct / (2 if v.get("stagger") else 1) for j in new}
                if v.get("stagger"):
                    for j in list(half):
                        if j in kept and ok[j]:
                            asks[j] = goal[j] * base / acct / 2
                            half.discard(j)
                    half.update(new)
                if asks:
                    f = min(1, free / max(sum(asks.values()), 1e-12))
                    for j, x in asks.items():
                        g = D.sec[j]
                        have = sum(y for a, y in w.items() if D.sec[a] == g)
                        w[j] = w.get(j, 0) + max(min(x * f, .4 - have), 0)
            if v.get("half"):
                for j in kept:
                    if j not in took and p[j] >= paid[j] * (1 + v["half"]):
                        w[j] /= 2
                        took.add(j)
            if v.get("target") and w:
                r = D.ret[i - 62: i + 1][:, list(w)] @ np.array(list(w.values()))
                sd = r.std(ddof=0) * np.sqrt(252)
                w = {j: x * min(1, v["target"] / max(sd, 1e-9)) for j, x in w.items()}
            moved = sum(abs(w.get(j, 0) - before.get(j, 0)) for j in {*w, *before}) / 2
            turn.append(moved)
            acct2 = acct * (1 - moved * D.cost[t] * times)
            for j in gone:
                leave(j, t)
            for j in new:
                paid[j], born[j] = ff[t, j], t
            book = {j: x * acct2 / ff[t, j] for j, x in w.items() if x > 0}
            for j in [j for j in paid if j not in book]:
                paid.pop(j)
                born.pop(j)
            cash = acct2 - acct2 * sum(w.values())
        names.append(len(book))
        if np.isnan(line[t]):
            line[t] = acct
        # days t+1 .. stop_t, selling on the way where a daily rule says so
        a = t
        watch = v.get("stop") or v.get("trail") or v.get("vtrail") or v.get("daily200") or (counts is not None and counts[1])
        while a < stop_t:
            js = list(book)
            us = np.array([book[j] for j in js])
            block = ff[a + 1: stop_t + 1][:, js] if js else np.zeros((stop_t - a, 0))
            cut, who = None, []
            if watch and js:
                if counts is not None and counts[1]:
                    for d in range(a, stop_t):
                        if d in counts[1]:
                            cut, who = d, [int(x) for x in rng.choice(js, min(len(js), counts[1][d]), replace=False)]
                            break
                else:
                    seen = ff[a: stop_t][:, js]          # the closes a sale can be decided on: today's to the day before the next fill
                    if v.get("stop"):
                        hit = seen <= np.array([paid[j] for j in js]) * (1 - v["stop"])
                    elif v.get("daily200"):
                        if D.e200 is None:
                            D.e200 = pd.DataFrame(D.raw).ewm(span=200).mean().to_numpy()
                        hit = seen < D.e200[a: stop_t][:, js]
                    else:
                        peak = np.array([np.nanmax(ff[born[j]: a + 1, j]) for j in js])
                        run = np.maximum.accumulate(np.vstack([peak, seen]), axis=0)[1:]
                        width = v.get("trail") or np.array([np.clip(v["vtrail"] * np.nan_to_num(q["vol"][m][j], nan=.03) * np.sqrt(21), .08, .6) for j in js])
                        hit = seen <= run * (1 - width)
                    hit[0] &= np.array([born[j] < a for j in js])
                    if hit.any():
                        r = int(np.argmax(hit.any(axis=1)))
                        cut, who = a + r, [js[c] for c in np.flatnonzero(hit[r])]
            b = stop_t if cut is None else cut + 1
            line[a + 1: b + 1] = cash + (block[: b - a] @ us if js else 0)
            if cut is not None:
                stop_n[cut] = len(who)
                for j in who:
                    x = leave(j, b)
                    cash += x * (1 - D.cost[b] * times / 2)
                    turn[-1] += x / line[b] / 2
                    again.add(j)
            a = b
        invested.append(1 - cash / line[stop_t])
    if facts is not None:
        facts.update(sold=sold_n, stops=stop_n, turn=turn, names=names, trades=trades, invested=invested,
                     open=[(j, born[j], D.end, ff[D.end, j] / paid[j] - 1) for j in book if j in paid])
    return pd.Series(line, index=D.dates[: D.end + 1]).dropna()


def a_year(q: pd.Series) -> float:
    return 100 * ((q.iloc[-1] / q.iloc[0]) ** (365.25 / (q.index[-1] - q.index[0]).days) - 1)


def fall(q: pd.Series) -> float:
    return 100 * max_drawdown(q)


def monthly(q: pd.Series) -> pd.Series:
    """Log return a month, the first counted from the first fill."""
    x = np.log(q).resample("ME").last()
    x = pd.concat([pd.Series([np.log(q.iloc[0])], index=[q.index[0] - pd.offsets.MonthBegin(1)]), x[x.index >= q.index[0].normalize()]])
    d = x.diff().dropna()
    return d.loc["1999-07":"2026-11"]


def base() -> None:
    q = simulate()
    print(f"live rule {a_year(q):.2f}% a year, deepest fall {fall(q):.1f}% ({q.index[0]:%d %b %Y} to {q.index[-1]:%d %b %Y}); the page: 27.2 and 64.7")


if __name__ == "__main__":
    D = Data(Path(sys.argv[2]))
    if sys.argv[1] == "base":
        base()
    else:
        import monte_carlo_report as mr
        mr.D = D
        mr.main(sys.argv[1], *sys.argv[3:])
