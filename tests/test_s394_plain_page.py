"""One new page as a folder of plain files (scripts/research/plain_page.py, S394)."""
from __future__ import annotations

import gzip
import importlib.util
import json
import os
import re
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DATA = {"as_of": "2026-12-31", "data": {"say": "₹1 </script>", "none": None}}


@pytest.fixture(scope="module")
def script():
    spec = importlib.util.spec_from_file_location("plain_page", ROOT / "scripts" / "research" / "plain_page.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_every_file_the_page_names_is_in_the_folder(script, tmp_path):
    script.build("market", tmp_path, DATA)
    index = (tmp_path / "index.html").read_text(encoding="utf-8")
    named = set(re.findall(r'"(?:\./)?((?:files|fonts|figures)/[^"]+)"', index))
    assert len(named) == 11 and all((tmp_path / n).is_file() for n in named)
    css = next((tmp_path / "files").glob("theme.*.css"))
    fonts = re.findall(r"url\((\.\./fonts/[^)]+)\)", css.read_text(encoding="utf-8"))
    assert fonts and all((css.parent / f).resolve().is_file() for f in fonts)


def test_the_figures_are_what_the_server_sends(script, tmp_path, monkeypatch):
    from src.newlook import frame, pages
    sent = []
    monkeypatch.setattr(frame, "_send", lambda kind, data: sent.append(data))
    monkeypatch.setattr(frame.st, "query_params", {})
    frame.mount("market", DATA)
    script.build("market", tmp_path, DATA)
    body = next((tmp_path / "figures").glob("market.*.bin")).read_bytes()
    assert body == sent[0]
    assert json.loads(gzip.decompress(body.split(b"\n", 1)[1])) == DATA
    assert pages.built()["market"].title == json.loads((ROOT / "static/newlook/pages/market/page.json").read_text(encoding="utf-8"))["title"]


def test_the_files_of_yesterday_stay_and_those_of_last_week_go(script, tmp_path):
    script.build("market", tmp_path, DATA)
    old = next((tmp_path / "figures").glob("*.bin"))
    script.build("market", tmp_path, {**DATA, "as_of": "2027-01-01"})
    assert old.is_file() and len(list((tmp_path / "figures").glob("*.bin"))) == 2
    os.utime(old, (time.time() - script.KEEP_S - 60,) * 2)
    script.build("market", tmp_path, {**DATA, "as_of": "2027-01-01"})
    assert not old.exists() and len(list((tmp_path / "figures").glob("*.bin"))) == 1


def test_a_page_that_asks_the_address_is_refused(script, tmp_path):
    with pytest.raises(SystemExit, match="stock"):
        script.build("stock", tmp_path, DATA)
    assert not (tmp_path / "index.html").exists()
