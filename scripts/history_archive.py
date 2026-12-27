"""What was collected by hand for the history before 2010 and the share counts, kept on R2 (S331, S335).

    python scripts/history_archive.py bse --part 1 --of 3 --out DIR [--publish]   # BSE's daily table and actions, by company
    python scripts/history_archive.py documents --out DIR [--publish]             # the filings the share counts cite, one zip
    python scripts/history_archive.py readings --out DIR [--publish]              # every reading behind the share counts

Read from BSE and from each filing's own link (nse_index_rebuild/archive/bse_codes.csv, shares/company_documents.csv). A part
short of what 27 December 2026 held is not written. Kept under reference/, which r2_retention.py never deletes from.
Readers: by hand, and the traded-value setting of the Backtest that counts both exchanges (docs/archive/S331_BSE_CHECK_2026-12-27.md).
User, 27 Dec 2026: "I want all these hardwork saved , price history etc on R2 so we don't miss anything".
"""
from __future__ import annotations

import argparse
import io
import json
import re
import sys
import time
import zipfile
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import bse_api  # noqa: E402
from src.core.http_headers import BROWSER_UA, BSE_API  # noqa: E402

AS_OF = "2026-12-27"            # the day they were collected: one dataset, one date
LAST_DAY = "26/12/2026"
CODES = ROOT / "nse_index_rebuild" / "archive" / "bse_codes.csv"
READINGS = ROOT / "nse_index_rebuild" / "archive" / "share_readings.parquet"
DOCUMENTS = ROOT / "nse_index_rebuild" / "shares" / "company_documents.csv"
COLUMNS = {"Open Price": "open", "High Price": "high", "Low Price": "low", "Close Price": "close", "No.of Shares": "volume",
           "No. of Trades": "trades", "Total Turnover (Rs.)": "value", "Deliverable Quantity": "delivered"}
ENOUGH = .99                    # of the rows held on 27 Dec 2026
DOCUMENTS_ENOUGH = .8           # some sites refuse a machine's address
DOCUMENTS_MOST = 1.6e9          # bytes: R2 held 2.39 GB of its free 10 on 26 Dec 2026, and its check warns at 4


def table(csv: bytes, code: str, company: str) -> pd.DataFrame:
    """BSE's price CSV as rows: prices as traded, volume and delivery in shares, value in rupees."""
    d = pd.read_csv(io.BytesIO(csv), encoding="utf-8-sig", index_col=False)
    d.columns = [c.strip() for c in d.columns]
    out = pd.DataFrame({"company": company, "code": code, "date": pd.to_datetime(d["Date"], format="%d-%B-%Y")})
    for theirs, ours in COLUMNS.items():
        out[ours] = pd.to_numeric(d[theirs], errors="coerce")
    return out.drop_duplicates("date").sort_values("date")


def part(codes: pd.DataFrame, n: int, of: int) -> pd.DataFrame:
    return codes.iloc[n - 1::of]


def bse(out: Path, n: int, of: int) -> list[tuple[Path, str]]:
    s = requests.Session()
    s.headers.update(BSE_API)
    todo = part(pd.read_csv(CODES, dtype={"code": str}), n, of)
    prices, actions, failed = [], [], []
    for r in todo.itertuples():
        try:
            prices.append(table(bse_api.fetch(s, "prices", pause=(1.5, 2.5), code=r.code, end=LAST_DAY), r.code, r.company))
            for name, rows in json.loads(bse_api.fetch(s, "actions", pause=(1.0, 2.0), code=r.code)).items():
                actions += [{"company": r.company, "code": r.code, "table": name, "row": json.dumps(x)} for x in rows or ()]
        except (SystemExit, ValueError) as e:
            if str(e).startswith("BSE refused"):
                raise
            failed.append(r.code)
            print(r.code, e, flush=True)
    p = pd.concat(prices, ignore_index=True)
    print(f"part {n} of {of}: {len(p):,} rows of {todo.rows.sum():,}, {len(actions):,} actions, no answer for {failed}")
    if len(p) < ENOUGH * todo.rows.sum():
        raise SystemExit("not written: fewer rows than on 27 Dec 2026")
    files = [(out / f"bse_history_{n}.parquet", f"reference/bse_history_{n}"), (out / f"bse_actions_{n}.parquet", f"reference/bse_actions_{n}")]
    p.astype({"company": "category", "code": "category"}).to_parquet(files[0][0], index=False, compression="zstd")
    pd.DataFrame(actions).to_parquet(files[1][0], index=False, compression="zstd")
    return files


def documents(out: Path) -> list[tuple[Path, str]]:
    links = sorted({u for u in pd.read_csv(DOCUMENTS)["document"].dropna() if str(u).startswith("http")})
    s = requests.Session()
    s.headers.update({"User-Agent": BROWSER_UA.replace("Chrome/140", "Chrome/153"), "Accept": "*/*", "Referer": "https://www.bseindia.com/"})
    path, listed = out / "share_count_documents.zip", []
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for i, u in enumerate(links):
            time.sleep(1.5)
            try:
                r = s.get(u, timeout=90)
            except requests.RequestException as e:
                listed.append((u, "", type(e).__name__))
                continue
            name = f"{i:04d}_{re.sub(r'[^A-Za-z0-9._-]+', '_', u.split('/')[-1])[-90:] or 'page'}" if r.ok else ""
            listed.append((u, name, r.status_code))
            if name:
                z.writestr(name, r.content)
        z.writestr("list.csv", pd.DataFrame(listed, columns=["link", "file", "answer"]).to_csv(index=False))
    held = sum(bool(x[1]) for x in listed)
    print(f"{held} of {len(links)} documents; not held: {[x[0] for x in listed if not x[1]]}")
    if held < DOCUMENTS_ENOUGH * len(links):
        raise SystemExit("not written: too many documents did not answer")
    if path.stat().st_size > DOCUMENTS_MOST:
        raise SystemExit(f"not written: {path.stat().st_size / 1e9:.2f} GB is more than R2 has room for now")
    return [(path, "reference/share_count_documents")]


def readings(out: Path) -> list[tuple[Path, str]]:
    path = out / READINGS.name
    path.write_bytes(READINGS.read_bytes())
    return [(path, "reference/share_readings")]


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("what", choices=("bse", "documents", "readings"))
    a.add_argument("--part", type=int, default=1)
    a.add_argument("--of", type=int, default=1)
    a.add_argument("--out", type=Path, required=True)
    a.add_argument("--publish", action="store_true")
    a = a.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    files = bse(a.out, a.part, a.of) if a.what == "bse" else {"documents": documents, "readings": readings}[a.what](a.out)
    for path, dataset in files:
        print(f"{path.name}: {path.stat().st_size / 1e6:.1f} MB -> {dataset}" + ("" if a.publish else " (not published)"))
        if a.publish:
            from src.storage.publish import publish
            publish(path, dataset=dataset, source="collected_by_hand", key_root=f"archive/{dataset}",
                    pipeline_version="history-archive", as_of=AS_OF, skip_if_published=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
