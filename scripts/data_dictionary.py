"""Write docs/DATA_DICTIONARY.md: each committed data file's columns, rows, dates and writer (S163 §3).

Read from the files and the workflows, so it can be run again when they change:
    python scripts/data_dictionary.py
Units are not inferred; DATA_CATALOGUE.md says what each dataset is.
"""
from __future__ import annotations

import fnmatch
import functools
import json
import re
import subprocess
import sys
import time
import warnings
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts._git import git  # noqa: E402
OUT = ROOT / "docs" / "DATA_DICTIONARY.md"
# A whole word of the column's name, so `days_held` and `monthly_return` are not taken for dates (S264 C11-013).
DATE_HINT = re.compile(r"(^|[\s_])(date|as_of|quarter_end|day|month)s?($|[\s_])", re.I)
# ... or its last capitalised word (`ATHDate`, `ListingDate`); `Holiday` is not one.
CAMEL_DATE = re.compile(r"[A-Za-z0-9](Date|Day|Month)s?$")


def writers() -> dict[str, list[str]]:
    """data path -> workflows whose `git add` names it (or its folder)."""
    found: dict[str, list[str]] = {}
    for wf in sorted((ROOT / ".github" / "workflows").glob("*.yml")):
        text = wf.read_text()
        for m in re.finditer(r"git add ([^\n;&|]+)", text):
            for token in m.group(1).split():
                if token.startswith("data"):
                    found.setdefault(token.rstrip("/"), []).append(wf.stem)
    return found


def bot_subjects() -> dict[str, str]:
    """Each workflow's bot commit subject -> the workflow. The subject is the `-m "chore(...): <subject> [skip ci]"`
    of its `git commit`, or of its `scripts/commit_and_push.sh` call (S264 K01-014)."""
    out = {}
    for wf in sorted((ROOT / ".github" / "workflows").glob("*.yml")):
        for m in re.finditer(r'(?:git commit|scripts/commit_and_push\.sh)[^"\n]*-m "[^:"]*:\s*([^"\[]+?)\s*(?:\[skip ci\])?"',
                             wf.read_text()):
            out[m.group(1)] = wf.stem
    return out


BOT_SUBJECTS = bot_subjects()
# A retired workflow's commits stay in the 60-day window after its file is gone, so its subject is kept
# here to name it; without it the dictionary read "a job (chore(data): weekly full sync findings [)".
RETIRED_SUBJECTS = {"weekly full sync findings": "the retired weekly_full_sync"}   # S264 T04-018, 4 Dec 2026
HISTORY_SINCE = "60 days ago"
HISTORY_DAYS = 60
UNCHANGED = "not changed in 60 days"


def _git(*args: str) -> str:
    return git(*args, cwd=ROOT).strip()


@functools.lru_cache(maxsize=1)
def history_covers_window() -> bool:
    """False in a shallow clone whose history stops inside the 60-day window (CI's depth-1 checkout, a
    fresh session's clone): its first commit would read as having written every file (S264 C11-013,
    4 Dec: a depth-94 clone credited 40 files to one nse_reference_sync commit)."""
    try:
        if _git("rev-parse", "--is-shallow-repository") != "true":
            return True
        shallow = Path(_git("rev-parse", "--git-path", "shallow"))
        shallow = shallow if shallow.is_absolute() else ROOT / shallow
        cut = time.time() - HISTORY_DAYS * 86400
        for sha in shallow.read_text().split():
            try:
                when = int(_git("log", "-1", "--format=%ct", sha))
            except subprocess.CalledProcessError:
                continue            # a boundary the clone no longer holds cannot appear in a log
            if when >= cut:
                return False
        return True
    except (OSError, subprocess.CalledProcessError, ValueError):
        return False


def history_writer(path: str, log: str | None = None) -> str | None:
    """Who committed `path` in the last 60 days, from git: the bot workflows named by their commit
    subject, or "pull requests only" for a file no job touched; UNCHANGED when the window holds no
    commit of it. None when git cannot answer (a clone too shallow, or a log given empty), so the
    caller keeps the workflow-level answer."""
    if log is None:
        if not history_covers_window():
            return None
        try:
            log = _git("log", f"--since={HISTORY_SINCE}", "--format=%an|%s", "--", path)
        except (OSError, subprocess.CalledProcessError):
            return None
        if not log:
            return UNCHANGED
    jobs, prs = {}, 0
    for line in filter(None, log.splitlines()):
        author, _, subject = line.partition("|")
        if author.startswith("github-actions"):
            job = next((j for k, j in (*BOT_SUBJECTS.items(), *RETIRED_SUBJECTS.items()) if k in subject),
                       "a job (" + subject[:40] + ")")
            jobs[job] = jobs.get(job, 0) + 1
        else:
            prs += 1
    if not jobs and not prs:
        return None
    if not jobs:
        return f"pull requests only ({prs} in 60 days; kept by hand)"
    named = ", ".join(f"{j} ({n} commits)" for j, n in sorted(jobs.items(), key=lambda kv: -kv[1]))
    return named + (f"; also {prs} by pull request" if prs else "")


