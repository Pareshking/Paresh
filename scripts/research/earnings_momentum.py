"""S360, the test of earnings momentum: the live rule with the half of the list dropped whose move around its latest result was the weaker.
Plan: docs/archive/S360_EARNINGS_MOMENTUM_PLAN_2026-12-29.md, section C. Definitions, fixed before any return was read, and the result:
docs/archive/S360_EARNINGS_MOMENTUM_RESULT_2027-01-01.md. Read-only research: nothing on the site imports it.

    python scripts/research/earnings_momentum.py ANN PRICES OUT coverage      for how many member-months a result day is known (no return is read)
    python scripts/research/earnings_momentum.py ANN PRICES OUT hand          20 result days drawn at random, with the exchange's own words
    python scripts/research/earnings_momentum.py ANN PRICES OUT engine        the live rule and the main test in the site's own engine
    python scripts/research/earnings_momentum.py ANN PRICES OUT random        1,000 random halves of the same size
    python scripts/research/earnings_momentum.py ANN PRICES OUT beside        what is only looked at

ANN: nse_announcements.parquet (artifact `nse-announcements`, R2 events/nse_announcements). PRICES: a folder with nse_long_close.parquet.
OUT: a scratch folder for what the steps hand to each other.
"""
from __future__ import annotations

import logging
import pickle
import re
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from src.engine import index_universe as iu  # noqa: E402
from src.engine import rebalance_calendar as rc  # noqa: E402
from src.engine.membership import members_on  # noqa: E402
from src.loaders import results_told  # noqa: E402

SPLIT, FIRST, LAST = pd.Timestamp("2018-12-31"), pd.Timestamp("2009-12-31"), pd.Timestamp("2026-11-30")
TOLD_FROM = pd.Timestamp("2018-12-31")      # quarters from this one on: data/results_told.csv; before: read here from the announcements
BEFORE, AFTER = 2, 1                        # from the close two sessions before the result's session to the close of the session after it
STALE_BASE = 5                              # sessions a missing close before the result may be old
GROWS_OLD = 6                               # months after its quarter's end a result still counts
# words of a company that says when or how it WILL publish (type "Publish Audited Results" to 2012): not a result
WILL = (r"(?:will|shall|would|propos\w+ to|intend\w* to|opt(?:ed|s)? to|decided to|expected to)\s+(?:be\s+|additionally\s+)?"
        r"(?:publish|submit|declar|announc|furnish|file|approv)")


def companies(ann: pd.DataFrame):
    """ticker -> company: tickers joined by NSE's renames and by the issuer's part of the ISIN, so a share is found under every ticker it had."""
    from src.loaders.nse_identity import auto_renames, current_isins, isin_history
    up: dict[str, str] = {}

    def find(x: str) -> str:
        up.setdefault(x, x)
        while up[x] != x:
            up[x] = up[up[x]]
            x = up[x]
        return x
    for old, v in auto_renames().items():
        up[find("S:" + old)] = find("S:" + v["new_symbol"])
    pairs = [*isin_history()[["symbol", "isin"]].itertuples(index=False), *current_isins().items(), *ann[["symbol", "isin"]].drop_duplicates().itertuples(index=False)]
    for s, i in pairs:
        if isinstance(i, str) and re.fullmatch(r"IN\w{10}", i):
            up[find("S:" + s)] = find("I:" + i[:7])
    return lambda s: find("S:" + s)


def result_days(ann: pd.DataFrame, co) -> pd.DataFrame:
    """co, quarter (its last day), at (the first hour it was told), type, text. One line a company and quarter."""
    a = ann[ann["at"] < TOLD_FROM + pd.Timedelta(days=200)].reset_index(drop=True)
    t = results_told.told(a).join(a[["type", "text"]])
    wait = t["type"].str.contains("publish", case=False) | t["text"].str.contains(WILL, case=False, regex=True)
    t = t[~wait & ~t["plain"]].copy()
    last = (t["at"] - pd.Timedelta(days=1)).dt.to_period("Q").dt.start_time - pd.Timedelta(days=1)
    t["quarter"] = t["of"].where(t["of"].notna() & t["of"].dt.is_quarter_end, last)
    t = t[(t["at"] > t["quarter"]) & (t["at"] - t["quarter"] < pd.Timedelta(days=365)) & (t["quarter"] < TOLD_FROM)]
    r = pd.read_csv(results_told.FILE, keep_default_na=False, dtype=str)
    r = pd.DataFrame({"symbol": r["symbol"], "quarter": pd.PeriodIndex(r["quarter"], freq="M").end_time.normalize(), "at": pd.to_datetime(r["told"]),
                      "type": "data/results_told.csv", "text": ""})
    r = r[r["quarter"] >= TOLD_FROM]
    e = pd.concat([t[["symbol", "quarter", "at", "type", "text"]], r], ignore_index=True)
    e["co"] = [co(s) for s in e["symbol"]]
    return e.sort_values("at", kind="stable").drop_duplicates(["co", "quarter"]).reset_index(drop=True)


