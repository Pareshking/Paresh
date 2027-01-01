"""The hour each company's quarterly results became known (S397).

  data/results_told.csv      symbol, quarter (YYYY-MM), told (YYYY-MM-DD HH:MM), a line a result, since 2019. From the exchange's list of announcements:
                             the years behind were read once (R2 events/nse_announcements), each night adds the last days. Written by
                             scripts/collect_results_told.py in the job "Results calendar". Read by the stock page ("What did the price do after each
                             result?") and, for the years behind, by scripts/build_results_day_study.py.

Not the exchange's list of filed results: its hour is that of the data file, a session or more after the news in 10 of 27 (F107).
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.core.logger import logger

FILE = Path(__file__).resolve().parents[2] / "data" / "results_told.csv"
CLOSED = pd.Timedelta(hours=15, minutes=30)         # news from then on is answered by the next session
STALE = pd.Timedelta(days=75)                       # results come in every month of the year: a file without one for longer has stopped

# an announcement of the results themselves, and the ones that only speak of them
TOLD = r"financial results?|results? update|audited results?|results? for the (?:quarter|period|half|nine|year)"
KINDS = r"^(?:outcome of board meeting|financial results? updates?|results\b.*|standalone results.*|consolidated results.*|publish.*results.*|press release.*|updates|general updates|investor presentation)$"
ABOUT = (r"newspaper|machine.?readable|trading window|reference to|will be held|scheduled|conference call|earnings call|clarif|non.?submission|delay|postpone|"
         r"resched|cancel|corrigend|revised|rectif|xbrl|recording|transcript")
ENDED = (r"ended,?\s+(?:on\s+)?(\w+ \d{1,2},? ?\d{4}|\d{1,2}(?:st|nd|rd|th)? \w+,? \d{4}|\d{1,2}-\w{3}-\d{4}|\d{1,2}[./]\d{1,2}[./]\d{4})")


def told(said: pd.DataFrame) -> pd.DataFrame:
    """The announcements that bring results: symbol, at, `of` (the end of the period they name, where they name one), `plain` (a board meeting's
    outcome that does not say what was decided)."""
    kind, text = said["type"].str.strip(), said["text"].fillna("")
    both = kind + " " + text
    board = kind.str.lower().eq("outcome of board meeting")
    ok = kind.str.contains(KINDS, case=False, regex=True) & ~both.str.contains(ABOUT, case=False, regex=True) & (board | ~both.str.contains("to consider", case=False))
    clear = both.str.contains(TOLD, case=False, regex=True)
    plain = ~clear & board
    d = said.loc[ok & (clear | plain), ["symbol", "at"]].copy()
    d["plain"] = plain[d.index]
    day = both[d.index].str.extract(ENDED, flags=2)[0].str.replace(r"(?<=\d)(?:st|nd|rd|th)\b", "", regex=True).str.replace(",", " ")
    d["of"] = pd.to_datetime(day, errors="coerce", dayfirst=True, format="mixed")
    return d


def by_quarter(said: pd.DataFrame) -> pd.DataFrame:
    """symbol, quarter (its last day), told: the first announcement of each quarter's results. One that names no period is of the last quarter that had
    ended; one that names the end of a quarter a year or more behind is a repair and is left out."""
    d = told(said)
    d = d[~d["plain"]]
    last = (d["at"] - pd.Timedelta(days=1)).dt.to_period("Q").dt.start_time - pd.Timedelta(days=1)
    d["quarter"] = d["of"].where(d["of"].notna() & d["of"].dt.is_quarter_end, last)
    d = d[(d["at"] > d["quarter"]) & (d["at"] - d["quarter"] < pd.Timedelta(days=365))]
    d = d.sort_values("at").drop_duplicates(["symbol", "quarter"])
    return d[["symbol", "quarter", "at"]].rename(columns={"at": "told"}).sort_values(["symbol", "quarter"]).reset_index(drop=True)


def answered(at: pd.Series, days: pd.DatetimeIndex) -> pd.Series:
    """The session of `days` that answers news of `at`: the same day before 15:30, else the next one; nothing for what came before the first session
    or has no answer yet."""
    day = at.dt.normalize()
    late = (at - day) >= CLOSED
    i = days.searchsorted(day.where(~late, day + pd.Timedelta(days=1)), side="left")
    return pd.Series([days[k] if 0 < k < len(days) else pd.NaT for k in i], index=at.index, dtype="datetime64[ns]")


def read(until: pd.Timestamp, path: Path | None = None) -> pd.DataFrame:
    """symbol (today's), quarter (its last day), told, oldest first; empty when the file is missing, unreadable or has stopped."""
    from src.loaders import app_pack
    from src.loaders.nse_identity import auto_renames
    path, none = path or FILE, pd.DataFrame({"symbol": pd.Series(dtype=object), "quarter": pd.Series(dtype="datetime64[ns]"), "told": pd.Series(dtype="datetime64[ns]")})
    try:
        d = pd.read_csv(app_pack.resolve(path), keep_default_na=False, dtype=str)
        d = pd.DataFrame({"symbol": d["symbol"], "quarter": pd.PeriodIndex(d["quarter"], freq="M").end_time.normalize(), "told": pd.to_datetime(d["told"], format="%Y-%m-%d %H:%M")})
    except FileNotFoundError:
        return none
    except (OSError, ValueError, KeyError) as exc:
        logger.warning("%s could not be read (%s); the page says so.", Path(path).name, type(exc).__name__)
        return none
    d = d[d["told"].dt.normalize() <= until]
    if d.empty or d["told"].max() < until - STALE:
        return none
    new = {old: v["new_symbol"] for old, v in auto_renames(set(d["symbol"])).items()}
    d["symbol"] = d["symbol"].map(lambda s: new.get(s, s))
    return d.sort_values(["symbol", "quarter", "told"]).drop_duplicates(["symbol", "quarter"]).reset_index(drop=True)
