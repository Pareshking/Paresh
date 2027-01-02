"""Every "max drawdown" on the site is the same arithmetic.

It was written out seven times -- the backtester's stats, the record's summary_stats, book_risk's panel,
the Portfolio page's record figure and its daily figure, and three research
scripts -- always as `curve / curve.cummax() - 1`. src/engine/metrics.py now
holds it once. These tests pin the formula and check that no module takes a
running peak (`.cummax`, numpy's `maximum.accumulate`) outside it, except the
uses listed in RUNNING_PEAKS_ALLOWED, each with its reason, so another copy
with a different peak basis cannot creep in unnoticed. The Screener's Max DD
1M-12M in momentum.py was the last copy; it calls the helper since 4 Dec 2026
(S264 C05-006, owner-approved: 52,479 figures compared, the largest change
7.63e-6 points).

They do NOT claim those figures are equal: the record's is struck on
month-end values and Portfolio's "Max drawdown, daily" on daily closes, which
is why the same book reads -9.9% and -13.5%. The basis belongs to the caller;
only the formula is shared.
"""
from __future__ import annotations

import ast
import inspect
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.engine import book_risk, metrics, track_record

ROOT = Path(metrics.__file__).resolve().parents[2]


def test_drawdown_is_the_fall_from_the_running_peak():
    eq = pd.Series([100.0, 120.0, 90.0, 150.0, 75.0])
    dd = metrics.drawdown(eq)
    assert dd.tolist() == [0.0, 0.0, -0.25, 0.0, -0.5]
    assert metrics.max_drawdown(eq) == -0.5
    # The peak is this curve's own running maximum: no window, no calendar.
    assert metrics.drawdown(pd.Series([1.0, 2.0, 3.0])).max() == 0.0


def test_nans_keep_their_place_so_a_plotted_line_keeps_its_length():
    eq = pd.Series([100.0, np.nan, 80.0])
    dd = metrics.drawdown(eq)
    assert len(dd) == 3 and pd.isna(dd.iloc[1])
    assert metrics.max_drawdown(eq) == pytest.approx(-0.2)


def test_it_matches_the_expression_the_call_sites_used_to_write():
    rng = np.random.default_rng(11)
    eq = pd.Series(100 * np.exp(np.cumsum(rng.normal(0.0004, 0.02, 900))),
                   index=pd.bdate_range("2020-01-01", periods=900))
    before = eq / eq.cummax() - 1
    pd.testing.assert_series_equal(metrics.drawdown(eq), before)
    assert metrics.max_drawdown(eq) == float(before.min())
    # book_risk reports (now, worst) off the same series.
    assert book_risk._drawdown(eq) == (float(before.iloc[-1]), float(before.min()))


# Every running peak taken outside metrics.py, and why it is not another copy of the
# drawdown (S264 T01-024: the old guard looked only for a `/` before `.cummax()` on one
# line, so momentum.py's two-line Max DD and a research script's `peak = eq.cummax()`
# passed it). Keyed by file, function and the expression the peak is taken of, not by
# line: an edit elsewhere cannot move an entry off the list, and a NEW running peak in
# the same function (of another expression) is still caught. Adding an entry is a
# decision to record with its reason, not a way to make the test pass.
RUNNING_PEAKS_ALLOWED = {
    # Listing state: True from a stock's first real print on, not a price's peak.
    ("src/engine/momentum.py", "compute_ffill_pct", "cleaned.notna().cummax"):
        "listing state: gaps are counted only after a stock's first print",
    ("src/engine/momentum.py", "too_new_to_rank", "adj_close.notna().cummax"):
        "listing state: rows since the first price (S215)",
    ("src/engine/rule_past.py", "longest_by_weeks", "lead.cummax"):
        "the best lead so far marks where a wait begins and ends; how deep it went is taken from that lead (S389)",
    ("src/engine/rule_past.py", "recovered", "index.cummax"):
        "the days that share one high of the index, to find the day it was passed (S389)",
    ("src/engine/reconcile.py", "reconcile", "ss_adj.reindex(index).notna().cummax"):
        "listing state: the sessions after SS's first close",
    ("src/newlook/lib/sector_counts.py", "Moves.__init__", "np.maximum.accumulate"):
        "listing state: the row of each share's last close so far, not a price's peak (S388)",
    ("src/loaders/result_parts.py", "latest", "sure.groupby(whose).cummax"):
        "filing state: whether a filing of the quarter with the quarter's own column came before this one, not a price's peak (S424)",
    ("src/engine/early_history.py", "_silent", "np.maximum.accumulate"):
        "listing state: the row of each share's last trade before 2010 (S334)",
    ("src/engine/early_history.py", "period_rules", "np.maximum.accumulate"):
        "listing state: the day each share's last long silence ended (S334)",
    # A peak used for something other than the depth below it.
    ("scripts/research/exit_diagnostics.py", "main", "np.maximum.accumulate"):
        "research (S243 D3): a holding's fall from its high since the fill, the trailing-stop trigger studied",
    ("scripts/research/exit_rules.py", "replay", "np.maximum.accumulate"):
        "research: a trailing stop's reference, the high since the fill",
    ("scripts/research/monte_carlo_rules.py", "simulate", "np.maximum.accumulate"):
        "research (S337): a trailing stop's reference, the high since the fill",
    # The same depth, for 10,000 shuffled histories at once: a table of LOG returns, which the helper
    # (one curve of values) does not take.
    ("scripts/research/monte_carlo_report.py", "deepest", "np.maximum.accumulate"):
        "research (S337): deepest fall of each shuffled history, in log returns",
    ("scripts/research/stress_test.py", "paths", "np.maximum.accumulate"):
        "research (S336): deepest fall of each shuffled history, in log returns",
}