class Ground:
    """Prices, lists, result days and the month's rank days, shared by every step."""

    def __init__(self, ann_file: str, prices: str, key: str = "nifty_500"):
        px = pd.read_parquet(Path(prices) / "nse_long_close.parquet")
        px.index = pd.DatetimeIndex(px.index)
        self.membership = iu.index_history(key)
        self.px = px[sorted(set(iu.ever_members(self.membership)) & set(px.columns))]
        self.days, self.cols = self.px.index, list(self.px.columns)
        ann = pd.read_parquet(ann_file, columns=["symbol", "isin", "at", "type", "text"])
        self.co = companies(ann)
        self.events = result_days(ann, self.co)
        on = results_told.answered(self.events["at"], self.days)
        self.events["r"] = self.days.get_indexer(on.fillna(pd.Timestamp("1900-01-01")))
        self.events = self.events[self.events["r"] >= 0].reset_index(drop=True)
        self.by = {c: g.sort_values("quarter") for c, g in self.events.groupby("co")}
        self.signals = [i for i in rc.signal_positions(self.days, 300, rc.THROUGHOUT)
                        if pd.Timestamp("2009-12-01") <= self.days[i] and rc.member_day(self.days[i], rc.THROUGHOUT) <= LAST]

    def members(self, i: int) -> list[str]:
        on = members_on(self.membership, rc.member_day(self.days[i], rc.THROUGHOUT).date(), canonical=True)
        return [c for c in self.cols if c in on]

    def latest(self, s: str, i: int):
        """The row of `events` with the newest quarter's result of share `s` whose move is complete at the close of row i; None when there is none
        or its quarter ended more than six months ago."""
        g = self.by.get(self.co(s))
        if g is None:
            return None
        g = g[g["r"] + AFTER <= i]
        if g.empty:
            return None
        e = g.iloc[-1]
        return e if self.days[i] <= e["quarter"] + pd.offsets.MonthEnd(GROWS_OLD) else None


def coverage(g: Ground) -> None:
    rows, none = [], {}
    for i in g.signals:
        m = g.members(i)
        known = [s for s in m if g.latest(s, i) is not None]
        for s in set(m) - set(known):
            none[s] = none.get(s, 0) + 1
        rows.append((rc.book_month(g.days[i]), len(m), len(known)))
    d = pd.DataFrame(rows, columns=["month", "members", "known"])
    y = d.groupby(d["month"].dt.year)[["members", "known"]].sum()
    y["of 100"] = (100 * y["known"] / y["members"]).round(1)
    print(y.to_string())
    for a, b, name in ((2010, 2018, "2010-18"), (2019, 2026, "2019-26")):
        k = y.loc[a:b]
        print(name, k["members"].sum(), k["known"].sum(), round(100 * k["known"].sum() / k["members"].sum(), 1))
    print("first months:", {str(r.month): round(100 * r.known / r.members) for r in d.head(13).itertuples()})
    print("most often without:", sorted(none.items(), key=lambda x: -x[1])[:25])
    e = g.events[(g.events["at"] >= FIRST - pd.Timedelta(days=200)) & (g.events["at"] <= LAST)]
    seen = {g.co(c) for c in g.cols}
    e = e[e["co"].isin(seen)]
    late = e["at"] - e["at"].dt.normalize() >= results_told.CLOSED
    print("results of shares ever on the list", len(e), "told at 15:30 or later, of 100:", (100 * late.groupby(e["at"].dt.year).mean()).round(0).astype(int).to_dict())
    lag = (e["at"].dt.normalize() - e["quarter"]).dt.days
    print("days from the quarter's end:", lag.describe(percentiles=[.01, .05, .5, .95, .99]).round(0).to_dict())


