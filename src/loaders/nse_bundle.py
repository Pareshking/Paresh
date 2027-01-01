"""NSE's own end-of-day bundle: prices, corporate actions and market caps.

NSE publishes one zip per trading day at
archives.nseindia.com/archives/equities/bhavcopy/pr/PR<ddmmyy>.zip. The
nightly sync has fetched it for years, but only read the market-cap file out
of it. The same zip carries the exchange's own record of the day:

  Pd<ddmmyy>.csv   every security's open, high, low, close, previous close,
                   traded value and quantity -- UNADJUSTED, as they traded
  Bc<ddmmyy>.csv   book closures and record dates, with the purpose in words
                   ("BONUS 1:1", "FACE VALUE SPLIT ... FROM RS 10/- ... TO
                   RS 2/-", "DIVIDEND - RS 5 PER SHARE")
  mcap<ddmmyyyy>.csv  market capitalisation of every listed security

This module fetches a bundle and turns those three files into tidy tables.
It never adjusts a price: the record is what NSE published that day, and
corporate actions are kept as their own rows so an adjusted series can be
rebuilt from the two at any time. The parsers match columns by name and
tolerate a missing column (it comes back empty) rather than failing, so a
format change shows up as blanks in the record, not as a lost day.
"""

from __future__ import annotations

import io
import re
import zipfile
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from src.core import nse_web
from src.core.config import HTTP_HEADERS
from src.loaders import price_rules

BUNDLE_URL = "https://archives.nseindia.com/archives/equities/bhavcopy/pr/PR{ddmmyy}.zip"


class NSEBlocked(RuntimeError):
    """NSE refused the client (401/403/429). Every other date will be refused
    too, so the caller stops for this run instead of retrying into a block."""


def bundle_url(day: date) -> str:
    return BUNDLE_URL.format(ddmmyy=day.strftime("%d%m%y"))


def fetch_bundle_status(day: date, session: requests.Session | None = None,
                        timeout: float = 20.0) -> tuple[dict[str, bytes] | None, str]:
    """(the bundle's files for `day` by name, or None; why): "ok", "none" (HTTP 404: a holiday, or
    not published yet), "http <code>" for any other answer, or "bad zip".

    A refusal (401/403/429) raises NSEBlocked; a request that gets no answer (a timeout, a dropped
    connection) raises requests.RequestException. Only "none" says NSE has no bundle for the day:
    the others are worth asking again (S264 C02-021)."""
    get = (session or requests).get
    resp = nse_web.archive_get(bundle_url(day), get, nse_web.is_zip, headers=HTTP_HEADERS, timeout=timeout)
    if resp.status_code in (401, 403, 429):
        raise NSEBlocked(f"HTTP {resp.status_code} for {day.isoformat()}")
    if resp.status_code == 404:
        return None, "none"
    if resp.status_code != 200:
        return None, f"http {resp.status_code}"
    try:
        with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
            return {info.filename: zf.read(info) for info in zf.infolist()
                    if not info.is_dir()}, "ok"
    except zipfile.BadZipFile:
        return None, "bad zip"


def fetch_bundle(day: date, session: requests.Session | None = None,
                 timeout: float = 20.0) -> dict[str, bytes] | None:
    """The bundle's files for `day`, by name, or None when NSE served none.

    None covers a 404 (a holiday, or not published yet) and any other answer
    that is not a readable zip; fetch_bundle_status says which. A refusal
    raises NSEBlocked, and a request that gets no answer (a timeout, a dropped
    connection) raises requests.RequestException (S264 C02-015: this said it
    returned None).
    """
    return fetch_bundle_status(day, session, timeout)[0]


def member(files: dict[str, bytes], prefix: str) -> bytes | None:
    """The CSV whose base name starts with `prefix` (case-insensitive)."""
    for name, body in files.items():
        base = name.rsplit("/", 1)[-1].lower()
        if base.startswith(prefix.lower()) and base.endswith(".csv"):
            return body
    return None


