"""Read the files fetch.py saved into dated share counts (S335).

    python nse_index_rebuild/shares/readings.py WORK RAW_PACK.parquet ACTIONS_DIR

Writes WORK/obs.pkl (ticker, date, shares, source), WORK/acts.pkl (splits and bonuses), WORK/gr.pkl (the
yearly table) for build.py, and WORK/more.ids: the filings that would date each change of over 1% seen
between two NSE lists more than 100 days apart (fetch.py filings WORK/more.ids, then run this again).
ACTIONS_DIR holds NSE's corporate-action list per year (yYYYY.json, ref_nse_action_list_api_2008_2026.zip).
"""
from __future__ import annotations

import io
import json
import math
import re
import sys
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.loaders import nse_identity  # noqa: E402
from src.loaders.nse_backfill import api_actions  # noqa: E402

CAP_FILES = {"MarketCap_31012019": "2019-01-31", "MCAP31122019": "2019-12-31", "MCAP_31032020": "2020-03-31",
             "MCAP31122020": "2020-12-31", "MCAP31032021": "2021-03-31", "MCAP31122021": "2021-12-31",
             "MCAP31032022": "2022-03-31", "MCAP31122022": "2022-12-30", "MCAP31032023": "2023-03-31",
             "MCAP31122023": "2023-12-29", "MCAP28032024": "2024-03-28"}
MAIN = ("EQ", "BE", "BZ", "SM", "ST", "SZ")  # series-ok: the share itself, all boards, not warrants or bonds
NUM = re.compile(r"[^\d.]")


def cap_files(folder: Path, raw: pd.DataFrame) -> list[tuple]:
    """Market cap / the close of the same day; a stock that did not trade that day is left out."""
    out = []
    for f in sorted(folder.glob("*.xlsx")):
        day = next((d for k, d in CAP_FILES.items() if f.name.startswith(k)), None)
        if day is None:
            continue                                  # the two half-year averages
        d = pd.read_excel(f, header=None).iloc[1:, [1, 3]].dropna()
        d.columns = ["symbol", "cap"]
        d["cap"] = pd.to_numeric(d.cap, errors="coerce")
        close = raw[raw.date == day].drop_duplicates("symbol").set_index("symbol").close
        rupees = 1 if d.cap.median() > 1e8 else 1e5     # two files are in rupees, the others in lakhs
        n = d.cap * rupees / d.symbol.astype(str).str.strip().map(close)
        out += [(s.strip(), pd.Timestamp(day), round(v), "nse_cap_file")
                for s, v in zip(d.symbol.astype(str), n) if v > 0]
    return out


def zipped(folder: Path, start: str, symbol: str, count: str, source: str) -> list[tuple]:
    out = []
    for f in sorted(folder.glob("PR*.zip")):
        z = zipfile.ZipFile(f)
        name = next((n for n in z.namelist() if n.lower().split("/")[-1].startswith(start)), None)
        if name is None:
            continue
        d = pd.read_csv(io.BytesIO(z.read(name))).rename(columns=str.strip)
        if "Series" in d:
            d = d[d["Series"].astype(str).str.strip().isin(MAIN)]
        d["n"] = pd.to_numeric(d[count], errors="coerce")
        d["s"] = d[symbol].astype(str).str.strip()
        day = pd.to_datetime(f.stem[2:8], format="%d%m%y")
        out += [(s, day, int(n), source) for s, n in d[d.n > 0].drop_duplicates("s")[["s", "n"]].itertuples(index=False)]
    return out


ALL_SHARES = {"106", "107", "108"}      # those forms' total rows; some answers hold only a list of large holders


