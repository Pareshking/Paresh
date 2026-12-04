#!/usr/bin/env python3
"""Domestic institutions' cash-market buying and selling on NSE, monthly from 2021 and daily (S153).

    python scripts/collect_nse_dii.py

NSE's archive publishes a "category-wise turnover" workbook for each session
(/archives/equities/cat/cat_turnover_DDMMYY.xls on NSE's archive hosts, about two days
after the session; HOSTS says which host is asked first, S274). Its "Daily" sheet has the day's buy and sell by client
category (banks, insurance companies, mutual funds, AIF, PMS, retail, others); its
"Historical" sheet has every month since January 2021 for domestic institutions: banks,
other financial institutions, insurance, mutual funds, the National Pension System, and
their total. Found 21 Nov 2026 (owner: "observations required to be cleared with right
data"): NSE's provisional FII/DII page keeps no history, so data/fii_dii_flows.csv starts
6 Nov 2026.

Writes data/nse_dii.csv: kind "month" (the Historical sheet's total DII, every month) and
kind "day" (banks + insurance + mutual funds from each Daily sheet, the categories it
lists). Refuses to write (exit 1) when, for a month the Historical sheet has and the daily
rows cover in full, banks + insurance + mutual funds disagree by more than Rs 1 crore:
checked 21 Nov 2026 on October 2026, 20 sessions, net +43,634 both ways.
A month the file holds and the newest sheet no longer lists is kept from the file, with a warning; a workbook
dated another day than the session asked for is skipped, with a warning, and asked for again next run (S264
C11-004, C11-005). Neither stops the FII/DII job, whose later steps commit data/fii_dii_flows.csv.
Scope: NSE trades only (BSE and MSEI are not in these files).

Sessions are NSE's calendar (src/loaders/nse_calendar.py, as scripts/nse_collect.py walks it): every weekday is
asked for, and so is every session NSE announced on a weekend or holiday (Muhurat, Sunday 8 Nov 2026), which a
weekday walk never reaches; a month's sessions are its weekdays less NSE's holidays plus those sessions (S264 C11-003).
"""
from __future__ import annotations

import io
import re
import sys
import time
from datetime import date, datetime, timedelta, UTC
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))  # src/ (http_headers), however the script is started
from src.core.http_headers import NSE as NSE_HEADERS  # noqa: E402
from src.loaders import nse_calendar  # noqa: E402

OUT = ROOT / "data" / "nse_dii.csv"
# NSE's archive hosts, asked in this order for each workbook (S274). From 4 Dec 2026 nsearchives.nseindia.com answers
# these workbooks with HTTP 200 and a "This site is not accessible in your region" page, to GitHub's runners and to
# other US addresses; nsearchives.nseindia.in and archives.nseindia.com serve the file. Checked 4 Dec 2026: the two
# serve the same bytes for 26 Nov to 2 Dec 2026, and 26, 27 and 30 Nov read the rows the file already held. .in is
# asked first, as `src/core/nse_web.py` asks www.nseindia.in first (owner, 18 Nov 2026: NSE moved to .in).
HOSTS = ("https://nsearchives.nseindia.in", "https://archives.nseindia.com", "https://nsearchives.nseindia.com")
URL = "{host}/archives/equities/cat/cat_turnover_{d:%d%m%y}.xls"
XLS = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"     # every .xls (an OLE2 file) starts with these eight bytes
REGION_PAGE = b"not accessible in your region"
DAILY_CATS = ("Bank", "Insurance Companies", "Mutual Funds")
FIELDS = ["kind", "period", "buy", "sell", "net", "scope"]
MONTHS = {m: i for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july",
                                      "august", "september", "october", "november", "december"], 1)}


class Refused(Exception):
    pass


class Unreachable(Exception):
    """Every host was passed over for one session: the region page, another answer that is not a workbook or a 404, or
    no answer."""


