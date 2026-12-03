"""The nightly sync records the trading day NSE confirmed, from the market-cap fetch.

The record was added because the sync judged a session before it asked NSE
about it. Market caps were fetched after prices, and the market-cap fetch is
what asks NSE for a bhavcopy, so on every run the newest session was judged on
vendor coverage alone and the confirmation that would have saved it was written
seconds later:

    2026-09-16  20:18:26  Dropping 2 session(s) ... (2026-09-16 at 20%)
                20:18:29  Loaded NSE PR market cap: 2544 stocks for 2026-09-16

That price download, and the drop that judged it, went with Yahoo on
2 Oct 2026 (the note after step 5 of scripts/sync_data.py). The record stays:
src/core/market_time.py reads the weekend days in it as sessions (Muhurat
trading).

What is left to guard, and is pinned here (S264 T04-014: this file had kept
its docstring and lost its tests, so pytest collected nothing from it):

  * the record is written from the facts the market-cap fetch notes, so it
    must come after that fetch. Before it, the facts are empty and nothing is
    recorded, with no error: the step only prints when it has a date.
  * the facts it reads are the ones src/loaders/mcap_loader.py writes, so a
    rename on either side fails here and not as an empty record.

These read the script's source rather than running it: the job needs NSE and
a whole night's state, and the order is the fix. The publish guards this file
once also named moved with the snapshot read-back: the precompute now ranks
price_source.ranking_frames, as the app does, pinned in
tests/test_no_yahoo_price_source.py.
"""

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = "scripts/sync_data.py"
MCAP_LOADER = "src/loaders/mcap_loader.py"


def _source(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def _job(source: str) -> ast.FunctionDef:
    """run_daily_sync, the nightly job's body."""
    tree = ast.parse(source)
    return next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "run_daily_sync")


def _calls(node: ast.AST, name: str) -> list[int]:
    """The line of each call to ``name`` under ``node``, plain or as an attribute."""
    lines = []
    for n in ast.walk(node):
        if isinstance(n, ast.Call):
            f = n.func
            if (f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", None)) == name:
                lines.append(n.lineno)
    return sorted(lines)


def test_the_confirmation_is_recorded_after_the_market_cap_fetch_it_reads():
    job = _job(_source(SCRIPT))
    fetch, record = _calls(job, "fetch_market_caps"), _calls(job, "record_confirmed")
    assert len(fetch) == 1 and len(record) == 1, (fetch, record)
    assert fetch[0] < record[0], (
        f"record_confirmed (line {record[0]}) runs before fetch_market_caps (line {fetch[0]}): "
        "the facts it records are noted by that fetch, so it would record nothing"
    )


def test_it_reads_the_facts_the_market_cap_fetch_writes():
    job = _job(_source(SCRIPT))
    keys = set()
    for n in ast.walk(job):
        if isinstance(n, ast.comprehension) and isinstance(n.iter, ast.Tuple):
            names = [e.value for e in n.iter.elts if isinstance(e, ast.Constant) and isinstance(e.value, str)]
            if names and all(k.startswith("mcap_pr_") for k in names):
                keys |= set(names)
    assert keys, "the sync no longer reads any mcap_pr_* fact for the trading-day record"
    noted = set(re.findall(r"\bnote\(\s*[\"'](\w+)[\"']", _source(MCAP_LOADER)))
    assert keys <= noted, f"the sync reads {sorted(keys - noted)}, which {MCAP_LOADER} never notes"