def filed(src: Path) -> tuple[list[tuple], pd.DataFrame]:
    """(counts of the filings read, every filing listed: symbol, date, id)."""
    known = {x["recordId"]: x for f in sorted((src / "shp").glob("*.json")) for x in json.loads(f.read_text())}
    out = []
    for f in (src / "det").glob("*.json"):
        x, parts = known.get(f.stem), {str(r.get("COL_I")).strip(): float(r.get("COL_VII") or 0) for r in json.loads(f.read_text())}
        n = max(parts.get("", 0), sum(parts.get(k, 0) for k in "ABC"))      # promoter + public + shares behind DRs
        if x and n:
            out.append((x["symbol"], pd.to_datetime(x["date"], format="%d-%b-%Y"), int(n), "nse_filing"))
    for f in (src / "old").glob("*.json"):      # NSE's archive of the 2011-2015 forms
        x = json.loads(f.read_text())
        n = max((r.get("TTL_SHARE") or 0 for r in x["rows"] if str(r.get("CAT_ID")) in ALL_SHARES), default=0)
        if n:
            out.append((x["t"], pd.to_datetime(x["d"], format="%d-%b-%Y"), int(n), "nse_filing"))
    m = pd.DataFrame([(x["symbol"], x["date"], i) for i, x in known.items()], columns=["symbol", "date", "id"])
    m["date"] = pd.to_datetime(m.date, format="%d-%b-%Y")
    return out, m


def share_factor(label: str) -> float | None:
    """Old shares per new one, from an action's label; None when it does not multiply the shares."""
    s, k = str(label), 1.0
    bonus = re.search(r"bon\w*[^0-9:]{0,14}(\d+)\s*:\s*(\d+)", s, re.I)
    if bonus and not re.search("deb|pref", s, re.I):
        k *= int(bonus[2]) / (int(bonus[1]) + int(bonus[2]))
    split = re.search(r"\b(?:spl\w*|fv|sp|sub-?div\w*)\b[^0-9%]{0,25}(\d+)(?!\d)\s*(?:/-)?\s*:?\s*(?:to)?\s*(?:r[se])?\.?\s*(\d+)", s, re.I)
    if split and int(split[2]) and int(split[1]) > int(split[2]) and not re.search(r"spl\w*\.?\s*[&]?\s*(?:int|fin|div)", s, re.I):
        k *= int(split[2]) / int(split[1])
    return k if k != 1 else None


def actions(folder: Path, today) -> pd.DataFrame:
    a = pd.concat([api_actions(json.loads(f.read_text())) for f in sorted(folder.glob("y*.json"))])
    a = a[a.kind.isin(["split", "bonus", "consolidation"]) & a.price_factor.notna()]
    a = a.assign(ticker=a.symbol.map(today))
    near = a.groupby("ticker").ex_date.apply(list).to_dict()
    notes = json.loads((ROOT / "data/nse_prices/notes.json").read_text())["corrections"]
    extra = []
    for c in notes:
        why, t, d = c["evidence"].lower(), today(c["symbol"]), pd.Timestamp(c["before"])
        if ("split" in why or "bonus" in why) and "preference" not in why \
                and not any(abs((d - x).days) <= 15 for x in near.get(t, [])):
            extra.append({"ticker": t, "ex_date": d, "kind": "note", "price_factor": c["factor"]})
            near.setdefault(t, []).append(d)
    # Before 2008: the splits and bonuses of the 1998-2009 rebuild (share actions only; a dividend, a
    # rights issue or a demerger moves the price without multiplying the shares), then NSE's own list of
    # 1995 to 2007 for every other share, whose labels are shortened ("Fv Spl-Rs10tors2/Bon-12:1").
    old = pd.read_csv(ROOT / "nse_index_rebuild/pre2010/actions.csv", parse_dates=["date"])
    pure = old.action.str.contains(r"split|bonus|sub-?division|consolidat", case=False, na=False) \
        & ~old.action.str.contains(r"rights|demerg|dividend|debenture|preference", case=False, na=False)
    said = pd.to_numeric(old.action.map(share_factor))      # exact, where the list rounds (0.3333)
    old["k"] = old.factor.where(pure & ~((said / old.factor - 1).abs() < .005), said)
    nse = pd.read_csv(ROOT / "nse_index_rebuild/pre2010/nse_actions_1995_2007.csv", parse_dates=["ex_date"])
    early = pd.concat([old[["ticker", "date", "k"]],
                       nse.assign(k=nse.subject.map(share_factor), ticker=nse.symbol, date=nse.ex_date)[["ticker", "date", "k"]]])
    for r in early.dropna(subset=["k"]).itertuples():
        t = today(r.ticker)
        if not any(abs((r.date - x).days) <= 15 for x in near.get(t, [])):
            extra.append({"ticker": t, "ex_date": r.date, "kind": "early", "price_factor": r.k})
            near.setdefault(t, []).append(r.date)
    a = pd.concat([a, pd.DataFrame(extra)])[["ticker", "ex_date", "kind", "price_factor"]]
    return a.sort_values("ex_date").drop_duplicates(["ticker", "ex_date", "kind", "price_factor"])