def hand(g: Ground, ann_file: str) -> None:
    """20 drawn from the results that stood behind a member at a rank day, ten of each stretch, with every announcement of that company around it."""
    used = {(e["co"], e["quarter"], s) for i in g.signals for s in g.members(i) if (e := g.latest(s, i)) is not None}
    u = pd.DataFrame(sorted(used), columns=["co", "quarter", "share"]).merge(g.events, on=["co", "quarter"])
    old = u["quarter"] < TOLD_FROM
    pick = pd.concat([u[old].sample(10, random_state=360), u[~old].sample(10, random_state=360)])
    ann = pd.read_parquet(ann_file, columns=["symbol", "at", "type", "text"])
    filed = pd.read_parquet(ROOT / "data/reference/nse/results_filed.parquet")
    for n, e in enumerate(pick.itertuples(), 1):
        print(f"\n{n}. {e.share}, quarter to {e.quarter:%d %b %Y}: told {e.at:%d %b %Y %H:%M}, counts on {g.days[e.r]:%d %b %Y} ({e.type})")
        near = ann[(ann["symbol"] == e.symbol) & (ann["at"] >= e.at - pd.Timedelta(days=12)) & (ann["at"] <= e.at + pd.Timedelta(days=2))].sort_values("at")
        for a in near.itertuples():
            print(f"   {a.at:%d %b %H:%M} | {a.type[:45]} | {' '.join(str(a.text).split())[:190]}")
        f = filed[(filed["symbol"] == e.symbol) & (filed["quarter"] == e.quarter)]
        print("   data file:", [f"{x:%d %b %Y %H:%M}" for x in f["filed"]])

# ── the move, the halves ─────────────────────────────────────────────────────────────────────────────────────────────
def index_closes(days: pd.DatetimeIndex) -> np.ndarray:
    d = pd.read_csv(ROOT / "data" / "benchmarks.csv", parse_dates=["date"]).set_index("date")["nifty500"].dropna()
    return d.reindex(d.index.union(days)).ffill().reindex(days).to_numpy()


def moves(g: Ground, after: int = AFTER):
    """A function (share, row of the result's session) -> its move against the Nifty 500; None where a close is missing."""
    px, n5 = g.px.to_numpy(), index_closes(g.days)
    col = {c: j for j, c in enumerate(g.cols)}

    def move(s: str, r: int) -> float | None:
        a, b = r - BEFORE, r + after
        if a < STALE_BASE or b >= len(px):
            return None
        p = px[:, col[s]]
        first = [k for k in range(a, a - STALE_BASE - 1, -1) if np.isfinite(p[k])]
        second = [k for k in range(b, r - 1, -1) if np.isfinite(p[k])]
        if not first or not second:
            return None
        return float(p[second[0]] / p[first[0]] - n5[second[0]] / n5[first[0]])
    return move


