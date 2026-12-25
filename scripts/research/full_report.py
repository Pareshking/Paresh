"""Reads what full_test.py ran, as docs/archive/S329_TEST_PLAN_2026-12-24.md fixed beforehand (S329). Read-only research.

    python scripts/research/full_report.py OUT effects           what each level adds on average, its error from the months, the other lists, pairs of rules
    python scripts/research/full_report.py OUT halves            chosen on one half of the stocks, traded on the other
    python scripts/research/full_report.py OUT walk              each January choose on the years before, trade the year after
    python scripts/research/full_report.py OUT luck              odds that the best set is luck
    python scripts/research/full_report.py OUT together          the finalists beside each other on every list, against "sell later"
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

from src.engine.metrics import drawdown  # noqa: E402

END = runs.END
SAMPLES = {"N500 10-17": ("nifty_500", "2010-01-01", "2017-12-31"), "N500 18-26": ("nifty_500", "2018-01-01", END), "Mid 16-26": ("nifty_midcap_150", "2016-04-01", END),
           "Small 16-26": ("nifty_smallcap_250", "2016-04-01", END), "Micro 21-26": ("nifty_microcap_250", "2021-11-01", END), "TM 21-26": ("nifty_total_market", "2021-11-01", END)}
CHOSEN_ON, OUTSIDE = ["N500 10-17", "N500 18-26"], ["Micro 21-26"]      # the Midcap 150 and Smallcap 250 are inside the Nifty 500
BLOCK, DRAWS = 12, 2000
PAIRS = [("when", "sell below average"), ("when", "sell below high"), ("sell below high", "sell below average"), ("no most traded", "no wildest"),
         ("sector strength", "against sector"), ("market", "when"), ("against sector", "sector cap"), ("keep", "sell below average"), ("stocks", "size")]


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


def by_set(c: pd.DataFrame) -> pd.DataFrame:
    """Months by rule set: the mean of its five review days, in logs, after costs and tax."""
    return c.diff().iloc[1:].dropna(how="all").T.groupby(level=0).mean().T


def monthly_effects(c: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """What each level adds over the live record's, month by month: the average over the sets that carry it, the other rules held even."""
    r = by_set(c)
    mine = [i for i in r if i.isdigit()]
    x = design(sets(mine))
    a = np.linalg.pinv(np.c_[np.ones(len(x)), x.to_numpy()])
    return pd.DataFrame(r[mine].to_numpy() @ a.T[:, 1:], r.index, x.columns), r