# Files whose writer neither the workflows nor the commits of the last 60 days tell rightly.
_TABLES = "screener_earnings; the first filling by pull request, from the pages kept on R2 (S359)"
_STUDY = "by hand (`scripts/build_results_day_study.py`, S389)"
TOLD = {"data/reference/screener_companies.csv": _TABLES, "data/reference/screener_companies_read.json": _TABLES,
        "data/reference/nse/results_filed.parquet": "read once, 28 Dec 2026, for `scripts/build_results_day_study.py` (S389)",
        "data/reference/nse/owner_kinds.csv": "nse_reference_sync (`scripts/build_owner_kinds.py`, S400); the first filling by hand from the filings read once, 1 Jan 2027",
        "data/results_day_study.json": _STUDY,
        "data/results_told.csv": "results_calendar (`scripts/collect_results_told.py`, S397); the years behind by hand, 1 Jan 2027",
        "data/reference/nse_result_parts.csv": "results_calendar (`scripts/collect_result_parts.py`, S398); the years behind once, 1 Jan 2027"}


def writer_of(path: str, table: dict[str, list[str]]) -> str:
    if path in TOLD:
        return TOLD[path]
    best = ""
    for key in table:
        # A token may be a folder, a file or a glob (`data/momentum_health_*.csv`).
        hit = path == key or path.startswith(key + "/") or ("*" in key and fnmatch.fnmatchcase(path, key))
        if hit and len(key) > len(best):
            best = key
    if not best:
        return "not written by a job"
    jobs = ", ".join(sorted(set(table[best])))
    # `git add -A data/` stages anything under data/ and names no file: ask git who committed it.
    if best == "data":
        found = history_writer(path)
        if found == UNCHANGED:
            return f"{UNCHANGED} ({jobs} stage all of `data/`)"
        return found or f"{jobs} (stages all of `data/`; writer not named)"
    return jobs


def span_of(df: pd.DataFrame, cols: list[str]) -> str:
    """The first date-like column's first and last date, or the index's when it holds dates."""
    candidates = [(c, df[c]) for c in cols if DATE_HINT.search(c) or CAMEL_DATE.search(c)]
    if isinstance(df.index, pd.DatetimeIndex):
        candidates.insert(0, ("index", df.index.to_series()))
    for name, values in candidates:
        # A number read as a date is nanoseconds since 1970: `days_held` was reported as "1970-01-01 to
        # 1970-01-01", and it won over the real date column after it (S264 C11-013).
        if pd.api.types.is_numeric_dtype(values) or pd.api.types.is_bool_dtype(values):
            continue
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                d = pd.to_datetime(values, errors="coerce").dropna()
            except ValueError:      # several days in one cell ("2026-01-24 2026-05-22", results_days.csv): no span to tell
                continue
        if len(d):
            return f"`{name}` {d.min():%Y-%m-%d} to {d.max():%Y-%m-%d}"
    return ""


def describe(path: Path) -> tuple[str, str, str]:
    """(rows, columns, date range) for one file."""
    try:
        if path.suffix == ".csv":
            df = pd.read_csv(path, low_memory=False)
        elif path.suffix == ".parquet":
            df = pd.read_parquet(path)
        elif path.suffix == ".jsonl":
            df = pd.read_json(path, lines=True)
        else:
            obj = json.loads(path.read_text())
            if isinstance(obj, dict):
                return (f"{len(obj)} keys", ", ".join(list(obj)[:12]) + (" ..." if len(obj) > 12 else ""), "")
            if isinstance(obj, list):
                return (f"{len(obj)} items", "", "")
            return ("", "", "")
    except Exception as exc:  # a dictionary, never a reason to stop
        return ("unreadable", type(exc).__name__, "")
    cols = [str(c) for c in df.columns]
    if len(cols) > 40:
        return (f"{len(df):,}", f"wide: {len(cols)} columns ({', '.join(cols[:3])}, ...)", span_of(df, cols))
    span = span_of(df, cols)
    shown = ", ".join(cols[:14]) + (f" ... (+{len(cols) - 14})" if len(cols) > 14 else "")
    return (f"{len(df):,}", shown, span)