def read_csv(body: bytes) -> pd.DataFrame:
    """Every value as stripped text, headers upper-cased and trimmed.

    A row with more fields than the header keeps them, joined back into its
    last column: NSE writes some purposes with an unquoted comma ("INTERIM
    DIVIDEND - RS 2, SPECIAL DIVIDEND - RS 1"), and the Bc file of 2024-08-22
    stopped the whole backfill on one ("Expected 10 fields, saw 11").
    """
    header = body.split(b"\n", 1)[0].decode("utf-8", "replace")
    width = len(header.split(","))

    def _rejoin(fields: list[str]) -> list[str]:
        return fields[:width - 1] + [",".join(fields[width - 1:])]

    frame = pd.read_csv(io.BytesIO(body), dtype=str, keep_default_na=False,
                        skipinitialspace=True, encoding_errors="replace",
                        engine="python", on_bad_lines=_rejoin)
    frame.columns = [str(c).strip().upper() for c in frame.columns]
    return frame.apply(lambda s: s.str.strip())


def _col(frame: pd.DataFrame, *names: str, contains: str | None = None) -> pd.Series:
    for n in names:
        if n in frame.columns:
            return frame[n]
    if contains:
        for c in frame.columns:
            if contains in c:
                return frame[c]
    return pd.Series("", index=frame.index, dtype=object)


def _num(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s.astype(str).str.replace(",", "", regex=False).str.strip(),
                         errors="coerce")


_ISO_DAY = r"^\s*\d{4}-\d{1,2}-\d{1,2}"


def _day(s: pd.Series) -> pd.Series:
    """NSE's dates, whichever way a file writes them.

    Most files write day first ("05-Dec-2025", "05-12-2025"), but the Bc file
    also writes ISO ("2025-12-05"), and pandas applies dayfirst to ISO too:
    "2025-12-05" became 12 May. CAMS's split (record date 5 Dec 2025) was
    stored as 2025-05-12 until 2026-09-27. ISO is read as ISO; the rest day
    first.
    """
    s = s.replace({"": None, "-": None})
    iso = s.fillna("").astype(str).str.match(_ISO_DAY)
    out = pd.to_datetime(s.where(~iso), errors="coerce", dayfirst=True, format="mixed")
    if iso.any():
        out[iso] = pd.to_datetime(s[iso].str.strip().str[:10], errors="coerce", format="%Y-%m-%d")
    return out


ACTION_DATE_COLUMNS = ["record_date", "bc_start", "bc_end", "ex_date", "nd_start", "nd_end"]


def repair_swapped_dates(actions: pd.DataFrame, before_days: int = 45,
                         after_days: int = 120) -> pd.DataFrame:
    """Undo the day/month swap in corporate actions stored before 2026-09-27.

    A Bc file lists closures around the day it was published. A stored date
    far outside that window whose day and month, swapped, land inside it was
    an ISO date read day-first; swap it back. Dates past the 12th could never
    be swapped and are left alone, as is anything the swap does not explain.
    """
    out = actions.copy()
    listed = pd.to_datetime(out["date"])
    lo, hi = listed - pd.Timedelta(days=before_days), listed + pd.Timedelta(days=after_days)
    for col in [c for c in ACTION_DATE_COLUMNS if c in out.columns]:
        d = pd.to_datetime(out[col])
        ok = d.notna() & (d.dt.day <= 12)
        swapped = pd.to_datetime(
            {"year": d.dt.year.where(ok, 2000), "month": d.dt.day.where(ok, 1),
             "day": d.dt.month.where(ok, 1)}, errors="coerce")
        fix = ok & ~d.between(lo, hi) & swapped.between(lo, hi)
        out.loc[fix, col] = swapped[fix]
    return out


def drop_swapped_twins(actions: pd.DataFrame, source: str = "source") -> pd.DataFrame:
    """Drop a Bc row whose ex-date is the yearly list's date for it, day and month swapped.

    repair_swapped_dates cannot see a swapped date that still falls inside its
    listing window: ALLCARGO's demerger (ex 12 Nov 2025) also stood on 11 Dec
    and priced that day's -3.6% as a second demerger; HCG's 1:17 rights (record
    date 2 Mar 2026) also stood on 3 Feb and was applied twice (sweep, 7 Oct
    2026). The yearly list spells the month ("02-Mar-2026"), so it cannot be
    swapped: for the same symbol and kind, its date wins.
    """
    if source not in actions or "kind" not in actions or actions.empty:
        return actions
    d = pd.to_datetime(actions["ex_date"], errors="coerce")
    ok = d.notna() & (d.dt.day <= 12) & (d.dt.day != d.dt.month)
    swapped = pd.to_datetime(
        {"year": d.dt.year.where(ok, 2000), "month": d.dt.day.where(ok, 1),
         "day": d.dt.month.where(ok, 1)}, errors="coerce")
    is_list = actions[source] == "list"
    listed = set(zip(actions.loc[is_list, "symbol"], actions.loc[is_list, "kind"], d[is_list]))
    twin = ok & ~is_list & pd.Series(
        [(s, k, w) in listed for s, k, w in zip(actions["symbol"], actions["kind"], swapped)],
        index=actions.index)
    return actions[~twin]


