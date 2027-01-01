"""Checks and tables of S360, after the steps of earnings_momentum.py have written OUT. Read-only research: nothing on the site imports it.

    python scripts/research/earnings_momentum_checks.py ANN PRICES OUT early     no result is used before it was told; result days against other days
    python scripts/research/earnings_momentum_checks.py ANN PRICES OUT years     year by year, the lead a month, the mean of five review days
    python scripts/research/earnings_momentum_checks.py ANN PRICES OUT turnover  do the random halves trade as often as the real one?
    python scripts/research/earnings_momentum_checks.py ANN PRICES OUT files     picks.csv, results_used.csv and account.csv, to count the figures again
    python scripts/research/earnings_momentum_checks.py ANN PRICES OUT bse       the ten older hand-checked days at BSE (ten requests, 2.5 seconds apart)
"""
from __future__ import annotations

import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import earnings_momentum as em  # noqa: E402

CLOSE = pd.Timedelta(hours=15, minutes=30)
# the ten results to 2018 drawn by `earnings_momentum.py hand`: share, BSE's code, the days asked for, the hour NSE's list gives
OLDER = (("PETRONET", "532522", "20121010", "20121025", "19 Oct 2012 13:12"), ("ABB", "500002", "20131030", "20131110", "06 Nov 2013 12:11"),
         ("HINDPETRO", "500104", "20120201", "20120215", "09 Feb 2012 16:07"), ("SUPREMEINF", "532904", "20150814", "20150828", "24 Aug 2015 09:45"),
         ("PFC", "532810", "20130122", "20130202", "30 Jan 2013 15:48"), ("NILKAMAL", "523385", "20120727", "20120808", "03 Aug 2012 18:28"),
         ("CONCOR", "531344", "20161108", "20161118", "15 Nov 2016 18:04"), ("BAJAJ-AUTO", "532977", "20110112", "20110122", "19 Jan 2011 13:20"),
         ("SUPREMEIND", "509930", "20110718", "20110728", "25 Jul 2011 14:11"), ("MOTHERSON", "517334", "20100803", "20100813", "10 Aug 2010 10:27"))


def early(g: em.Ground, out: Path) -> None:
    m = pickle.loads((out / "months.pkl").read_bytes())
    used = [(g.days[i], g.events["at"].iloc[e], g.events["r"].iloc[e] + em.AFTER - i) for i, _mem, ev, _mv in m["rows"] for e in ev[ev >= 0]]
    print("results used", len(used), "| told after the rank day's close:", sum(at >= day + CLOSE for day, at, _ in used),
          "| move not complete on the rank day:", sum(x > 0 for *_, x in used))
    px, events, days = g.px, g.events, g.days
    for n in (20, 90, 150, 200):          # the half rebuilt from announcements and prices that end at the rank day's close
        i, *_ = m["rows"][n]
        g.px, g.days, g.signals = px.iloc[: i + 1], days[: i + 1], [i]
        g.events = events[events["at"] < days[i] + CLOSE]
        g.by = {c: x.sort_values("quarter") for c, x in g.events.groupby("co")}
        again = em.Months(g).dropped(em.same)[0]
        print(f"{days[i]:%d %b %Y}: {len(again)} dropped with what was known then, the same as in the test: {again == m['drop'][n]}")
    p, n5, col = px.to_numpy(), em.index_closes(days), {c: j for j, c in enumerate(px.columns)}
    with np.errstate(all="ignore"):
        a = np.abs((p[1:] / p[:-1] - 1) - (n5[1:] / n5[:-1] - 1)[:, None])
    a = np.vstack([np.full(p.shape[1], np.nan), a])
    seen = {(mem[k], ev[k]) for _i, mem, ev, _mv in m["rows"] for k in np.flatnonzero(ev >= 0)}
    r = pd.DataFrame([(events["at"].iloc[e].year, events["r"].iloc[e], col[s]) for s, e in seen], columns=["y", "r", "c"])
    r = r[r["r"] + 10 < len(p)]
    for name, x in (("2010-18", r[r["y"] <= 2018]), ("2019-26", r[r["y"] >= 2019])):
        print(name, "of 100 results, moved over 5% against the index, by sessions from the result's:",
              {f"{k:+d}": round(float(100 * np.mean(a[x["r"] + k, x["c"]] > .05)), 1) for k in (-10, -3, -2, -1, 0, 1, 2, 3, 10)})


def years(out: Path) -> None:
    b, res = (pickle.loads((out / f).read_bytes()) for f in ("beside.pkl", "engine.pkl"))
    n5 = pd.read_csv(em.ROOT / "data" / "benchmarks.csv", parse_dates=["date"]).set_index("date")["nifty500"].dropna().loc[: em.LAST]
    n5 = n5.groupby(n5.index.year).last()
    n5 = 100 * (n5 / n5.shift(1) - 1)
    live, test, buying = (b[k]["years"] for k in ("live rule", "weaker half dropped (the test)", "weaker half not bought, a holding stays"))
    for y in sorted(live):
        print(f"| {y} | {live[y]:.1f} | {test[y]:.1f} | {test[y] - live[y]:+.1f} | {buying[y]:.1f} | {n5[y]:.1f} |")
    curves = {}
    for k in ("live", "filter"):
        c = pd.Series(res[k]["equity_curve"]).dropna()
        c.index = pd.DatetimeIndex(c.index)
        curves[k] = c.groupby(c.index.to_period("M")).last().pct_change().dropna()
    lead = curves["filter"] - curves["live"]
    for a, z in (("2010-01", "2018-12"), ("2019-01", "2026-11"), ("2010-01", "2026-11")):
        x = lead.loc[a:z]
        print(f"{a} to {z}: lead a month {100 * x.mean():.2f}%, t {x.mean() / x.std(ddof=0) * np.sqrt(len(x) - 1):.1f}, months ahead {100 * (x > 0).mean():.0f} of 100")
    days = [v for k, v in b.items() if k.startswith("review ")]
    for k in ("live rule", "filter", "filter, buying only"):
        print("mean of five review days,", k, {p: round(float(np.mean([d[k][p] for d in days])), 1) for p in ("2010-18", "2019-26", "all", "worst")})


