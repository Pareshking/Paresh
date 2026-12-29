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
