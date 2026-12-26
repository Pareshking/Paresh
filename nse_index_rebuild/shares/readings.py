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


def filed(src: Path) -> tuple[list[tuple], pd.DataFrame]:
    """(counts of the filings read, every filing listed: symbol, date, id)."""
    known = {x["recordId"]: x for f in sorted((src / "shp").glob("*.json")) for x in json.loads(f.read_text())}
    out = []
    for f in (src / "det").glob("*.json"):
        x, parts = known.get(f.stem), {str(r.get("COL_I")).strip(): float(r.get("COL_VII") or 0) for r in json.loads(f.read_text())}
        n = max(parts.get("", 0), sum(parts.get(k, 0) for k in "ABC"))      # promoter + public + shares behind DRs
        if x and n:
            out.append((x["symbol"], pd.to_datetime(x["date"], format="%d-%b-%Y"), int(n), "nse_filing"))
    m = pd.DataFrame([(x["symbol"], x["date"], i) for i, x in known.items()], columns=["symbol", "date", "id"])
    m["date"] = pd.to_datetime(m.date, format="%d-%b-%Y")
    return out, m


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
    a = pd.concat([a, pd.DataFrame(extra)])[["ticker", "ex_date", "kind", "price_factor"]]
    return a.sort_values("ex_date").drop_duplicates(["ticker", "ex_date", "kind", "price_factor"])


def yearly(f: Path, today) -> pd.DataFrame:
    rows = []
    for line in f.read_text().splitlines():
        x = json.loads(line)
        for _, year, kind, _, _, n, face, paid in x["rows"]:
            n, face, paid = (float(NUM.sub("", v) or 0) for v in (n, face, paid))
            if "equity" in kind.lower() and n > 0:
                rows.append((today(x["c"]), int(year), n, abs(n * face / 1e7 - paid) <= .02 * paid))
    return pd.DataFrame(rows, columns=["ticker", "fy", "shares", "paidok"])


def main(work: str, raw_pack: str, actions_dir: str) -> None:
    w = Path(work)
    t = nse_identity.resolve()
    to = {r.old: r.new for r in t.itertuples() if not r.conflict}

    def today(s: str) -> str:
        return to.get(s, s)

    raw = pd.read_parquet(raw_pack, columns=["date", "symbol", "series", "close"],
                          filters=[("series", "in", list(MAIN)), ("date", "in", [pd.Timestamp(d) for d in CAP_FILES.values()])])
    counts, listed = filed(w / "src")
    counts += cap_files(w / "src/nse", raw)
    counts += zipped(w / "src/pr", "mcap", "Symbol", "Issue Size", "nse_daily")
    counts += zipped(w / "src/ix", "ix", "SYMBOL", "ISSUE_CAP", "nse_index_file")
    o = pd.DataFrame(counts, columns=["symbol", "date", "shares", "source"])
    o["ticker"] = o.symbol.map(today)
    o = o.sort_values(["ticker", "date"])
    a = actions(Path(actions_dir), today)
    o.to_pickle(w / "obs.pkl")
    a.to_pickle(w / "acts.pkl")
    yearly(w / "src/gr/cap.jsonl", today).to_pickle(w / "gr.pkl")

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
