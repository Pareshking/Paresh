"""Reads what full_test.py ran, as docs/archive/S329_TEST_PLAN_2026-12-24.md fixed beforehand (S329). Read-only research.

    python scripts/research/full_report.py OUT effects           what each level adds on average, the halves, the other lists, pairs of rules
    python scripts/research/full_report.py OUT walk              each January choose on the years before, trade the year after
    python scripts/research/full_report.py OUT luck              odds that the best set is luck
    python scripts/research/full_report.py OUT finalists DIR LIST  every output of the plan's section 4, for the rule sets in OUT/finalists.json
"""
from __future__ import annotations

import itertools
import json
import logging
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import full_test as ft  # noqa: E402
import strategy_lab as sl  # noqa: E402
import strategy_lab_highs as highs  # noqa: E402
import strategy_lab_runs as runs  # noqa: E402

END = runs.END
SAMPLES = {"N500 10-17": ("nifty_500", "2010-01-01", "2017-12-31"), "N500 18-26": ("nifty_500", "2018-01-01", END), "Mid 16-26": ("nifty_midcap_150", "2016-04-01", END),
           "Small 16-26": ("nifty_smallcap_250", "2016-04-01", END), "Micro 21-26": ("nifty_microcap_250", "2021-11-01", END), "TM 21-26": ("nifty_total_market", "2021-11-01", END)}
CHOSEN_ON, CONFIRMED_ON = ["N500 10-17", "N500 18-26"], ["Mid 16-26", "Small 16-26", "Micro 21-26"]
PAIRS = [("when", "sell below average"), ("when", "sell below high"), ("sell below high", "sell below average"), ("no most traded", "no wildest"),
         ("sector strength", "against sector"), ("market", "sell below average"), ("keep", "sell below average"), ("stocks", "size")]


def curves(out: Path, key: str) -> pd.DataFrame | None:
    f = out / f"curves_{key}.pkl"
    return pd.read_pickle(f) if f.exists() else None


def yearly(c: pd.DataFrame, a, b) -> pd.Series:
    x = c.loc[pd.Timestamp(a) - pd.Timedelta(days=32):b]
    y = np.exp((x.iloc[-1] - x.iloc[0]) * 12 / (len(x) - 1)) - 1
    return 100 * y.groupby(level=0).mean()


def sets(index) -> pd.DataFrame:
    s = pd.DataFrame(ft.draws(max(int(i) for i in index) + 1))
    s.index = s.index.astype(str)
    return s.loc[list(index)]


def design(s: pd.DataFrame) -> pd.DataFrame:
    x = pd.concat({k: pd.get_dummies(s[k].map(str), dtype=float).drop(columns=str(ft.LIVE[k])) for k in ft.SPACE}, axis=1)
    x.columns = [f"{a}: {b}" for a, b in x.columns]
    return x


def fit(x: pd.DataFrame, y: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series, np.ndarray]:
    a = np.c_[np.ones(len(x)), x.to_numpy()]
    beta = np.linalg.lstsq(a, y.to_numpy(), rcond=None)[0]
    left = y.to_numpy() - a @ beta
    se = np.sqrt(np.outer(np.diag(np.linalg.pinv(a.T @ a)), (left ** 2).sum(0) / (len(a) - a.shape[1])))
    share = 1 - (left ** 2).sum(0) / ((y - y.mean()) ** 2).to_numpy().sum(0)
    return pd.DataFrame(beta[1:], x.columns, y.columns), pd.Series(se[1:].mean(1), x.columns), share


def results(out: Path) -> pd.DataFrame:
    got = {}
    for nm, (key, a, b) in SAMPLES.items():
        c = curves(out, key)
        if c is not None:
            got[nm] = yearly(c, a, b)
    return pd.DataFrame(got)