def _num(v: str) -> float:
    return float(NUM.sub("", v) or 0)


def whole(paid: dict) -> list:
    """The year ends whose paid-up capital is the whole of it, out of {year end: Rs crore}. A split
    does not move it. Out go a year over five times the years on both sides (Vijaya Bank, 2004: 4,333.52
    for 433.52), and one under a tenth of the last good year (Raasi Cement, 1999 on: 0.83 after 16.54) or
    of the year after it (Bank of Rajasthan, 2000: 5.00 before 98.57)."""
    days = sorted(paid)
    days = [d for i, d in enumerate(days) if not (0 < i < len(days) - 1
            and paid[d] > 5 * max(paid[days[i - 1]], paid[days[i + 1]]))]
    out: list = []
    for i, d in enumerate(days):
        after = paid[days[i + 1]] if i + 1 < len(days) and (days[i + 1] - d).days <= 460 else 0
        if paid[d] >= .1 * max(paid[out[-1]] if out else 0, after):
            out.append(d)
    return out


def yearly(src: Path, today, pages: dict[str, str], reports: pd.DataFrame) -> pd.DataFrame:
    """The yearly tables: gr/cap.jsonl (by ticker), rd/cap.jsonl (by page number, `pages` names its
    ticker) and annual report counts. A row counts when shares x face value is its paid-up capital."""
    rows = []
    for name, source in (("rd", "yearly_table"), ("gr", "yearly_table_2")):
        f = src / name / "cap.jsonl"
        for line in f.read_text().splitlines() if f.exists() else ():
            x = json.loads(line)
            t = pages.get(x["i"]) if name == "rd" else today(x["c"])
            year: dict = {}
            for a, b, kind, _, issued, n, face, paid in x["rows"] if t else ():
                n, face, paid = _num(n), _num(face), _num(paid)
                if "pref" in kind.lower() or n < 1000 or not face or abs(n * face / 1e7 - paid) > max(.02 * paid, .011):
                    continue
                # "1994 - 1999" is five years with one count; "2003 - 2003" a year that ends in December
                for y in range(int(a) + 1, int(b) + 1) if int(a) < int(b) else (int(b),):
                    day = pd.Timestamp(y, 3, 31) if int(a) < int(b) else pd.Timestamp(y, 12, 31)
                    # two rows for a year: the smaller is a second class, at times preference shares named
                    # "Equity Share" (Piramal, 2004: 15,00,000 of Rs 100). Unless one of them is the whole
                    # equity capital of the page's own column (Malwa Cotton: 6.17 crore, beside 17.25 of Rs 100)
                    if paid < .5 * _num(issued):
                        continue              # a part of it, the rest not shown (Henkel Spic, 1999: 28 of 110.75)
                    rank = (abs(paid - _num(issued)) <= .011, paid)
                    if rank > year.get(day, (0, (False, 0)))[1]:
                        year[day] = (n, rank)
            rows += [(t, day, year[day][0], source) for day in whole({d: v[1][1] for d, v in year.items()})]
    rows += [(r.ticker, r.date, r.shares, "annual_report") for r in reports.itertuples()]
    return pd.DataFrame(rows, columns=["ticker", "date", "shares", "source"]).drop_duplicates()