SUFFIXES = {".csv", ".parquet", ".json", ".jsonl"}


def data_files() -> list[Path]:
    """The committed data files the dictionary lists: git's, so a file a run left in data/ is not one;
    the folder's own when git cannot answer."""
    try:
        names = _git("ls-files", "data").splitlines()
        found = [ROOT / n for n in names]
    except (OSError, subprocess.CalledProcessError):
        found = [p for p in (ROOT / "data").rglob("*") if p.is_file()]
    return sorted(p for p in found if p.suffix in SUFFIXES and "__pycache__" not in p.parts and p.is_file())


def listed_files(text: str | None = None) -> set[str]:
    """The files docs/DATA_DICTIONARY.md has a row for."""
    text = OUT.read_text() if text is None else text
    return set(re.findall(r"^\| `(data/[^`]+)` \|", text, re.M))


def due_files() -> dict[str, str]:
    """{path: writer note} for each file a job will write later than its code is merged: each shadow book's ledger, listed before the
    freeze first writes it (S309, U08-01), and the company tables of the weekly Screener job (S359).

    The freeze commits a shadow's ledger (`git add data/track_record*.json`) the night it first closes the shadow's
    first month. Until the dictionary had a row for it, every CI run was red from that night: the five December shadows
    in the 1-5 Jan 2027 freeze, mid25 and long20 in February's (precedent: 6 Dec, #815)."""
    from src.engine.track_record import SHADOWS

    out = {}
    for shadow in SHADOWS.values():
        rel = Path(shadow.ledger_path).resolve().relative_to(ROOT).as_posix()
        out[rel] = (f"monthly_track_record, first in the freeze of {(shadow.inception + 1).strftime('%b %Y')} "
                    f"(its first month, {shadow.inception.strftime('%b %Y')})")
    for name in ("screener_companies.csv", "screener_companies_read.json"):
        out[f"data/reference/{name}"] = "screener_earnings, first in the run after S359 is merged; every company from 9 Jan 2027"
    # the nightly files of the new pages (S389): each is written the first time its job runs after the merge
    for name, job in (("results_days.csv", "results_calendar"), ("closes_beside.csv", "nse_long_prices"), ("highest_close.json", "nse_long_prices"),
                      ("index_funds.json", "nse_long_prices"), ("rule_on_past_prices.json", "backtest_reference"), ("strong_by_size.csv", "momentum_health")):
        out[f"data/{name}"] = f"{job}, first in its run after S389 is merged"
    out["data/reference/nse/total_market_notices.json"] = "nse_reference_sync and daily_sync, first in their run after S330 is merged"
    # the Nifty 500's ledger: a person starts its first write (S446), and the job commits it with [skip ci]
    out["data/track_record_500.json"] = "monthly_track_record, first in the run a person starts with 2026 in its box, January 2027 (S446)"
    return out


def due_rows(have: set[str]) -> list[str]:
    """The dictionary's rows for the ledgers `due_files` names that are not committed yet."""
    return [f"| `{rel}` | not yet written |  |  | {note} |" for rel, note in sorted(due_files().items())
            if rel not in have]


def main() -> None:
    table = writers()
    if not history_covers_window():
        print("warning: this clone's history stops inside the last 60 days, so files staged with all of "
              "data/ get the workflow answer; deepen it first (git fetch --shallow-since=<a date 70 days back>)")
    files = data_files()
    lines = [
        "# Data dictionary (S163, generated by `scripts/data_dictionary.py`)",
        "",
        "Each committed data file: rows, columns, the first date column's range, and the workflow whose",
        "`git add` writes it. Where that workflow stages all of `data/`, the writer is read from git instead:",
        "the jobs that committed the file in the last 60 days (by their commit subject), \"pull requests",
        "only\" for a file kept by hand, or \"not changed in 60 days\". Run the script again after a data",
        "change, from a clone with that history; do not edit by hand. What each dataset means, its R2 copy and its readers are in",
        "`docs/DATA_CATALOGUE.md`. Units are not inferred.",
        "",
        "| File | Rows | Columns | Dates | Written by |",
        "|---|---|---|---|---|",
    ]
    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        rows, cols, span = describe(p)
        lines.append(f"| `{rel}` | {rows} | {cols.replace('|', '/')} | {span} | {writer_of(rel, table)} |")
    lines += due_rows({p.relative_to(ROOT).as_posix() for p in files})
    OUT.write_text("\n".join(lines) + "\n")
    print(f"{OUT.relative_to(ROOT)}: {len(files)} files")


if __name__ == "__main__":
    main()
