"""The Data page's figures: can one trust the prices today? What came in, what was changed, what is wrong and how old each thing is.

The closes are the ones the places are counted from; NSE's long daily file is held against them (lib/data_checks.py). The changed days are
lib/changes.py's, the 27 files and their rules src/core/datasets.py's: the same source as today's Data and Configuration pages. Whether the
prices are late is said in the browser, by the hour of the reader, as the Dashboard does. A share's own days lie in pieces (lib/pieces.py).
The owner's part goes to the owner alone (`_own`)."""
from __future__ import annotations

import json
import os
from typing import Any

import pandas as pd

from src.core import datasets, disk_memo
from src.core.config import INDICES_LOCAL
from src.core.logger import logger
from src.newlook import pages
from src.newlook.lib import changes, data_checks, everybody, owner_tools, packed, paid, past_prices, pieces, price_to_profit, profits, version
from src.newlook.lib import market_figures as mf
from src.newlook.lib.book_figures import iso, number
from src.newlook.lib.everybody import ORDER
from src.newlook.lib.kept import Kept

# What the page needs and the site's server does not hold: the file, its size, who would write it.
NOT_HELD = ()             # S389: the closes before 2008 and those of shares outside the long file come from scripts/build_closes_beside.py
FILES = tuple(dict.fromkeys((*everybody.FILES, "track_record.json", "track_record_1000.json", "track_record_500.json", "track_record_nano.json", "record_books.json", "membership_history.json", "price_limits.json", "at_limit.csv", "closes_beside.csv", "highest_close.json",
                             "reference/nse/corporate_actions_recent.json", "reference/nse/holidays.csv", "reference/screener_quarters.csv", "reference/nse_result_parts.csv", "reference/results_restated.csv",
                             "indices/ind_niftytotalmarket_list.csv", *(f"indices/{os.path.basename(p)}" for p in INDICES_LOCAL.values()), *(d.file.removeprefix("data/") for d in datasets.DATASETS if d.page))))
CACHED = ("nse_long_report.json",)      # fetched beside the long file; its revision stands in the page's name (_version)
SINCE = "2024-10-01"            # the changed days begin here
STRIP = 36                      # trading days of a share's picture
AFTER = 13                      # of them after its newest change
LATELY = 45                     # days of "what was changed lately"
FAILED = .1                     # a company that is gone had failed if it ended below this part of its high
VISIBLE = .5                    # points by which the exchange's change and ours must part to be a changed day
TERMS = {"rights": "new shares offered to holders", "demerger": "a part split off", "dividend": "a very large dividend"}
WORTH = {("DALMIASUG", "2025-10-31"): .09}      # a split-off still in the long file, in percent of the price: one share of Dalmia Bharat Refractories for 48 (S426)


def _version() -> str:
    from src.loaders import nse_long
    return version.of("data", FILES, *(nse_long.published(name=f) or "none" for f in CACHED))


KEPT = Kept("data", _version)


def kept() -> tuple[dict, bool] | None:
    try:
        owner_tools.answer()            # every run of this page passes here first (frame.Look.early)
    except Exception:  # noqa: BLE001 - the page stands without the owner's buttons
        logger.exception("New look: the owner's buttons could not be answered.")
    held = pieces.ready(KEPT)
    return held and (_seen_by_owner(held[0]), held[1])


def _seen_by_owner(out: dict) -> dict:
    """The page with the lists as they lie here now; the owner's part only for the owner."""
    from src.ui.views.config_view import owner_mode
    out = {**out, "D": {**out["D"], "disk": owner_tools.on_disk()}}
    return {**out, "_own": 1, "D": {**out["D"], "own": owners()}} if owner_mode() else out


def figures(site: Any) -> dict:
    """The page for everybody, and with it the owner's part when the owner looks (config_view.owner_mode)."""
    return _seen_by_owner(pieces.figures(KEPT, lambda: make(site), lambda: make(site, first=True), getattr(site, "show", None)))