# ── Prices ───────────────────────────────────────────────────────────────────

PRICE_COLUMNS = ["date", "mkt", "series", "symbol", "security", "prev_close",
                 "open", "high", "low", "close", "value", "volume", "trades",
                 "corp_ind", "hi_52w", "lo_52w", "ind_sec"]


def parse_prices(body: bytes, day: date) -> pd.DataFrame:
    """Pd<date>.csv: one row per traded security, as NSE printed it.

    Index rows (MKT = Y, no symbol, the index name in SECURITY) stay in: they
    carry the day's index closes. IND_SEC = Y is not an index row; it marks a
    stock that is an index member.
    """
    raw = read_csv(body)
    out = pd.DataFrame({
        "date": pd.Timestamp(day),
        "mkt": _col(raw, "MKT"),
        "series": _col(raw, "SERIES").str.upper(),
        "symbol": _col(raw, "SYMBOL").str.upper(),
        "security": _col(raw, "SECURITY"),
        "prev_close": _num(_col(raw, "PREV_CL_PR", "PREV_CLOSE", "PREVCLOSE")),
        "open": _num(_col(raw, "OPEN_PRICE", "OPEN")),
        "high": _num(_col(raw, "HIGH_PRICE", "HIGH")),
        "low": _num(_col(raw, "LOW_PRICE", "LOW")),
        "close": _num(_col(raw, "CLOSE_PRICE", "CLOSE")),
        "value": _num(_col(raw, "NET_TRDVAL", "TURNOVER")),
        "volume": _num(_col(raw, "NET_TRDQTY", "TOTTRDQTY")),
        "trades": _num(_col(raw, "TRADES", "TOTALTRADES")),
        "corp_ind": _col(raw, "CORP_IND"),
        "hi_52w": _num(_col(raw, "HI_52_WK")),
        "lo_52w": _num(_col(raw, "LO_52_WK")),
        "ind_sec": _col(raw, "IND_SEC").str.upper(),
    }, index=raw.index)
    out = out[(out["symbol"] != "") | (out["security"] != "")]
    return out[PRICE_COLUMNS].reset_index(drop=True)


# ── NSE's full bhavcopy: the stocks Pd leaves out (S276) ─────────────────────

# Pd<ddmmyy>.csv is not the whole day. Pd280325.csv left out the five stocks that left the Nifty Next 50 that
# day (ATGL, BHEL, IRCTC, NHPC, UNIONBANK; BHEL closed 216.43 in sec_bhavdata_full_28032025.csv) and listed the
# five entrants twice, so the long file and the two-year closes had no price for them (TODO S276). NSE's full
# CM bhavcopy lists every security that traded: the old cm<DD><MON><YYYY>bhav.csv.zip until 5 Jul 2024, the
# UDiFF file from 8 Jul 2024 (NSE moved every bhavcopy to UDiFF that day).
FULL_URL_CM = ("https://nsearchives.nseindia.com/content/historical/EQUITIES/{yyyy}/{mon}/"
               "cm{dd}{mon}{yyyy}bhav.csv.zip")
FULL_URL_UDIFF = "https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_{yyyymmdd}_F_0000.csv.zip"
UDIFF_FROM = date(2024, 7, 8)
# A row taken from the full bhavcopy carries MKT "F" (Pd's own rows read "N", index rows "Y"), so a price that
# did not come from Pd can always be told apart.
FULL_MKT = "F"


def full_bhavcopy_url(day: date) -> str:
    if day >= UDIFF_FROM:
        return FULL_URL_UDIFF.format(yyyymmdd=day.strftime("%Y%m%d"))
    mon = day.strftime("%b").upper()
    return FULL_URL_CM.format(yyyy=day.year, mon=mon, dd=day.strftime("%d"))


