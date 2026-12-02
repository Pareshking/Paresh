"""S264 C05-033 / T03-022 / X00-002: one year of sessions and one crore, imported, never retyped.

The site annualises every volatility, Sharpe, Sortino and tracking error with 252 sessions
(owner, 24 Nov 2026, S211; #759). Before S264 the number was typed in nine places, so a
change to it would have reached some figures and not others. The 52-week window in
breadth.py is a lookback, not an annualiser, and is left alone.
"""
from __future__ import annotations

import re
import tokenize
from pathlib import Path

from src.core import config
from src.engine import portfolio_report as pr

ROOT = Path(__file__).resolve().parents[1]
ANNUALISER = re.compile(r"sqrt\(\s*252\s*\)|\*\s*252\b|/\s*252(?:\.0)?\b|\*\*\s*\(\s*1\s*/\s*252\s*\)")
CRORE_LITERAL = re.compile(r"(?<![\w.])1e7(?![\w.])")


def _code_lines(path: Path):
    """Each line's code with strings and comments taken out, so a docstring that explains √252 is not a hit."""
    lines: dict[int, list[str]] = {}
    with tokenize.open(path) as fh:
        for tok in tokenize.generate_tokens(fh.readline):
            if tok.type not in (tokenize.STRING, tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE,
                                tokenize.INDENT, tokenize.DEDENT) and tok.type != getattr(tokenize, "FSTRING_MIDDLE", -1):
                lines.setdefault(tok.start[0], []).append(tok.string)
    for n, toks in sorted(lines.items()):
        yield n, " ".join(toks)


def test_one_constant():
    assert config.SESSIONS_PER_YEAR == 252
    assert pr.YEAR is config.SESSIONS_PER_YEAR


def test_no_annualiser_typed_in_src():
    found = [f"{p.relative_to(ROOT)}:{n}" for p in sorted((ROOT / "src").rglob("*.py"))
             if p.name != "breadth.py"
             for n, code in _code_lines(p) if ANNUALISER.search(code)]
    assert found == []


def test_no_crore_typed_in_ui():
    found = [f"{p.relative_to(ROOT)}:{n}" for p in sorted((ROOT / "src/ui").rglob("*.py"))
             for n, code in _code_lines(p) if CRORE_LITERAL.search(code)]
    assert found == []


def test_tracking_line_names_the_constant(monkeypatch):
    from src.ui.views import portfolio_page as pp
    monkeypatch.setattr(pr, "YEAR", 250)
    assert pp.tracking_line(15.8).endswith("(tracking error ÷ √250).")


def test_actions_cushion_rounds_half_up():
    """Actions' cushion cells round as the exit watch's sentence does: 1.25% reads 1.3%, not 1.2%."""
    from src.ui import formats as fm
    assert f"{0.0125 * 100:.1f}" == "1.2"          # the old cell
    assert fm.fixed(0.0125 * 100, 1) == "1.3"      # the cell now, and ew._rooms
    src = (ROOT / "src/ui/views/actions_page.py").read_text(encoding="utf-8")
    assert "ema * 100:.1f" not in src and "hi * 100:.1f" not in src