def owners() -> dict:
    """What only the owner sees: the copies the server keeps. The files themselves are in D.files, the buttons in lib/owner_tools.py."""
    from src.ui.views import data_view as dv
    said = (("Market values", dv.MCAPS_FILE, "rebuilt when needed"), ("Sectors", dv.TV_CLASSIFICATION_FILE, "missing"),
            ("The exchange\u2019s four levels of sectors", dv.NSE_CLASSIFICATION_FILE, "missing"))
    return {"server": [[n, "present" if os.path.exists(p) else absent, os.path.getsize(p) if os.path.exists(p) else None] for n, p, absent in said],
            "why": {d.name: d.why for d in datasets.DATASETS if d.page}}


# ── the files ─────────────────────────────────────────────────────────────────

def read_by(file: str, told: str) -> str:
    """The pages that read a file of data/, from what each new page says it reads (its FILES), so that the page a late file touches is the one a reader finds it on
    (S415: the institutions' file was put down to the Dashboard, which has no figure of it; Market has). `told` is today's pages' word for it
    (core/datasets.py): it stands for what every page reads; "" for a file that today's Dashboard alone reads."""
    from importlib import import_module
    titles = {n: p.title for n, p in pages.built().items()}
    have = [titles[p] for p in (*pages.MENU, "stock") if p in titles and p != "data" and file in getattr(import_module(f"src.newlook.figures.{p}"), "FILES", ())]
    return told if told.startswith("Every page") or file in version.LISTS else ", ".join(have) or ("" if told == "Dashboard" else told)


def file_rows() -> list[list]:
    """[name, daily, weekly or monthly, when it is brought up to date, how late it may be, its last date, who reads it], in the order the jobs run."""
    from src.loaders.nse_prices import closes_path
    out = []
    for d in sorted((d for d in datasets.DATASETS if d.page), key=datasets.arrival):
        path = version.held(d.file.removeprefix("data/"))
        if not path.exists() and d.file.endswith("nse_prices/closes.parquet"):
            path = closes_path() or path        # not in the repository: the published copy is what the pages read
        last = datasets.read_date(str(path), d.how, str(version.held(d.frozen_into.removeprefix("data/"))) if d.frozen_into else None)
        out.append([d.name, d.kind, datasets.updates(d), d.lag, iso(last), read_by(d.file.removeprefix("data/"), d.readers)])
    return out


def lists_read() -> dict:
    """When the exchange's lists were last read, Indian time, and whether the last try failed; the codes in its list of the Total Market."""
    from src.ui.views.config_view import sync_time_ist
    out: dict[str, Any] = {"at": None, "failed": None, "codes": []}
    try:
        meta = json.loads(version.held("indices_sync_meta.json").read_text(encoding="utf-8"))
        at, tried = (sync_time_ist(meta.get(a), meta.get(b)) for a, b in (("timestamp", "last_synced"), ("last_attempt_timestamp", "last_attempt")))
        out["at"] = None if at is None else f"{at:%Y-%m-%dT%H:%M}"
        out["failed"] = f"{tried:%Y-%m-%dT%H:%M}" if meta.get("last_attempt_ok") is False and tried is not None else None
        out["codes"] = pd.read_csv(version.held("indices/ind_niftytotalmarket_list.csv"))["Symbol"].astype(str).str.strip().tolist()
    except (OSError, ValueError, KeyError) as exc:
        logger.warning("New look: when the lists were read is not known (%s).", type(exc).__name__)
    return out


# ── the changed days ──────────────────────────────────────────────────────────