def fetch_full_bhavcopy(day: date, session: requests.Session | None = None, timeout: float = 30.0) -> bytes | None:
    """The day's full CM bhavcopy CSV, or None when NSE serves none (404, or not a readable zip).

    A refusal (401/403/429) raises NSEBlocked; a request that gets no answer raises requests.RequestException."""
    get = (session or requests).get
    resp = nse_web.archive_get(full_bhavcopy_url(day), get, nse_web.is_zip, headers=HTTP_HEADERS, timeout=timeout)
    if resp.status_code in (401, 403, 429):
        raise NSEBlocked(f"HTTP {resp.status_code} for the full bhavcopy of {day.isoformat()}")
    if resp.status_code != 200:
        return None
    try:
        with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
            names = [i for i in zf.infolist() if not i.is_dir() and i.filename.lower().endswith(".csv")]
            return zf.read(names[0]) if names else None
    except zipfile.BadZipFile:
        return None


def parse_full_bhavcopy(body: bytes, day: date) -> pd.DataFrame:
    """The full bhavcopy (old cm format or UDiFF) as Pd's columns, MKT "F", equity rows only.

    Value is in rupees in both formats, as Pd's NET_TRDVAL. Rows of another day (a UDiFF file carries its own
    TradDt) and rows with no close are dropped."""
    raw = read_csv(body)
    udiff = "TCKRSYMB" in raw.columns
    if udiff:
        on = pd.to_datetime(_col(raw, "TRADDT"), errors="coerce", format="%Y-%m-%d").dt.date
        raw = raw[(on == day) & (_col(raw, "SGMT").isin(["CM", ""]))]
    out = pd.DataFrame({
        "date": pd.Timestamp(day),
        "mkt": FULL_MKT,
        "series": _col(raw, "SCTYSRS", "SERIES").str.upper(),
        "symbol": _col(raw, "TCKRSYMB", "SYMBOL").str.upper(),
        "security": _col(raw, "FININSTRMNM", "ISIN"),
        "prev_close": _num(_col(raw, "PRVSCLSGPRIC", "PREVCLOSE")),
        "open": _num(_col(raw, "OPNPRIC", "OPEN")),
        "high": _num(_col(raw, "HGHPRIC", "HIGH")),
        "low": _num(_col(raw, "LWPRIC", "LOW")),
        "close": _num(_col(raw, "CLSPRIC", "CLOSE")),
        "value": _num(_col(raw, "TTLTRFVAL", "TOTTRDVAL")),
        "volume": _num(_col(raw, "TTLTRADGVOL", "TOTTRDQTY")),
        "trades": _num(_col(raw, "TTLNBOFTXSEXCTD", "TOTALTRADES")),
        "corp_ind": "",
        "hi_52w": np.nan,
        "lo_52w": np.nan,
        "ind_sec": "",
    }, index=raw.index)
    out = out[(out["symbol"] != "") & out["close"].notna() & (out["close"] > 0)]
    return out[PRICE_COLUMNS].reset_index(drop=True)


def missing_from_pd(pd_rows: pd.DataFrame, full: pd.DataFrame, series: tuple[str, ...] | None = None
                    ) -> pd.DataFrame:
    """The full bhavcopy's rows for a (date, symbol) that Pd has no row for in any equity series, and that
    traded (volume above 0). `series` limits the rows taken (default: the equity series the price files read).

    A symbol Pd lists in any equity series that day is left alone, so Pd's own close and its choice of series
    are never replaced; only a stock Pd left out altogether is added."""
    if full is None or full.empty:
        return full.iloc[0:0] if full is not None else pd.DataFrame(columns=PRICE_COLUMNS)
    if series is None:
        from src.loaders.nse_adjusted import PRICE_SERIES
        series = PRICE_SERIES
    f = full[full["series"].isin(series) & (full["volume"].fillna(0) > 0)]
    if pd_rows is None or pd_rows.empty:
        return f.reset_index(drop=True)
    p = pd_rows[pd_rows["series"].isin(series) & (pd_rows["symbol"].fillna("") != "")]
    have = set(zip(pd.to_datetime(p["date"]), p["symbol"]))
    keep = [(d, s) not in have for d, s in zip(pd.to_datetime(f["date"]), f["symbol"])]
    return f[keep].reset_index(drop=True)


# The rows Pd left out of past sessions, read once from NSE's full bhavcopy by scripts/nse_full_extra.py and
# committed (S276; owner, 7 Dec 2026: "We should and we must fill all those holes, Now"). The nightly collector
# adds them to each new day itself (scripts/nse_collect.py with_full_rows), so this file holds history only, plus
# any day the collector could not read the full file for.
FULL_EXTRA = Path(__file__).resolve().parents[2] / "data" / "nse_prices" / "full_extra.parquet"


