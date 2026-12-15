"""The glossary audit takes a company's name out before its "industry" rule runs (S278 rehearsal 1, 15 Dec 2026).

On the 31 Dec data, Nano's January book holds MANAKCOAT, "Manaksia Coated Metals & Industries", and the audit
flagged it as "industry" used for NSE's groups: Full Validation runs the audit on portfolio?sys=nano, so every pull
request and main would have failed from the night the January book is bought. The allowance read one capitalised
word before "Industries", so "Metals & Industries" and "Sugar and Industries" slipped past it.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")
needs_node = pytest.mark.skipif(NODE is None, reason="node is not installed")


def _audit(tmp_path: Path, text: str) -> subprocess.CompletedProcess:
    page = tmp_path / "page.txt"
    page.write_text(text, encoding="utf-8")
    return subprocess.run([NODE, str(ROOT / "scripts" / "glossary_audit.mjs"), "--files", str(page)],
                          capture_output=True, text=True, cwd=ROOT, timeout=60)


@needs_node
@pytest.mark.parametrize("name", [
    "MANAKCOAT\tManaksia Coated Metals & Industries\t₹1,00,000",      # the Nano Portfolio's holdings line, 31 Dec
    "JK Tyre & Industries Ltd",                                         # in NSE's index lists
    "Dalmia Bharat Sugar and Industries Ltd",
    "MANAKSIA COATED METALS & INDUSTRIES LTD",                          # as NSE's lists write it
    "SUTLEJ TEXTILES AND INDUSTRIES LIMITED",
    "Reliance Industries",                                              # the allowance as it was
])
def test_a_company_name_with_industries_is_not_a_finding(tmp_path, name):
    out = _audit(tmp_path, name + "\n")
    assert out.returncode == 0, out.stdout
    assert ": clean" in out.stdout


@needs_node
@pytest.mark.parametrize("line", ["The book holds three industry groups.", "Spread across industries and sizes."])
def test_industry_for_a_group_of_stocks_is_still_found(tmp_path, line):
    out = _audit(tmp_path, line + "\n")
    assert out.returncode == 1
    assert '"industry" for NSE\'s groups' in out.stdout
