"""BSE's own API: a company's daily prices and volume, dividends and annual reports, delisted companies included.

    python scripts/bse_api.py codes --status Delisted --out codes.json
    python scripts/bse_api.py names --out names.json            # every change of name since the 1990s, with its code
    python scripts/bse_api.py prices  500004 --out folder      # daily since 1991; volume since 1996
    python scripts/bse_api.py actions 500004 --out folder      # a company that is gone: all since 1998; else the last five
    python scripts/bse_api.py reports 500004 --out folder      # links to its annual reports, many from 1997

BSE answers only a request that looks like its own page's (src/core/http_headers.BSE_API). The method is the owner's
NSE-BSE-Insider-Tracker collector (collectors/bse/client.py). One request at a time, 2 to 3 seconds apart; a 401, 403
or 429 ends the run. By hand only: no schedule reads it. Prices are as traded, in the CSV BSE sends.
"""
from __future__ import annotations

import argparse
import random
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.core.http_headers import BSE_API  # noqa: E402

API = "https://api.bseindia.com/BseIndiaAPI/api/"
STOP = (401, 403, 429)


def request(kind: str, code: str = "", status: str = "Active", start: str = "01/01/1990", end: str = "") -> tuple[str, dict]:
    """The address and parameters BSE's page uses for `kind`; dates are DD/MM/YYYY."""
    if kind == "codes":
        return "ListofScripData/w", {"Group": "", "Scripcode": "", "industry": "", "segment": "Equity", "status": status}
    if kind == "names":
        return "GetNameChanges_ng/w", {"year": "", "String": "", "Isnew": ""}
    if kind == "prices":
        return "StockPriceCSVDownload/w", {"pageType": "0", "rbType": "D", "Scode": code, "FDates": start,
                                           "TDates": end or time.strftime("%d/%m/%Y"), "Seg": "C"}
    return {"actions": "CorporateAction/w", "reports": "AnnualReport_New/w"}[kind], {"scripcode": code}


def fetch(session: requests.Session, kind: str, pause=(2.0, 3.0), **kw) -> bytes:
    path, params = request(kind, **kw)
    for _ in range(4):
        time.sleep(random.uniform(*pause))
        try:
            r = session.get(API + path, params=params, timeout=90)
        except requests.RequestException:
            continue
        if r.status_code in STOP:
            raise SystemExit(f"BSE refused ({r.status_code}): {path}")
        if r.status_code == 200:
            if kind == "prices" and not r.content.lstrip(b"\xef\xbb\xbf").startswith(b"Date"):
                raise SystemExit(f"not a price table: {r.content[:80]!r}")
            return r.content
    raise SystemExit(f"no answer: {path} {params}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("kind", choices=("codes", "names", "prices", "actions", "reports"))
    p.add_argument("codes", nargs="*")
    p.add_argument("--status", default="Active", choices=("Active", "Delisted", "Suspended"))
    p.add_argument("--out", required=True)
    a = p.parse_args()
    s = requests.Session()
    s.headers.update(BSE_API)
    out = Path(a.out)
    if a.kind in ("codes", "names"):
        out.write_bytes(fetch(s, a.kind, status=a.status))
        return
    out.mkdir(parents=True, exist_ok=True)
    for code in a.codes:
        f = out / f"{code}_{a.kind}.{'csv' if a.kind == 'prices' else 'json'}"
        if not f.exists():
            f.write_bytes(fetch(s, a.kind, code=code))


if __name__ == "__main__":
    main()
