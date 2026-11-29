"""S236 F10: the distance from the year's highest close has one name, "From 52W high" (GLOSSARY 14)."""
from pathlib import Path


def test_no_page_calls_it_the_12m_high():
    src = Path(__file__).resolve().parents[1] / "src"
    hits = [str(p) for p in src.rglob("*.py") if "12M high" in p.read_text(encoding="utf-8")]
    assert not hits, hits