def effects(out: Path) -> None:
    y = results(out)
    known, y = y[~y.index.str.isdigit()], y[y.index.str.isdigit()].dropna()
    s = sets(y.index)
    print(len(y), "rule sets, % a year after costs and tax\n", y.quantile([.05, .25, .5, .75, .95]).round(1).to_string())
    print("\nknown rules\n", known.round(1).to_string(), "\nshare of the sets they beat, %\n",
          known.apply(lambda c: 100 * (c.to_numpy()[:, None] > y[c.name].to_numpy()).mean(1)).round(0).to_string())
    print("\nhow the samples agree on the rule sets (correlation)\n", y.corr().round(2).to_string())
    e, noise, share = fit(design(s), y)
    e["chosen on"], e["noise"] = e[CHOSEN_ON].mean(axis=1), noise
    there = [c for c in CONFIRMED_ON if c in y]
    e["kept"] = (e[CHOSEN_ON] > 0).all(axis=1) & (e["chosen on"] > 2 * e.noise)
    e["confirmed"] = (e[there] > 0).sum(axis=1)
    print("\nwhat each level adds over the live record's, everything else at random, points a year; `kept` by the Nifty 500 alone, `confirmed` on", len(there), "other lists\n",
          e.round(2).to_string(), "\nshare of the differences the levels explain", share.round(2))
    for a, b in PAIRS:
        t = pd.concat([y[CHOSEN_ON].mean(axis=1).rename("v"), s[[a, b]]], axis=1).pivot_table(index=a, columns=b, values="v")
        u = pd.concat([y[there].mean(axis=1).rename("v"), s[[a, b]]], axis=1).pivot_table(index=a, columns=b, values="v")
        print(f"\n{a} against {b}: Nifty 500, then the other lists\n", pd.concat({"N500": t, "others": u}, axis=1).round(1).to_string())


def walk(out: Path, first: int = 2014) -> None:
    """Each January: fit the average effects on the years before, take the rule set they rate highest, trade it for the year. No choice sees its own year."""
    for key in ("nifty_500", "nifty_midcap_150", "nifty_smallcap_250"):
        c = curves(out, key)
        if c is None:
            continue
        mine = [i for i in c.columns.get_level_values(0).unique() if i.isdigit()]
        m = c.T.groupby(level=0).mean().T
        x, begin = design(sets(mine)), max(first, m.index[0].year + 4)
        rows, picks = {}, {}
        for year in range(begin, 2027):
            past, now = yearly(c, m.index[0] + pd.Timedelta(days=31), f"{year - 1}-12-31"), yearly(c, f"{year}-01-01", min(pd.Timestamp(f"{year}-12-31"), pd.Timestamp(END)))
            part = (len(m.loc[f"{year}"]) / 12)
            now = 100 * ((1 + now / 100) ** part - 1)
            e, noise, _ = fit(x, past.loc[mine].to_frame("v"))
            guess = pd.Series(x.to_numpy() @ e["v"].to_numpy(), x.index)
            pick, best = guess.idxmax(), past.loc[mine].idxmax()
            top = guess.nlargest(20).index
            rows[year] = {"chosen by average effects": now[pick], "its 20 best, mean": now[top].mean(), "best past run": now[best], "middle of all sets": now[mine].median(),
                          **{k: now[k] for k in ft.KNOWN}}
            picks[year] = ft.draws(int(pick) + 1)[int(pick)]
        r = pd.DataFrame(rows).T
        months = len(m.loc[f"{begin}":])
        print(f"\n{key}: % in each year, after tax, chosen on the years before\n", r.round(1).to_string(), "\na year\n",
              (100 * ((1 + r / 100).prod() ** (12 / months) - 1)).round(1).to_string())
        if key == "nifty_500":
            p = pd.DataFrame(picks).T
            print("\nhow often each level was chosen\n", "\n".join(f"  {k}: {p[k].map(str).value_counts().to_dict()}" for k in p))