def read_full_extra(path: Path | str = FULL_EXTRA) -> pd.DataFrame:
    """The committed full-bhavcopy rows (Pd's columns, MKT "F"), or an empty frame when there is no file."""
    try:
        out = pd.read_parquet(path)
    except (OSError, ValueError):
        return pd.DataFrame(columns=PRICE_COLUMNS)
    out["date"] = pd.to_datetime(out["date"])
    return out


def with_full_extra(prices: pd.DataFrame, extra: pd.DataFrame | None = None) -> tuple[pd.DataFrame, int]:
    """(`prices` plus the committed extras for sessions `prices` holds, rows added). Only a (date, symbol) with no
    equity row in `prices` is added (missing_from_pd), so Pd's close and its series always stand, and a row the
    collector already added (MKT "F") is not added twice."""
    extra = read_full_extra() if extra is None else extra
    if extra is None or extra.empty or prices is None or prices.empty:
        return prices, 0
    dates = pd.to_datetime(prices["date"])
    extra = extra[pd.to_datetime(extra["date"]).isin(set(dates.unique()))]
    if extra.empty:
        return prices, 0
    add = missing_from_pd(prices[dates.isin(set(pd.to_datetime(extra["date"]).unique()))], extra)
    if add.empty:
        return prices, 0
    return pd.concat([prices, add.reindex(columns=prices.columns)], ignore_index=True), int(len(add))


# ── Corporate actions ────────────────────────────────────────────────────────

ACTION_COLUMNS = ["date", "series", "symbol", "security", "record_date",
                  "bc_start", "bc_end", "ex_date", "nd_start", "nd_end",
                  "purpose", "kind", "ratio_new", "ratio_held", "face_from",
                  "face_to", "amount", "price_factor"]