def agreeing(g: pd.DataFrame, nse: pd.DataFrame) -> pd.DataFrame:
    """g without the companies whose yearly table never comes within 5% of NSE's own (or a dated document's)
    count of the nearest 200 days: a name matched to the wrong company, or a table of another share class. A
    table that agrees on the reading before or after, within a year, stays: a count may double between two
    readings (Agro Dutch, 2006). A company's own annual report is not tested: it is not matched by name."""
    a = nse[["ticker", "date", "shares"]].astype({"date": "datetime64[ns]"}).sort_values("date")
    keep = []
    for src, q in g.astype({"date": "datetime64[ns]"}).groupby("source"):
        if src == "annual_report":
            keep.append(q)
            continue
        t = q[["ticker", "date", "shares"]].sort_values("date")

        def agrees(side: str, days: int, t=t) -> pd.Series:
            m = pd.merge_asof(a, t, on="date", by="ticker", direction=side,
                              tolerance=pd.Timedelta(days=days)).dropna(subset=["shares_y"])
            return ((m.shares_y / m.shares_x - 1).abs() < .05).groupby(m.ticker).any()

        ok = agrees("nearest", 200)
        for side in ("backward", "forward"):
            wide = agrees(side, 366)
            ok |= ok.index.isin(wide[wide].index)
        keep.append(q[~q.ticker.isin(ok[~ok].index)])
        print(src, "companies set aside:", sorted(ok[~ok].index))
    return pd.concat(keep) if keep else g


def reviews(f: Path) -> list[tuple]:
    """Month-end counts worked from NSE's yearly reviews (read_reviews.py)."""
    return list(pd.read_csv(f, parse_dates=["date"]).itertuples(index=False, name=None)) if f.exists() else []


HERE = Path(__file__).resolve().parent
FACES = (1, 2, 5, 10)      # rupees; the companies of the Nifty 100


