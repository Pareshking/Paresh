"""The company pages one read brought, kept as they came, so that a figure nobody took from them yet needs no second visit (S359).

User, 1 January 2027: "Hope we will save history so again we don't require to download it, save in R2 if possible so reusage will be easy".

    python -I scripts/screener_pages_keep.py pack   --cache DIR --out pages.parquet      # the publisher then puts it on R2
    python -I scripts/screener_pages_keep.py unpack --file pages.parquet --cache DIR     # the same directory again, for screener_companies.py build
    python -I scripts/screener_pages_keep.py unpack --from-r2 --cache DIR                # the newest on R2

`pack` takes several directories: of a company that is in two of them the later one counts, so a second read of a few adds to the first.

On R2: ``fundamentals/screener_company_pages``, one revision per read of all companies. It is the site's own page, so it stays on R2, which is
private: never a release file, never the repository. Read by: screener_companies.py build, through ``unpack``, when a new table or a mended
reader needs the pages again.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
DATASET = "fundamentals/screener_company_pages"
KINDS = ("consolidated", "standalone")


def pack(caches: list[str], out: str) -> int:
    asked = {}
    for cache in caches:
        with open(os.path.join(cache, "manifest.json"), encoding="utf-8") as fh:
            asked.update({s: (cache, e) for s, e in json.load(fh).items() if s not in asked or any(os.path.exists(os.path.join(cache, f"{s}__{k}.html")) for k in KINDS)})
    rows = []
    for sym, (cache, entry) in sorted(asked.items()):
        said = json.dumps(entry, sort_keys=True)
        got = [(k, p) for k in KINDS if os.path.exists(p := os.path.join(cache, f"{sym}__{k}.html"))]
        for kind, path in got or [("", "")]:          # a company without a page keeps its row: that it was asked for is known too
            text = ""
            if path:
                with open(path, encoding="utf-8", newline="") as fh:
                    text = fh.read()
            rows.append((sym, kind, entry.get("read"), said, text))
    if not rows:
        print("No page to keep")
        return 1
    frame = pd.DataFrame(rows, columns=["Symbol", "kind", "read", "entry", "html"])
    frame["as_of"] = frame["read"].max()
    pq.write_table(pa.Table.from_pandas(frame, preserve_index=False), out, compression="zstd", compression_level=12, row_group_size=100)
    print(f"{frame['Symbol'].nunique()} companies, {int((frame['html'] != '').sum())} pages, {os.path.getsize(out) / 1e6:.1f} MB")
    return 0


def from_r2(file: str, dataset: str = DATASET) -> str:
    from src.storage.r2 import R2Archive, R2Config
    from src.storage.reader import R2DatasetReader
    reader = R2DatasetReader(R2Archive(R2Config.from_env()))
    with open(file, "wb") as fh:
        fh.write(reader.read_bytes(reader.resolve_current(dataset)))
    return file


def unpack(file: str, cache: str) -> int:
    os.makedirs(cache, exist_ok=True)
    manifest = {}
    for batch in pq.ParquetFile(file).iter_batches(batch_size=100):
        for r in batch.to_pylist():
            manifest[r["Symbol"]] = json.loads(r["entry"])
            if r["html"]:
                with open(os.path.join(cache, f"{r['Symbol']}__{r['kind']}.html"), "w", encoding="utf-8", newline="") as fh:
                    fh.write(r["html"])
    with open(os.path.join(cache, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=1, sort_keys=True)
    print(f"{len(manifest)} companies")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("step", choices=["pack", "unpack"])
    ap.add_argument("--cache", required=True, action="append")
    ap.add_argument("--out")
    ap.add_argument("--file")
    ap.add_argument("--from-r2", action="store_true")
    a = ap.parse_args(argv)
    if a.step == "pack":
        return pack(a.cache, a.out or ap.error("pack needs --out"))
    if a.from_r2:
        os.makedirs(a.cache[0], exist_ok=True)
        a.file = from_r2(os.path.join(a.cache[0], "pages.parquet"))
    return unpack(a.file or ap.error("unpack needs --file or --from-r2"), a.cache[0])


if __name__ == "__main__":
    sys.exit(main())