# Most price-changing first: a purpose naming several takes the first match.
# NSE's Bc file abbreviates: a split reads "FVSPLT FRM RS 10 TO RE 1" (also
# "FV SPLT", "FRMRS 100", "TO 1", "RE1"), and a bonus of preference shares
# "SCH AGMT-BONUS NCRPS 4:1". The first sample year (2026-09-27) recognised
# no split at all and counted NCRPS bonuses as equity bonuses; both are
# pinned in tests/test_nse_bundle.py with NSE's own wording.
_SPLIT = re.compile(r"SPLIT|SPLT|SUB[- ]?DIVISION|SUBDIVISION")
# NSE's Bc file also writes a consolidation "CNSLDATNRE1 TO RS10" (CCAVENUE, 12 Oct 2026),
# "CNSLDATN RE 1 TO RS 10" (SHEKHAWATI 2024), "CNSLDATNRS10 TO RS1000" (KAUSHALYA 2024):
# read as "other" until S213, so the 10:1 went unapplied and the long file read +840%.
_CONSOLIDATION = re.compile(r"CONSOLIDAT|CNSLDAT")
# Preference shares issued as bonus: equity holders keep every share, so
# the equity price has no bonus step (TVSMOTOR 2025-08-25 moved -0.3%).
_BONUS_PREFERENCE = re.compile(r"BONUS\s*(?:NCRPS|PREF|RPS|NCPS|DEB)")
_KINDS = [
    ("split", _SPLIT),
    ("consolidation", _CONSOLIDATION),
    ("bonus_preference", _BONUS_PREFERENCE),
    ("bonus", re.compile(r"BONUS")),
    ("demerger", re.compile(r"DE-?MERGER|SPIN[- ]?OFF")),
    # NSE's yearly list files many demergers only as a scheme: ALEMBICLTD
    # 2011 (Alembic Pharma), TCI 2016, GRASIM 2017, CESC 2018. A scheme can
    # also be a merger or a capital change, so nse_adjusted prices one only
    # where the stock fell enough that day (SCHEME_CAP). "Sheme" is NSE's own (STLTECH 2016, S331).
    ("scheme", re.compile(r"\bSC?HEME\s+OF\s+ARR?ANGEMENT|COMPOSITE\s+SC?HEME")),
    # NSE's 2008-2009 lists abbreviate: "Rhs 3:7@Prem Rs95" (HINDALCO), "Rht 9:20",
    # "Rhts Eq 2:5", "Right Issue 1:15" (TATASTLBSL 2013): 15 issues the word
    # RIGHTS alone missed. "Rhgt 35:100@Prem Rs.34.50" (THOMASCOOK 2008) was one more (S331).
    # The daily Bc file writes "RGHTS 2:7 @PRM RS 3496/-" (SMLMAH, 20 Nov 2026), "RGTS 277:630PRM" and "RIGHTS1:11", and
    # until the yearly list is taken again it is the only word of a rights issue (S331).
    ("rights", re.compile(r"\bRIGHTS?(?![A-Z])|\bR(?:H(?:TS|T|S|GTS?)|GH?TS?)(?![A-Z])")),
    ("buyback", re.compile(r"BUY[- ]?BACK")),
    # NSE's daily Bc file abbreviates: "INTDIV - RS 105 PER SH", "SPLDIV - RS 140 PER SH"
    # (2,850 and 50 rows in the actions pack), which \bDIV\b missed until 1 Dec 2026 (S253);
    # INEOSSTYRO's Rs 105 of 6 Jun 2022 (11% of the price) stayed a fall in the long file.
    # And shorter still (S264 C02-016; 552 rows of the pack read "other"): "INTDVSPDVRS 7.50 & 86.50"
    # (FMGOETZE), "INTDV/SPDV - RS 170 & 25", "AGM/DV/SPDV RS10 & 37.50", "DVSPDV - RS 35/RS 130",
    # "AGMDIV- RS 1.50 PER SH", and the misspellings "INTERIM DIVDEND", "DIVIDNED", "DIVIDEN".
    # DV needs a non-letter or RS/RE after it, so a DVR share is not a dividend.
    ("dividend", re.compile(r"DIVIDEN|DIVIDNED|DIVDEND|DIVD\b"
                            r"|(?:\b|INT|FIN|SPL|SP|AGM|NT|IN|SPECIAL)DIV(?![A-Z])"
                            r"|(?:\b|INT|FIN|SPL|SP|/)DV(?=R[SE]|[^A-Z]|$)|DISTRIBUTION")),
]
# The words the ranking, the record and the nightly jobs read an action by until the user has seen both sets of ranks (S342, part 6;
# src/loaders/price_rules.py): without "DEB", "DE-MERGER", "SHEME" and the short words of a rights issue.
_KINDS_2026 = [(kind, {
    "bonus_preference": re.compile(r"BONUS\s*(?:NCRPS|PREF|RPS|NCPS|DEBENTURE)"),
    "demerger": re.compile(r"DEMERGER|SPIN[- ]?OFF"),
    "scheme": re.compile(r"SCHEME\s+OF\s+ARR?ANGEMENT|COMPOSITE\s+SCHEME"),
    "rights": re.compile(r"\bRIGHTS?\b|\bRH(?:TS|T|S)(?![A-Z])")}.get(kind, rx)) for kind, rx in _KINDS]
_RATIO = re.compile(r"(\d+(?:\.\d+)?)\s*:\s*(\d+(?:\.\d+)?)")
# NSE's yearly list often leaves out the "from": "FV SPLIT RS.10/- TO RE.1/-",
# "Face Value Split Rs 10 To Re 1" (ASIANPAINT, M&MFIN 2013). 95 splits from
# 2008 to 2021 read as no factor and were never applied (2026-10-03). Read
# from the split's own word on, with no digit between the two face values.
_FACE = re.compile(r"(?:(?:FROM|FRM)\s*(?:R[SE]\.?)?|\bR[SE]\.?)\s*([\d.]+)[^\d]*?\bTO\s*"
                   r"(?:FACE\s*VALUE\s*)?(?:R[SE]\.?)?\s*([\d.]+)")
# A dividend's amounts: each after a currency word ("RS-525", "RS.3/-"), and each after "&",
# "AND" or "/" that follows one ("RS 170 & 25", "RS 3.75/1.25"). A face value named in the text
# ("(FACE VALUE RS 10)", "FV RS 2") is not a payout (S264 C02-016).
# A dot right after the currency word is its abbreviation ("RS.2.50"); after a space it opens the
# amount ("RE .50" is 0.50, not 50: RENUKA 2009).
_DIV_AMOUNT = re.compile(r"(?:\b(?:RS|RE|INR)\.?|(?<=\d)\s*(?:&|\bAND\b|/)\s*(?:(?:RS|RE|INR)\b\.?)?)"
                         r"[\-\s]*(\d*\.\d+|\d+(?:\.\d+)?)")
