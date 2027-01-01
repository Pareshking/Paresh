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
NONE = pd.DataFrame({"symbol": pd.Series(dtype=object), "quarter": pd.Series(dtype="datetime64[ns]"), "told": pd.Series(dtype="datetime64[ns]")})
CLOSED = pd.Timedelta(hours=15, minutes=30)         # news from then on is answered by the next session
APART = pd.Timedelta(hours=1)                       # a bare "Outcome of Board Meeting" this long before the clear words was the news itself
STALE = pd.Timedelta(days=75)                       # results come in every month of the year: a file without one for longer has stopped

# an announcement of the results themselves, and the ones that only speak of them
TOLD = r"financial results?|financial statements?|results? update|audited results?|results? for the (?:quarter|period|half|nine|year)|\bq[1-4]\b.{0,12}results?"
KINDS = r"^(?:outcome of board meeting|financial results? updates?|results\b.*|standalone results.*|consolidated results.*|publish.*results.*|press release.*|updates|general updates|investor presentation)$"
ABOUT = (r"newspaper|machine.?readable|trading window|reference to|will be held|scheduled|conference call|earnings call|clarif|non.?submission|delay|postpone|"
         r"resched|cancel|corrigend|revised|rectif|xbrl|recording|transcript|\bcalls? with\b|provisional (?:business|figures)")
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


