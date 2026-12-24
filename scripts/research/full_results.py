"""One further test on the finalists (S329, plan section 8): what the market made of a company's last results. Read-only research.

    python scripts/research/full_results.py OUT DIR RESULTS nifty_500          on the finalists
    python scripts/research/full_results.py OUT DIR RESULTS nifty_500 many     on 200 random rule sets, four forms

RESULTS holds NSE's board meetings, one JSON file a month (fetched for this test, not kept in the repository). Fixed before it was run,
24 Dec 2026: the reaction is the stock's rise from the close before the board meeting to the close after it, less the same two days of
the list's equal-weight line; it counts for the next 63 sessions; a stock whose reaction is in the lowest quarter of the list's latest
ones is not bought (a holding is not sold for it). The mirror, only the highest quarter bought, is run to show whether the effect has one side.
"""
from __future__ import annotations

import json
import logging
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import full_report as fr  # noqa: E402
import full_test as ft  # noqa: E402
import strategy_lab as sl  # noqa: E402

from src.engine.metrics import drawdown  # noqa: E402

HOLDS = 63


def meetings(folder: Path) -> pd.DataFrame:
    rows = [(r["bm_symbol"], r["bm_date"], f"{r['bm_purpose']} {r['bm_desc']}", r["bm_timestamp"]) for f in sorted(folder.glob("20*.json")) for r in json.loads(f.read_text())]
    d = pd.DataFrame(rows, columns=["symbol", "date", "text", "told"])
    d["date"] = pd.to_datetime(d.date, format="%d-%b-%Y", errors="coerce")
    d = d[d.text.str.contains("result|annual accounts", case=False) & ~d.text.str.contains("postponed|adjourned|cancel", case=False)]
    return d.dropna(subset=["date"]).drop_duplicates(["symbol", "date"])


def reactions(folder: Path) -> tuple[np.ndarray, pd.DataFrame]:
    """The latest reaction known at each close (row, stock), blank when the last one is over 63 sessions old."""
    from src.loaders.nse_identity import auto_renames
    f, lab = ft.F, ft.F.lab
    now = {o: v["new_symbol"] for o, v in auto_renames().items()}
    col = {c: j for j, c in enumerate(lab.cols)}
    d = meetings(folder)
    d["j"] = [col.get(s, col.get(now.get(s, ""), -1)) for s in d.symbol]
    d = d[d.j >= 0]
    d["row"] = lab.dates.searchsorted(d.date)                       # the meeting's session, or the next one
    d = d[(d.row > 0) & (d.row + 1 < f.end)]
    a, b, j = d.row.to_numpy() - 1, d.row.to_numpy() + 1, d.j.to_numpy()
    d["reaction"] = np.log(lab.px[b, j] / lab.px[a, j]) - (f.equal[b] - f.equal[a])
    d["listed"] = lab.member[d.row, j]
    out = np.full(lab.px.shape, np.nan)
    for r in d.sort_values("row").itertuples():
        out[r.row + 1:r.row + 1 + HOLDS, r.j] = r.reaction
    return out, d