def as_printed(ours: pd.DataFrame, changed: pd.DataFrame, printed: pd.DataFrame, codes: dict[str, str], listed: pd.Series) -> pd.DataFrame:
    """The exchange's own closes of the days in `ours`: as it printed them where the site holds that file, else ours with every later
    change put back. `codes`: {our code: the exchange's, where it has changed}; `listed`: the first day of each on the exchange, before which
    our closes are the other exchange's."""
    out = ours.copy()
    for code, g in changed[(changed["status"] == "ok") & changed["factor"].notna()].groupby("code"):
        if code in out.columns:
            for day, f in zip(g["date"], g["factor"]):
                if f > 0:
                    out.loc[out.index < day, code] /= f
    theirs = printed.rename(columns={n: o for o, n in codes.items()})
    theirs = theirs.loc[:, ~theirs.columns.duplicated()]
    both = [c for c in theirs.columns if c in out.columns]
    days = out.index[(out.index >= theirs.index[0]) & (out.index <= theirs.index[-1])] if len(theirs) else out.index[:0]
    out.loc[days, both] = theirs[both].reindex(days)        # a day the exchange has no close of stays empty, though ours may be the other exchange's
    for code in out.columns.difference(both):
        if pd.notna(listed.get(code)):
            out.loc[out.index < listed[code], code] = float("nan")
    return out


def changed_days(changed: pd.DataFrame, ours: pd.DataFrame, theirs: pd.DataFrame, group: dict[str, int]) -> tuple[list[list], dict[str, list]]:
    """([day, code, what, the exchange's change in %, ours, its close before, its close that day, what an old price is multiplied by, kind, list]
    of every ranked share's day on which the two part, newest first; {code: [day, kind, points]} of an offer or a split-off that moved less)."""
    out, beside = [], {}
    for r in changed[(changed["status"] == "ok") & (changed["date"] >= pd.Timestamp(SINCE))].itertuples():
        if r.code not in group or r.date not in ours.index:
            continue
        a, b = theirs[r.code][:r.date].dropna(), ours[r.code][:r.date].dropna()
        if len(a) < 2 or len(b) < 2 or a.index[-1] != r.date or b.index[-1] != r.date:
            continue
        pr, own = (a.iloc[-1] / a.iloc[-2] - 1) * 100, (b.iloc[-1] / b.iloc[-2] - 1) * 100
        if abs(pr - own) <= VISIBLE:
            beside.setdefault(r.code, [iso(r.date), r.kind, 0.0])
            continue
        step = (1 + pr / 100) / (1 + own / 100)         # what our file really took out; the announced division where it is that
        factor = float(r.factor) if r.factor and abs(r.factor / step - 1) < .01 else step
        out.append([iso(r.date), r.code, changes.words(r.kind, r.factor, r.code, r.date) or TERMS.get(r.kind, r.kind), number(pr), number(own),
                    number(a.iloc[-2], 2), number(a.iloc[-1], 2), round(factor, 6), r.kind, group[r.code]])
    known = {c[1] for c in out}
    return out, {s: v for s, v in beside.items() if s not in known}


def lately(changed: pd.DataFrame, days: list[list], ours: pd.DataFrame, theirs: pd.DataFrame, day: pd.Timestamp, group: dict[str, int], gone: dict[str, str]) -> list[list]:
    """[day, code, what, the exchange's change, ours, ok, check, waiting, none or due, factor, list or -1] of the last 45 days and those still to come. none: the
    share has had no price since, so there is nothing to check; the day of its last one stands last. `gone`: {code: that day}."""
    out = []
    for r in changed[changed["date"] > day - pd.Timedelta(days=LATELY)].itertuples():
        f = None if r.factor is None or r.factor != r.factor else round(float(r.factor), 6)
        pr, own = (None if v is None or v != v else number(v * 100) for v in (r.printed, r.ours))      # the nightly check's, rounded once already
        if r.status == "ok" and r.code in ours.columns and r.date in ours.index:
            a, b = theirs[r.code][:r.date].dropna(), ours[r.code][:r.date].dropna()
            if len(a) > 1 and len(b) > 1 and a.index[-1] == b.index[-1] == r.date:
                ours_, exact = (b.iloc[-1] / b.iloc[-2] - 1) * 100, (a.iloc[-1] / a.iloc[-2] - 1) * 100
                if pr is None or own is None or abs(exact - pr) < .11 and abs(ours_ - own) < .11:
                    pr, own = number(exact), number(ours_)
        status = r.status if r.status != "ok" or pr is not None and own is not None else "waiting"
        since = gone.get(r.code) if status == "waiting" and r.date <= day else None
        status, tail = ("none", [since]) if since and since < iso(r.date) else (status, [])
        out.append([iso(r.date), r.code, changes.words(r.kind, r.factor, r.code, r.date) or TERMS.get(r.kind, r.kind), pr, own, status, f, group.get(r.code, -1), *tail])
    return out