class Months:
    """For each rank day: the members, the event behind each (its row in `events`, -1 for none) and its move."""

    def __init__(self, g: Ground, after: int = AFTER):
        move, known = moves(g, after), {}
        self.rows = []
        for i in g.signals:
            m = g.members(i)
            ev, mv = np.full(len(m), -1), np.full(len(m), np.nan)
            for k, s in enumerate(m):
                e = g.latest(s, i)
                if e is None:
                    continue
                key = (s, e.name)
                if key not in known:
                    known[key] = move(s, int(e["r"]))
                if known[key] is not None:
                    ev[k], mv[k] = e.name, known[key]
            self.rows.append((i, m, ev, mv))

    def dropped(self, value) -> list[set[str]]:
        """The lower half, rounded down, of each month's members with a counting move by `value(ev, mv, month number)`; ties by ticker (the
        members stand in that order and the sort is stable)."""
        out = []
        for n, (_i, m, ev, mv) in enumerate(self.rows):
            has = np.flatnonzero(ev >= 0)
            v = value(ev[has], mv[has], n)
            low = has[np.argsort(v, kind="stable")[: len(has) // 2]]
            out.append({m[k] for k in low})
        return out


# ── the site's own engine ────────────────────────────────────────────────────────────────────────────────────────────
def page_inputs(prices: str, key: str, start: str, end: str | None = None):
    """The Backtest page's own inputs for a list, read from the folder's price file."""
    from src.engine import backtest_page as bp
    from src.loaders import nse_long
    from src.ui.views import backtest_view as bv

    def fetch(name, *_a, **_k):
        p = Path(prices) / name
        return p if p.exists() else None
    nse_long._fetch = fetch
    nse_long._from_r2 = lambda name, *_a, **_k: (fetch(name), None)
    d = bp.DEFAULT_CONFIG
    s = {"top_n": d["top_n"], "rebal_freq": d["rebal_freq"], "weight_method": d["weight_method"], "buffer_n": d["buffer_n"], "cost_bps": d["cost_bps"],
         "ema_period": d["ema_period"], "high_pct": d["high_pct"], "ath_pct": None, "exit_ema_period": d.get("exit_ema_period"),
         "exit_high_pct": d.get("exit_high_pct"), "exit_ath_pct": None, "ath_min_years": 3.0, "score_method": "sharpe",
         "weights": tuple(d["config_weights"]), "rule": bp.DEFAULT_RULE, "score_skip": int(d.get("score_skip") or 0),
         "no_buy_index": d.get("no_buy_index"), "hold_cap": d["hold_cap"]}
    bounds = bv._history_bounds()
    choice = {"index": key, "start": pd.Period(start, "M"), "end": pd.Period(end, "M") if end else bounds["months"][-1], "floor": 0.0}
    return s, bv._history_inputs(pd.DataFrame(), choice, bounds)


def engine(s: dict, h: dict, tag: str = "", **extra) -> dict:
    """One run of `run_backtest` as the Backtest page calls it; `extra`: a gate."""
    from src.engine import backtest_page as bp
    from src.ui.views import backtest_view as bv
    n5 = pd.read_csv(ROOT / "data" / "benchmarks.csv", parse_dates=["date"]).set_index("date")["nifty500"].dropna()
    d = bp.DEFAULT_CONFIG
    return bv._run(s, {**h, "close_fingerprint": h["close_fingerprint"] + tag}, n5, d["stock_cap"], d["sector_cap"], extra=extra)


def gate(h: dict, rows, out: list[set[str]]) -> pd.DataFrame:
    """The shares that stay, as the engine's `extra_gate`: one True/False row a rank day. The ranks after the last month counted (the page's
    current book, in no figure here) pass everyone."""
    days = h["close"].index
    f = pd.DataFrame(True, index=days[[i for i in rc.signal_positions(days, 0, rc.THROUGHOUT) if i >= rows[0][0]]], columns=h["close"].columns)
    for (i, *_), drop in zip(rows, out, strict=True):
        f.loc[h["close"].index[i], sorted(drop & set(f.columns))] = False
    return f


def stretches(c: pd.Series) -> tuple[pd.Series, pd.Series]:
    """The curve to the last close of 2018 and from that same close: the move into 2019 is in the second (S311)."""
    cut = c.index[c.index.searchsorted(SPLIT, side="right") - 1]
    return c.loc[:cut], c.loc[cut:]


def figures(curve: pd.Series) -> dict:
    """% a year in each stretch and over all years, each calendar year, the worst one and the deepest fall."""
    from src.engine import backtest_page as bp
    from src.engine.metrics import max_drawdown
    c = curve.dropna()
    c.index = pd.DatetimeIndex(c.index)
    ends = c.groupby(c.index.year).last()
    years = (ends / ends.shift(1) - 1).dropna()
    first, second = stretches(c)
    return {"2010-18": 100 * bp.a_year(first), "2019-26": 100 * bp.a_year(second), "all": 100 * bp.a_year(c),
            "years": (100 * years).to_dict(), "worst": 100 * years.min(), "worst year": int(years.idxmin()), "fall": 100 * max_drawdown(c)}


def show(name: str, f: dict) -> None:
    print(f"{name:42s} 2010-18 {f['2010-18']:6.2f}  2019-26 {f['2019-26']:6.2f}  all {f['all']:6.2f}  worst year {f['worst']:6.2f} ({f['worst year']})"
          + (f"  deepest fall {f['fall']:6.2f}" if "fall" in f else ""), flush=True)


def step_engine(g: Ground, prices: str, out: Path) -> None:
    s, h = page_inputs(prices, "nifty_500", "2010-01")
    res = {"live": engine(s, h)}
    f = figures(pd.Series(res["live"]["equity_curve"]))
    show("live rule", f)
    if abs(f["all"] - 24.6) > 0.1 or abs(f["fall"] + 33.0) > 0.1:
        raise SystemExit("the live rule does not give its known 24.6% a year and a fall of 33.0%: stop")
    assert h["close"].index.equals(g.days), "the engine and the filter count sessions differently"
    m = Months(g)
    drop = m.dropped(lambda ev, mv, n: mv)
    (out / "months.pkl").write_bytes(pickle.dumps({"rows": m.rows, "drop": drop}))
    res["filter"] = engine(s, h, "|weaker half out", extra_gate=gate(h, m.rows, drop), extra_gate_mode="both")
    show("weaker half dropped", figures(pd.Series(res["filter"]["equity_curve"])))
    (out / "engine.pkl").write_bytes(pickle.dumps(res))


# ── a quick account for the random filters, the engine's own steps on arrays ─────────────────────────────────────────
class Quick:
    """The live rule month by month: scores, the buying and the keeping rule are worked out once (the engine's own functions), then a filter is one
    pass over the months. `check` holds it to the engine, month end by month end."""

    def __init__(self, g: Ground, s: dict, h: dict, signals: list[int] | None = None):
        from src.engine import backtester as bt
        from src.engine import backtest_page as bp
        from src.engine.calendar_momentum import anchor_frame, daily_log_returns
        px = h["close"]
        self.cols = list(px.columns)
        self.at = {c: j for j, c in enumerate(self.cols)}
        ff, lr, anchor = px.ffill(), daily_log_returns(px), anchor_frame(px)
        e50, e200 = px.ewm(span=s["ema_period"]).mean(), px.ewm(span=s["exit_ema_period"]).mean()
        self.ff = ff.to_numpy()
        self.signals = signals or g.signals
        self.end = int(px.index.searchsorted(LAST, side="right")) - 1
        w = np.array(s["weights"]) / sum(s["weights"])
        d = bp.DEFAULT_CONFIG
        self.n, self.keep, self.cost, self.cap = s["top_n"], s["buffer_n"], s["cost_bps"] / 1e4, d["hold_cap"]
        self.size, self.reset, self.sector_cap = d["buy_size"], tuple(d["weight_reset_months"]), d["sector_cap"]
        self.slots = bt.sector_slots(s["top_n"], d["stock_cap"], d["sector_cap"])
        same = sorted(set(bt.SAME_COMPANY.values()))
        self.company = np.array([1 + same.index(bt.SAME_COMPANY[c]) if c in bt.SAME_COMPANY else 0 for c in self.cols])
        before = sorted((pd.Timestamp(k), {**h["sector_map"], **v}) for k, v in (h.get("sector_before") or {}).items())
        self.months, memo = [], {}
        warm = bt._warmup_cutoff_rows(px, bt.EMA_MIN_PRINTS)
        for i in self.signals:
            day = px.index[i]
            member = bt._index_mask(h["membership"], px.columns, rc.member_day(day, rc.THROUGHOUT), memo).to_numpy()
            gap = bt.gap_log_returns(px) if day >= pd.Timestamp(bt.GAP_RETURNS_FROM) else None
            z = bt._signal_scores(px, lr, i, bt.MOMENTUM_WINDOWS, list(w), anchor=anchor, metric="sharpe", members=pd.Series(member, index=px.columns),
                                  on=day, members_from=rc.THROUGHOUT, gap_ret=gap, gap_from=bt.GAP_RETURNS_FROM).to_numpy()
            p, high = px.iloc[i].to_numpy(), bt._rolling_high_at(px, i).to_numpy()
            a50, a200 = (np.where((day < pd.Timestamp(bt.EMA_WARMUP_FROM)) | (warm <= i), e.iloc[i].to_numpy(), np.nan) for e in (e50, e200))
            with np.errstate(invalid="ignore"):
                near = (p >= high * s["high_pct"]) & (p > 0)
                buy, hold = near & (p > a50), near & (p > a200)
            order = pd.Series(z, index=px.columns)[member & np.isfinite(z)].sort_values(ascending=False)
            order = np.array([self.at[c] for c in order.index])
            labels = next((m for since, m in before if day < since), h["sector_map"])
            number: dict[str, int] = {}
            sector = np.array([number.setdefault(labels.get(c, "Other"), len(number)) for c in self.cols])
            self.months.append((i, day.month, order, buy, hold, sector))

    def run(self, out: list[set[str]] | None = None, mode: str = "both", detail: list | None = None) -> np.ndarray:
        """The account at each fill and at the end (1.0 at the first fill), after costs. `out`: the shares dropped each month; `mode` "entry": a
        share held may stay."""
        value, track = 1.0, [1.0]
        held, weight, filled = np.array([], dtype=int), np.array([]), None
        acct = base = 1.0
        for k, (i, month, order, buy, hold, sector) in enumerate(self.months):
            is_held = np.zeros(len(self.cols), bool)
            is_held[held] = True
            ok = buy | (hold & is_held)
            if out is not None:
                gone = np.zeros(len(self.cols), bool)
                gone[[self.at[c] for c in out[k] if c in self.at]] = True
                ok = ok & ~(gone if mode == "both" else gone & ~is_held)
            ranked = order[ok[order]]
            used, firms, book = {}, set(), []

            def fits(j, used=used, firms=firms, sector=sector):
                if self.company[j] and self.company[j] in firms:
                    return False
                if used.get(sector[j], 0) >= self.slots:
                    return False
                used[sector[j]] = used.get(sector[j], 0) + 1
                if self.company[j]:
                    firms.add(self.company[j])
                return True
            for j in ranked[: self.keep]:
                if len(book) < self.n and is_held[j] and fits(j):
                    book.append(j)
            kept = set(book)
            for j in ranked:
                if len(book) >= self.n:
                    break
                if j not in kept and fits(j):
                    book.append(j)
            book = np.array(book, dtype=int)
            f = i + 1
            # the old book as it stands at this fill
            stand = np.zeros(len(self.cols))
            if filled is not None:
                if len(held):
                    grown = weight * self._growth(held, filled, f)
                    cash = max(1.0 - weight.sum(), 0.0)
                    acct *= (cash + grown.sum()) / (cash + weight.sum())
                    stand[held] = grown / (grown.sum() + cash)
            w = np.full(len(book), 1.0 / self.n)
            if month in self.reset or filled is None:
                base = acct
            if month not in self.reset and len(book):
                was = stand[book] * is_held[book]
                old = was > 0
                w = np.where(old, np.minimum(was, self.cap), 0.0)
                by = np.bincount(sector[book], weights=w)
                for q in np.flatnonzero(by > self.sector_cap):
                    w[sector[book] == q] *= self.sector_cap / by[q]
                new = np.flatnonzero(~old)
                if len(new):
                    each = min(self.size * base / acct, max(1.0 - w.sum(), 0.0) / len(new), self.cap)
                    for q in new:
                        w[q] = max(min(each, self.sector_cap - w[sector[book] == sector[book[q]]].sum()), 0.0)
            full = np.zeros(len(self.cols))
            full[book] = w
            turn = np.abs(full - stand).sum() / 2
            drag = turn * self.cost
            acct *= 1 - drag
            stop = self.months[k + 1][0] + 1 if k + 1 < len(self.months) else self.end
            cash = max(1.0 - w.sum(), 0.0)
            if len(book):
                one, end = (cash + (w * self._growth(book, f, t)).sum() for t in (f + 1, stop))
                total = cash + w.sum()
                value *= (one / total - drag) * (end / one)
            else:
                value *= 1 - drag
            track.append(value)
            if detail is not None:
                detail.append((i, [self.cols[j] for j in book], turn, len(set(held) - set(book)), len(set(book) - set(held)), w.copy()))
            held, weight, filled = book, w, f
        return np.array(track)

    def _growth(self, j, a: int, b: int) -> np.ndarray:
        with np.errstate(divide="ignore", invalid="ignore"):
            x = self.ff[b, j] / self.ff[a, j]
        return np.where(np.isfinite(x) & (x > 0), x, 1.0)

    def curve(self, track: np.ndarray, days: pd.DatetimeIndex) -> pd.Series:
        return pd.Series(track, index=days[[m[0] + 1 for m in self.months] + [self.end]])


def month_figures(c: pd.Series) -> dict:
    """`figures` of an account known at month ends (no deepest fall)."""
    f = figures(c)
    f.pop("fall")
    return f


def quick(g: Ground, prices: str, out: Path) -> tuple[Quick, dict]:
    s, h = page_inputs(prices, "nifty_500", "2010-01")
    q = Quick(g, s, h)
    res, m = pickle.loads((out / "engine.pkl").read_bytes()), pickle.loads((out / "months.pkl").read_bytes())
    for name, drop in (("live", None), ("filter", m["drop"])):
        mine = q.curve(q.run(drop), g.days)
        site = pd.Series(res[name]["equity_curve"]).dropna()
        site.index = pd.DatetimeIndex(site.index)
        gap = float((mine / site.reindex(mine.index) - 1).abs().max())
        print(f"quick account against the site's engine, {name}: widest gap at {len(mine)} month ends {gap:.1e}", flush=True)
        if not gap < 1e-9:
            raise SystemExit("the quick account is not the engine: stop")
    return q, m


DRAWS, SEED = 1000, 360


def step_random(g: Ground, prices: str, out: Path) -> None:
    q, m = quick(g, prices, out)
    months = Months.__new__(Months)
    months.rows = m["rows"]
    firms = {c: n for n, c in enumerate(sorted(set(g.events["co"])))}
    line = pd.factorize(pd.Series([firms[c] for c in g.events["co"]]).astype(str) + "|" + g.events["quarter"].astype(str))[0]
    rng, got, fresh, buying = np.random.default_rng(SEED), [], [], []
    for k in range(DRAWS):
        number = rng.random(len(g.events))[line]
        half = months.dropped(lambda ev, mv, n, number=number: number[ev])
        got.append(month_figures(q.curve(q.run(half), g.days)))
        buying.append(month_figures(q.curve(q.run(half, "entry"), g.days)))          # looked at: the same half, kept from buying only
        if k < 200:          # looked at: a half drawn afresh each month
            fresh.append(month_figures(q.curve(q.run(months.dropped(lambda ev, mv, n: rng.random(len(ev)))), g.days)))
        if k % 100 == 99:
            print(k + 1, "drawn", flush=True)
            (out / "random.pkl").write_bytes(pickle.dumps({"kept": got, "fresh": fresh, "buying": buying}))
    place(q, m, g, got, "random halves")
    place(q, m, g, fresh, "random halves, drawn afresh each month")
    place(q, m, g, buying, "random halves, buying only", "entry")


def place(q: Quick, m: dict, g: Ground, got: list[dict], name: str, mode: str = "both") -> None:
    mine = month_figures(q.curve(q.run(m["drop"], mode), g.days))
    for part in ("2010-18", "2019-26", "all", "worst"):
        v = np.array([x[part] for x in got])
        print(f"{name}, {part}: filter {mine[part]:.2f}, beats {int((v < mine[part]).sum())} of {len(v)}; random middle {np.median(v):.2f}, "
              f"5th {np.quantile(v, .05):.2f}, 95th {np.quantile(v, .95):.2f}, best {v.max():.2f}", flush=True)


# ── looked at, without a pass mark ───────────────────────────────────────────────────────────────────────────────────
def same(ev, mv, n):
    return mv


def books(stays: pd.DataFrame) -> tuple:
    """The live rule, the test, and the same halves kept from buying only, as the engine's keywords."""
    return (("live rule", {}), ("filter", {"extra_gate": stays, "extra_gate_mode": "both"}), ("filter, buying only", {"extra_gate": stays, "extra_gate_mode": "entry"}))


def lists_apart(g: Ground, m: Months) -> dict[str, list[set[str]]]:
    """The weaker half dropped within the Nifty 100 alone, and within the other members alone; the rest keep their places."""
    large = iu.index_history("nifty_100")
    out = {"Nifty 100 alone": [], "the other 400 alone": []}
    for i, mem, ev, mv in m.rows:
        on = members_on(large, rc.member_day(g.days[i], rc.THROUGHOUT).date(), canonical=True)
        top = np.array([s in on for s in mem])
        for name, part in (("Nifty 100 alone", top), ("the other 400 alone", ~top)):
            has = np.flatnonzero(part & (ev >= 0))
            out[name].append({mem[k] for k in has[np.argsort(mv[has], kind="stable")[: len(has) // 2]]})
    return out


def step_beside(ann: str, g: Ground, prices: str, out: Path) -> None:
    from src.engine import after_tax
    from src.engine import backtest_page as bp
    from src.engine import backtest_rules as br
    from src.ui.views import backtest_view as bv
    q, m = quick(g, prices, out)
    months = Months.__new__(Months)
    months.rows, drop, keep = m["rows"], m["drop"], {}

    def line(name, track):
        keep[name] = month_figures(q.curve(track, g.days))
        show(name, keep[name])
    d0, d1 = [], []
    line("live rule", q.run(detail=d0))
    line("weaker half dropped (the test)", q.run(drop, detail=d1))
    line("weaker half not bought, a holding stays", q.run(drop, "entry"))
    line("move to the close of the result's session", q.run(Months(g, after=0).dropped(same)))
    line("stronger half dropped", q.run(months.dropped(lambda ev, mv, n: -mv)))
    for name, x in lists_apart(g, months).items():
        line(name, q.run(x))
    yrs = len(q.months) / 12
    for name, d in (("live rule", d0), ("filter", d1)):
        print(f"{name}: bought a year {sum(x[4] for x in d) / yrs:.0f}, sold {sum(x[3] for x in d) / yrs:.0f}, turned over a year {100 * sum(x[2] for x in d) / yrs:.0f}%, "
              f"shares held {np.mean([len(x[1]) for x in d]):.1f}, months with fewer than 20: {sum(len(x[1]) < 20 for x in d)}")
    print("of the live rule's holdings, in the weaker half, of 100:", round(100 * np.mean([len(set(x[1]) & a) / max(len(x[1]), 1) for x, a in zip(d0, drop)]), 1))
    print("holdings in common, of 20:", round(np.mean([len(set(a[1]) & set(b[1])) for a, b in zip(d0, d1)]), 1))
    # the move beside the live rank, and the month after
    ff, rho, lead = q.ff, [], []
    for (i, mem, ev, mv), (_i, _mo, order, buy, _h, _s), nxt in zip(months.rows, q.months, [*[x[0] + 1 for x in q.months[1:]], q.end], strict=True):
        place = {q.cols[j]: n for n, j in enumerate(order)}
        has = [k for k in np.flatnonzero(ev >= 0) if mem[k] in place]
        rho.append(pd.Series(mv[has]).rank().corr(pd.Series([-place[mem[k]] for k in has]).rank()))
        j = np.array([q.at[mem[k]] for k in np.flatnonzero(ev >= 0)])
        v = mv[ev >= 0]
        ret = ff[nxt, j] / ff[i + 1, j] - 1
        low = np.zeros(len(j), bool)
        low[np.argsort(v, kind="stable")[: len(j) // 2]] = True
        top = buy[j]
        lead.append((g.days[i], np.nanmean(ret[~low]) - np.nanmean(ret[low]), np.nanmean(ret[~low & top]) - np.nanmean(ret[low & top]) if (low & top).any() and (~low & top).any() else np.nan))
    lead = pd.DataFrame(lead, columns=["day", "all", "buyable"]).set_index("day")
    print(f"rank agreement of the move and the live score: {np.mean(rho):.2f} a month on average")
    for a, b, name in (("2009-12", "2018-11", "2010-18"), ("2018-12", "2026-12", "2019-26")):
        x = lead.loc[a:b]
        print(f"stronger half less weaker half, % the next month, {name}:", {c: f"{100 * x[c].mean():.2f} (t {x[c].mean() / x[c].std(ddof=0) * np.sqrt(x[c].count() - 1):.1f})" for c in x})
    # after tax, in the engine
    s, h = page_inputs(prices, "nifty_500", "2010-01")
    n5 = pd.read_csv(ROOT / "data" / "benchmarks.csv", parse_dates=["date"]).set_index("date")["nifty500"].dropna()
    upto = h["close"].loc[: h["close"].index[h["close"].index > LAST][0]]
    c = bp.DEFAULT_CONFIG
    base = {**bv.engine_kwargs(s), "stock_cap": c["stock_cap"], "sector_cap": c["sector_cap"], "sector_before": h["sector_before"]}
    for name, extra in books(gate(h, months.rows, drop)):
        res, (pre, post) = after_tax.run(upto, n5, "nifty_500", bp.DEFAULT_START.start_time, {}, settings={**base, **extra}, sector_map=lambda cols: h["sector_map"])
        eq = pd.Series(res["equity_curve"]).dropna()
        y = bp.calendar_years(eq)
        keep["tax " + name] = {k: after_tax.cagr(after_tax.CAPITAL, v, y) for k, v in (("before", pre["value"]), ("after", post["after_liquidation"]))}
        print("after tax, sold at the end:", name, {k: round(v, 2) for k, v in keep["tax " + name].items()}, flush=True)
    # five days of review, and the other lists
    for early in br.REVIEW_DAYS:
        with br.review_day(early):
            e = Ground(ann, prices)
            e_drop = Months(e)
            row = {}
            for name, extra in books(gate(h, e_drop.rows, e_drop.dropped(same))):
                eq = pd.Series(engine(s, h, f"|{early}|{name}", **extra)["equity_curve"]).dropna()
                eq.index = pd.DatetimeIndex(eq.index)
                row[name] = figures(eq.loc[FIRST:])
                show(f"review {early} sessions earlier, {name}", row[name])
            keep[f"review {early}"] = row
    for key, start in (("nifty_total_market", "2021-11"), ("nifty_midcap_150", "2016-04"), ("nifty_smallcap_250", "2016-04"), ("nifty_microcap_250", "2021-10"), ("nifty_100", "2010-01")):
        e = Ground(ann, prices, key)
        s2, h2 = page_inputs(prices, key, start)
        e.signals = [i for i in e.signals if rc.member_day(e.days[i], rc.THROUGHOUT) >= pd.Timestamp(start)]
        rows = Months(e)
        row = {}
        for name, extra in books(gate(h2, rows.rows, rows.dropped(same))):
            eq = pd.Series(engine(s2, h2, f"|{key}|{name}", **extra)["equity_curve"]).dropna()
            eq.index = pd.DatetimeIndex(eq.index)
            ends = eq.groupby(eq.index.year).last()
            row[name] = {"all": 100 * bp.a_year(eq), "years": (100 * (ends / ends.shift(1) - 1).dropna()).to_dict()}
            print(f"{key} from {start}, {name}: {row[name]['all']:.2f} a year,", {k: round(v) for k, v in row[name]["years"].items()}, flush=True)
        keep[key] = row
    (out / "beside.pkl").write_bytes(pickle.dumps(keep))


def quiet() -> None:
    logging.disable(logging.ERROR)
    warnings.filterwarnings("ignore")


def main() -> None:
    quiet()
    ann, prices, out, step = sys.argv[1:5]
    Path(out).mkdir(parents=True, exist_ok=True)
    g = Ground(ann, prices)
    if step == "coverage":
        coverage(g)
    elif step == "hand":
        hand(g, ann)
    elif step == "engine":
        step_engine(g, prices, Path(out))
    elif step == "random":
        step_random(g, prices, Path(out))
    elif step == "beside":
        step_beside(ann, g, prices, Path(out))
    else:
        raise SystemExit(f"no step {step}")


if __name__ == "__main__":
    main()
