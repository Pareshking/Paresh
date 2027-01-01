"""NSE's market-cap file of one session, with its Category column, as the parquet REHEARSAL_NSE_CAPS reads (r12).

NSE's PR zip (https://nsearchives.nseindia.com/archives/equities/bhavcopy/pr/PRDDMMYY.zip, NSE's headers from
src/core/http_headers.py, saved in a new empty folder) holds mcapDDMMYYYY.csv. Run from the sandbox checkout:
    PYTHONPATH=. python -I make_caps.py PRDDMMYY.zip OUT.parquet
It parses the file with src.loaders.nse_bundle.parse_market_caps, the parser the nightly sync uses, and prints the
row count by category. harness_patch.py then makes the rehearsal's night read it. Rehearsal 2, r12, 27 Dec 2026
(TODO S278).
"""
import re
import sys
import zipfile
from datetime import date
from pathlib import Path


def main() -> int:
    sys.path.insert(0, ".")
    from src.loaders.nse_bundle import parse_market_caps

    zpath, out = Path(sys.argv[1]), Path(sys.argv[2])
    with zipfile.ZipFile(zpath) as z:
        names = [n for n in z.namelist() if re.fullmatch(r"mcap\d{8}\.csv", Path(n).name, re.I)]
        if len(names) != 1:
            print(f"no single mcapDDMMYYYY.csv in {zpath.name}: {z.namelist()}")
            return 1
        stem = Path(names[0]).stem[4:]
        day = date(int(stem[4:]), int(stem[2:4]), int(stem[:2]))
        caps = parse_market_caps(z.read(names[0]), day)
    cats = caps["category"].fillna("").str.strip().replace("", "<blank>").value_counts().to_dict()
    print(f"{names[0]}: {len(caps)} rows for {day}; categories {cats}")
    caps.to_parquet(out, index=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
