"""The runs, the chance runs and the tables of S337; started through monte_carlo_rules.py. Read-only research."""
from __future__ import annotations

import itertools
import pickle

import monte_carlo_rules as mr
import numpy as np
import pandas as pd

PERIODS = {"1999-2009": ("1999-07", "2009-12"), "2010-2026": ("2010-01", "2026-11")}
FOUR = {"whole": ("1999-07", "2026-11"), "1999-2009": ("1999-07", "2009-12"), "2010-2019": ("2010-01", "2019-12"), "2020-2026": ("2020-01", "2026-11")}
D: mr.Data = None          # set by main()
SEED = 20261226


def one(change: dict, k: int = 0, times: float = 1.0, **kw) -> dict:
    f: dict = {}
    q = mr.simulate(change, k=k, times=times, facts=f, **kw)
    cut = pd.Timestamp("2009-12-31")
    return {"m": mr.monthly(q), "a": mr.a_year(q), "falls": (mr.fall(q[:cut]), mr.fall(q[cut:]), mr.fall(q)),
            "turn": 12 / change.get("every", 1) * float(np.mean(f["turn"])), "names": float(np.mean(f["names"])), "in": float(np.mean(f["invested"]))}


def save(name: str, part: int, got) -> None:
    (D.folder / f"{name}.{part}.pkl").write_bytes(pickle.dumps(got))


def load(name: str) -> dict:
    out: dict = {}
    for p in sorted(D.folder.glob(f"{name}.*.pkl")):
        out |= pickle.loads(p.read_bytes())
    return out


def runs(part: int, parts: int) -> None:
    v = {"live": {}, **mr.variants()}
    jobs = [(n, k, t) for k in mr.FIVE for t in (1.0, 2.0) for n in v]
    got = {}
    for i, (n, k, t) in enumerate(jobs):
        if mr.FIVE.index(k) % parts == part:
            got[n, k, t] = one(v[n], k, t)
            if i % 60 == 0:
                print(n, k, t, round(got[n, k, t]["a"], 1), flush=True)
    save("runs", part, got)