def capital(f: Path, known: pd.DataFrame, acts: dict[str, pd.DataFrame], today) -> list[tuple]:
    """NSE's monthly equity capital (rupees) as counts. The face value is the same from one split or
    bonus to the next, so one is chosen for the whole stretch: the one that brings most months nearest
    the count known closest in time (month by month, SBI in 2014 came out ten times too small)."""
    # In 2009 to 2011 the column at times holds shares, or another multiple, in place of rupees (ACC, May
    # 2010 to May 2011; most of April 2010): where NSE's own count of those months says the row is off by
    # a fifth, the multiple that agrees is taken, and with none the row is left out.
    if not f.exists():
        return []
    sure = {t: q for t, q in known[known.source.str.startswith("nse_")].groupby("ticker")}
    by, out = {t: q for t, q in known.groupby("ticker")}, []
    c = pd.read_csv(f, parse_dates=["date"])
    for s, rows in c.groupby("symbol"):
        t = today(s)
        if t not in by:
            continue
        q, ex = by[t], [(x.ex_date, x.price_factor) for x in acts[t].itertuples()] if t in acts else []
        stretch: dict[int, list] = {}
        for r in rows.itertuples(index=False):
            k = q.iloc[(q.date - r.date).abs().argmin()]
            n, lo, hi = k.shares, min(k.date, r.date), max(k.date, r.date)
            for d, x in ex:
                if lo < d <= hi:
                    n = n * x if r.date < k.date else n / x
            stretch.setdefault(sum(d <= r.date for d, _ in ex), []).append((r.date, r.capital, n))
        for v in stretch.values():
            off = {face: sorted(abs(math.log(cap / face / n)) for _, cap, n in v)[len(v) // 2] for face in FACES}
            face = min(off, key=off.get)
            for d, cap, n in v if off[face] < math.log(2) else ():
                f_, k = face, sure.get(t)
                if d.year < 2012 and k is not None and (gap := (k.date - d).abs()).min().days <= 270:
                    k = k.iloc[gap.argmin()]
                    n = k.shares
                    for e, x in ex:
                        if min(k.date, d) < e <= max(k.date, d):
                            n = n * x if d < k.date else n / x
                    if abs(cap / face / n - 1) > .2:
                        f_ = next((z for z in (1, 2, 5, 10, 100) if abs(cap / z / n - 1) < .02), None)
                if f_ and (f_ != face or off[face] < .05 or .5 < cap / f_ / n < 2):
                    out.append((s, d, round(cap / f_), "nse_capital"))
    return out


def main(work: str, raw_pack: str, actions_dir: str) -> None:
    w = Path(work)
    t = nse_identity.resolve()
    to = {r.old: r.new for r in t.itertuples() if not r.conflict}

    # Old tickers NSE's rename list lacks (CEAT -> CEATLTD), matched by company name
    alias = dict(pd.read_csv(HERE / "old_tickers.csv").itertuples(index=False, name=None))

    def today(s: str) -> str:
        s = to.get(s, s)
        return alias.get(s, s)

    raw = pd.read_parquet(raw_pack, columns=["date", "symbol", "series", "close"],
                          filters=[("series", "in", list(MAIN)), ("date", "in", [pd.Timestamp(d) for d in CAP_FILES.values()])])
    counts, listed = filed(w / "src")
    counts += reviews(w / "src/reviews.csv")
    counts += cap_files(w / "src/nse", raw)
    counts += zipped(w / "src/pr", "mcap", "Symbol", "Issue Size", "nse_daily")
    counts += zipped(w / "src/ix", "ix", "SYMBOL", "ISSUE_CAP", "nse_index_file")
    offers = pd.read_csv(HERE / "company_documents.csv", parse_dates=["date"]).query("source != 'annual_report'")
    counts += list(offers[["company", "date", "shares", "source"]].itertuples(index=False, name=None))
    o = pd.DataFrame(counts, columns=["symbol", "date", "shares", "source"])
    o["ticker"] = o.symbol.map(today)
    a = actions(Path(actions_dir), today)
    pages = json.loads((w / "src/rd/pages.json").read_text()) if (w / "src/rd/pages.json").exists() else {}
    docs = pd.read_csv(HERE / "company_documents.csv", parse_dates=["date"])
    g = yearly(w / "src", today, pages, docs[docs.source == "annual_report"].assign(ticker=lambda x: x.company.map(today)))
    g = agreeing(g, o)
    known = pd.concat([x[["ticker", "date", "shares", "source"]] for x in (o, g)])
    m = pd.DataFrame(capital(w / "src/capital.csv", known, dict(tuple(a.groupby("ticker"))), today),
                     columns=["symbol", "date", "shares", "source"])
    o = pd.concat([o, m.assign(ticker=m.symbol.map(today))]).sort_values(["ticker", "date"])
    o.to_pickle(w / "obs.pkl")
    a.to_pickle(w / "acts.pkl")
    g.to_pickle(w / "gr.pkl")

    listed["ticker"] = listed.symbol.map(today)
    by, acts = dict(tuple(listed.groupby("ticker"))), dict(tuple(a.groupby("ticker")))
    want: list[str] = []
    for tick, q in o[o.date >= "2015-12-01"].drop_duplicates(["ticker", "date"]).groupby("ticker"):
        for p, r in zip(q.itertuples(), q.iloc[1:].itertuples()):
            f = 1.0
            for x in acts.get(tick, a.iloc[:0]).itertuples():
                f /= x.price_factor if p.date < x.ex_date <= r.date else 1
            if (r.date - p.date).days > 100 and abs(r.shares / p.shares / f - 1) > .01 and tick in by:
                g = by[tick]
                want += g[(g.date > p.date) & (g.date < r.date)].id.tolist()
    want = [i for i in dict.fromkeys(want) if not (w / f"src/det/{i}.json").exists()]
    (w / "more.ids").write_text("\n".join(want))
    print(o.source.value_counts().to_dict(), "actions", len(a), "filings still to read", len(want))


if __name__ == "__main__":
    main(*sys.argv[1:4])