def _get(d: date) -> bytes | None:
    """The session's workbook from the first host that serves one; None when a host says it is not published.

    A body is a workbook only if it starts with the .xls signature: the region page is HTTP 200 and 18,590 bytes,
    and passed the old "200 and over 10,000 bytes" test, so pandas was handed HTML and the job stopped with a
    traceback (4 Dec 2026, run 47435844242). A host that answers 404 has not published the session (or it was a
    day off: checked 4 Dec on Saturday 29 Nov 2025 and on 3 and 4 Dec 2026, not yet posted, a 3,425-byte page from
    both .in and archives). Any other answer (the region page, another status or page, no answer) is passed over for the next
    host; when every host is passed over, Unreachable, so the run fails loudly instead of reading as "nothing
    published"."""
    import requests
    refused = []
    for host in HOSTS:
        try:
            r = requests.get(URL.format(host=host, d=d), headers=NSE_HEADERS, timeout=30)
        except requests.RequestException as exc:
            refused.append(f"{host} did not answer ({type(exc).__name__})")
            continue
        if r.status_code == 200 and r.content.startswith(XLS):
            if host != HOSTS[0]:
                print(f"NSE DII {d:%d %b %Y}: answered by {host}")
            return r.content
        if r.status_code == 404:
            return None
        why = "its 'not accessible in your region' page" if REGION_PAGE in r.content else \
            f"HTTP {r.status_code}, {len(r.content):,} bytes, not a workbook"
        refused.append(f"{host} answered {why}")
    raise Unreachable(f"{d:%d %b %Y}: " + "; ".join(refused))


def parse_daily(sheet: pd.DataFrame) -> tuple[pd.Timestamp, float, float]:
    """(trade date, buy, sell) for banks + insurance + mutual funds, Rs crore.

    The date is read day first, as NSE writes it: `pd.Timestamp` read a dd-mm-yyyy text month first
    (S264 C11-004). main() skips a workbook whose date is not the session it asked for."""
    when = pd.Timestamp(pd.to_datetime(sheet.iloc[2, 0], dayfirst=True)).normalize()
    rows = sheet.iloc[1:12, 1:4].dropna(how="all")
    rows.columns = ["cat", "buy", "sell"]
    rows = rows[rows["cat"].astype(str).str.strip().isin(DAILY_CATS)].drop_duplicates("cat").set_index("cat")
    missing = set(DAILY_CATS) - set(rows.index)
    if missing:
        raise Refused(f"{when:%d %b %Y}: categories missing {sorted(missing)}")
    return when, float(pd.to_numeric(rows["buy"]).sum()), float(pd.to_numeric(rows["sell"]).sum())


def _month(label) -> pd.Period | None:
    m = re.match(r"\s*([A-Za-z]+)\s*'?\s*(\d{2})\s*$", str(label))
    # NSE spells months out, except "Aug'24": a name of three letters or more matches its month.
    hit = [n for name, n in MONTHS.items() if m and len(m.group(1)) >= 3 and name.startswith(m.group(1).lower())]
    if not hit:
        return None
    return pd.Period(year=2000 + int(m.group(2)), month=hit[0], freq="M")


def parse_history(sheet: pd.DataFrame) -> pd.DataFrame:
    """Every month: total DII buy, sell, net, and banks + insurance + mutual funds (for the check)."""
    out = []
    for _, r in sheet.iloc[3:].iterrows():
        p = _month(r.iloc[0])
        if p is None:
            continue
        raw = pd.to_numeric(r.iloc[1:14], errors="coerce")
        # columns: bank b/s, DFI b/s, insurance b/s, MF b/s, NPS b/s, total b/s, net. A blank total was read as
        # 0 and written (S264 C11-005); a blank category still counts as nothing bought or sold.
        if raw.iloc[10:13].isna().any():
            raise Refused(f"Historical sheet: {p}'s total buy, sell or net is blank")
        v = raw.fillna(0.0).to_numpy()
        out.append({"period": str(p), "buy": v[10], "sell": v[11], "net": v[12],
                    "bim_net": (v[0] - v[1]) + (v[4] - v[5]) + (v[6] - v[7])})
    if not out:
        raise Refused("Historical sheet: no months read")
    frame = pd.DataFrame(out)
    want = pd.period_range(frame["period"].min(), frame["period"].max(), freq="M").astype(str)
    gaps = sorted(set(want) - set(frame["period"]))
    if gaps:
        raise Refused(f"Historical sheet: months not read {gaps}")
    return frame


def months_lost(history: pd.DataFrame, kept: pd.DataFrame) -> list[str]:
    """Months the file holds that the new Historical sheet lacks: the file is replaced whole, so a sheet that
    started later than January 2021 used to drop them without a word (S264 C11-005); main() keeps them."""
    held = set(kept.loc[kept["kind"] == "month", "period"].astype(str)) if len(kept) else set()
    return sorted(held - set(history["period"].astype(str)))


