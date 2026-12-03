"""S264 round 14 (group 4): the modules that re-typed the date rule now use formats.date.

C06-009 (components), C06-020 (missing_words), C08-033 (config_view). A glibc-only "%-d" strftime is
one more copy of the rule and misprints off glibc; formats.date is the one form ("20 Nov 2026", "20 Nov").
"""
from __future__ import annotations

import ast
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from src.ui import formats as fmt
from src.ui import missing_words as mw

ROOT = Path(__file__).resolve().parents[1]

ONE_RULE = ("src/ui/components.py", "src/ui/missing_words.py", "src/ui/views/config_view.py")


def _date_formats(path: Path) -> list[str]:
    """Every strftime pattern and f-string format spec in the file that writes a day number."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    hits = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and ("%-d" in node.value or "%d %b" in node.value):
            hits.append(f"{node.lineno}: {node.value!r}")
    return hits


@pytest.mark.parametrize("rel", ONE_RULE)
def test_no_module_retypes_the_day_format(rel):
    hits = _date_formats(ROOT / rel)
    if rel == "src/ui/views/config_view.py":
        # The sync file's stored text is PARSED with "%d %b %Y, %H:%M" (strptime), never printed with it.
        hits = [h for h in hits if "'%d %b %Y, %H:%M'" not in h]
    assert not hits, hits


def test_missing_words_dates_read_as_formats_date():
    d = pd.Timestamp("2026-01-28")
    assert mw.since(d) == "since 28 Jan 2026" == fmt.since(d, capital=False)
    assert mw.index_too_new(d) == f"the index is too new (since {fmt.date(d)})"
    assert mw.stock_too_new(d, 40) == f"the stock is too new (listed {fmt.date(d)}, 40 sessions)"
    assert mw.book_just_bought(d).endswith(f"({fmt.date(d)}); its first move is the next session's")
    assert mw.not_published("NSE", d) == f"not published yet (NSE ends {fmt.date(d, short=True)})"
    assert mw.not_in_yet("Nifty 50", d, d + pd.Timedelta(days=1)) == (
        "Nifty 50 to 28 Jan: NSE’s closes for 29 Jan are not in yet")
    assert mw.no_events("it", d) == "No board meeting or ex-date is announced for it before the 28 Jan fill."


def test_a_missing_launch_date_reads_a_dash_not_an_error():
    # The old _day ran pd.Timestamp(NaT).strftime, which raises ValueError.
    assert mw.since(pd.NaT) == f"since {fmt.DASH}"


def test_formats_since_keeps_its_capital_by_default():
    assert fmt.since(date(2026, 1, 1)) == "Since 1 Jan 2026"


def test_configuration_log_dates_and_moves_use_the_shared_helpers():
    from src.ui.views import config_view as cv

    assert cv._day("2026-10-01") == "1 Oct 2026" == fmt.date("2026-10-01")
    assert cv._day(None) == fmt.DASH and cv._day("not a date") == fmt.DASH
    src = (ROOT / "src/ui/views/config_view.py").read_text(encoding="utf-8")
    assert "_move * 100" not in src and '"Move": _fmt.pct(_move)' in src


def test_the_stale_prices_line_uses_the_short_date(monkeypatch):
    from src.ui import components

    item = {"label": "Prices", "stale": True, "date": date(2026, 12, 1), "due": date(2026, 12, 2)}
    monkeypatch.setattr(components, "data_freshness", lambda: [item])
    line = components.stale_prices_notice()
    assert line.startswith("Prices stop at 1 Dec; 2 Dec's closes were due by 3 Dec, ")
