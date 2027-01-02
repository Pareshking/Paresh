"""New pages as plain web files (S394, scripts/plain_pages.py): what lies in the folder, and that it always shows the last good day. What a reader does with them
is tried in a browser by docs/archive/S458_LEFT/tools/plain_check.js."""
from __future__ import annotations

import gzip
import importlib.util
import json
import re
from pathlib import Path

import pytest

from src.newlook import frame, pages
from src.newlook.lib import kept, night

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("plain_pages", ROOT / "scripts" / "plain_pages.py")
script = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(script)
ADDRESS = re.compile(r'(?:href|from) ?["\']?(?:\./)?((?:app|figures)/[^"\'<> ]+)')


@pytest.fixture
def evening(tmp_path, monkeypatch):
    """A night's file of one day, as scripts/newlook_night.py leaves it."""
    monkeypatch.setattr(kept, "code", lambda: "ours")
    monkeypatch.setattr(night, "_folder", lambda: tmp_path / "nights")

    def made(day: str, names=("market",), code: str = "ours", parts: dict | None = None) -> dict:
        about = {n: {"key": "tonight", "code": code, "as_of": day, "made": {"names-1": ["0.bin"]}} for n in names}
        files = [(f"{n}.json", json.dumps({"as_of": day, "say": f"<b>{n}</b>"}).encode()) for n in names] + [("made/names-1/0.bin", b"names")]
        (tmp_path / "one.zip").unlink(missing_ok=True)
        night.write(tmp_path / "one.zip", about, files)
        return night._opened(night.put_in_place("pages", tmp_path / "one.zip"))
    return made


def read(out: Path, at: str) -> dict:
    return json.loads(gzip.decompress((out / at).read_bytes()))


def told(out: Path, file: str = "index.html") -> dict:
    return json.loads(re.search(r'id="plain">(.*?)</script>', (out / file).read_text(encoding="utf-8"))[1])


def whole(out: Path) -> dict[str, bytes]:
    return {p.relative_to(out).as_posix(): p.read_bytes() for p in out.rglob("*") if p.is_file()}


def test_everything_a_page_names_lies_in_the_folder(tmp_path, evening):
    script.build(tmp_path / "out", ["market", "guide"], evening("2027-01-01", ("market", "guide")))
    out = tmp_path / "out"
    assert (out / "index.html").read_bytes() == (out / "market.html").read_bytes()
    for file, name in (("market.html", "market"), ("guide.html", "guide")):
        page = (out / file).read_text(encoding="utf-8")
        d = told(out, file)["set"]
        named = {*ADDRESS.findall(page), *d["theme"]["letters"], d["theme"]["css"], d["theme"]["js"], *(u for p in d["pages"].values() for u in p["files"].values())}
        assert d["page"] == name and any("frame.js?v=" in u for u in named) and len(named) > 12
        assert [u for u in named if not (out / u.partition("?")[0]).is_file()] == []
        assert not any(".html" in u for u in named), "a host may send it on to an address without .html"
    assert (out / "app/static/newlook/made/names-1/0.bin").read_bytes() == b"names"


def test_the_pages_files_and_figures_are_the_sites(tmp_path, evening):
    script.build(tmp_path, ["market"], evening("2027-01-01"))
    for kind, to in (("html", "txt"), ("css", "css"), ("js", "js")):
        assert (tmp_path / f"app/static/newlook/pages/market/page.{to}").read_bytes() == (pages.STATIC / f"pages/market/page.{kind}").read_bytes()
    assert read(tmp_path, told(tmp_path)["figures"]["market"][0]["at"]) == {"as_of": "2027-01-01", "say": "<b>market</b>"}


def test_the_frame_is_told_what_the_app_tells_it(tmp_path, evening, monkeypatch):
    sent = {}
    monkeypatch.setattr(frame, "_send", lambda kind, data: sent.setdefault(kind, data))
    monkeypatch.setattr(frame.st, "session_state", {})              # another test may have left the note that one of today's pages was open
    monkeypatch.setattr(pages, "asked", lambda: "market")
    monkeypatch.setattr(pages, "lost", lambda: None)
    monkeypatch.setattr(frame, "asks_earlier", lambda: False)
    monkeypatch.setattr(frame.Look, "early", lambda self: None)
    monkeypatch.setattr(frame.route, "go", lambda look: look)
    for name in ("served", "waits", "begin"):
        monkeypatch.setattr(frame.ahead, name, lambda *a: None)
    monkeypatch.setattr(frame.systems, "state", lambda: None)
    frame.begin()
    script.build(tmp_path, ["market"], evening("2027-01-01"))
    app, here = sent["frame"], told(tmp_path)["set"]
    assert set(app) == set(here)
    assert {k: v for k, v in json.loads(json.dumps(app)).items() if k != "pages"} == {k: v for k, v in here.items() if k != "pages"}
    assert set(app["pages"]["market"]) <= set(here["pages"]["market"])


def test_the_last_good_day_stays(tmp_path, evening):
    out = tmp_path / "out"
    days = lambda: [h["as_of"] for h in told(out)["figures"]["market"]]  # noqa: E731
    script.build(out, ["market"], evening("2026-12-30"))
    script.build(out, ["market"], evening("2026-12-31"))
    first = script.build(out, ["market"], evening("2027-01-01"))
    assert days() == ["2027-01-01", "2026-12-31"] and len(list((out / "figures").iterdir())) == 2      # two days, no more
    before, torn = whole(out), evening("2027-01-02")
    torn["list"]["files"]["market.json"][1] = "another"
    for none in (None, evening("2026-12-31"), evening("2027-01-02", ("guide",)), evening("2027-01-02", code="older code"), torn):
        assert script.build(out, ["market"], none) == first and whole(out) == before


def test_without_any_figures_nothing_is_touched(tmp_path, evening, monkeypatch):
    out = tmp_path / "out"
    assert script.build(out, ["market"], None) is None and whole(out) == {}
    script.build(out, ["market"], evening("2027-01-01"))
    before = whole(out)
    monkeypatch.setattr(kept, "code", lambda: "new code")           # figures of the code before would meet a page they do not know
    assert script.build(out, ["market"], None) is None and whole(out) == before


def test_addresses_of_other_pages_are_the_live_sites(tmp_path, evening):
    script.build(tmp_path, ["guide", "dashboard"], evening("2027-01-01", ("guide", "dashboard")), "https://live.example/")
    moves = dict(line.split()[:2] for line in (tmp_path / "_redirects").read_text().splitlines())
    assert moves["/screener"] == "https://live.example/screener" and moves["/stock"] == "https://live.example/stock"
    assert moves["/home"] == "/" and not {"/guide", "/dashboard", "/"} & set(moves)
    assert told(tmp_path)["set"]["page"] == "dashboard"             # "./" is the Dashboard on every page