def at_the_lowest(low: dict[str, list[int] | None], closes: pd.DataFrame, shares: Any) -> list[list]:
    """[code, name, days running at its lowest price allowed, on how many of them no other price all day, the change over these days in %]; longest first."""
    out = []
    for s, v in low.items():
        if v:
            p = closes[s].dropna()
            out.append([s, shares.name(s), v[0], v[2], number((p.iloc[-1] / p.iloc[-1 - v[0]] - 1) * 100) if len(p) > v[0] else None])
    return sorted(out, key=lambda q: (-q[2], -q[3], q[1]))


def left_in(still: list[tuple[str, str]] | None, shares: Any) -> list[list] | None:
    """[code, name, day, what it was worth in % where that is known] of every split-off the long file still shows as a fall; None when the file does not say."""
    return None if still is None else [[s, shares.name(s) if shares.today(s) else s, d, WORTH.get((s, d))] for s, d in still]


def strips(ours: pd.DataFrame, theirs: pd.DataFrame, days: list[list], sessions: pd.DatetimeIndex) -> dict[str, list]:
    """{code: [the place of its first day among the page's days, the exchange's closes of 36 trading days, packed, its newest changed day or -1]}: for
    a changed share round its newest change, from that day on as what one old share became; for every other the last ones."""
    newest: dict[str, int] = {}
    for k, c in enumerate(days):
        newest.setdefault(c[1], k)
    at, n = {iso(d): i for i, d in enumerate(sessions)}, len(sessions)
    values = theirs.reindex(sessions)
    out = {}
    for s in ours.columns:
        k, e, a = newest.get(s, -1), n, max(0, n - STRIP)
        if k >= 0:
            i = at[days[k][0]]
            e = min(n, max(STRIP, i + AFTER))
            a = max([0, e - STRIP, *(at[c[0]] for c in days if c[1] == s and at[c[0]] < i)])
        v = values[s].to_numpy(float).copy()
        if k >= 0:                      # in the scale of one old share, so that a price of hundreds and one of tens are told as finely
            v[at[days[k][0]]:] /= days[k][7]
        out[s] = [a, *packed.closes(v[a:e]), k]
    return out


# ── what moves with the long file, once a week ────────────────────────────────

def of_the_history(still: set[str]) -> dict:
    """What NSE's long file says of the companies that are gone and of where the prices begin, kept until that file changes."""
    from src.engine.index_universe import ever_members, index_history
    from src.engine.membership import members_on
    from src.engine.pit_breadth import member_mask
    from src.loaders import nse_long

    def count() -> dict:
        from pathlib import Path

        import pyarrow.parquet as pq

        from src.core.config import DATA_DIR
        path = Path(DATA_DIR) / nse_long.CLOSE_FILE
        if not path.is_file():
            return {}
        all_ = nse_long.load_columns([c for c in pq.read_schema(path).names if c != "date" and not c.startswith("__")])
        if all_ is None or all_.empty:
            return {}
        h500 = index_history("nifty_500") or {}
        mine = all_[[c for c in all_.columns if c in ever_members(h500)]]["2009-12-01":]
        now = (members_on(h500, all_.index[-1], canonical=True) if h500 else None) or set()
        ended = data_checks.stopped(all_, still)
        then = all_["2009-12-01":"2010-01-04"]
        there = set(then.columns[then.tail(1).notna().iloc[0]]) if len(then) else set()
        return {"first": iso(all_.index[0]), "gone": len(ended), "failed": int((ended < FAILED).sum()), "bought": [s for s in ("HDFC", "MINDTREE") if ended.get(s, 0) > .5], "in_2010": len(there), "in_2010_on": iso(then.index[-1]) if len(then) else None,
                "of_today_in_2010": len(now & there), "members": len(now), "lines": data_checks.then_and_now(mine, member_mask(h500, mine.index, mine.columns), now) if now else None}
    key = disk_memo.digest("data_history", version.long_file(), version.stamp(version.held("membership_history.json")),
                           version.stamp(version.held("reference/nse/equity_l.csv")), disk_memo.code_fingerprint())
    return disk_memo.get("newlook_data_history", key, count, slot="history")


