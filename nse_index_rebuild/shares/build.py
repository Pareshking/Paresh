"""Dated share counts per NSE company (S335): counts.csv, one row per change.

    python nse_index_rebuild/shares/build.py OBS.pkl ACTIONS.pkl GR.pkl OUT_DIR

A market cap on a day is that day's ACTUAL close (never the adjusted one) times
the count in force. counts.csv columns:

    ticker      today's NSE ticker (src/loaders/nse_identity.py)
    from        first day the count is in force here
    shares      equity shares in issue
    not_before  the last day the previous count was still seen: the change lies
                after it and on or before `from`; equal to `from` for a split or
                bonus, which is dated by its ex-date. A count worked out on a split
                is not a count seen: a change read after the split may have come
                before it (Gammon India's issues of late 2004, split in March 2005)
    source      where the figure was read (SOURCES)

A split or bonus multiplies the count on its ex-date, because the price falls
that day; NSE's own files often keep the old count until the new shares are
listed weeks later, and such a reading is dropped (counted in the report).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

SOURCES = {          # best first; the first one wins on a day two sources share
    "nse_daily": "NSE daily market cap file, Issue Size (Feb 2024 on)",
    "nse_cap_file": "NSE all-company market cap list / that day's NSE close (Jan 2019 to Mar 2024)",
    "nse_capital": "NSE Nifty 50 and Next 50 monthly table, equity capital / face value (Jan 2008 on)",
    "nse_filing": "company's shareholding filing at NSE (2011, June 2015 on)",
    "nse_index_file": "NSE CNX 500 index file, ISSUE_CAP (Jan to Oct 2010)",
    "nse_review": "NSE yearly market review, month-end market cap of the Nifty 50 / close (Apr 1998 to Mar 2004)",
    "offer_document": "prospectus, letter of offer or public announcement at SEBI (company_documents.csv, with its link)",
    "bse_announcement": "company's announcement to BSE of the day it issued the shares (dated_changes.csv)",
    "dated_report": "annual report at BSE, the count on a day it states (company_documents.csv, with its link)",
    "yearly_table": "yearly capital table, financial year end (1990 on)",
    "yearly_table_2": "a second yearly capital table (2006 on, some companies since gone)",
    "annual_report": "annual report, the count two reports agree on, or read by eye",
}
YEARLY = ("yearly_table", "yearly_table_2", "annual_report")
SAME = 1e-3          # counts this close are one count
LAG_DAYS = 120       # how long NSE may take to list bonus shares


def series(obs: pd.DataFrame, acts: pd.DataFrame | None, unmade: list | None = None) -> tuple[list[dict], int]:
    """(changes, readings dropped as late) for one ticker; obs: date, shares, source, by date."""
    unmade = [] if unmade is None else unmade
    ex = [] if acts is None else [(r.ex_date, 1 / r.price_factor) for r in acts.itertuples()]
    seen = list(obs[["date", "shares", "source"]].itertuples(index=False, name=None))
    # A yearly figure from a company whose year ends after the split (CRISIL, December 2011): dated
    # 31 March it would be split twice, so it moves to the year end when the next reading says so.
    for i, (day, n, src) in enumerate(seen[:-1]):
        inside = [f for d, f in ex if day < d <= day + pd.Timedelta(days=276)]
        if src in YEARLY and inside:
            to, run = seen[i + 1][0], n
            for d, f in ex:
                run *= f if day < d <= to else 1
            later = n
            for d, f in ex:
                later *= f if day + pd.Timedelta(days=276) < d <= to else 1
            if abs(seen[i + 1][1] / later - 1) < abs(seen[i + 1][1] / run - 1):
                seen[i] = (day + pd.Timedelta(days=275), n, src)
    seen.sort(key=lambda r: r[0])
    # A listed bonus the company never made (DVL, "Bonus 1:2", 5 Aug 2021: no price fall, eight filings
    # with the old count): two readings from LAG_DAYS after it still show the old count.
    for d, f in list(ex):
        before = [n for x, n, s in seen if x < d]
        after = [(x, n) for x, n, s in seen if x > d + pd.Timedelta(days=LAG_DAYS) and s not in YEARLY][:2]
        if before and len(after) == 2 and abs(f - 1) > .05 and all(abs(n / before[-1] - 1) <= .02 for _, n in after) \
                and not [e for e, _ in ex if d < e <= after[1][0]]:
            ex.remove((d, f))
            unmade.append((d, f))
    # One reading alone that the next one takes back is a slip in that file (AHLEAST, 30 Dec 2022).
    def carried(a, b):
        k = 1.0
        for d, f in ex:
            k *= f if a < d <= b else 1
        return k
    slips = [i for i in range(1, len(seen) - 1)
             if abs(seen[i + 1][1] / (seen[i - 1][1] * carried(seen[i - 1][0], seen[i + 1][0])) - 1) <= SAME
             and abs(seen[i][1] / (seen[i - 1][1] * carried(seen[i - 1][0], seen[i][0])) - 1) > .01
             and abs(seen[i][1] / seen[i - 1][1] - 1) > SAME
             or seen[i][2] in YEARLY and (r := seen[i][1] / (seen[i - 1][1] * carried(seen[i - 1][0], seen[i][0]))) < .7
             and abs(r * seen[i + 1][1] / (seen[i][1] * carried(seen[i][0], seen[i + 1][0])) - 1) < .15]
    # The same over several yearly figures: a part of the capital (a second class, a part-paid lot) shown
    # for the whole, until the full count is back (India Cements, 2013 and 2014: 1,441 shares).
    i = 1
    while i < len(seen):
        base = seen[i - 1]
        j = i
        while j < len(seen) and j - i < 5 and seen[j][1] / (base[1] * carried(base[0], seen[j][0])) < (.5 if seen[j][2] in YEARLY else .02):
            j += 1
        back = seen[j][1] / (base[1] * carried(base[0], seen[j][0])) if j < len(seen) else 0
        low = max((seen[k][1] / (base[1] * carried(base[0], seen[k][0])) for k in range(i, j)), default=1)
        if j > i and (.85 < back < 1.15 or low < .1 and back > .5):
            slips += range(i, j)
            i = j
        i += 1
    slips = sorted(set(slips))
    seen = [r for i, r in enumerate(seen) if i not in slips]
    out: list[dict] = []
    late = len(slips)
    prev = None
    for i, (day, n, src) in enumerate(seen):
        if prev is None:
            out.append(dict(zip(("from", "shares", "not_before", "source"), (day, n, day, src))))
            prev = (day, n)
            continue
        if src in YEARLY:
            # The table names a year, not its last month (Castrol's ends in December): a figure that
            # fits either side of a split in that year or the next months is no change.
            run, made, hit = prev[1], [], [] if abs(n / prev[1] - 1) <= SAME else None
            for d, f in ex:
                if hit is None and prev[0] < d <= day + pd.Timedelta(days=276):
                    run *= f
                    made.append((d, run))
                    if abs(n / run - 1) <= SAME:
                        hit = made
            if hit is not None:
                if not hit and [d for d, _ in ex if prev[0] < d <= day - pd.Timedelta(days=370)]:
                    pass                      # over a year after a split and still the old count: a change of its own
                else:
                    out += [{"from": d, "shares": round(m), "not_before": d, "source": "split_or_bonus"} for d, m in hit]
                    if hit:
                        prev = (max(day, hit[-1][0]), n)
                    elif not [d for d, _ in ex if prev[0] < d <= day]:
                        prev = (day, prev[1])     # still the same count: seen again on this day
                    continue
            old = prev[1]
            for _d, f in reversed([x for x in ex if x[0] <= day and (day - x[0]).days <= 550]):
                old /= f                      # the count of before the last split, not yet updated
                if abs(n / old - 1) <= SAME:
                    hit = []
            if hit is not None:
                continue
        between = [(d, f) for d, f in ex if prev[0] < d <= day]
        expect = prev[1]
        for _, f in between:
            expect *= f
        if between and abs(n / expect - 1) > SAME:
            # the old count still shown after a recent ex-date, and the new one later: late listing
            last_d, _ = between[-1]
            nxt = [m for d, m, _ in seen[i + 1:] if (d - last_d).days <= LAG_DAYS + 60]
            if abs(n / prev[1] - 1) <= .02 and (day - last_d).days <= LAG_DAYS and \
                    any(abs(m / expect - 1) < .05 for m in nxt):
                late += 1
                continue
        run = prev[1]
        for d, f in between:
            run *= f
            out.append({"from": d, "shares": round(run), "not_before": d, "source": "split_or_bonus"})
        if abs(n / expect - 1) > SAME:
            out.append({"from": day, "shares": n, "not_before": day if between and between[-1][0] == day else prev[0], "source": src})
        prev = (day, n)
    # A split or bonus after the last count seen (Sun Earth Ceramics, February 2001).
    run = prev[1] if prev else 0
    for d, f in ex:
        if prev and d > prev[0]:
            run *= f
            out.append({"from": d, "shares": round(run), "not_before": d, "source": "split_or_bonus"})
    return out, late


def dated(c: pd.DataFrame, changes: pd.DataFrame) -> pd.DataFrame:
    """counts.csv with dated_changes.csv put in: a yearly figure says in which year the count changed, the
    company's own announcement or report on which day. A row whose source is "drop" takes one out: the same
    change by its year end, or a figure shown wrong (its note says why)."""
    key = ["ticker", "from"]
    c = c.merge(changes[key].drop_duplicates(), on=key, how="left", indicator=True)
    c = c[c._merge == "left_only"][["ticker", "from", "shares", "not_before", "source"]]
    c = pd.concat([c, changes[changes.source != "drop"][list(c.columns)]]).sort_values(key)
    return c[~(c.shares / c.groupby("ticker").shares.shift() - 1).abs().le(1e-9)]     # the same count again


def main(obs_f: str, acts_f: str, gr_f: str, out: str) -> None:
    o = pd.read_pickle(obs_f)[["ticker", "date", "shares", "source"]]
    g = pd.read_pickle(gr_f)[["ticker", "date", "shares", "source"]]
    # The yearly sources only fill what NSE itself does not say: none within a year of an NSE reading
    # on both sides, and the first of them (SOURCES order) that has the company's year.
    nse = {t: v.values for t, v in o.groupby("ticker").date}
    keep = [not ((n := nse.get(r.ticker)) is not None and ((n <= r.date) & (n > r.date - pd.Timedelta(days=366))).any()
                 and ((n >= r.date) & (n < r.date + pd.Timedelta(days=366))).any()) for r in g.itertuples()]
    g = g[keep].assign(rank=lambda x: x.source.map({k: i for i, k in enumerate(SOURCES)}), year=lambda x: x.date.dt.year)
    g = g.sort_values(["ticker", "year", "rank"]).drop_duplicates(["ticker", "year"])
    o = pd.concat([o, g[["ticker", "date", "shares", "source"]]])
    o["rank"] = o.source.map({k: i for i, k in enumerate(SOURCES)})
    o = o.sort_values(["ticker", "date", "rank"]).drop_duplicates(["ticker", "date"])
    acts = {k: v.sort_values("ex_date") for k, v in pd.read_pickle(acts_f).groupby("ticker")}
    rows, late, never = [], 0, {}
    for t, q in o.groupby("ticker"):
        r, x = series(q, acts.get(t), never.setdefault(t, []))
        rows += [{"ticker": t, **k} for k in r]
        late += x
    c = pd.DataFrame(rows)[["ticker", "from", "shares", "not_before", "source"]]
    for k in ("from", "not_before"):
        c[k] = pd.to_datetime(c[k]).dt.strftime("%Y-%m-%d")
    c = c.drop_duplicates(["ticker", "from"], keep="last")      # a split and a bonus on one day: the count after both
    c = dated(c, pd.read_csv(Path(__file__).with_name("dated_changes.csv")))
    Path(out).mkdir(parents=True, exist_ok=True)
    c.to_csv(Path(out) / "counts.csv", index=False)
    wide = (pd.to_datetime(c["from"]) - pd.to_datetime(c.not_before)).dt.days
    print(json.dumps({"tickers": int(c.ticker.nunique()), "rows": len(c), "late readings dropped": late,
                      "actions no count confirms": [f"{t} {d:%Y-%m-%d} x{f:.3g}" for t, v in never.items() for d, f in v],
                      "by source": c.source.value_counts().to_dict(),
                      "dated within 100 days": int((wide <= 100).sum()), "wider": int((wide > 100).sum())}, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:5])