# Where code that could take a running peak lives (tests excluded: they may write one out).
CODE = ("app.py", "src", "scripts", "research", "nse_index_rebuild", "r2")


def _is_running_peak(call: ast.Call) -> bool:
    f = call.func
    if isinstance(f, ast.Attribute) and f.attr == "cummax":                      # pandas
        return True
    if (isinstance(f, ast.Attribute) and f.attr == "accumulate"                  # numpy
            and isinstance(f.value, ast.Attribute) and f.value.attr == "maximum"):
        return True
    # .transform("cummax"), .agg("cummax"), getattr(x, "cummax")
    return any(isinstance(a, ast.Constant) and a.value == "cummax" for a in call.args)


def _running_peaks(path: Path, rel: str) -> list[tuple[str, str, str, int]]:
    """(file, function, expression, line) of every running peak a file takes.

    Read from the syntax tree, so a peak taken on one line and divided on the next
    (momentum.py's Max DD) is found as surely as `curve / curve.cummax()`."""
    out: list[tuple[str, str, str, int]] = []

    def visit(node: ast.AST, scope: list[str]) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                visit(child, scope + [child.name])
                continue
            if isinstance(child, ast.Call) and _is_running_peak(child):
                out.append((rel, ".".join(scope) or "<module>", ast.unparse(child.func), child.lineno))
            visit(child, scope)

    visit(ast.parse(path.read_text(encoding="utf-8")), [])
    return out


def _code_files() -> list[Path]:
    files: list[Path] = []
    for name in CODE:
        p = ROOT / name
        files += [p] if p.is_file() else sorted(p.rglob("*.py"))
    helper = Path(metrics.__file__).resolve()
    return [p for p in files if p.resolve() != helper]


def test_no_module_takes_a_running_peak_except_the_listed_ones():
    found = [peak for p in _code_files() for peak in _running_peaks(p, p.relative_to(ROOT).as_posix())]
    unlisted = [f"{f}:{line} in {fn}: {expr}(...)" for f, fn, expr, line in found
                if (f, fn, expr) not in RUNNING_PEAKS_ALLOWED]
    assert unlisted == [], ("a running peak outside src/engine/metrics.py: call metrics.drawdown, "
                            "or list it with its reason\n" + "\n".join(unlisted))
    stale = sorted(set(RUNNING_PEAKS_ALLOWED) - {(f, fn, expr) for f, fn, expr, _ in found})
    assert stale == [], f"listed but no longer in the code, remove: {stale}"


@pytest.mark.parametrize("planted", [
    # momentum.py's form: the peak on one line, the division on the next
    "def dd(close):\n    roll_max = close.cummax()\n    return ((close - roll_max) / roll_max).min() * 100\n",
    # the research form
    "def dd(eq):\n    peak = eq.cummax()\n    return eq / peak - 1\n",
    "import numpy as np\ndef dd(px):\n    return px / np.maximum.accumulate(px, axis=0) - 1\n",
    "def dd(df):\n    return df / df.groupby('s').transform('cummax') - 1\n",
    "def dd(eq):\n    return eq / eq.cummax(skipna=True) - 1\n",
])
def test_the_guard_finds_a_copy_however_it_is_written(tmp_path, planted):
    path = tmp_path / "planted.py"
    path.write_text(planted, encoding="utf-8")
    assert [fn for _f, fn, _e, _l in _running_peaks(path, "planted.py")] == ["dd"]


def test_the_screeners_max_dd_is_the_helpers_drawdown_on_the_same_window():
    """momentum.py's Max DD is metrics.drawdown on the window's closes, in percent: the fall from the
    window's own running peak. Equal to 1e-9 points, so a change of peak basis or window there fails here."""
    from src.core.config import MOMENTUM_WINDOWS
    from src.engine.calendar_momentum import calendar_start_positions, latest_as_of_date
    from src.engine.momentum import MomentumEngine

    n, cols = 400, 6
    idx = pd.bdate_range(end="2026-11-30", periods=n)
    rng = np.random.default_rng(5)
    px = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, 0.015, (n, cols)), axis=0)),
                      index=idx, columns=[f"S{i}" for i in range(cols)])
    info = pd.DataFrame({"Symbol": list(px.columns), "Industry": ["IT", "Bank"] * (cols // 2),
                         "Indices": ["NIFTY"] * cols})
    calc = MomentumEngine(px, high_df=px * 1.01, low_df=px * 0.99, close_df=px,
                          volume_df=pd.DataFrame(1e5, index=idx, columns=px.columns))
    rank = calc.get_rankings(info, pd.Series(1e4, index=px.columns),
                             close_prices_df=px).set_index("Symbol")
    as_of = latest_as_of_date(idx)
    for months in MOMENTUM_WINDOWS:
        start = int(calendar_start_positions(idx, months, latest_as_of=as_of)[-1])
        want = px.iloc[start:].apply(metrics.max_drawdown) * 100
        got = rank[f"Max DD {months}M"].reindex(want.index)
        assert got.notna().all(), months
        np.testing.assert_allclose(got.to_numpy(float), want.to_numpy(float), rtol=0, atol=1e-9)


def test_the_engine_calls_the_helper():
    from src.engine.momentum import MomentumEngine
    for func in (track_record.summary_stats, book_risk._drawdown, MomentumEngine._precompute_signals):
        # `drawdown(...)` or `metrics.drawdown(...)`
        names = {n.func.id if isinstance(n.func, ast.Name) else n.func.attr
                 for n in ast.walk(ast.parse(inspect.getsource(func).lstrip()))
                 if isinstance(n, ast.Call) and isinstance(n.func, (ast.Name, ast.Attribute))}
        assert names & {"drawdown", "max_drawdown"}, func.__name__