def steps_marked(path: str) -> list[dict] | None:
    """The steps our own rule marked as possible splits; None when its list cannot be read."""
    try:
        with open(path, encoding="utf-8") as f:
            return list((json.load(f).get("events") or {}).values())
    except (OSError, ValueError, AttributeError) as exc:
        logger.warning("New look: the list of the steps our rule took out not read (%s).", type(exc).__name__)
        return None


def recounted(y) -> dict | None:
    """The finished live month whose recorded figure and today's own count of it lie furthest apart: [month, recorded, counted again]."""
    if (curve := (y.record or {}).get("equity_curve")) is None:          # no month of the record could be counted again
        return None
    ends = curve.groupby(curve.index.to_period("M")).last()
    now = ends.pct_change() * 100
    rows = [(abs(now[p] - v["strategy"] * 100), m, v["strategy"] * 100, float(now[p])) for m, v in (y.ledger.get("months") or {}).items()
            if v.get("origin") == "recorded" and v.get("strategy") is not None and (p := pd.Period(m, "M")) in now.index and p < y.as_of.to_period("M") and now[p] == now[p]]
    if not rows or max(rows)[0] < .05:
        return None
    _, m, was, again = max(rows)
    return {"month": m, "recorded": number(was, 2), "again": number(again, 2)}


def earlier_elsewhere(closes: pd.DataFrame, first: pd.Series, order: pd.Index, day: pd.Timestamp) -> list[str]:
    """The ranked shares that came to the NSE within a year and have closes of a month and more before that day: the other exchange's. In `order`."""
    new = first.reindex(closes.columns).dropna()
    new = new[new > day - pd.DateOffset(years=1)]
    out = {s for s, d in new.items() if (v := closes[s].first_valid_index()) is not None and v < d - pd.Timedelta(days=31)}
    return [s for s in order if s in out]


def examples(days: list[list], ranking: pd.DataFrame, two: list[dict], day: pd.Timestamp) -> list[list[str]]:
    """[[code, what was typed]] of the shares the page opens with: the newest split or gift of shares among the Total Market's, the largest company
    with one in two years, the largest one that became two."""
    cap = ranking.set_index("Symbol")["Market Cap (Cr)"]
    big = [c for c in days if c[8] in ("split", "bonus") and c[9] == 0]
    out = [[c[1], ""] for c in big[:1]]
    other = [c[1] for c in big if pd.Timestamp(c[0]) > day - pd.DateOffset(years=2) and [c[1], ""] not in out]
    out += [[max(other, key=lambda s: cap.get(s, 0)), ""]] if other else []
    halves = [t for t in two if set(t["into"]) <= set(cap.index)]
    out += [[t["into"][0], t["typed"]] for t in sorted(halves, key=lambda t: -sum(cap[s] for s in t["into"]))[:1]]
    return out or [[ranking["Symbol"].iloc[0], ""]]


# ── everything ────────────────────────────────────────────────────────────────

