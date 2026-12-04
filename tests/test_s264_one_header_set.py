"""S264 X00-001: every fetcher sends one browser identity, from src/core/http_headers.py.

Owner, 2 Dec 2026: "We must use all the tricks including disguise, User Agents etc". Before, 27 places
typed their own User-Agent (Chrome 120, 124, 130, 140, a bare "Mozilla/5.0", "umiya-*" names). Each source
was probed on 2 Dec with its old headers and the shared set: the same status and the same bytes.
"""
import re
import subprocess
import sys
from pathlib import Path

import pytest

from src.core import config, http_headers as hh

ROOT = Path(__file__).resolve().parents[1]
# Kept apart on purpose: SS, whose owner agreed our rate, is sent our own name; the two probes of our own site send
# one Chrome 136 identity of their own (_streamlit_nav.QA_USER_AGENT), not our name as http_headers' docstring says.
OWN_NAME = {"src/loaders/ss_prices.py", "scripts/_streamlit_nav.py"}


def _code_files():
    for base in ("src", "scripts", ".github/workflows"):
        for p in (ROOT / base).rglob("*"):
            rel = p.relative_to(ROOT).as_posix()
            if p.suffix in {".py", ".yml", ".sh"} and not rel.startswith("scripts/research/") and "__pycache__" not in rel:
                yield rel, p


def test_no_fetcher_types_its_own_user_agent():
    typed = [rel for rel, p in _code_files()
             if rel != "src/core/http_headers.py" and rel not in OWN_NAME
             and re.search(r"Mozilla/5\.0", p.read_text(encoding="utf-8"))]
    assert typed == []


def test_bse_is_sent_its_bhavcopy_page_as_referer():
    from scripts import bse_bhavcopy
    assert bse_bhavcopy.HEADERS == ["-A", hh.BROWSER_UA, "-e", "https://www.bseindia.com/markets/MarketInfo/BhavCopy.aspx"]


def test_the_families_are_one_browser_with_their_referers():
    assert hh.browser("https://www.nseindia.in/") == hh.NSE
    assert hh.browser("https://www.niftyindices.com/") == hh.NIFTY_INDICES
    assert hh.SCREENER == hh.GENERIC == hh.browser()
    assert config.HTTP_HEADERS == hh.NSE and "br" not in config.HTTP_HEADERS.get("Accept-Encoding", "")


def test_the_fetchers_read_the_shared_set():
    from scripts import (classify_missing, fetch_nse_bhavcopy, nifty1000_notices, nse_classification,
                         nsdl_fpi, sync_nse_reference)
    from src.core import nse_web
    from src.loaders import screener_loader
    assert nse_web.UA == hh.BROWSER_UA
    assert screener_loader.HTTP_HEADERS == hh.SCREENER and nse_classification.UA == hh.SCREENER
    assert fetch_nse_bhavcopy.HEADERS == hh.NSE and sync_nse_reference.UA == hh.NSE
    assert nifty1000_notices.UA == hh.NIFTY_INDICES
    assert classify_missing.UA == hh.GENERIC and nsdl_fpi.UA == hh.GENERIC


@pytest.mark.parametrize("name", ["bse_bhavcopy", "sync_fo_symbols", "check_index_anchor", "nsdl_fpi",
                                  "collect_nse_dii", "collect_nse_total_market", "nse_earnings_review", "build_fonts"])
def test_a_script_started_from_anywhere_finds_the_shared_set(name, tmp_path):
    """The workflows run `python scripts/x.py`, so the repository root is not on the path unless the script puts it there."""
    code = f"import sys; sys.path.insert(0, {str(ROOT / 'scripts')!r}); import {name}"
    r = subprocess.run([sys.executable, "-I", "-c", code], cwd=tmp_path, capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr[-800:]