def main(out: Path, folder: str, results: Path, key: str) -> None:
    ft.F = f = ft.Field(folder, key)
    lab = f.lab
    now, d = reactions(results)
    inside = d[d.listed]
    years = inside.groupby(inside.date.dt.year).size() / pd.Series({y: lab.member[(lab.dates.year == y).nonzero()[0]].sum(1).mean() for y in range(2010, 2027)})
    print("results dates found, a year for each member (four would be all)\n", years.round(1).to_string())
    seen = np.where(lab.member, now, np.nan)
    rank = pd.DataFrame(seen).rank(axis=1, pct=True).to_numpy()
    print("share of members with a reaction under 63 sessions old:", f"{np.isfinite(seen[lab.start:f.end]).sum() / lab.member[lab.start:f.end].sum():.0%}")
    ahead = {}
    for h in (21, 63):                                               # what followed, by quarter of the reaction, on review days, all members
        i = np.concatenate([sl.review_rows(lab, x) for x in (0, 8, 16)])
        i = i[(i >= lab.start) & (i + 1 + h < f.end)]
        go = np.log(f.px[i + 1 + h] / f.px[i + 1]) - (f.equal[i + 1 + h] - f.equal[i + 1])[:, None]
        q = np.ceil(rank[i] * 4)
        ahead[f"next {h} sessions, all members"] = [100 * np.nanmean(go[q == z]) for z in (1, 2, 3, 4)]
        s = ft.score_of(ft.LIVE)[i]
        top = pd.DataFrame(np.where(np.isfinite(s) & lab.member[i], s, np.nan)).rank(axis=1, pct=True).to_numpy() > 0.8
        ahead[f"next {h} sessions, top fifth by the live score"] = [100 * np.nanmean(go[(q == z) & top]) for z in (1, 2, 3, 4)]
    print("\nreturn over the list after the review, %, by quarter of the last reaction\n", pd.DataFrame(ahead, index=["lowest", "2", "3", "highest"]).T.round(2).to_string())
    rules = {"today": ft.LIVE, "sell later": ft.LATER, **json.loads((out / "finalists.json").read_text())}
    rows = {}
    for nm, s in rules.items():
        got = {}
        for label, gate in (("as it is", None), ("not after the worst quarter of reactions", ~(rank <= .25)), ("only after the best quarter", rank > .75)):
            got[label] = [ft.simulate(s, k, gate=gate) for k in range(5)]
        base = pd.concat([np.log(e).resample("ME").last().diff() for e in got["as it is"]], axis=1).mean(axis=1)
        for label, e in got.items():
            m = pd.concat([np.log(x).resample("ME").last().diff() for x in e], axis=1).mean(axis=1)
            gap = (m - base).dropna()
            rows[nm, label] = {"after tax": 100 * np.mean([sl.cagr(x) for x in e]), "deepest fall": 100 * np.mean([drawdown(x).min() for x in e]), "adds": 1200 * gap.mean(),
                               "t": gap.mean() / gap.std(ddof=0) * (len(gap) - 1) ** .5 if gap.std(ddof=0) else np.nan, "to 2017": 1200 * gap.loc[:"2017"].mean(), "from 2018": 1200 * gap.loc["2018":].mean(), "since 2022": 1200 * gap.loc["2022":].mean()}
    print("\n", pd.DataFrame(rows).T.round(2).to_string())


FORMS = {"not after the worst quarter": ("gate", lambda q, z: ~(q <= .25)), "only after the better half": ("gate", lambda q, z: q > .5),
         "score + a quarter of the reaction": ("tilt", lambda q, z: .25 * np.nan_to_num(z)), "score + half the reaction": ("tilt", lambda q, z: .5 * np.nan_to_num(z))}


def many(out: Path, folder: str, results: Path, key: str, sets: int = 200, days=(0, 2, 4)) -> None:
    """The same measure as the plan's section 4.1: what each form adds on average over random rule sets, month by month. The four forms were
    written down before the run (24 Dec 2026, 21:45 UTC), after the plain spread of the worst and best quarters had been seen."""
    ft.F = ft.Field(folder, key)
    now, _ = reactions(results)
    seen = np.where(ft.F.lab.member, now, np.nan)
    q, z = pd.DataFrame(seen).rank(axis=1, pct=True).to_numpy(), ft.in_deviations(now)
    forms = {nm: {kind: f(q, z)} for nm, (kind, f) in FORMS.items()}
    month = lambda e: np.log(e).resample("ME").last().diff()   # noqa: E731
    gaps, base = {nm: [] for nm in forms}, []
    for s in ft.draws(2000)[:sets]:
        plain = [month(ft.simulate(s, k)) for k in days]
        base.append(sum(plain) / len(days))
        for nm, how in forms.items():
            gaps[nm].append(sum(month(ft.simulate(s, k, **how)) - p for k, p in zip(days, plain, strict=True)) / len(days))
    rows = {}
    for nm, g in gaps.items():
        each = pd.concat(g, axis=1).dropna()
        m = each.mean(axis=1)
        draw = m.to_numpy()[fr.resamples(len(m))].mean(1) * 1200
        rows[nm] = {"adds, points a year": 1200 * m.mean(), "error": draw.std(ddof=0), "t": 1200 * m.mean() / draw.std(ddof=0), "positive in % of histories": 100 * (draw > 0).mean(), "sets it helps %": 100 * (each.mean() > 0).mean(),
                    "2010-17": 1200 * m.loc[:"2017"].mean(), "2018-26": 1200 * m.loc["2018":].mean(), "since 2022": 1200 * m.loc["2022":].mean()}
    print(f"{key}: {sets} random rule sets, {len(days)} review days, after costs and tax; the plain sets make {1200 * pd.concat(base, axis=1).mean().mean():.1f} a year in logs\n", pd.DataFrame(rows).T.round(2).to_string(), flush=True)


if __name__ == "__main__":
    warnings.filterwarnings("ignore")
    logging.disable(logging.WARNING)
    pd.set_option("display.width", 250, "display.max_columns", 60, "display.max_rows", 400)
    (many if "many" in sys.argv else main)(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), sys.argv[4])
