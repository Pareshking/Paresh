"""The redesign process runs in order (user, 29 Dec 2026: "strictly follow as you mentioned in correct sequence").

docs/PAGE_MOVES.md holds, per page, the date each of the eight steps finished. A date after an empty step is a skipped step.
"""
from pathlib import Path

PAGE_MOVES = Path(__file__).resolve().parents[1] / "docs" / "PAGE_MOVES.md"
STEPS = [str(n) for n in range(1, 9)]


def _progress(text: str) -> dict[str, list[str]]:
    rows = [[c.strip() for c in line.strip().strip("|").split("|")] for line in text.splitlines() if line.startswith("|")]
    start = next(i for i, r in enumerate(rows) if r == ["Page", *STEPS])
    out: dict[str, list[str]] = {}
    for row in rows[start + 2:]:
        if len(row) != 9:
            break
        out[row[0]] = row[1:]
    return out


def _skipped(steps: list[str]) -> bool:
    done = [bool(s) for s in steps]
    return done != sorted(done, reverse=True)


def test_no_page_skips_a_step():
    pages = _progress(PAGE_MOVES.read_text(encoding="utf-8"))
    assert {"Dashboard", "Market", "Portfolio", "Actions"} <= pages.keys()
    assert [p for p, steps in pages.items() if _skipped(steps)] == []


def test_a_skipped_step_is_seen():
    assert _skipped(["28 Dec", "", "29 Dec", "", "", "", "", ""])
    assert not _skipped(["28 Dec", "28 Dec", "", "", "", "", "", ""])


# User, 30 Dec 2026: "let's always stick to process". The six checks the Dashboard had and a shorter drill left out (S371).
LEFT = {"Screener", "Watchlist", "Data", "Guide", "Backtest"}


def _checks(text: str) -> dict[str, list[str]]:
    rows = [[c.strip() for c in line.strip().strip("|").split("|")] for line in text.splitlines() if line.startswith("|")]
    start = next(i for i, r in enumerate(rows) if r[:2] == ["Page", "Every state read"])
    out: dict[str, list[str]] = {}
    for row in rows[start + 2:]:
        if len(row) != 7:
            break
        out[row[0]] = row[1:]
    return out


def _short_cuts(pages: dict[str, list[str]], checks: dict[str, list[str]]) -> list[str]:
    """Pages called final (one of the five left) or built (any but the Dashboard) with one of the six checks open."""
    return [p for p, steps in pages.items() if p != "Dashboard" and not all(checks.get(p, [""]))
            and (steps[7] or (p in LEFT and steps[6]))]


def test_no_page_is_final_or_built_with_a_check_missing():
    text = PAGE_MOVES.read_text(encoding="utf-8")
    checks = _checks(text)
    assert LEFT | {"Market", "Portfolio", "Actions", "Indices", "Sectors", "Stock page"} == checks.keys()
    assert _short_cuts(_progress(text), checks) == []


def test_a_short_cut_is_seen():
    d = "30 Dec"
    assert _short_cuts({"Screener": [d] * 7 + [""]}, {"Screener": [d] * 5 + [""]}) == ["Screener"]
    assert _short_cuts({"Market": [d] * 8}, {"Market": [""] * 6}) == ["Market"]
    assert _short_cuts({"Market": [d] * 7 + [""]}, {"Market": [""] * 6}) == []
    assert _short_cuts({"Screener": [d] * 8}, {"Screener": [d] * 6}) == []


def test_the_index_beside_a_figure_is_named():
    """The rule the owner gave on 20, 21, 28 November and 30 December, which the new pages' designers were first not told."""
    text = PAGE_MOVES.read_text(encoding="utf-8")
    part = text.split("## Which index stands beside a figure")[1].split("\n## ")[0]
    assert '| "The market" on every page, and a single share against it | Nifty Total Market |' in part
    assert "| A result of the Total Market list | Nifty Total Market |" in part