def turnover(g: em.Ground, prices: str, out: Path) -> None:
    q, m = em.quick(g, prices, out)
    months = em.Months.__new__(em.Months)
    months.rows, rng = m["rows"], np.random.default_rng(1)

    def busy(drop) -> tuple[float, float, float]:
        d: list = []
        q.run(drop, detail=d)
        new = np.mean([len(a - b) / len(a) for a, b in zip(drop[1:], drop, strict=False)])
        return 1200 * sum(x[2] for x in d) / len(d), 12 * sum(x[4] for x in d) / len(d), 100 * new
    got = [busy(months.dropped(lambda ev, mv, n, x=rng.random(len(g.events)): x[ev])) for _ in range(60)]
    for name, x in (("the real half", busy(m["drop"])), ("60 random halves, mean", np.mean(got, axis=0))):
        print(f"{name}: turned over {x[0]:.0f}% a year, bought {x[1]:.0f} a year, new in the dropped half each month {x[2]:.0f} of 100")


def files(g: em.Ground, prices: str, out: Path) -> None:
    """picks.csv: a line a share and month of each book, with its weight after the purchase. results_used.csv: a line a member and month, with the
    result that counted, the two closes its move is measured between, and whether the share left the list. account.csv: each book's value."""
    q, m = em.quick(g, prices, out)
    n5, px = em.index_closes(g.days), g.px.to_numpy()
    col = {c: j for j, c in enumerate(g.cols)}
    picks, value = [], {}
    for name, drop, mode in (("live", None, "both"), ("test", m["drop"], "both"), ("buying only", m["drop"], "entry")):
        d: list = []
        value[name] = q.curve(q.run(drop, mode, d), g.days)
        for i, names, turn, _s, _b, w in d:
            picks += [(name, str(em.rc.book_month(g.days[i])), g.days[i], g.days[i + 1], s, round(float(x), 8), q.ff[i + 1, q.at[s]], round(turn, 8))
                      for s, x in zip(names, w, strict=True)]
    pd.DataFrame(picks, columns=["book", "month", "rank_day", "bought_at_close_of", "share", "weight", "close", "month_turnover"]).to_csv(out / "picks.csv", index=False)
    pd.DataFrame(value).rename_axis("close_of").to_csv(out / "account.csv")
    rows = []
    for (i, mem, ev, mv), drop in zip(m["rows"], m["drop"], strict=True):
        for s, e, v in zip(mem, ev, mv, strict=True):
            line = [str(em.rc.book_month(g.days[i])), g.days[i], s]
            if e < 0:
                rows.append([*line, *[None] * 9, False])
                continue
            x, p = g.events.iloc[e], px[:, col[s]]
            a = next(k for k in range(x["r"] - em.BEFORE, -1, -1) if np.isfinite(p[k]))
            b = next(k for k in range(x["r"] + em.AFTER, -1, -1) if np.isfinite(p[k]))
            rows.append([*line, x["quarter"], x["at"], g.days[x["r"]], g.days[a], p[a], g.days[b], p[b], n5[b] / n5[a] - 1, v, s in drop])
    names = ["month", "rank_day", "share", "quarter_end", "told", "result_session", "first_close_of", "first_close", "second_close_of", "second_close",
             "index_move", "move_against_index", "dropped"]
    pd.DataFrame(rows, columns=names).to_csv(out / "results_used.csv", index=False)
    print("written:", *(f"{out / f} ({len((out / f).read_bytes().splitlines()) - 1:,} lines)" for f in ("picks.csv", "results_used.csv", "account.csv")), sep="\n")


def bse() -> None:
    import requests

    from src.core.http_headers import BSE_API
    s = requests.Session()
    s.headers.update(BSE_API)
    for share, code, a, b, ours in OLDER:
        r = s.get("https://api.bseindia.com/BseIndiaAPI/api/AnnSubCategoryGetData/w", timeout=40,
                  params={"pageno": 1, "strCat": "-1", "strPrevDate": a, "strScrip": code, "strSearch": "P", "strToDate": b, "strType": "C", "subcategory": "-1"})
        r.raise_for_status()
        said = sorted((x["NEWS_DT"], x["NEWSSUB"]) for x in r.json().get("Table", []) if "result" in (x.get("NEWSSUB") or "").lower())
        print(f"{share}: NSE {ours}; BSE", [f"{at[:16]} {text[:60]}" for at, text in said])
        time.sleep(2.5)


if __name__ == "__main__":
    em.quiet()
    ann_file, price_folder, folder, step = sys.argv[1:5]
    if step == "early":
        early(em.Ground(ann_file, price_folder), Path(folder))
    elif step == "years":
        years(Path(folder))
    elif step == "turnover":
        turnover(em.Ground(ann_file, price_folder), price_folder, Path(folder))
    elif step == "files":
        files(em.Ground(ann_file, price_folder), price_folder, Path(folder))
    elif step == "bse":
        bse()
    else:
        raise SystemExit(f"no step {step}")