def resamples(months: int, seed: int = 7) -> np.ndarray:
    """Histories made of this one's 12-month blocks (wrapped round), the same months for everything compared."""
    rng = np.random.default_rng(seed)
    start = rng.integers(0, months, (DRAWS, months // BLOCK + 1))
    return ((start[:, :, None] + np.arange(BLOCK)) % months).reshape(DRAWS, -1)[:, :months]


def effects(out: Path) -> None:
    y = results(out)
    known, y = y[~y.index.str.isdigit()], y[y.index.str.isdigit()].dropna()
    print(len(y), "rule sets, % a year after costs and tax\n", y.quantile([.05, .25, .5, .75, .95]).round(1).to_string())
    print("\nknown rules\n", known.round(1).to_string(), "\nshare of the sets they beat, %\n",
          known.apply(lambda c: 100 * (c.to_numpy()[:, None] > y[c.name].to_numpy()).mean(1)).round(0).to_string())
    print("\nhow the samples agree on the rule sets (correlation)\n", y.corr().round(2).to_string())
    e, _ = monthly_effects(curves(out, "nifty_500"))
    draw = e.to_numpy()[resamples(len(e))].mean(1) * 1200                             # DRAWS x levels
    mean = e.mean() * 1200
    centred = (draw - mean.to_numpy()) / draw.std(0, ddof=0)
    table = pd.DataFrame({"adds, points a year": mean, "error": draw.std(0, ddof=0), "t": mean / draw.std(0, ddof=0), "positive in % of histories": 100 * (draw > 0).mean(0),
                          "2010-17": 1200 * e.loc[:"2017"].mean(), "2018-26": 1200 * e.loc["2018":].mean(), "since 2022": 1200 * e.loc["2022":].mean()})
    bar = np.quantile(np.abs(centred).max(1), [.5, .95])
    c = curves(out, "nifty_500")                                                     # a reviewer's point: sets that buy what they would sell the next day
    s = sets([i for i in c.columns.get_level_values(0).unique() if i.isdigit()])
    plain = s.index[s.when.isin(["monthly", "weekly"]) & (s["buy within"] <= s["sell below high"]) & ~((s["buy above"] == 200) & s["sell below average"].isin([50, 100]))]
    e2 = monthly_effects(c.loc[:, c.columns.get_level_values(0).isin(plain)])[0]
    table[f"only reviewed, consistent sets ({len(plain)})"], table["their t"] = 1200 * e2.mean(), e2.mean() / e2.to_numpy()[resamples(len(e2))].mean(1).std(0, ddof=0)
    for nm, (key, *_rest) in SAMPLES.items():
        c = curves(out, key)
        if c is not None and nm not in CHOSEN_ON:
            table[nm] = 1200 * monthly_effects(c)[0].mean()
    print("\nwhat each level adds over the live record's, everything else at random (Nifty 500; error from 12-month blocks)\n", table.round(2).to_string())
    print(f"\nthe largest |t| that luck gives among all {len(mean)} levels: {bar[0]:.1f} usually, {bar[1]:.1f} once in 20. Levels beyond it: "
          + (", ".join(table.index[table.t.abs() > bar[1]]) or "none"))
    table.to_pickle(out / "effects.pkl")
    s = sets(y.index)
    for a, b in PAIRS:
        both = pd.concat([y[c].rename("v").to_frame().join(s[[a, b]]).pivot_table(index=a, columns=b, values="v") for c in ("N500 10-17", "N500 18-26")], keys=["2010-17", "2018-26"], axis=1)
        print(f"\n{a} against {b}, % a year after tax\n", both.round(1).to_string())


def pick(e: pd.DataFrame, floor: float) -> dict:
    """One level a rule: the one with the highest average effect, if it is positive in at least `floor` of resampled histories; else the live one."""
    draw, mean, chosen = e.to_numpy()[resamples(len(e))].mean(1), e.mean(), dict(ft.LIVE)
    sure = pd.Series((draw > 0).mean(0), e.columns)
    for rule, levels in ft.SPACE.items():
        names = {f"{rule}: {v}": v for v in levels[1:]}
        best = max(names, key=lambda k: mean[k])
        if mean[best] > 0 and sure[best] >= floor:
            chosen[rule] = names[best]
    return chosen


def changed(s: dict) -> str:
    return "; ".join(f"{k} {v if not isinstance(v, float) else round(v, 2)}" for k, v in s.items() if v != ft.LIVE[k]) or "the live rules"


def halves(out: Path, folder: str) -> None:
    """Choose on one half of the stocks, trade the other half: ten times, ten holdings each."""
    import full_test
    rows, chosen = [], {}
    for n in range(5):
        for a, b in (("A", "B"), ("B", "A")):
            ca, cb = curves(out, f"nifty_500_{n}{a}"), curves(out, f"nifty_500_{n}{b}")
            if ca is None or cb is None:
                continue
            e, ra = monthly_effects(ca)
            rb = by_set(cb)
            mine = [i for i in rb if i.isdigit()]
            rule = chosen[f"{n}{a}"] = pick(e, 0.90)
            full_test.F = ft.F = ft.Field(folder, f"nifty_500:{n}{b}")
            here = pd.concat([np.log(ft.simulate(rule, k)).resample("ME").last().diff() for k in range(5)], axis=1).mean(axis=1).dropna()
            best = ra[mine].mean().idxmax()
            row = {"chosen by average effects": here.mean(), "best run on the other half": rb[best].mean(), "middle of all sets": rb[mine].mean().median(), **{k: rb[k].mean() for k in ft.KNOWN}}
            rows.append({"split": f"{n}{a} to {n}{b}", **{k: 100 * (np.exp(12 * v) - 1) for k, v in row.items()}, "chosen": changed(rule)})
    r = pd.DataFrame(rows).set_index("split")
    print("% a year after tax on the half NOT used for choosing\n", r.drop(columns="chosen").round(1).to_string(), "\nmean\n", r.drop(columns="chosen").mean().round(1).to_string())
    print("\nwhat was chosen\n", "\n".join(f"  {i}: {v}" for i, v in r.chosen.items()))


def walk(out: Path) -> None:
    """Each January: the average effects on the years before give one level a rule; the nearest thing traded that year is that very set, run afresh."""
    c = curves(out, "nifty_500")
    r = by_set(c)
    mine = [i for i in r if i.isdigit()]
    x = design(sets(mine))
    rows, picks = {}, {}
    inverse = np.linalg.pinv(np.c_[np.ones(len(x)), x.to_numpy()]).T[:, 1:]
    e = pd.DataFrame(r[mine].to_numpy() @ inverse, r.index, x.columns)
    for year in range(2014, 2027):
        rule = pick(e.loc[:f"{year - 1}"], 0.90)
        now = pd.concat([np.log(ft.simulate(rule, k)).resample("ME").last().diff() for k in range(5)], axis=1).mean(axis=1).loc[f"{year}"]
        past = r[mine].loc[:f"{year - 1}"].mean()
        rows[year] = {"chosen by average effects": now.sum(), "best past run": r[past.idxmax()].loc[f"{year}"].sum(), "middle of all sets": r[mine].loc[f"{year}"].sum().median(), **{k: r[k].loc[f"{year}"].sum() for k in ft.KNOWN}}
        picks[year] = changed(rule)
    t = pd.DataFrame(rows).T
    print("% in each year after tax, chosen only on the years before\n", (100 * (np.exp(t) - 1)).round(1).to_string())
    months = {y: len(r.loc[f"{y}"]) for y in t.index}
    for first in (2014, 2016):
        print(f"a year from {first}\n", (100 * (np.exp(t.loc[first:].sum() * 12 / sum(v for k, v in months.items() if k >= first)) - 1)).round(1).to_string())
    print("\nwhat was chosen\n", "\n".join(f"  {k}: {v}" for k, v in picks.items()))
    print("\non all years:", changed(pick(e, 0.90)))
    print("\nleaving one year out, how often each choice changes:")
    whole, drop = pick(e, 0.90), {}
    for year in range(2010, 2027):
        other = pick(e[e.index.year != year], 0.90)
        drop[year] = "; ".join(f"{k} {other[k]}" for k in other if other[k] != whole[k]) or "no change"
    print("\n".join(f"  without {k}: {v}" for k, v in drop.items()))


def luck(out: Path, blocks: int = 16) -> None:
    """The best of many: how often the best of half the time is below the middle in the rest, and the lead that luck alone would give the best set."""
    for key in ('nifty_500', 'nifty_microcap_250', 'nifty_total_market'):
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
        gap = r[mine].sub(r["sell later"], axis=0)
        t = gap.mean() / gap.std(ddof=0) * (len(gap) - 1) ** 0.5
        rng = np.random.default_rng(1)                                     # what the best t would be if no set had any lead: months' signs flipped in blocks of 6
        g = (gap - gap.mean()).to_numpy()
        best = []
        for _ in range(300):
            flip = np.repeat(rng.choice([-1, 1], len(g) // 6 + 1), 6)[:len(g)]
            z = g * flip[:, None]
            best.append((z.mean(0) / z.std(0, ddof=0) * len(g) ** 0.5).max())
        print(f"{key}: best of half the time is below the middle later {100 * np.mean(below):.0f}% of the time; the best keeps {100 * np.mean(lost):.1f} points a year over the middle; "
              f"halves agree {np.mean(agree):.2f}. Lead over sell later: best t {t.max():.1f}, luck alone gives the best set {np.quantile(best, .5):.1f} usually and {np.quantile(best, .95):.1f} once in 20;"
              f" its own lead over today's rules t {t_of(r['sell later'] - r['today']):.1f}, the best mix's over sell later {t_of(r['best mix (S327)'] - r['sell later']):.1f}")


# ── the plan's section 4, for a few finalists ────────────────────────────

def spells(e: pd.Series) -> int:
    under = (drawdown(e) < 0).to_numpy()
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
    show = lambda title, d: print(f"\n## {title}\n", (pd.DataFrame(d) if not isinstance(d, pd.DataFrame) else d).map(lambda v: round(v, 2) if isinstance(v, float) else v).to_string(), flush=True)   # noqa: E731
    mean = lambda fn, es: float(np.mean([fn(e) for e in es]))   # noqa: E731

    print(f"# {key}, {lab.dates[lab.start]:%d %b %Y} to {lab.dates[f.end - 1]:%d %b %Y}, five review days averaged")
    head = {}
    for nm in rules:
        x = pd.DataFrame([r for log in logs[nm] for r in log], columns=["j", "buy", "sell", "ret"])
        g, m = gross[nm], [e.resample("ME").last().pct_change().dropna() for e in gross[nm]]
        head[nm] = {"a year before tax": 100 * mean(sl.cagr, g), "after tax": 100 * mean(sl.cagr, net[nm]), "after tax, all sold at the end": 100 * np.mean([sl.cagr(ft.simulate(rules[nm], k, close_out=True)) for k in range(5)]), "lowest review day": 100 * min(sl.cagr(e) for e in net[nm]),
                    "highest": 100 * max(sl.cagr(e) for e in net[nm]), "volatility": 100 * mean(lambda e: e.pct_change().std(ddof=0) * 252 ** .5, g), "deepest fall": 100 * mean(lambda e: drawdown(e).min(), g),
                    "longest under water, days": mean(spells, g), "worst month": 100 * np.mean([r.min() for r in m]), "worst quarter": 100 * mean(lambda e: e.resample("QE").last().pct_change().min(), g),
                    "months gain/pain": np.mean([gain_pain(r) for r in m]), "trades a year": len(x) / 5 / ((lab.dates[f.end - 1] - lab.dates[lab.start]).days / 365.25), "won %": 100 * (x.ret > 0).mean(),
                    "avg gain": 100 * x.ret[x.ret > 0].mean(), "avg loss": 100 * x.ret[x.ret <= 0].mean(), "trades gain/pain": gain_pain(x.ret), "lost over 20%, %": 100 * (x.ret < -.2).mean(),
                    "worst twentieth": 100 * x.ret.nsmallest(max(len(x) // 20, 1)).mean(), "after tax, 0.6% cost": 100 * np.mean([sl.cagr(ft.simulate(rules[nm], k, cost=.003)) for k in range(5)]),
                    "after tax, 1.0% cost": 100 * np.mean([sl.cagr(ft.simulate(rules[nm], k, cost=.005)) for k in range(5)]), "after tax, fills a day late": 100 * np.mean([sl.cagr(ft.simulate(rules[nm], k, delay=2)) for k in range(5)]),
                    "after tax, no trade at a price limit": 100 * np.mean([sl.cagr(ft.simulate(rules[nm], k, limits=True)) for k in range(5)]),
                    "after tax, cost 1.0 / 0.6 / 0.2% by traded value": 100 * np.mean([sl.cagr(ft.simulate(rules[nm], k, by_value=(.005, .003, .001))) for k in range(5)]),
                    "days that need action a year": np.mean([len({t for r in log for t in (r[1], r[2])}) for log in logs[nm]]) / ((lab.dates[f.end - 1] - lab.dates[lab.start]).days / 365.25)}
        kept = []
        for k in range(5):
            open_ = np.ones(lab.px.shape, bool)                                              # the stock may not be bought at any time in that trade
            for j, buy, sold, _ in sorted(logs[nm][k], key=lambda r: -r[3])[:10]:
                open_[buy - 1:sold, j] = False
            kept.append(sl.cagr(ft.simulate(rules[nm], k, gate=open_)))
        head[nm]["after tax, without its ten best trades"] = 100 * np.mean(kept)
        gains = x.groupby(f.sector[x.j]).ret.sum()
        gate = np.broadcast_to(f.sector != gains.idxmax(), lab.px.shape)
        head[nm]["after tax, without its best sector"] = 100 * np.mean([sl.cagr(ft.simulate(rules[nm], k, gate=gate)) for k in range(5)])
        head[nm]["its best sector"] = f.groups[int(gains.idxmax())]
    show("Return, pain and practice", head)

    series = {**{nm: pd.concat([np.log(e) for e in net[nm]], axis=1).mean(axis=1) for nm in rules}, "index": np.log(index.dropna()),
              "all members equally": equally(f)}
    logs_m = pd.DataFrame({k: v.resample("ME").last() for k, v in series.items()}).diff().dropna(how="all")
    yr = 100 * (np.exp(logs_m.groupby(logs_m.index.year).sum(min_count=1)) - 1)
    show("Each year, % after tax (index without tax)", yr)
    base = logs_m["today"]
    stop = {}
    for nm in [r for r in rules if r != "today"]:
        gap = (logs_m[nm] - base).dropna()
        y = 100 * gap.groupby(gap.index.year).sum()
        x = np.arange(len(gap)) / 12
        slope, se = line(x, gap.to_numpy())
        roll = gap.rolling(36).mean() * 1200
        stop[nm] = {"lead over today a year": 1200 * gap.mean(), "t": t_of(gap), "years ahead %": 100 * (y > 0).mean(), "largest year's share of the lead %": 100 * y.max() / y.sum() if y.sum() > 0 else np.nan,
                    "since 2022, a year": 1200 * gap.loc["2022":].mean(), "since 2024, a year": 1200 * gap.loc["2024":].mean(), "trend of the lead, points a year each year": 1200 * slope, "trend t": slope / se,
                    "without its best year, a year": 1200 * gap[gap.index.year != y.idxmax()].mean(), "rolling 3-year lead now": roll.iloc[-1], "its lowest": roll.min(), "its middle": roll.median(), "largest break": breaks(gap),
                    **{f"{a}-{b % 100}": 1200 * gap.loc[f"{a}":f"{b}"].mean() for a, b in ((2010, 2012), (2013, 2015), (2016, 2018), (2019, 2021), (2022, 2024), (2025, 2026)) if len(gap.loc[f"{a}":f"{b}"]) > 6}}
    show("Has it stopped working? Lead over today's rules, points a year after tax", stop)
    against = {}
    for nm in rules:
        gap = (logs_m[nm] - logs_m["index"]).dropna()
        against[nm] = {"lead over the index a year": 1200 * gap.mean(), "t": t_of(gap), **{f"{a}-{b % 100}": 1200 * gap.loc[f"{a}":f"{b}"].mean() for a, b in ((2010, 2012), (2013, 2015), (2016, 2018), (2019, 2021), (2022, 2024), (2025, 2026)) if len(gap.loc[f"{a}":f"{b}"]) > 6},
                       "rolling 3-year lead now": 1200 * gap.rolling(36).mean().iloc[-1], "3-year leads below zero %": 100 * (gap.rolling(36).mean().dropna() < 0).mean()}
    show("Lead over the index, points a year; the book after tax, the index untaxed", against)
    when = resamples(len(logs_m.dropna()))
    odds = {}
    for nm in rules:
        g = {o: (logs_m[nm] - logs_m[o]).dropna().to_numpy() for o in ("today", "sell later", "index", "all members equally") if o != nm}
        odds[nm] = {f"ahead of {o} in % of resampled histories": 100 * (v[when % len(v)].mean(1) > 0).mean() for o, v in g.items()}
    show("Odds after tax, 12-month blocks resampled", odds)
    before = pd.DataFrame({nm: pd.concat([np.log(e).resample("ME").last().diff() for e in gross[nm]], axis=1).mean(axis=1) for nm in rules}).dropna(how="all")
    for yard in ("index", "all members equally"):
        fair = {}
        for nm in rules:
            gap = (before[nm] - logs_m[yard]).dropna()
            roll, x = 1200 * gap.rolling(36).mean().dropna(), gap.to_numpy()
            three = x[resamples(len(x))[:, :36]].mean(1) * 1200
            cut = int((gap.index < "2022").sum())
            fair[nm] = {"lead a year": 1200 * gap.mean(), "t": t_of(gap), **{str(y): 100 * v for y, v in gap.groupby(gap.index.year).sum().items()}, "to 2021": 1200 * gap.iloc[:cut].mean(), "since 2022": 1200 * gap.iloc[cut:].mean(),
                        "smallest change this history could show": 2.8 * 1200 * gap.std(ddof=0) * (1 / max(cut, 1) + 1 / max(len(gap) - cut, 1)) ** .5, "rolling 3-year lead now": roll.iloc[-1], "its lowest": roll.min(),
                        "ALARM: 3-year lead below": np.quantile(three, .05), "months since its high": len(gap) - 1 - int(gap.cumsum().to_numpy().argmax()), "largest break (1.36 is once in 20)": breaks(gap)}
        show(f"Is momentum itself still working? Before tax, points a year over: {yard}", fair)
    ladder(f, rules, logs_m, show)
    funds(logs_m, before, rules, show)
    blend = {nm: sum(e / e.iloc[0] for e in net[nm]) / 5 for nm in rules}                         # five accounts, one started on each review day
    show("The same rules run as five part-books, one on each review day, after tax", {nm: {"a year": 100 * sl.cagr(e), "volatility": 100 * e.pct_change().std(ddof=0) * 252 ** .5, "deepest fall": 100 * drawdown(e).min()} for nm, e in blend.items()})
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

    named = {"April": [4], "March": [3], "quarter-ends (Mar, Jun, Sep, Dec)": [3, 6, 9, 12], "results months (Jan, Apr, May, Jul, Aug, Oct, Nov)": [1, 4, 5, 7, 8, 10, 11], "the month before the Budget (Jan)": [1]}
    tests = {}
    for nm in rules:
        gap = (logs_m[nm] - logs_m["all members equally"]).dropna()
        for label, ms in named.items():
            inside = gap.index.month.isin(ms)
            d = [100 * (part[part.index.month.isin(ms)].mean() - part[~part.index.month.isin(ms)].mean()) for part in (gap, gap.loc[:"2017"], gap.loc["2018":])]
            err = 100 * (gap[inside].var() / inside.sum() + gap[~inside].var() / (~inside).sum()) ** .5
            tests[nm, label] = {"lead over the list, these months less the others, % a month": d[0], "t": d[0] / err, "to 2017": d[1], "from 2018": d[2], "same sign": d[1] * d[2] > 0}
    show("Five named seasons", pd.DataFrame(tests).T)

    m_end = pd.Series(np.arange(f.end), lab.dates[:f.end]).resample("ME").last().dropna().astype(int)
    v = pd.Series(lab.logret.mean(1, where=lab.member & np.isfinite(lab.logret))).rolling(60).std(ddof=0).to_numpy()
    small = index_gap(lab, f.end)
    four = np.select([f.year_up & f.month_up, f.year_up & ~f.month_up, ~f.year_up & ~f.month_up], ["bull", "correction", "bear"], "rebound")
    states = pd.DataFrame({"12- and 1-month return": four[m_end], "spread between sectors": pd.cut(pd.Series(f.sector_spread[m_end]).rank(pct=True), [0, 1 / 3, 2 / 3, 1], labels=["narrow", "middle", "wide"]).astype(str).to_numpy(), "trend": np.where(f.market[m_end], "above its 200-day line", "below"), "breadth": pd.cut(f.breadth[m_end], [-1, 1 / 3, 2 / 3, 1.01], labels=["narrow", "mixed", "broad"]).astype(str),
                           "volatility": pd.cut(pd.Series(v[m_end]).rank(pct=True), [0, 1 / 3, 2 / 3, 1], labels=["calm", "middle", "wild"]).astype(str).to_numpy(),
                           "small stocks, last 6 months": np.where(small[m_end] > 0, "leading", "lagging"),
                           "index P/E in its past": state_pe(m_end.index)}, index=m_end.index).shift(1)
    rows = {}
    for name in states:
        for level, d in states.groupby(name).groups.items():
            d = d.intersection(logs_m.index)
            rows[name, level] = {"months": len(d), **{nm: 1200 * logs_m.loc[d, nm].mean() for nm in [*rules, "index", "all members equally"]}}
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


def equally(f) -> pd.Series:
    """All members in equal parts, set afresh at each month's end and left alone between: the plain account that needs no rule (no costs, no tax), in logs."""
    lab = f.lab
    ends = [t for t in range(lab.start - 1, f.end) if t == lab.start - 1 or t == f.end - 1 or lab.dates[t].month != lab.dates[t + 1].month]
    out, now = np.full(f.end, np.nan), 1.0
    out[ends[0]] = 1.0
    for a, b in itertools.pairwise(ends):
        who = np.flatnonzero(lab.member[a] & (lab.silent[a] <= 5))
        out[a + 1:b + 1] = now * (f.px[a + 1:b + 1, who] / f.px[a, who]).mean(1)
        now = out[b]
    return pd.Series(np.log(out), lab.dates[:f.end]).dropna()


def together(out: Path) -> None:
    """From the finalists' daily lines (after tax, five review days averaged): each list, against "sell later"."""
    rows = {}
    for key in ("nifty_500", "nifty_total_market", "nifty_midcap_150", "nifty_smallcap_250", "nifty_microcap_250"):
        file = out / f"daily_{key}.pkl"
        if not file.exists():
            continue
        m = pd.read_pickle(file).resample("ME").last().diff().dropna(how="all")
        for nm in [c for c in m if c not in ("index", "all members equally")]:
            gap = (m[nm] - m["sell later"]).dropna()
            draw = gap.to_numpy()[resamples(len(gap))].mean(1)
            own = m[nm].dropna()
            y = gap.groupby(gap.index.year).sum()
            roll = 1200 * gap.rolling(36).mean().dropna()
            rows[key, nm] = {"after tax": 100 * (np.exp(12 * own.mean()) - 1), "over sell later, points": 1200 * gap.mean(), "t": t_of(gap) if gap.std(ddof=0) else np.nan, "ahead in % of histories": 100 * (draw > 0).mean(),
                             "years ahead": f"{int((y > 0).sum())} of {len(y)}", "to 2017": 1200 * gap.loc[:"2017"].mean(), "from 2018": 1200 * gap.loc["2018":].mean(), "since 2022": 1200 * gap.loc["2022":].mean(), "since 2024": 1200 * gap.loc["2024":].mean(),
                             "3-year leads below zero %": 100 * (roll < 0).mean(), "over the list equally": 1200 * (m[nm] - m["all members equally"]).mean(), "same, since 2022": 1200 * (m[nm] - m["all members equally"]).loc["2022":].mean()}
    print("The Total Market holds the other four lists, and the Midcap 150 and Smallcap 250 are inside the Nifty 500; only the Microcap 250 is not. After tax, the list untaxed.\n", pd.DataFrame(rows).T.map(lambda v: round(v, 1) if isinstance(v, float) else v).to_string())


def ladder(f, rules: dict, logs_m: pd.DataFrame, show) -> None:
    """Where the return comes from: each step held from one month's fill to the next, % a year, before tax, five review days."""
    lab, rows, rng = f.lab, {}, np.random.default_rng(5)
    for nm, s in rules.items():
        score, n = ft.score_of(s), max(round(s["stocks"] * f.size / 500), 5)
        got = {"all that pass the buying filters": [], "the best ranked of them": [], "beats random ones that pass, % of draws": []}
        for k in range(5):
            r = sl.review_rows(lab, runs.DAYS[k])
            r = r[r + 1 < f.end]
            all_, top, any_ = [], [], []
            for a, b in zip(r[:-1], r[1:], strict=True):
                who = np.flatnonzero(ft.may_buy(s, a, score))
                go = np.log(np.maximum(f.px[b + 1, who] / f.px[a + 1, who], 1e-6))
                if len(who) == 0:
                    all_.append(0), top.append(0), any_.append(np.zeros(300))
                    continue
                go = np.exp(go)
                all_.append(np.log(go.mean()))
                top.append(np.log(go[np.argsort(-score[a, who])[:n]].mean()))
                any_.append(np.log(go[rng.integers(0, len(who), (300, n))].mean(1)))
            years = (lab.dates[r[-1]] - lab.dates[r[0]]).days / 365.25
            got["all that pass the buying filters"].append(100 * (np.exp(np.sum(all_) / years) - 1))
            got["the best ranked of them"].append(100 * (np.exp(np.sum(top) / years) - 1))
            got["beats random ones that pass, % of draws"].append(100 * (np.sum(top) > np.sum(any_, axis=0)).mean())
        rows[nm] = {"the index": 100 * (np.exp(12 * logs_m["index"].mean()) - 1), "all members equally": 100 * (np.exp(12 * logs_m["all members equally"].mean()) - 1), **{k: np.mean(v) for k, v in got.items()},
                    "with the selling rules, no cost": 100 * np.mean([sl.cagr(ft.simulate(s, k, tax=False, cost=0)) for k in range(5)]), "after costs": 100 * np.mean([sl.cagr(ft.simulate(s, k, tax=False)) for k in range(5)]),
                    "after costs and tax": 100 * np.mean([sl.cagr(ft.simulate(s, k)) for k in range(5)])}
    show("Where the return comes from, % a year", rows)


def funds(logs_m: pd.DataFrame, before: pd.DataFrame, rules: dict, show) -> None:
    """Against momentum indices that funds track, from the first full month after each went live; both before tax and without dividends."""
    b = pd.read_csv(sl.ROOT / "data" / "benchmark_indices.csv", parse_dates=["date"])
    rows = {}
    n500 = highs.index_close("nifty_500").rename("nifty500").reset_index().set_axis(["date", "close"], axis=1).assign(index="nifty500")
    b = pd.concat([b, n500[n500.date >= b.date.min()]])
    line = lambda key: np.log(b[b["index"] == key].set_index("date").close.sort_index().resample("ME").last()).diff().dropna()   # noqa: E731
    for key, name, parent in (("nifty200_mom30", "Nifty200 Momentum 30", "nifty200"), ("midcap150_mom50", "Midcap150 Momentum 50", "midcap150"), ("nifty500_mom50", "Nifty500 Momentum 50", "nifty500")):
        s, own = line(key), line(parent)
        d = s.index.intersection(before.dropna().index)
        rows[f"{name}, from {d[0]:%b %Y}"] = {"the index itself": 1200 * s[d].mean(), "the list it is drawn from": 1200 * own[d].mean(), "months": len(d), **{nm: 1200 * before.loc[d, nm].mean() for nm in rules}, "Nifty 500 or own index": 1200 * logs_m.loc[d, "index"].mean()}
    show("Against momentum indices anyone can buy, points a year before tax", pd.DataFrame(rows).T)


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
    return float(x.mean() / x.std(ddof=0) * (len(x) - 1) ** 0.5) if len(x) > 2 else np.nan


def line(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    a = np.c_[np.ones(len(x)), x]
    b = np.linalg.lstsq(a, y, rcond=None)[0]
    return b[1], float(np.sqrt(((y - a @ b) ** 2).sum() / (len(x) - 2) / ((x - x.mean()) ** 2).sum()))


def breaks(gap: pd.Series) -> str:
    """The month at which the lead's average changed most (CUSUM), and its size against chance: over 1.36 is once in 20."""
    x = gap - gap.mean()
    c = x.cumsum() / (gap.std(ddof=0) * len(gap) ** 0.5)
    return f"{c.abs().idxmax():%b %Y} ({c.abs().max():.2f})"


if __name__ == "__main__":
    warnings.filterwarnings("ignore")
    logging.disable(logging.WARNING)
    where, what = Path(sys.argv[1]), sys.argv[2]
    pd.set_option("display.width", 250, "display.max_columns", 60, "display.max_rows", 400)
    if what == "finalists":
        finalists(where, sys.argv[3], sys.argv[4])
    else:
        if what in ("walk",):
            ft.F = ft.Field(sys.argv[3], "nifty_500")
        halves(where, sys.argv[3]) if what == "halves" else {"effects": effects, "walk": walk, "luck": luck, "together": together}[what](where)