def chance(part: int, parts: int) -> None:
    rng = np.random.default_rng(SEED + part)
    got: dict = {}
    f: dict = {}
    live = mr.simulate(facts=f)
    turn = 12 * np.mean(f["turn"])

    # the rate at which a random book lets go, so that it trades as much as the live rule
    def rate(change):
        lo, hi = 0.0, .5
        for _ in range(7):
            mid = (lo + hi) / 2
            t = np.mean([one(change, order="random", drop=mid, rng=np.random.default_rng(s))["turn"] for s in range(3)])
            lo, hi = (mid, hi) if t < turn else (lo, mid)
        return (lo + hi) / 2
    free = {"buy_ema": 0, "buy_in": .99, "sell_ema": 0, "sell_in": .99}
    for name, change in (("random, the live filters", {}), ("random, no filters", free)):
        r = rate(change)
        print(name, "let go", round(r, 3), "live turnover a year", round(float(turn), 2), flush=True)
        for s in range(1000 // parts):
            got[name, part, s] = one(change, order="random", drop=r, rng=rng)
    got["trades", part, 0] = {"trades": f["trades"] + f["open"], "line": live}
    for s in range(500 // parts):
        got["random sales", part, s] = one({}, counts=(f["sold"], {}), rng=rng)
    for name in ("sell: stop 15% below cost", "sell: stop 25% below cost", "sell: trailing stop 20%", "sell: trailing stop 30%", "sell: trailing stop 2.5 x own monthly volatility",
                 "sell: day after close below 200-day"):
        g: dict = {}
        mr.simulate(mr.variants()[name], facts=g)
        for s in range(200 // parts):
            got[f"random {name}", part, s] = one({}, counts=(g["sold"], g["stops"]), rng=rng)
    for k in range(16):
        if k % parts == part:
            got["day", k, 0] = one({}, k)
    for s in range(200 // parts):
        got["noise", part, s] = one({}, noise=.05, rng=rng)
        got["missed", part, s] = one({}, miss=.25, rng=rng)
    save("luck", part, got)


def main(what: str, *a: str) -> None:
    mr.D = D
    part, parts = (int(a[0]), int(a[1])) if len(a) > 1 else (0, 1)
    if what == "runs":
        runs(part, parts)
    elif what == "luck":
        chance(part, parts)
    elif what == "report":
        report()


# ── statistics ────────────────────────────────────────────────────────────────

def blocks(n: int, count: int = 10_000, block: int = 12, seed: int = SEED) -> np.ndarray:
    rng = np.random.default_rng(seed)
    st = rng.integers(0, n, (count, -(-n // block)))
    return ((st[:, :, None] + np.arange(block)) % n).reshape(count, -1)[:, :n]


def deepest(paths: np.ndarray) -> np.ndarray:
    c = np.c_[np.zeros(len(paths)), np.cumsum(paths, 1)]
    return (c - np.maximum.accumulate(c, 1)).min(1)


def table(got: dict, names: list[str], times: float = 1.0) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(monthly lead over live, monthly line), five days averaged."""
    m = {n: pd.concat([got[n, k, times]["m"] for k in mr.FIVE], axis=1).mean(axis=1) for n in names}
    line = pd.DataFrame(m)
    return line.sub(line["live"], axis=0), line


def spa(lead: np.ndarray, idx: np.ndarray) -> tuple[float, np.ndarray, np.ndarray, np.ndarray]:
    """Hansen's consistent p for the best lead; the chance leads of the best (points a year, all true leads zero); each variant's t; the best t by chance."""
    n = len(lead)
    mean = lead.mean(0)
    boot = np.stack([lead[ix].mean(0) for ix in idx])
    se = np.maximum(boot.std(0, ddof=0), 1e-6)
    t = np.sqrt(1) * mean / se
    keep = t >= -np.sqrt(2 * np.log(np.log(n)))
    z = (boot - mean * keep) / se
    best = np.maximum(z.max(1), 0)
    zero = 1200 * (boot - mean).max(1)
    return float((best >= max(t.max(), 0)).mean()), zero, t, np.maximum(((boot - mean) / se).max(1), 0)


def report() -> None:
    pd.set_option("display.width", 230, "display.max_rows", 400, "display.max_colwidth", 60)
    got = load("runs")
    names = ["live", *mr.variants()]
    lead, line = table(got, names)
    lead2, _ = table(got, names, 2.0)
    rows = {}
    parts = {p: lead.loc[a:b] for p, (a, b) in PERIODS.items()}
    ix = {p: blocks(len(x)) for p, x in parts.items()}
    for n in names:
        r = {"a year": np.mean([got[n, k, 1.0]["a"] for k in mr.FIVE]), "site day": got[n, 0, 1.0]["a"], "turnover": np.mean([got[n, k, 1.0]["turn"] for k in mr.FIVE])}
        for q, (p, x) in enumerate(parts.items()):
            y, me, li = x[n].to_numpy(), line[n].loc[slice(*PERIODS[p])].to_numpy(), line["live"].loc[slice(*PERIODS[p])].to_numpy()
            s = ix[p]
            r |= {f"lead {p}": 1200 * y.mean(), f"ahead {p}": 100 * (y[s].mean(1) > 0).mean(), f"x2 {p}": 1200 * lead2[n].loc[slice(*PERIODS[p])].mean(),
                  f"days {p}": sum(got[n, k, 1.0]["m"].loc[slice(*PERIODS[p])].mean() > got["live", k, 1.0]["m"].loc[slice(*PERIODS[p])].mean() for k in mr.FIVE),
                  f"fall {p}": np.mean([got[n, k, 1.0]["falls"][q] for k in mr.FIVE]), f"shallower {p}": 100 * (deepest(me[s]) > deepest(li[s])).mean()}
        A, B = PERIODS
        better = min(r[f"ahead {A}"], r[f"ahead {B}"]) >= 90 and min(r[f"x2 {A}"], r[f"x2 {B}"]) > 0 and min(r[f"days {A}"], r[f"days {B}"]) >= 4
        r["verdict"] = "live" if n == "live" else "passes 1, 3, 4" if better else "worse" if max(r[f"ahead {A}"], r[f"ahead {B}"]) <= 10 else "cannot tell"
        if n != "live" and min(r[f"shallower {A}"], r[f"shallower {B}"]) >= 90:
            r["verdict"] += ", less pain" if min(r[f"lead {A}"], r[f"lead {B}"]) > -.5 else ", shallower but dearer"
        rows[n] = r
    t = pd.DataFrame(rows).T
    t.to_csv(D.folder / "table.csv")
    show = [c for c in t if c != "site day"]
    t[show[:-1]] = t[show[:-1]].astype(float).round(1)
    print(t[show].to_string())
    print("\nSPA and the luck bar (124 variants, all true leads zero)")
    fam = [n for n in names if n != "live"]
    for p, x in {"whole": lead, **parts}.items():
        pval, zero, ts, chance_t = spa(x[fam].to_numpy(), blocks(len(x), 5000))
        best = 1200 * x[fam].mean()
        for b in (3, 24):
            other = spa(x[fam].to_numpy(), blocks(len(x), 2000, b))[0]
            print(f"  {p}: p with {b}-month blocks {other:.2f}")
        print(f"{p}: steadiest {fam[int(ts.argmax())]}, t {ts.max():.1f}; the best t by chance: middle {np.median(chance_t):.1f}, 95th {np.quantile(chance_t, .95):.1f}")
        print(f"{p}: best found {best.max():.1f} ({best.idxmax()}), chance best: middle {np.median(zero):.1f}, 95th {np.quantile(zero, .95):.1f}; SPA p {pval:.2f}; best without the grid {best[[n for n in fam if not n.startswith('grid')]].idxmax()} "
              f"{best[[n for n in fam if not n.startswith('grid')]].max():.1f}")
    print("\nDoes choosing work?")
    L = line[names]
    for what, cols in (("all 125", names), ("without the grid", [n for n in names if not n.startswith("grid")])):
        for b in (16,):
            chunk = np.array_split(np.arange(len(L)), b)
            sums = np.stack([L[cols].to_numpy()[c].sum(0) for c in chunk])
            size = np.array([len(c) for c in chunk])
            below, places = [], []
            for h in itertools.combinations(range(b), b // 2):
                h = list(h)
                o = [i for i in range(b) if i not in h]
                a, z = sums[h].sum(0) / size[h].sum(), sums[o].sum(0) / size[o].sum()
                r = (z < z[a.argmax()]).mean()
                places.append(r)
                below.append(r < .5)
            print(f"{what}: winner of one half below the middle in the other {100 * np.mean(below):.0f}% of {len(below)} splits; its middle place there {100 * np.median(places):.0f} of 100")
        a, z = 1200 * parts["1999-2009"][cols].mean(), 1200 * parts["2010-2026"][cols].mean()
        print(f"   winner 1999-2009 {a.idxmax()} {a.max():+.1f}, then {z[a.idxmax()]:+.1f}; winner 2010-2026 {z.idxmax()} {z.max():+.1f}, before {a[z.idxmax()]:+.1f}; rank correlation {a.rank().corr(z.rank()):.2f}")
    # the two books the rule makes itself
    fam_of = lambda n: n.split(":")[0]     # noqa: E731
    v = mr.variants()
    print("\nBest level of each family joined")
    for a, b in (("1999-2009", "2010-2026"), ("2010-2026", "1999-2009")):
        x = 1200 * parts[a].mean()
        change, taken = {}, []
        for f in ("stocks", "keep to place", "months", "score", "buy", "sell", "size", "review"):
            c = x[[n for n in fam if fam_of(n) == f]]
            if c.max() > 0:
                n = c.idxmax()
                new = dict(v[n])
                if f == "keep to place" and "n" in change:
                    new["keep"] = round(new["keep"] / 20 * change["n"])
                if f == "score" and change.get("z", "z") != "z":
                    continue
                change |= new
                taken.append(n)
        r = [one(change, k)["m"] for k in mr.FIVE]
        y = pd.concat(r, axis=1).mean(axis=1) - line["live"]
        for p in (a, b):
            z = y.loc[slice(*PERIODS[p])].to_numpy()
            print(f"chosen on {a}: {taken}\n   {p}: lead {1200 * z.mean():+.1f}, ahead in {100 * (z[ix[p]].mean(1) > 0).mean():.0f}%")
    luck_tables(got, line)


def luck_tables(got: dict, line: pd.DataFrame) -> None:
    x = load("luck")
    live = got["live", 0, 1.0]
    yearly = lambda m, p: 100 * (np.exp(12 * m.loc[slice(*FOUR[p])].mean()) - 1)    # noqa: E731
    print("\nChance runs: % a year, live on the site's day")
    kinds = sorted({k[0] for k in x} - {"trades", "day"})
    for kind in kinds:
        ms = [r for k, r in x.items() if k[0] == kind]
        ref = live
        real = kind.removeprefix("random ")
        if (real, 0, 1.0) in got:
            ref = got[real, 0, 1.0]
        for p in FOUR:
            a = np.array([yearly(r["m"], p) for r in ms])
            me = yearly(ref["m"], p)
            print(f"{kind:62} {p:10} rule {me:5.1f} chance 5/50/95 {np.quantile(a, .05):5.1f} {np.median(a):5.1f} {np.quantile(a, .95):5.1f} best {a.max():5.1f}; rule beats {100 * (a < me).mean():5.1f}% of {len(a)}")
        print(f"{'':62} fall {np.median([r['falls'][2] for r in ms]):.1f} (rule {ref['falls'][2]:.1f}), turnover {np.mean([r['turn'] for r in ms]):.1f} (rule {ref['turn']:.1f}), names {np.mean([r['names'] for r in ms]):.1f}")
    print("\nReview days")
    d = {k[1]: r for k, r in x.items() if k[0] == "day"}
    print(pd.DataFrame({k: {**{p: yearly(r["m"], p) for p in FOUR}, "fall": r["falls"][2]} for k, r in sorted(d.items())}).round(1).to_string())
    # the live rule's own lead
    b = pd.Series(D.bench, index=D.dates)
    im = np.log(b).resample("ME").last()
    im.iloc[im.index.get_loc(pd.Timestamp("1999-06-30"))] = np.log(b.asof(pd.Timestamp("1999-06-30")))
    im = im.diff().loc["1999-07":"2026-11"]
    lm = live["m"]
    im.index = lm.index
    simple = lists_of()
    print("\nThe live rule's lead, log points a year [90% range], t")
    for name, bench in {"Nifty 500": im, **simple}.items():
        for p in FOUR:
            y = (lm - bench).loc[slice(*FOUR[p])].to_numpy()
            s = 1200 * y[blocks(len(y))].mean(1)
            sd = y.std(ddof=0) * np.sqrt(12) * 100
            se = s.std(ddof=0)
            years = {g: ((1.645 + .842) * se * np.sqrt(len(y) / 12) / g) ** 2 for g in (3, 5)}
            print(f"{name:32} {p:10} list {yearly(bench, p):5.1f}% lead {1200 * y.mean():5.1f} [{np.quantile(s, .05):5.1f}, {np.quantile(s, .95):5.1f}] t {1200 * y.mean() / se:4.1f} above zero {100 * (s > 0).mean():.0f}%; swing {sd:.0f}; years for 3 points {years[3]:.0f}, 5 points {years[5]:.0f}")
    y = (lm - im)
    print("best months:", {n: round(1200 * y.sort_values().iloc[:len(y) - n].sum() / len(y), 1) for n in (0, 10, 20)}, "worst left out", {n: round(1200 * y.sort_values().iloc[n:].sum() / len(y), 1) for n in (10, 20)})
    tr = [r for k, r in x.items() if k[0] == "trades"][0]["trades"]
    top = sorted(tr, key=lambda r: -np.log1p(max(r[3], -.99)))
    print("trades", len(tr), "best", [(str(D.cols[j]), f"{D.dates[a]:%b %Y}", round(100 * r)) for j, a, _, r in top[:20]])
    earned: dict = {}
    for j, _, _, r in tr:
        earned[j] = earned.get(j, 0) + r
    order = sorted(earned, key=lambda j: -earned[j])
    for n in (5, 10, 20):
        r = one({"bar": tuple(order[:n])})
        print(f"the {n} shares that earned most never bought:", {p: round(yearly(r["m"], p), 1) for p in FOUR})
    q = D.day(0)
    s = np.where(q["mem"], mr.score(q, mr.LIVE), np.nan)
    print("gap between neighbours in places 1 to 30:", round(float(np.nanmedian(-np.diff(-np.sort(-np.nan_to_num(s, nan=-9), axis=1)[:, :30], axis=1))), 3))
    v = pd.DataFrame({n: pd.concat([got[n, k, 1.0]["m"] for k in mr.FIVE], axis=1).mean(axis=1) for n in mr.variants() if not n.startswith("grid")}).sub(line["live"], axis=0)
    se = pd.Series({n: 1200 * v[n].to_numpy()[blocks(len(v), 2000)].mean(1).std(ddof=0) for n in v})
    print(f"a variant's lead is known to +-{se.median():.1f} points (one standard error, middle variant, 27 years); 80% power needs a true lead of {2.487 * se.median():.1f}")
    print("\nLive months on simple lists (Newey-West, 6 lags)")
    for p in FOUR:
        w = slice(*FOUR[p])
        for cols in (["all members equally"], ["all members equally", "top fifth, 12 months"], ["all members equally", "top fifth, 12 months", "outside the Nifty 100", "Nifty 500"]):
            A = pd.DataFrame({**simple, "Nifty 500": im}).loc[w, cols]
            Z = np.c_[np.ones(len(A)), A.to_numpy()]
            yy = lm.loc[w].to_numpy()
            co, *_ = np.linalg.lstsq(Z, yy, rcond=None)
            u = Z * (yy - Z @ co)[:, None]
            S = u.T @ u
            for h in range(1, 7):
                g = u[h:].T @ u[:-h]
                S += (1 - h / 7) * (g + g.T)
            iv = np.linalg.pinv(Z.T @ Z)
            print(f"{p:10} {cols}: left {1200 * co[0]:.1f} a year, t {co[0] / np.sqrt((iv @ S @ iv)[0, 0]):.1f}, slopes {np.round(co[1:], 2)}")


def lists_of() -> dict[str, pd.Series]:
    """Simple lists held equally from one fill to the next, no costs."""
    q = D.day(0)
    ends = [*(q["at"] + 1), D.end]
    out: dict[str, list] = {}
    live = mr.score(q, mr.LIVE)
    for m in range(len(q["at"])):
        a, b = ends[m], ends[m + 1]
        p, mem = q["p"][m], q["mem"][m] & np.isfinite(q["p"][m]) & q["gate"][m]
        with np.errstate(invalid="ignore"):
            ok = mem & np.isfinite(live[m]) & (p > q["ema50"][m]) & (p >= .8 * q["high"][m])
        r12 = np.where(mem, q["r252"][m], np.nan)
        top = r12 >= np.nanquantile(r12, .8)
        for n, who in {"all members equally": mem, "outside the Nifty 100": mem & ~q["large"][m], "top fifth, 12 months": top, "all that pass the filters": ok}.items():
            out.setdefault(n, []).append(np.log(np.nanmean(D.ff[b, who] / D.ff[a, who])) if who.any() else 0.0)
    idx = mr.monthly(mr.simulate()).index
    return {n: pd.Series(v, index=idx) for n, v in out.items()}


if __name__ == "__main__":
    raise SystemExit("start it through monte_carlo_rules.py")