def luck(out: Path, blocks: int = 16) -> None:
    """The best of many: how often the best of half the time is below the middle in the rest, and the lead that luck alone would give the best set."""
    for key in dict.fromkeys(k for k, *_ in SAMPLES.values()):
        c = curves(out, key)
        if c is None:
            continue
        r = c.diff().dropna(how="all").T.groupby(level=0).mean().T
        mine = [i for i in r if i.isdigit()]
        x = r[mine].to_numpy()
        parts = np.array([x[p].sum(0) for p in np.array_split(np.arange(len(x)), blocks)])
        below, agree, lost = [], [], []
        for pick in itertools.combinations(range(blocks), blocks // 2):
            inside = parts[list(pick)].sum(0)
            outside = parts.sum(0) - inside
            w = inside.argmax()
            below.append((outside < outside[w]).mean() < 0.5)
            agree.append(np.corrcoef(inside, outside)[0, 1])
            lost.append((outside[w] - np.median(outside)) / (len(x) / 24))
        gap = r[mine].sub(r["today"], axis=0)
        t = gap.mean() / gap.std() * len(gap) ** 0.5
        rng = np.random.default_rng(1)                                     # what the best t would be if no set had any lead: months' signs flipped in blocks of 6
        g = (gap - gap.mean()).to_numpy()
        best = []
        for _ in range(300):
            flip = np.repeat(rng.choice([-1, 1], len(g) // 6 + 1), 6)[:len(g)]
            z = g * flip[:, None]
            best.append((z.mean(0) / z.std(0) * len(g) ** 0.5).max())
        print(f"{key}: best of half the time is below the middle later {100 * np.mean(below):.0f}% of the time; the best keeps {100 * np.mean(lost):.1f} points a year over the middle; "
              f"halves agree {np.mean(agree):.2f}. Lead over today's rules: best t {t.max():.1f}, luck alone gives the best set {np.quantile(best, .5):.1f} usually and {np.quantile(best, .95):.1f} once in 20;"
              f" known rules' t {({k: round(float((r[k] - r['today']).mean() / (r[k] - r['today']).std() * len(r) ** .5), 1) for k in ft.KNOWN if k != 'today'})}")


# ── the plan's section 4, for a few finalists ────────────────────────────

def spells(e: pd.Series) -> int:
    under = (e < e.cummax()).to_numpy()
    longest = start = 0
    for i, u in enumerate(under):
        if not u:
            longest, start = max(longest, (e.index[i] - e.index[start]).days), i
    return max(longest, (e.index[-1] - e.index[start]).days)


def gain_pain(r: pd.Series) -> float:
    """All gains over all losses: 2 means two rupees made for each one lost. Months or trades alike."""
    return float(r[r > 0].sum() / -r[r < 0].sum()) if (r < 0).any() else np.nan


def finalists(out: Path, folder: str, key: str) -> None:
    ft.F = f = ft.Field(folder, key)
    lab = f.lab
    rules = {"today": ft.LIVE, "sell later": ft.LATER, **json.loads((out / "finalists.json").read_text())}
    index = highs.index_close(key).reindex(lab.dates[:f.end]).ffill().iloc[lab.start - 1:]
    net, gross, logs = {}, {}, {}
    for nm, s in rules.items():
        logs[nm], net[nm], gross[nm] = [], [], []
        for k in range(5):
            log: list = []
            net[nm].append(ft.simulate(s, k))
            gross[nm].append(ft.simulate(s, k, tax=False, log=log))
            logs[nm].append(log)
    show = lambda title, d: print(f"\n## {title}\n", (pd.DataFrame(d) if not isinstance(d, pd.DataFrame) else d).round(2).to_string(), flush=True)   # noqa: E731
    mean = lambda fn, es: float(np.mean([fn(e) for e in es]))   # noqa: E731

    print(f"# {key}, {lab.dates[lab.start]:%d %b %Y} to {lab.dates[f.end - 1]:%d %b %Y}, five review days averaged")
    head = {}
    for nm in rules:
        x = pd.DataFrame([r for log in logs[nm] for r in log], columns=["j", "buy", "sell", "ret"])
        g, m = gross[nm], [e.resample("ME").last().pct_change().dropna() for e in gross[nm]]
        head[nm] = {"a year before tax": 100 * mean(sl.cagr, g), "after tax": 100 * mean(sl.cagr, net[nm]), "lowest review day": 100 * min(sl.cagr(e) for e in net[nm]),
                    "highest": 100 * max(sl.cagr(e) for e in net[nm]), "volatility": 100 * mean(lambda e: e.pct_change().std() * 252 ** .5, g), "deepest fall": 100 * mean(lambda e: (e / e.cummax() - 1).min(), g),
                    "longest under water, days": mean(spells, g), "worst month": 100 * np.mean([r.min() for r in m]), "worst quarter": 100 * mean(lambda e: e.resample("QE").last().pct_change().min(), g),
                    "months gain/pain": np.mean([gain_pain(r) for r in m]), "trades a year": len(x) / 5 / ((lab.dates[f.end - 1] - lab.dates[lab.start]).days / 365.25), "won %": 100 * (x.ret > 0).mean(),
                    "avg gain": 100 * x.ret[x.ret > 0].mean(), "avg loss": 100 * x.ret[x.ret <= 0].mean(), "trades gain/pain": gain_pain(x.ret), "lost over 20%, %": 100 * (x.ret < -.2).mean(),
                    "worst twentieth": 100 * x.ret.nsmallest(max(len(x) // 20, 1)).mean(), "after tax, 0.6% cost": 100 * np.mean([sl.cagr(ft.simulate(rules[nm], k, cost=.003)) for k in range(5)]),
                    "after tax, 1.0% cost": 100 * np.mean([sl.cagr(ft.simulate(rules[nm], k, cost=.005)) for k in range(5)]), "after tax, fills a day late": 100 * np.mean([sl.cagr(ft.simulate(rules[nm], k, delay=2)) for k in range(5)]),
                    "days that need action a year": np.mean([len({t for r in log for t in (r[1], r[2])}) for log in logs[nm]]) / ((lab.dates[f.end - 1] - lab.dates[lab.start]).days / 365.25)}
        kept = []
        for k in range(5):
            best = sorted(logs[nm][k], key=lambda r: -r[3])[:10]
            kept.append(sl.cagr(ft.simulate(rules[nm], k, drop=frozenset((r[0], r[1]) for r in best))))
        head[nm]["after tax, without its ten best trades"] = 100 * np.mean(kept)
    show("Return, pain and practice", head)

    series = {**{nm: pd.concat([np.log(e) for e in net[nm]], axis=1).mean(axis=1) for nm in rules}, "index": np.log(index.dropna())}
    logs_m = pd.DataFrame({k: v.resample("ME").last() for k, v in series.items()}).diff().dropna(how="all")
    yr = 100 * (np.exp(logs_m.groupby(logs_m.index.year).sum(min_count=1)) - 1)
    show("Each year, % after tax (index without tax)", yr)
    base = logs_m["today"]
    stop = {}
    for nm in [r for r in rules if r != "today"] + ["index"]:
        gap = (logs_m[nm] - base).dropna()
        y = 100 * gap.groupby(gap.index.year).sum()
        x = np.arange(len(gap)) / 12
        slope, se = line(x, gap.to_numpy())
        roll = gap.rolling(36).mean() * 1200
        stop[nm] = {"lead over today a year": 1200 * gap.mean(), "t": t_of(gap), "years ahead %": 100 * (y > 0).mean(), "largest year's share of the lead %": 100 * y.max() / y.sum() if y.sum() > 0 else np.nan,
                    "since 2022, a year": 1200 * gap.loc["2022":].mean(), "since 2024, a year": 1200 * gap.loc["2024":].mean(), "trend of the lead, points a year each year": 1200 * slope, "trend t": slope / se,
                    "rolling 3-year lead now": roll.iloc[-1], "its lowest": roll.min(), "its middle": roll.median(), "last break": breaks(gap),
                    **{f"{a}-{b % 100}": 1200 * gap.loc[f"{a}":f"{b}"].mean() for a, b in ((2010, 2012), (2013, 2015), (2016, 2018), (2019, 2021), (2022, 2024), (2025, 2026)) if len(gap.loc[f"{a}":f"{b}"]) > 6}}
    show("Has it stopped working? Lead over today's rules, points a year after tax", stop)
    against = {}
    for nm in rules:
        gap = (logs_m[nm] - logs_m["index"]).dropna()
        against[nm] = {"lead over the index a year": 1200 * gap.mean(), "t": t_of(gap), **{f"{a}-{b % 100}": 1200 * gap.loc[f"{a}":f"{b}"].mean() for a, b in ((2010, 2012), (2013, 2015), (2016, 2018), (2019, 2021), (2022, 2024), (2025, 2026)) if len(gap.loc[f"{a}":f"{b}"]) > 6},
                       "rolling 3-year lead now": 1200 * gap.rolling(36).mean().iloc[-1], "3-year leads below zero %": 100 * (gap.rolling(36).mean().dropna() < 0).mean()}
    show("Lead over the index, points a year; the book after tax, the index untaxed", against)
    before = pd.DataFrame({nm: pd.concat([np.log(e).resample("ME").last().diff() for e in gross[nm]], axis=1).mean(axis=1) for nm in rules}).dropna(how="all")
    fair = {}
    for nm in rules:
        gap = (before[nm] - logs_m["index"]).dropna()
        roll = 1200 * gap.rolling(36).mean().dropna()
        fair[nm] = {"lead a year": 1200 * gap.mean(), "t": t_of(gap), **{str(y): 100 * v for y, v in gap.groupby(gap.index.year).sum().items()}, "rolling 3-year lead now": roll.iloc[-1],
                    "3-year leads this low or lower %": 100 * (roll <= roll.iloc[-1]).mean(), "its lowest": roll.min(), "months to its last high": len(gap) - 1 - int(gap.cumsum().to_numpy().argmax()), "last break": breaks(gap)}
    show("Is momentum itself still working? Both sides before tax, points a year over the index", fair)
    blend = {nm: sum(e / e.iloc[0] for e in net[nm]) / 5 for nm in rules}                         # five accounts, one started on each review day
    show("The same rules run as five part-books, one on each review day, after tax", {nm: {"a year": 100 * sl.cagr(e), "volatility": 100 * e.pct_change().std() * 252 ** .5, "deepest fall": 100 * (e / e.cummax() - 1).min()} for nm, e in blend.items()})
    show("Months gain/pain in each year, before tax", {nm: pd.concat([e.resample("ME").last().pct_change() for e in gross[nm]], axis=1).mean(axis=1).groupby(lambda d: d.year).apply(gain_pain) for nm in rules})
    tr = {nm: pd.DataFrame([r for log in logs[nm] for r in log], columns=["j", "buy", "sell", "ret"]) for nm in rules}
    show("Trades gain/pain by the year bought", {nm: x.groupby(lab.dates[x.buy].year).ret.apply(gain_pain) for nm, x in tr.items()})

    season = {}
    for nm in [*rules, "index"]:
        r = logs_m[nm].dropna()
        season[nm] = {pd.Timestamp(2000, m, 1).strftime("%b"): 100 * r[r.index.month == m].mean() for m in range(1, 13)}
    show("Seasonality: average month, %", pd.DataFrame(season))
    sure = {}
    for nm in rules:
        r = (logs_m[nm] - logs_m["index"]).dropna()
        for m in range(1, 13):
            x = r[r.index.month == m]
            a, b = x[x.index.year < 2018].mean(), x[x.index.year >= 2018].mean()
            sure[nm, pd.Timestamp(2000, m, 1).strftime("%b")] = f"{100 * x.mean():.1f} (t {t_of(x):.1f}){' both halves' if np.sign(a) == np.sign(b) else ''}"
    show("Lead over the index by month, %, t and whether both halves agree", pd.Series(sure).unstack(0).reindex([pd.Timestamp(2000, m, 1).strftime("%b") for m in range(1, 13)]))
    show("Trades gain/pain by the month bought", {nm: x.groupby(lab.dates[x.buy].month).ret.apply(gain_pain) for nm, x in tr.items()})

    m_end = pd.Series(np.arange(f.end), lab.dates[:f.end]).resample("ME").last().dropna().astype(int)
    v = pd.Series(lab.logret.mean(1, where=lab.member & np.isfinite(lab.logret))).rolling(60).std().to_numpy()
    small = index_gap(lab, f.end)
    states = pd.DataFrame({"trend": np.where(f.market[m_end], "above its 200-day line", "below"), "breadth": pd.cut(f.breadth[m_end], [-1, 1 / 3, 2 / 3, 1.01], labels=["narrow", "mixed", "broad"]).astype(str),
                           "volatility": pd.cut(pd.Series(v[m_end]).rank(pct=True), [0, 1 / 3, 2 / 3, 1], labels=["calm", "middle", "wild"]).astype(str).to_numpy(),
                           "small stocks, last 6 months": np.where(small[m_end] > 0, "leading", "lagging"),
                           "index P/E in its past": state_pe(m_end.index)}, index=m_end.index).shift(1)
    rows = {}
    for name in states:
        for level, d in states.groupby(name).groups.items():
            d = d.intersection(logs_m.index)
            rows[name, level] = {"months": len(d), **{nm: 1200 * logs_m.loc[d, nm].mean() for nm in [*rules, "index"]}}
    show("The market's state at the month's start, % a year in the months that followed, after tax", pd.DataFrame(rows).T)

    freq = {}
    for nm in rules:
        d = {}
        for label, rule in (("days", None), ("weeks", "W"), ("months", "ME"), ("quarters", "QE")):
            for other in ("index", "today"):
                if other == nm:
                    continue
                pair = pd.concat([series[nm], series[other]], axis=1).dropna()
                pair = pair.resample(rule).last() if rule else pair
                d[f"{label} ahead of {other} %"] = 100 * (pair.diff().dropna().pipe(lambda p: p.iloc[:, 0] - p.iloc[:, 1]) > 0).mean()
        for y in (1, 3, 5):
            own = pd.concat([np.log(e).diff(248 * y).dropna() for e in net[nm]], axis=1).stack()
            per = 100 * (np.exp(own / y) - 1)
            d |= {f"{y}Y worst": per.min(), f"{y}Y middle": per.median(), f"{y}Y made money %": 100 * (per > 0).mean()}
            for other in ("index", "today"):
                if other != nm:
                    w = (series[nm].diff(248 * y) - series[other].reindex(series[nm].index).diff(248 * y)).dropna()
                    d[f"{y}Y ahead of {other} %"] = 100 * (w > 0).mean()
        freq[nm] = d
    show("Days, weeks, months, and every rolling 1, 3 and 5 years (daily starts), after tax", freq)

    sector, size, exits = {}, {}, {}
    for nm, x in tr.items():
        g = x.groupby([f.groups[q] for q in f.sector[x.j]]).ret
        sector[nm + ", trades"], sector[nm + ", gain/pain"], sector[nm + ", share of gains %"] = g.count() / 5, g.apply(gain_pain), 100 * g.sum() / x.ret.sum()
        value = lab.value.rolling(20, min_periods=10).median().to_numpy()[x.buy - 1, x.j]
        for book in (1, 10):
            size[f"Rs {book} crore: share of a day's trade, middle / top tenth %", nm] = f"{100 * np.nanmedian(book / rules[nm]['stocks'] / value):.2f} / {100 * np.nanquantile(book / rules[nm]['stocks'] / value, .9):.1f}"
        s = rules[nm]
        i, j = x.sell.to_numpy() - 1, x.j.to_numpy()
        broke = pd.DataFrame({"high": f.fall[i, j] > s["sell below high"], "average": ~f.over[s["sell below average"]][i, j] if s["sell below average"] else False, "index": ~lab.member[i, j]})
        why = broke.apply(lambda r: " + ".join(k for k in r.index if r[k]) or "rank, sector or place", axis=1)
        for m, h in (("1M", 21), ("3M", 63)):
            ok = x.sell + h < len(lab.dates)
            go = np.full(len(x), np.nan)
            go[ok] = f.px[(x.sell + h)[ok], j[ok]] / f.px[x.sell[ok], j[ok]] - 1
            x["after " + m] = go
        bought = x.groupby("buy").apply(lambda g: g.j.unique().tolist(), include_groups=False)
        new = [np.mean(f.px[t + 21, bought[t]] / f.px[t, bought[t]] - 1) if t in bought.index and t + 21 < len(lab.dates) else np.nan for t in x.sell]
        x["new 1M"], x["why"] = new, why.to_numpy()
        for r, g in x.groupby("why"):
            both = g.dropna(subset=["after 1M", "new 1M"])
            exits[nm, r] = {"share of sales %": 100 * len(g) / len(x), "own trade": 100 * g.ret.mean(), "stock's next month": 100 * g["after 1M"].mean(), "its replacement's": 100 * both["new 1M"].mean(),
                            "right %": 100 * (both["new 1M"] > both["after 1M"]).mean() if len(both) else np.nan, "stock's next 3 months": 100 * g["after 3M"].mean()}
    show("By sector", pd.DataFrame(sector).sort_values("today, trades", ascending=False))
    show("Exits: every rule broken at the sale", pd.DataFrame(exits).T)
    show("Can it be traded?", pd.Series(size).unstack())
    pd.DataFrame(series).to_pickle(out / f"daily_{key}.pkl")
    pd.concat({nm: x.assign(stock=lab.cols[x.j], bought=lab.dates[x.buy], sold=lab.dates[x.sell]).drop(columns=["j", "buy", "sell"]) for nm, x in tr.items()}).to_csv(out / f"trades_{key}.csv")


def index_gap(lab: sl.Lab, end: int) -> np.ndarray:
    """The smaller half of the list against the larger half by traded value, last six months."""
    r, big = lab.logret, lab.pct_value > 0.5
    ok = lab.member & np.isfinite(r)
    a = np.where((ok & ~big).any(1), np.where(ok & ~big, r, 0).sum(1) / np.maximum((ok & ~big).sum(1), 1), 0)
    b = np.where((ok & big).any(1), np.where(ok & big, r, 0).sum(1) / np.maximum((ok & big).sum(1), 1), 0)
    return pd.Series(a - b).rolling(126).sum().fillna(0).to_numpy()


def state_pe(days: pd.DatetimeIndex) -> np.ndarray:
    """The Nifty 500's P/E against its own past at each month's end (from 2013), in thirds. The index changed to group earnings in 2021."""
    d = pd.read_parquet(sl.ROOT / "data" / "nse_indices_history.parquet", columns=["date", "key", "pe"])
    s = d[d.key == "nifty_500"].assign(date=lambda x: pd.to_datetime(x.date)).set_index("date").pe.sort_index()
    rank = s.expanding(250).apply(lambda x: (x <= x[-1]).mean(), raw=True).reindex(days, method="ffill")
    return pd.cut(rank, [0, 1 / 3, 2 / 3, 1], labels=["cheap", "middle", "dear"]).astype(str).to_numpy()


def t_of(x: pd.Series) -> float:
    return float(x.mean() / x.std() * len(x) ** 0.5) if len(x) > 2 else np.nan


def line(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    a = np.c_[np.ones(len(x)), x]
    b = np.linalg.lstsq(a, y, rcond=None)[0]
    return b[1], float(np.sqrt(((y - a @ b) ** 2).sum() / (len(x) - 2) / ((x - x.mean()) ** 2).sum()))


def breaks(gap: pd.Series) -> str:
    """The month at which the lead's average changed most (CUSUM), and its size against chance: over 1.36 is once in 20."""
    x = gap - gap.mean()
    c = x.cumsum() / (gap.std() * len(gap) ** 0.5)
    return f"{c.abs().idxmax():%b %Y} ({c.abs().max():.2f})"


if __name__ == "__main__":
    warnings.filterwarnings("ignore")
    logging.disable(logging.WARNING)
    where, what = Path(sys.argv[1]), sys.argv[2]
    pd.set_option("display.width", 250, "display.max_columns", 60, "display.max_rows", 400)
    if what == "finalists":
        finalists(where, sys.argv[3], sys.argv[4])
    else:
        {"effects": effects, "walk": walk, "luck": luck}[what](where)