_FACE_NOTE = re.compile(r"\(?\s*(?:FACE\s*VALUE|\bF\.?\s*V\b\.?)[^)A-Z]*(?:(?:RS|RE|INR)\.?\s*[\d.]+[^)]*)?\)?")


def dividend_amount(text: str) -> float:
    """Every amount a dividend text names, added: "Final Rs 6.50 And Special Rs 60" is 66.50,
    "INTDV/SPDV - RS 170 & 25" is 195. 0.0 when it names none."""
    t = _FACE_NOTE.sub(" ", (text or "").upper())
    t = re.sub(r"(?<=[A-Z])(?=(?:RS|RE)[\d.\s-])", " ", t)     # "INTDVSPDVRS 7.50": the RS glued on
    return float(sum(float(x) for x in _DIV_AMOUNT.findall(t)))
# A rights issue's premium over face value: "Rights 3:4 @ Premium Rs 78/-",
# "@Prem Rs.91.5", "@ Prm Rs 102/-"; "At Par" is a premium of 0.
_PREMIUM = re.compile(r"(?:PREMIUM|PREM|PRM)\.?[\s@-]*(?:OF)?\s*(?:RS|RE|INR)?\.?\s*([\d]+(?:\.\d+)?)")
_AT_PAR = re.compile(r"\bAT\s+PAR\b|@\s*PAR\b")


PRICE_STEP_KINDS = ("split", "consolidation", "bonus")


def fill_ex_dates(actions: pd.DataFrame) -> pd.DataFrame:
    """A split, consolidation or bonus NSE lists without an ex-date takes its record date.

    Under T+1 settlement (India, from 27 Jan 2023) the ex-date is the record date. NSE's Bc file
    left the ex-date out of CCAVENUE's 10:1 consolidation (record date 13 Oct 2026; trading halted
    13-16 Oct, first price at the new level 19 Oct), and every reader drops an action with no
    ex-date. nse_adjusted confirms the step on the first session on or after the date the stock
    trades, so a halt after the record date is crossed (S213).
    """
    if actions is None or actions.empty or "record_date" not in actions or "ex_date" not in actions:
        return actions
    ex = pd.to_datetime(actions["ex_date"], errors="coerce")
    rec = pd.to_datetime(actions["record_date"], errors="coerce")
    miss = ex.isna() & rec.notna() & actions["kind"].isin(PRICE_STEP_KINDS)
    if not miss.any():
        return actions
    out = actions.copy()
    out["ex_date"] = pd.to_datetime(out["ex_date"], errors="coerce")
    out.loc[miss, "ex_date"] = rec[miss]
    return out


def classify_purpose(purpose: str) -> dict:
    """What an action is and, where the words say it, the price factor.

    price_factor is what every price before the ex-date is multiplied by to
    sit on the same basis as prices after it:
      split / consolidation  face value to / face value from  (10 -> 2: 0.2)
      bonus a:b              b / (a + b)   (a new shares for every b held)
    Dividends, rights and demergers have none here: their factor depends on
    prices or on terms the purpose text does not carry. A rights issue keeps
    its ratio and, in `amount`, its premium over face value (0 at par);
    nse_adjusted prices it against the close before the ex-date.
    """
    text = (purpose or "").upper()
    # "CNSLDATNRE1": the face value glued to the word, which _FACE's word boundary misses.
    text = re.sub(r"(CNSLDATN)(?=R[SE])", r"\1 ", text)
    kind = next((k for k, rx in (_KINDS if price_rules.newest() else _KINDS_2026) if rx.search(text)), "other")
    info = {"kind": kind, "ratio_new": np.nan, "ratio_held": np.nan,
            "face_from": np.nan, "face_to": np.nan, "amount": np.nan,
            "price_factor": np.nan}
    if kind in ("split", "consolidation"):
        word = (_SPLIT if kind == "split" else _CONSOLIDATION).search(text)
        m = _FACE.search(text, word.start())
        if m:
            f_from, f_to = float(m.group(1)), float(m.group(2))
            info.update(face_from=f_from, face_to=f_to)
            if f_from > 0 and f_to > 0:
                info["price_factor"] = f_to / f_from
        # One row for both: "Bonus 1:1 And Face Value Split Rs 10 To Rs 2"
        # (CCL 2013) is 0.5 x 0.2, not the split's 0.2 alone.
        bonus = re.search(r"BONUS", text)
        if (kind == "split" and bonus and np.isfinite(info["price_factor"])
                and not _BONUS_PREFERENCE.search(text)):
            r = _RATIO.search(text, bonus.start())
            if r and float(r.group(1)) > 0 and float(r.group(2)) > 0:
                new, held = float(r.group(1)), float(r.group(2))
                info.update(ratio_new=new, ratio_held=held)
                info["price_factor"] *= held / (new + held)
    elif kind in ("bonus", "rights"):
        m = _RATIO.search(text)
        if m:
            new, held = float(m.group(1)), float(m.group(2))
            info.update(ratio_new=new, ratio_held=held)
            if kind == "bonus" and new > 0 and held > 0:
                info["price_factor"] = held / (new + held)
        if kind == "rights":
            prem = _PREMIUM.search(text)
            if prem:
                info["amount"] = float(prem.group(1))
            elif _AT_PAR.search(text):
                info["amount"] = 0.0
    elif kind == "dividend":
        # Every amount, as _dividends reads them: one text, one reading (S264 C02-016).
        amount = dividend_amount(text)
        if amount > 0:
            info["amount"] = amount
    return info