def make(site: Any, first: bool = False) -> dict:       # noqa: PLR0915 - the page from top to bottom
    """`first`: the head alone, the closes of the Nifty Total Market's shares; the page says that the rest is still being read."""
    from src.engine.corporate_actions import LOG_PATH
    from src.engine.index_universe import index_history
    from src.engine.action_checks import load_announced
    from src.engine.rebalance_calendar import next_rebalance
    from src.engine.systems import membership_for
    from src.loaders import app_pack, benchmark_store, closes_beside, nse_long, nse_prices, price_limits
    from src.newlook.figures import watchlist
    from src.newlook.figures.dashboard import restated
    from src.loaders.nse_calendar import not_a_session

    all_ = everybody.read(site, "the Data page", first)
    lists, day, sessions, shares, changed, printed = all_.lists, all_.day, all_.sessions, all_.shares, all_.changed, all_.printed
    limits = price_limits.AtLimit(day, sessions)
    tm = lists["total_market"]
    group: dict[str, int] = {}
    co, place = [], {}
    for g, k in enumerate(ORDER):
        if lists[k] is None:
            continue
        for r in lists[k].ranking.sort_values("Rank", kind="stable")[["Symbol", "Rank", "CMP"]].itertuples(index=False):
            if r.Symbol not in group:
                group[r.Symbol], place[r.Symbol] = g, int(r.Rank)
                co.append([r.Symbol, int(r.Rank), g, number(r.CMP, 2)])
    ranking = pd.concat([lists[k].ranking for k in ORDER if lists[k] is not None]).drop_duplicates("Symbol")
    low = {s: watchlist.at_lowest(limits, shares.new_code.get(s, s)) for s in all_.ranked.columns if s in group} if limits.known else {}        # the ranked ones alone: the page says so
    stuck = at_the_lowest(low, all_.ranked, shares) if limits.known else None
    ours = all_.ranked[[s for s in all_.ranked.columns if s in group]].reindex(sessions[sessions >= pd.Timestamp(SINCE) - pd.Timedelta(days=70)])
    here = set(ours.columns[ours.loc[day].notna()]) if day in ours.index else set()
    shut = [iso(d) for d in pd.date_range(day - pd.Timedelta(days=20), day + pd.Timedelta(days=130)) if d.weekday() < 5 and not_a_session(d.date())]
    d: dict[str, Any] = {"to": iso(day), "sizes": [sum(v == g for v in group.values()) for g in range(len(ORDER))], "in": sum(s in here for s in group), "missing": [s for s in group if s not in here],
                         "hol": shut, "part": int(first), "of": [0 if lists[k] is None else len(lists[k].ranking) for k in ORDER], "last10": [iso(x) for x in sessions[-10:]]}
    if first:
        return {"as_of": iso(day), "D": d, "_with": {"NAMES": pieces.table("names", all_.names)}}

    # the exchange's own file beside our closes, the highs and the year behind the places
    cmp_ = pd.to_numeric(ranking.set_index("Symbol")["CMP"], errors="coerce")
    events = steps_marked(app_pack.resolve(LOG_PATH))
    exchange = nse_long.load_columns([*group, *(e["symbol"] for e in events or ()), *(shares.today(e["symbol"]) or "" for e in events or ())])
    exchange = pd.DataFrame(index=sessions[:0]) if exchange is None else exchange[:day].astype(float)
    beside_it = closes_beside.lately(day).reindex(columns=list(group)).dropna(axis=1, how="all")         # NSE's closes of the last days of the shares that file leaves out
    since_1997 = closes_beside.highest(day)
    high, tally, two, counted = {}, [], {}, []
    for g, k in enumerate(ORDER):
        if (y := lists[k]) is None:
            tally.append([0, 0, 0, 0])
            continue
        own = y.ranking[[group[s] == g for s in y.ranking["Symbol"]]]
        found, low, over, can = data_checks.high_faults(own, exchange, since_1997 and since_1997[1])
        high |= found
        tally.append([low, over, can, len(own)])
        prices = y.prices[[s for s in y.ranking["Symbol"] if s in y.prices.columns]][:day]
        apart = {s: v for s, v in data_checks.two_files(prices, exchange, day).items() if group[s] == g}
        large = [s for s in apart if ((changed["code"] == s) & (changed["kind"] == "dividend") & (changed["status"] == "ok") & (changed["date"] > day - pd.DateOffset(years=1))).any()]
        if large:
            right = data_checks.place_with(prices, large, exchange, day)
            counted += [[s, place[s], right[s], len(y.ranking)] for s in large if right.get(s, place[s]) != place[s]]
        two |= {s: v for s, v in apart.items() if s not in large}
    apart_by = [abs(a / b - 1) * 100 for a, b in two.values()]
    last_day = (exchange.loc[day] if day in exchange.index else pd.Series(dtype=float)).combine_first(beside_it.loc[day] if day in beside_it.index else pd.Series(dtype=float)).dropna()
    seen = set(last_day.index)

    theirs = as_printed(ours, changed, printed, shares.new_code, shares.nse["first"])
    days, beside = changed_days(changed, ours, theirs, group)
    for s, v in beside.items():         # how far the file the places are counted from moved on that day, beside the exchange's price
        y, t = lists[ORDER[group[s]]], pd.Timestamp(v[0])
        a, b = (p[s][:t].dropna() for p in (y.prices, theirs))
        v[2] = number(abs((a.iloc[-1] / a.iloc[-2] - b.iloc[-1] / b.iloc[-2]) * 100)) if len(a) > 1 and len(b) > 1 and a.index[-1] == b.index[-1] == t else 0.0
    strip = strips(ours, theirs, days, sessions[sessions >= ours.index[0]])

    pays, reach = paid.payments(day, lambda s: shares.today(s) or s)
    if nse_prices.load() is None:
        pays, reach = pays[:0], None            # NSE's list of the last weeks is not twelve months
    by, none = dict(iter(changed.groupby("code"))), changed.iloc[:0]
    exchanges_code = shares.new_code
    paid_of = {s: paid.year(s, g, all_.ranked[s], by.get(s, none), printed.get(s, printed.get(exchanges_code.get(s, ""))), day, s in two)
               for s, g in pays.groupby("code") if s in group and s in all_.ranked.columns}
    lowered = {s: x[0] for s, g in pays.groupby("code") if s in paid_of and (x := paid.against_today(g, by.get(s, none), day))}
    part = [lowered.get(s, v[0]) / cmp_[s] * 100 for s, v in paid_of.items() if group[s] == 0 and v[0] is not None and s in here]      # of today's price

    before = theirs[:day].iloc[:-1].ffill(limit=5).iloc[-1]
    rows: dict[str, Any] = {s: [strip[s], cmp_.get(s) if s in here else None, number(before[s], 2), beside.get(s, 0), high.get(s, 0), two.get(s, 0), paid_of.get(s, 0),
                                0 if s in here else iso(all_.ranked[s].last_valid_index()), int(s in here and s in seen)] for s in ours.columns}
    for r in rows.values():
        r[1] = number(r[1], 2)
    rows |= everybody.beside_rows(shares, everybody.unranked(all_), sessions, all_.waiting)
    everybody.send_on(rows, all_.names, printed)

    log = load_announced()
    new = earlier_elsewhere(all_.ranked[list(ours.columns)], shares.nse["first"], cmp_.index, day)
    history = of_the_history(set(shares.nse.index) | set(group))
    q = profits.read()
    quarter = profits.quarter_of(q, day)
    read = lists_read()
    halves = [{"name": t["name"], "before": rows[t["typed"]]["before"], "day": rows[t["typed"]]["day"], "now": [number(cmp_[s], 2) for s in t["into"]]}
              for t in all_.names["two"] if set(t["into"]) <= here and rows.get(t["typed"], {}).get("before")]
    began = all_.ranked[[s for s in group if group[s] == 0 and s in all_.ranked.columns]].apply(pd.Series.first_valid_index)
    held = {s for y in lists.values() if y is not None for s in y.book["Symbol"]}
    try:
        looked = json.loads(version.held("results_calendar_meta.json").read_text(encoding="utf-8")).get("fetched_on")
    except (OSError, ValueError):
        looked = None
    since_1000 = (membership_for(lists["nifty_1000"].system) or {}).get("baseline", {}).get("date") if lists["nifty_1000"] is not None else None
    today = {e["symbol"]: shares.today(e["symbol"]) or e["symbol"] for e in events or ()} | {t["typed"]: t["into"][0] for t in all_.names["two"]}
    d |= {
        "ses": [iso(x) for x in sessions[sessions >= ours.index[0]]], "co": co, "same": data_checks.equal_closes(cmp_[[s for s in cmp_.index if s in here]], last_day.to_frame(day).T if len(last_day) else exchange, day),
        "ch": days, "share_days": int(ours[SINCE:].notna().sum().sum()), "rows": lately(changed, days, ours, theirs, day, group, {g[0]: g[2] for g in all_.names["gone"]}), "checked": str(log.get("checked") or "")[:10] or None,
        "events": None if events is None else data_checks.steps_taken_out(events, exchange, today), "rule_now": log.get("rule_now"), "since97": int(since_1997 is not None), "examples": examples(days, ranking, all_.names["two"], day),
        "faults": {"div": sorted(counted, key=lambda c: group[c[0]]), "high": list(high), "tally": tally, "two": list(two),
                   "apart": [round(min(apart_by)), round(max(apart_by))] if two else None}, "held": [s for s in ranking["Symbol"] if s in held],
        "shown": {s: high[s] for s in ("SUZLON", "ITC") if s in high} or dict(list(high.items())[:1]), "left_in": left_in(nse_long.demergers_left(), shares),
        "files": file_rows(), "lists": {"n": len(read["codes"]), "at": read["at"], "failed": read["failed"], "out": [c for c in read["codes"] if c not in group]},
        "pay": {"n": sum(group[s] == 0 for s in paid_of), "over3": int(sum(v > 3 for v in part)), "to": iso(reach),
                "one": next(([s, *paid_of[s][:3]] for s in ("ITC", *ranking["Symbol"]) if s in paid_of and paid_of[s][1] is not None), None)},
        "ages": {"looked": None if looked is None else str(looked)[:10], "quarter": iso(quarter), "results": int(q[(q["quarter_end"] == quarter) & q["symbol"].isin(tm.ranking["Symbol"])]["symbol"].nunique()),
                 "base": iso(price_to_profit.BASE)},
        "history": history, "elsewhere": [len(new), new[:2]], "halves": halves, "again": recounted(tm) if past_prices.trades_as_recorded(membership_for(tm.system)) else None,
        "again_small": None if lists["smaller_companies"] is None else restated(lists["smaller_companies"]), "codes": shares.code_changes,
        "began": {**({"later": int((began > pd.Timestamp("2021-12-31")).sum()), "year": past_prices.under_a_year(all_.ranked[began.index], day)} if len(exchange) else {"later": None, "year": None}), "n500": iso(benchmark_store.read()["nifty500"].first_valid_index()),
                  "market": iso(all_.index.index[0]) if len(all_.index) and all_.index.index[0] < mf.SINCE else None, "m750": (membership_for(tm.system) or {}).get("baseline", {}).get("date"), "m1000": since_1000,
                  "m500": (index_history("nifty_500") or {}).get("baseline", {}).get("date")},
        "stuck": stuck, "check_day": [iso(x) for x in next_rebalance(day)],
    }
    return {"as_of": iso(day), "D": d, "_with": {"NAMES": pieces.table("names", all_.names)},
            "_each": pieces.each("data", rows, first=tuple(e[1] or e[0] for e in d["examples"]) + tuple(e[0] for e in d["examples"]), own=False)}