def first(d: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    """Of each result's announcements (`by`, at, plain) the one that told it: the first clear one, or a board meeting's bare outcome an hour or more
    before it, or the bare one where nothing clear came. Measured on 413 results whose two hours fall on either side of a close: with an hour between
    them the larger move followed the bare one (a median of 2.6% against 1.8%), with less than an hour it followed the clear one (1.8% against 2.8%)."""
    d = d.sort_values("at").drop_duplicates(by + ["plain"])
    clear = d[~d["plain"]].set_index(by)["at"]
    until = pd.Series(pd.MultiIndex.from_frame(d[by]).map(clear) if len(by) > 1 else d[by[0]].map(clear), index=d.index)
    return d[~d["plain"] | until.isna() | (d["at"] + APART <= until)].drop_duplicates(by)


def by_quarter(said: pd.DataFrame, met: pd.DataFrame | None = None) -> pd.DataFrame:
    """symbol, quarter (its last day), told: the first announcement of each quarter's results. One that names no period is of the last quarter that had
    ended; one that names the end of a quarter a year or more behind is a repair and is left out. `met` (symbol, day): the board meetings called to
    pass results; a bare outcome counts on such a day and the day after it, and on no other."""
    d = told(said)
    day = pd.MultiIndex.from_arrays([d["symbol"], d["at"].dt.normalize()])
    held = pd.MultiIndex.from_frame(met[["symbol", "day"]]) if met is not None and len(met) else pd.MultiIndex.from_arrays([[], []])
    d = d[~d["plain"] | day.isin(held) | pd.MultiIndex.from_arrays([d["symbol"], d["at"].dt.normalize() - pd.Timedelta(days=1)]).isin(held)]
    last = (d["at"] - pd.Timedelta(days=1)).dt.to_period("Q").dt.start_time - pd.Timedelta(days=1)
    d["quarter"] = d["of"].where(d["of"].notna() & d["of"].dt.is_quarter_end, last)
    d = d[(d["at"] > d["quarter"]) & (d["at"] - d["quarter"] < pd.Timedelta(days=365))]
    d = first(d, ["symbol", "quarter"])
    return d[["symbol", "quarter", "at"]].rename(columns={"at": "told"}).sort_values(["symbol", "quarter"]).reset_index(drop=True)


def news_hours(filed: pd.DataFrame, said: pd.DataFrame) -> pd.DataFrame:
    """`filed` (symbol, quarter, filed: the exchange's list of data files) with the hour its results became known (`news`): the announcement of them, or
    the data file where that came before it; nothing where the list has no announcement of them up to three days after the file. A board meeting's
    outcome without a word on results counts only on the day before the data file or that day."""
    f = filed.reset_index(drop=True).copy()
    f["n"] = f.index
    m = f.merge(told(said), on="symbol")
    m = m[(m["at"] > m["quarter"] + pd.Timedelta(days=1)) & (m["at"] <= m["filed"] + pd.Timedelta(days=3)) & (m["of"].isna() | (m["of"] == m["quarter"]))]
    m = m[~m["plain"] | (m["filed"].dt.normalize() - m["at"].dt.normalize() <= pd.Timedelta(days=1)) & (m["at"] <= m["filed"] + pd.Timedelta(minutes=10))]
    at = f["n"].map(first(m, ["n"]).set_index("n")["at"])
    return f.assign(news=at.where(~(at > f["filed"]), f["filed"])).drop(columns="n")


def answered(at: pd.Series, days: pd.DatetimeIndex) -> pd.Series:
    """The session of `days` that answers news of `at`: the same day before 15:30, else the next one; nothing for what came before the first session
    or has no answer yet."""
    day = at.dt.normalize()
    late = (at - day) >= CLOSED
    i = days.searchsorted(day.where(~late, day + pd.Timedelta(days=1)), side="left")
    return pd.Series([days[k] if 0 < k < len(days) else pd.NaT for k in i], index=at.index, dtype="datetime64[ns]")


def by_meeting(t: pd.DataFrame, met: dict[str, pd.DatetimeIndex], filed: pd.DataFrame | None) -> pd.DataFrame:
    """`t` (read) without the announcements that only spoke of a result: ICICI Bank's notice of a call "on financial results", five days before them; Bank of
    India's provisional figures, three weeks before. Such a day is no day of a meeting that passed results (`met`, loaders/results_days.py) and not that of
    the exchange's data file either (`filed`: symbol, quarter_end, filed). In its place stands the data file's hour, where that came within the lawful
    time; else the next such meeting within that time, whose hour nobody has (`hour` is False). Where a company did so three times, its quarters before the list of
    meetings begins go by the data file too."""
    t = t.assign(hour=True)
    if filed is None or not met or t.empty:
        return t
    at = {(s, q): pd.Timestamp(f) for s, q, f in zip(filed["symbol"], filed["quarter_end"], filed["filed"]) if isinstance(f, str)}
    one, since, wrong, before = pd.Timedelta(days=1), min(d[0] for d in met.values() if len(d)), {}, []
    for i, s, q, told_ in t[["symbol", "quarter", "told"]].itertuples():
        f, on = at.get((s, q)), told_.normalize()
        if f is None or abs(f.normalize() - on) <= one:
            continue
        due = q + pd.Timedelta(days=61 if q.month == 3 else 46)
        lawful = f <= due
        if told_ < since:
            before += [(i, s, f)] if lawful and f > told_ else []
            continue
        days = [d for d in met.get(s, ()) if q < d <= q + pd.Timedelta(days=120)]
        if not days or any(abs(d - on) <= one for d in days):
            continue
        late = next((d for d in days if on < d <= due), None)
        if lawful or late is not None:
            wrong[i] = (s, f if lawful else late, lawful)
    often = pd.Series([s for s, *_ in wrong.values()], dtype=object).value_counts()
    for i, s, f in before:
        if often.get(s, 0) >= 3:
            wrong[i] = (s, f, True)
    for i, (_, d, hour) in wrong.items():
        t.loc[i, "told"], t.loc[i, "hour"] = d, hour
    return t


def read(until: pd.Timestamp, path: Path | None = None) -> pd.DataFrame:
    """symbol (today's), quarter (its last day), told, oldest first; empty when the file is missing, unreadable or has stopped."""
    from src.loaders import app_pack
    from src.loaders.nse_identity import auto_renames
    path = path or FILE
    try:
        d = pd.read_csv(app_pack.resolve(path), keep_default_na=False, dtype=str)
        d = pd.DataFrame({"symbol": d["symbol"], "quarter": pd.PeriodIndex(d["quarter"], freq="M").end_time.normalize(), "told": pd.to_datetime(d["told"], format="%Y-%m-%d %H:%M")})
    except FileNotFoundError:
        return NONE
    except (OSError, ValueError, KeyError) as exc:
        logger.warning("%s could not be read (%s); the page says so.", Path(path).name, type(exc).__name__)
        return NONE
    d = d[d["told"].dt.normalize() <= until]
    if d.empty or d["told"].max() < until - STALE:
        return NONE
    new = {old: v["new_symbol"] for old, v in auto_renames(set(d["symbol"])).items()}
    d["symbol"] = d["symbol"].map(lambda s: new.get(s, s))
    return d.sort_values(["symbol", "quarter", "told"]).drop_duplicates(["symbol", "quarter"]).reset_index(drop=True)