def parse_corporate_actions(body: bytes, day: date) -> pd.DataFrame:
    """Bc<date>.csv: the book closures and record dates NSE listed that day."""
    raw = read_csv(body)
    out = pd.DataFrame({
        "date": pd.Timestamp(day),
        "series": _col(raw, "SERIES").str.upper(),
        "symbol": _col(raw, "SYMBOL").str.upper(),
        "security": _col(raw, "SECURITY"),
        "record_date": _day(_col(raw, "RECORD_DT", "RECORD_DATE")),
        "bc_start": _day(_col(raw, "BC_STRT_DT", "BC_START_DT")),
        "bc_end": _day(_col(raw, "BC_END_DT")),
        "ex_date": _day(_col(raw, "EX_DT", "EX_DATE")),
        "nd_start": _day(_col(raw, "ND_STRT_DT", "ND_START_DT")),
        "nd_end": _day(_col(raw, "ND_END_DT")),
        "purpose": _col(raw, "PURPOSE"),
    }, index=raw.index)
    out = out[out["symbol"] != ""].reset_index(drop=True)
    parsed = pd.DataFrame([classify_purpose(p) for p in out["purpose"]],
                          index=out.index,
                          columns=["kind", "ratio_new", "ratio_held", "face_from",
                                   "face_to", "amount", "price_factor"])
    return pd.concat([out, parsed], axis=1)[ACTION_COLUMNS]


# ── Market caps ──────────────────────────────────────────────────────────────

MCAP_COLUMNS = ["date", "symbol", "series", "security", "category",
                "last_trade_date", "face_value", "issue_size", "close", "mcap"]


def parse_market_caps(body: bytes, day: date) -> pd.DataFrame:
    """mcap<date>.csv: every listed security's market capitalisation (rupees)."""
    raw = read_csv(body)
    out = pd.DataFrame({
        "date": pd.Timestamp(day),
        "symbol": _col(raw, "SYMBOL", contains="SYMBOL").str.upper(),
        "series": _col(raw, "SERIES").str.upper(),
        "security": _col(raw, "SECURITY NAME", "SECURITY", contains="SECURITY"),
        "category": _col(raw, "CATEGORY", contains="CATEGORY"),
        "last_trade_date": _day(_col(raw, "LAST TRADE DATE", contains="TRADE DATE")),
        "face_value": _num(_col(raw, contains="FACE VALUE")),
        "issue_size": _num(_col(raw, contains="ISSUE SIZE")),
        "close": _num(_col(raw, contains="CLOSE PRICE")),
        "mcap": _num(_col(raw, contains="MARKET CAP")),
    }, index=raw.index)
    out = out[out["symbol"] != ""].reset_index(drop=True)
    return out[MCAP_COLUMNS]


def parse_bundle(files: dict[str, bytes], day: date) -> dict[str, pd.DataFrame]:
    """The three tables a bundle yields; a file the zip lacks is left out."""
    tables: dict[str, pd.DataFrame] = {}
    for key, prefix, parser in (("prices", "pd", parse_prices),
                                ("corporate_actions", "bc", parse_corporate_actions),
                                ("market_caps", "mcap", parse_market_caps)):
        body = member(files, prefix)
        if body is not None:
            tables[key] = parser(body, day)
    return tables
