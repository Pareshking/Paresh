"""S442: on Portfolio a word that sends the reader elsewhere can be pressed, and every link to a part of the page has that part."""
from __future__ import annotations

import re

from src.newlook import pages

PAGE = (pages.STATIC / "pages/portfolio/page.js").read_text(encoding="utf-8")
HTML = (pages.STATIC / "pages/portfolio/page.html").read_text(encoding="utf-8")


def test_every_link_to_a_part_of_the_page_has_its_part():
    parts = set(re.findall(r'id="([a-z][\w-]*)"', PAGE + HTML)) | set(re.findall(r"ask\('(\w+)'", PAGE))
    asked = set(re.findall(r'<a [^>]*href="#([a-z][\w-]*)"', PAGE + HTML))
    assert {"hold", "months", "quarters", "falls", "years"} <= asked and not asked - parts, asked - parts


def test_no_words_send_the_reader_elsewhere_without_a_link():
    for gone in ("see Record", "The buttons above lead", "under Figures", "the falls below", "the line above.'", "stands in the table of months", "calendar years above", "as on the Dashboard. A"):
        assert gone not in PAGE, gone
    assert 'href="./#list"' in PAGE and "closest('.asfigs')" in PAGE and "the ranking on the Dashboard</a>" in PAGE
