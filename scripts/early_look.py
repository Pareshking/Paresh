#!/usr/bin/env python3
"""Look whether today's session has settled before 22:30 IST (S413): read NSE's file of the day and about 20 closes on
Screener, and let src/core/early_settle.py judge them.

Run by the price step of `.github/workflows/screener_catchup.yml`, before it asks which session is due. Prints the proof
(when NSE wrote its file, ISO) when the session counts as settled early; otherwise nothing. Everything else goes to stderr,
the run's summary and one line `EARLY_LOOK {json}` in the log, which is what a week of watching reads.

While market_time.EARLY_SETTLE_FROM is None it only watches: it looks in every catch-up from 16:30 IST to midnight, says what
the rule would have decided, and prints no proof. From 22:30 IST it reads NSE's file only, to see whether it was written again:
the evening's walk of Screener is about to start then. It costs NSE two files and Screener at most 30 requests, one a second or so.
It writes no data, and a failure of any kind reads as "not settled": the session then settles at 22:30 as before.

Usage:
  early_look.py [--store PATH]     PATH: the published Screener store; a session it already holds is not looked at again
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import sys
import zipfile
from datetime import date, datetime, time
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.core import early_settle as es  # noqa: E402
from src.core import market_time as mt  # noqa: E402

LISTS = ("ind_niftytotalmarket_list.csv", "ind_nifty1000_list.csv", "ind_nanocap_list.csv")   # fetch_done.RANKED
WATCH_FROM = time(16, 30)


def listed(root: Path = ROOT) -> set[str]:
    """Every share of a ranked list."""
    import pandas as pd
    out: set[str] = set()
    for name in LISTS:
        out |= {str(s).strip().upper() for s in pd.read_csv(root / "data" / "indices" / name)["Symbol"].dropna()}
    return {s for s in out if s and not s.startswith("DUMMY")}


def futures(root: Path = ROOT) -> set[str]:
    return set(json.loads((root / "data" / "nse_fo_symbols.json").read_text(encoding="utf-8"))["symbols"])


def _members(body: bytes) -> dict[str, bytes]:
    with zipfile.ZipFile(io.BytesIO(body)) as zf:
        return {i.filename: zf.read(i) for i in zf.infolist() if not i.is_dir()}


def read_nse(day: date, get=None) -> tuple[es.NseDay | None, str]:
    """(NSE's two files of `day`, a mark of their bytes), or (None, why they could not be had)."""
    import requests

    from src.core import nse_web
    from src.core.config import HTTP_HEADERS
    from src.loaders import nse_bundle as nb

    written, bodies = [], []
    for url in (nb.full_bhavcopy_url(day), nb.bundle_url(day)):
        resp = nse_web.archive_get(url, get or requests.get, nse_web.is_zip, headers=HTTP_HEADERS, timeout=30)
        if resp.status_code != 200 or not nse_web.is_zip(resp.content):
            return None, f"HTTP {resp.status_code} for {url.rsplit('/', 1)[-1]}"
        bodies.append(resp.content)
        stamp = resp.headers.get("Last-Modified")
        written.append(parsedate_to_datetime(stamp) if stamp else None)
    csv, files = _members(bodies[0]), _members(bodies[1])
    full = nb.parse_full_bhavcopy(next(iter(csv.values())), day)
    members = tuple(m for m in es.MEMBERS if nb.member(files, m))
    bundle = nb.parse_prices(nb.member(files, "pd") or b"", day) if "pd" in members else full.iloc[:0]
    return (es.NseDay(day, None if None in written else max(written), full, bundle, members),
            hashlib.sha256(b"".join(bodies)).hexdigest()[:12])


def ask_screener(halves: tuple[list[str], list[str]], ids: dict[str, str], session=None, pause=None) -> dict[str, es.Shown]:
    """Screener's newest row for each half's quota of the draw, going on to its spares for a share it does not answer for."""
    import requests

    from src.core.config import SCREENER_DELAY_S
    from src.loaders import screener_loader as sl

    session, pause = session or requests.Session(), pause or (lambda: sl._pause(SCREENER_DELAY_S))
    shown: dict[str, es.Shown] = {}
    short = 0
    for names, quota in zip(halves, (es.FUTURES, es.DRAW - es.FUTURES)):
        quota, got = quota + short, 0              # a list with too few shares with futures: the others make up the twenty
        for sym in names:
            if got == quota:
                break
            series = sl.fetch_series(ids[sym], session) if sym in ids else None
            pause()
            if series is None or series[0].dropna().empty:
                continue
            close = series[0].dropna().sort_index()
            shown[sym] = es.Shown(close.index[-1].date(), float(close.iloc[-1]), float(series[1].reindex(close.index).iloc[-1]))
            got += 1
        short = quota - got
    return shown


def worth_a_look(now: datetime, held: date | None) -> str:
    """Why nothing is read from the two sites; "" when they are asked."""
    at, day = now.time(), now.date()
    if why := es.day_problem(day):
        return why
    if mt.EARLY_SETTLE_FROM is None:               # watching: also after 22:30, to see whether NSE's file was written again
        return "" if at >= WATCH_FROM else f"before {WATCH_FROM:%H:%M}"
    if held is not None and held >= day:
        return f"the published store holds {held}"
    return es.hour_problem(day, now)


def look(now: datetime, held: date | None, *, read=None, ask=None, root: Path = ROOT) -> tuple[datetime | None, str, dict]:
    """(the proof or None, why, what was seen)."""
    from src.loaders import screener_loader as sl
    day = now.date()
    if why := worth_a_look(now, held):
        return None, why, {}
    nse, mark = (read or read_nse)(day)
    if nse is None:
        return None, f"NSE's file of the day is not out ({mark})", {"nse": mark}
    names = listed(root)
    seen = {"nse_written": nse.written and nse.written.astimezone(mt.INDIA_TZ).isoformat(), "nse_mark": mark,
            "nse_problem": es.file_problem(nse, names, now)}
    if mt.session_is_downloadable(day, now=now):
        return None, "after 22:30: NSE's file only, to compare its mark with the evening's earlier looks", seen
    ids = sl.load_ids(str(root / "data" / "screener_company_ids.json"))
    shown = (ask or ask_screener)(es.draw(day, nse, names, futures(root)), ids)
    seen |= {"shares": sorted(shown), "shares_problem": es.shares_problem(nse, shown)}
    at, why = es.verdict(day, now, nse, names, shown)
    return at, why, seen


def main(argv: list[str] | None = None, now: datetime | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--store", default="", help="the published Screener store")
    a = ap.parse_args(argv)
    from scripts.screener_catchup import store_last_session
    now = (now or mt.ist_now()).astimezone(mt.INDIA_TZ)
    try:
        at, why, seen = look(now, store_last_session(a.store) if a.store else None)
    except Exception as exc:  # noqa: BLE001  (a look that fails must not cost the evening anything: 22:30 stands)
        at, why, seen = None, f"could not look ({type(exc).__name__}: {exc})", {}
    settled = mt.proven_settled(now.date(), at, now=now)
    said = f"{now:%d %b %H:%M} IST: " + (
        f"{now:%d %b} is settled: {why}" if settled else
        f"would be settled (watching only, EARLY_SETTLE_FROM is not set): {why}" if at else f"waits for 22:30: {why}")
    print(said, file=sys.stderr)
    print("EARLY_LOOK " + json.dumps({"at": now.isoformat(timespec="seconds"), "day": str(now.date()),
                                      "early": at.isoformat() if at else None, "why": why, **seen}), file=sys.stderr)
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write(f"Early settle (S413), {said}\n\n")
    if settled:
        print(at.isoformat())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
