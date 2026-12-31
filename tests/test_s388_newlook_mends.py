"""Faults the site's checks found in the new pages (S388), held so that they do not come back."""
import re
from pathlib import Path

PAGES = Path(__file__).resolve().parents[1] / "static" / "newlook" / "pages"


def _js(page: str) -> str:
    return (PAGES / page / "page.js").read_text(encoding="utf-8")


def test_data_sets_a_share_name_as_text_without_escaping_it_first():
    # "Triveni Engineering &amp; Industries": a name escaped for markup, then set as text.
    js = _js("data")
    assert not re.search(r"h:(nm|nq)\((?!M\[)", js), "a reading's head is set as text: use tx()"
    assert "rows:HI.map(i=>[tx(" in js and "rows:R1.map(r=>[tx(" in js


def test_every_link_to_a_part_of_another_new_page_finds_the_part():
    built = {p.name: (p / "page.html").read_text(encoding="utf-8") + _js(p.name) for p in PAGES.iterdir() if p.is_dir()}
    missing = []
    for name, text in built.items():
        for page, part in re.findall(r"""href=\\?["']([a-z]+)(?:\?[^"'#`]*)?#([A-Za-z][\w-]*)\\?["']""", text):
            if page in built and not re.search(rf"""(?<![\w-])id=\\?["']?{part}(?![\w-])|\.id\s*=\s*["']{part}["']|id:\s*["']{part}["']|\b(?:ask|fig)\(\s*["']{part}["']""", built[page]):
                missing.append(f"{name}: {page}#{part}")
    assert not missing, sorted(set(missing))