def carry_months(frame: pd.DataFrame, kept: pd.DataFrame, lost: list[str]) -> pd.DataFrame:
    """`frame` with the file's rows for the months in `lost`, months in order, then the days."""
    carried = kept[(kept["kind"] == "month") & kept["period"].astype(str).isin(lost)][FIELDS]
    months = pd.concat([carried, frame[frame["kind"] == "month"]], ignore_index=True).sort_values("period")
    return pd.concat([months, frame[frame["kind"] == "day"]], ignore_index=True)


def days_to_ask(start: date, end: date) -> list[pd.Timestamp]:
    """Every weekday from `start` to `end`, and every session NSE announced on a weekend or holiday between them."""
    announced = {pd.Timestamp(d) for d in nse_calendar.announced_sessions() if start <= d <= end}
    return sorted(set(pd.bdate_range(start, end)) | announced)


def session_count(month: pd.Period) -> int:
    """NSE's sessions in `month`: the days nse_calendar.not_a_session() does not rule out."""
    return sum(not nse_calendar.not_a_session(d) for d in pd.date_range(month.start_time, month.end_time, freq="D"))


def build(history: pd.DataFrame, days: pd.DataFrame, sessions: dict[str, int]) -> pd.DataFrame:
    """The file's rows, after the check that the daily rows and the history agree."""
    for _, h in history.iterrows():
        d = days[days["period"].str[:7] == h["period"]]
        if len(d) and len(d) == sessions.get(h["period"], -1):
            got = float((d["buy"] - d["sell"]).sum())
            if abs(got - h["bim_net"]) > 1.0:
                raise Refused(f"{h['period']}: daily banks+insurance+MF net {got:,.0f} against the month's {h['bim_net']:,.0f}")
    months = history.assign(kind="month", scope="NSE, total DII")[FIELDS]
    daily = days.assign(kind="day", net=days["buy"] - days["sell"], scope="NSE, banks + insurance + mutual funds")[FIELDS]
    return pd.concat([months, daily], ignore_index=True).round(2)


def main() -> int:
    today = datetime.now(UTC).date()
    kept = pd.read_csv(OUT, dtype={"period": str}) if OUT.exists() else pd.DataFrame(columns=FIELDS)
    have = set(kept.loc[kept["kind"] == "day", "period"])
    start = date(today.year, today.month, 1) - timedelta(days=45)       # this month and last, for the check
    days, newest = [], None
    for d in days_to_ask(start, today):
        if d.strftime("%Y-%m-%d") in have:
            continue
        try:
            raw = _get(d.date())
        except Unreachable as exc:
            print(f"::error::NSE DII: no archive host serves the workbook ({exc}); nothing written")
            return 1
        time.sleep(0.5)
        if raw is None:
            continue
        book = pd.read_excel(io.BytesIO(raw), header=None, sheet_name=None, engine="xlrd")
        try:
            when, buy, sell = parse_daily(book["Daily"])
        except Refused as exc:
            print(f"::error::NSE DII: {exc}; nothing written")
            return 1
        # The row was stored under the workbook's date while `have` is keyed on the date asked, so a mismatch
        # was stored under the wrong day and asked for again every run (S264 C11-004). Skipped, not stored.
        if when.date() != d.date():
            print(f"::warning::NSE DII: the workbook asked for {d:%d %b %Y} is dated {when:%d %b %Y}; skipped")
            continue
        days.append({"period": f"{when:%Y-%m-%d}", "buy": buy, "sell": sell})
        newest = book
    if newest is None:
        print("No new session published; nothing written.")
        return 0
    old_days = kept[kept["kind"] == "day"][["period", "buy", "sell"]]
    all_days = pd.concat([old_days, pd.DataFrame(days)]).drop_duplicates("period", keep="last").sort_values("period")
    sessions = {str(p): session_count(p) for p in pd.PeriodIndex(all_days["period"].str[:7], freq="M").unique()}
    try:
        history = parse_history(newest["Historical"])
        frame = build(history, all_days, sessions)
    except Refused as exc:
        print(f"::error::NSE DII: {exc}; nothing written")
        return 1
    lost = months_lost(history, kept)
    if lost:
        print(f"::warning::NSE DII: the Historical sheet lacks {len(lost)} month(s) the file holds "
              f"({lost[0]}..{lost[-1]}); kept from the file")
        frame = carry_months(frame, kept, lost)
    frame.to_csv(OUT, index=False)
    print(f"Wrote {OUT.name}: {int((frame.kind == 'month').sum())} months, {int((frame.kind == 'day').sum())} days, "
          f"latest {frame.loc[frame.kind == 'day', 'period'].max()}")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    raise SystemExit(main())
