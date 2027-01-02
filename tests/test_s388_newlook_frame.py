"""S388: the frame of the new look. With the switch off nothing of it is imported; the owner alone sees it in between; a
page without figures says so in its own words and never shows a traceback."""
from __future__ import annotations

import ast
import gzip
import json
import logging
import re
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from src.core import new_look
from src.ui import page_kit

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "static" / "newlook"
KEY = "a-key-of-this-test-only"
NODE = shutil.which("node")


@pytest.fixture(autouse=True)
def _clean(monkeypatch):
    monkeypatch.delenv(new_look.NAME, raising=False)
    monkeypatch.setattr(sys, new_look._SAID, None, raising=False)
    monkeypatch.setattr(new_look, "_secret", lambda name: "")


@pytest.fixture
def log():
    """The project's log, which does not pass its lines on to pytest's own."""
    lines: list[str] = []

    class Keep(logging.Handler):
        def emit(self, record):
            lines.append(self.format(record))

    keep, ours, was = Keep(), logging.getLogger("nse_momentum"), logging.root.manager.disable
    ours.addHandler(keep)
    logging.disable(logging.NOTSET)         # a research script another test loads turns INFO off for the whole process
    yield lines
    logging.disable(was)
    ours.removeHandler(keep)


# ── 1. The switch ────────────────────────────────────────────────────────────
@pytest.mark.parametrize("value, where", [
    (None, "off"), ("", "off"), ("off", "off"), ("On", "on"), (" owner ", "owner"), ("1", "off"), ("true", "off"), ("onn", "off")])
def test_the_switch_has_three_positions_and_is_off_when_odd(monkeypatch, value, where):
    if value is not None:
        monkeypatch.setenv(new_look.NAME, value)
    assert new_look.position() == where


def test_the_secret_goes_before_the_environment(monkeypatch):
    monkeypatch.setenv(new_look.NAME, "on")
    monkeypatch.setattr(new_look, "_secret", lambda name: "off" if name == new_look.NAME else "")
    assert new_look.position() == "off"


def test_one_line_in_the_log_says_where_it_stands(monkeypatch, log):
    for _ in range(3):
        assert new_look.begin(lambda: True) is None
    assert [x for x in log if "new look" in x] == ["The new look is off: today's pages for everybody."]


def _imports(path: Path) -> set[str]:
    out: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            out |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            out |= {node.module} | {f"{node.module}.{a.name}" for a in node.names}
    return out


def test_no_page_no_job_and_not_app_py_imports_the_new_look():
    """Read from the files: only src/newlook itself does, and src/core/new_look.py by name, after the switch."""
    own = ROOT / "src" / "newlook"
    files = [ROOT / "app.py", *(p for d in ("src", "r2", "scripts") for p in (ROOT / d).rglob("*.py"))]
    assert len(files) > 100
    for path in files:
        # the nightly job (S393), the monthly one, which lets the Backtest page's own reader read its new file before it is published (S457),
        # and the trial of the pages as plain files, which nothing starts (S394)
        if own in path.parents or path in {ROOT / "scripts" / n for n in ("newlook_night.py", "backtest_page_month.py", "plain_pages.py")}:
            continue
        assert not {n for n in _imports(path) if n.startswith("src.newlook")}, path
        if "src.newlook" in path.read_text(encoding="utf-8"):
            # the switch, and the smoke test, which looks whether the switch has loaded it
            assert path in (ROOT / "src" / "core" / "new_look.py", ROOT / "scripts" / "headless_smoke.py"), f"{path} names src.newlook"
    for flow in (ROOT / ".github" / "workflows").glob("*.yml"):
        text = flow.read_text(encoding="utf-8")
        if flow.name != "app_pack.yml" and "newlook" in text:   # its job `night` makes the figures, after the pack is out (tests/test_s393_night.py)
            # the look in three browsers: on a pull request that touches the new pages, or by hand; no clock, no secret, nothing written to the repository
            on = yaml.safe_load(text)
            assert on[True] == {"workflow_dispatch": None, "pull_request": {"paths": on[True]["pull_request"]["paths"]}} and "secrets." not in text, flow
            assert on["permissions"] == {"contents": "read"}, flow


def test_with_the_switch_off_nothing_of_it_is_loaded():
    """Seen in sys.modules: everything app.py imports is loaded, the door is asked, and src.newlook is not there."""
    code = """
import ast, importlib, os, sys
os.environ.pop("NEW_LOOK", None)
for node in ast.walk(ast.parse(open("app.py", encoding="utf-8").read())):
    if isinstance(node, ast.ImportFrom) and node.module and node.module.split(".")[0] in ("src", "r2"):
        importlib.import_module(node.module)
        for a in node.names:
            try: importlib.import_module(f"{node.module}.{a.name}")
            except ModuleNotFoundError: pass
from src.core import new_look
assert new_look.begin(lambda: True) is None
os.environ["NEW_LOOK"] = "owner"
assert new_look.begin(lambda: False) is None
print(sorted(m for m in sys.modules if m.startswith("src.newlook")), len([m for m in sys.modules if m.startswith("src.ui.views")]))
"""
    done = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, timeout=120)
    assert done.returncode == 0, done.stderr[-800:]
    loaded, views = done.stdout.strip().splitlines()[-1].rsplit(" ", 1)
    assert loaded == "[]" and int(views) > 10


# ── 2. Who sees it ───────────────────────────────────────────────────────────
@pytest.fixture
def door(monkeypatch):
    """The door with a stand-in behind it; says what the frame was given."""
    given = []

    class Frame:
        @staticmethod
        def begin(mark):
            given.append(mark)
            return "the new page"

    monkeypatch.setattr(new_look.importlib, "import_module", lambda name: Frame)
    return given


def test_on_shows_it_to_everybody(monkeypatch, door):
    monkeypatch.setenv(new_look.NAME, "on")
    assert new_look.begin(lambda: pytest.fail("nobody is asked who he is")) == "the new page"
    assert door == [""]


def test_owner_shows_it_to_the_owner_only_and_writes_no_key(monkeypatch, door, log):
    monkeypatch.setenv(new_look.NAME, "owner")
    monkeypatch.setattr(new_look, "_secret", lambda name: KEY if name == "OWNER_KEY" else "")
    assert new_look.begin(lambda: False) is None
    assert new_look.begin(lambda: True) == "the new page"
    mark = door[0]
    assert re.fullmatch(r"[0-9a-f]{64}", mark) and KEY not in mark      # the browser keeps this, not the key
    assert not any(KEY in x or mark in x for x in log)


def test_the_owner_is_known_again_after_a_reload(monkeypatch, door):
    monkeypatch.setenv(new_look.NAME, "owner")
    monkeypatch.setattr(new_look, "_secret", lambda name: KEY if name == "OWNER_KEY" else "")
    kept = {new_look.COOKIE: new_look.owner_mark()}
    monkeypatch.setattr(type(new_look.st.context), "cookies", property(lambda self: kept))
    assert new_look.begin(lambda: False) == "the new page"
    kept[new_look.COOKIE] = "0" * 64
    assert new_look.begin(lambda: False) is None
    monkeypatch.setattr(new_look, "_secret", lambda name: "")           # no key set: nobody is the owner
    kept[new_look.COOKIE] = ""
    assert new_look.begin(lambda: False) is None


def test_a_fault_in_the_frame_shows_todays_page(monkeypatch, log):
    monkeypatch.setenv(new_look.NAME, "on")
    monkeypatch.setattr(new_look.importlib, "import_module", lambda name: 1 / 0)
    assert new_look.begin(lambda: False) is None
    assert any("today's page is shown" in x for x in log)


# ── 3. Pages and addresses ───────────────────────────────────────────────────
@pytest.fixture
def frame(monkeypatch, tmp_path):
    """The frame with one page, `market`, and what it sends caught."""
    from src.newlook import frame, pages

    folder = tmp_path / "newlook" / "pages" / "market"
    folder.mkdir(parents=True)
    (folder / "page.json").write_text(json.dumps({"title": "Market", "what": "Reading.", "sorry": "No prices today."}))
    for kind in ("html", "css", "js"):
        (folder / f"page.{kind}").write_text(kind)
    for f in ("frame.js", "frame.css", "theme.js", "theme.css"):
        (tmp_path / "newlook" / f).write_text(f)
    monkeypatch.setattr(pages, "STATIC", tmp_path / "newlook")
    monkeypatch.setattr(frame, "_GOOD", {})
    sent = []
    monkeypatch.setattr(frame, "_send", lambda kind, data: sent.append((kind, data)))
    monkeypatch.setattr(frame.st, "session_state", {})
    monkeypatch.setattr(frame.st, "query_params", _Query())
    monkeypatch.setattr(pages, "asked", lambda: "market")
    frame.sent = sent
    return frame


class _Query(dict):
    def to_dict(self):
        return dict(self)


def _told(data: bytes) -> tuple[dict, dict | None]:
    head, packed = data.split(b"\n", 1)
    return json.loads(head), json.loads(gzip.decompress(packed)) if packed else None



_LEGAL = " ".join(f"{page_kit.DISCLAIMER_LEAD} {page_kit.DISCLAIMER}".split())


def _without_the_legal_words(folder: Path) -> list[str]:
    def words(html: str) -> str:
        return " ".join(re.sub(r"<[^>]+>", " ", html).split())
    return [p.parent.name for p in sorted(folder.glob("*/page.html")) if _LEGAL not in words(p.read_text(encoding="utf-8"))]


def test_every_new_page_ends_with_the_sites_legal_words(tmp_path):
    """Under every page (S328). app.py draws them on today's pages; a new page has them in its own foot."""
    assert _without_the_legal_words(STATIC / "pages") == []
    for name, foot in (("with", _LEGAL.replace("advice.", "advice.</b>")), ("without", "Not investment advice.")):
        (tmp_path / name).mkdir()
        (tmp_path / name / "page.html").write_text(f"<footer><b>{foot}</footer>", encoding="utf-8")
    assert _without_the_legal_words(tmp_path) == ["without"]


def test_every_page_folder_is_whole():
    from src.newlook import pages

    for name, page in pages.built().items():
        assert name in pages.MENU + ("stock",) and page.title and page.sorry
        assert all(pages.files(page)[k] for k in ("html", "css", "js")), name
        assert (ROOT / "src" / "newlook" / "figures" / f"{name}.py").exists(), name
        assert (STATIC / "pages" / name / "shapes.json").exists(), f"{name}: scripts/newlook_check.mjs --shapes makes it"
        assert not (STATIC / "pages" / name / "figures.json").exists(), f"{name}: the drawing's figures are not for the site"


@pytest.mark.parametrize("path, query, page", [
    ("", {}, "dashboard"), ("market", {}, "market"), ("breadth", {}, "market"), ("track-record", {}, "portfolio"),
    ("screener", {"stock": "ITC"}, "stock"), ("stock", {"stock": "ITC"}, "stock"), ("", {"stock": "ITC"}, "stock"),
    ("configuration", {}, "screener"), ("no-such-page", {}, "no-such-page")])
def test_which_page_an_address_means(path, query, page):
    from src.newlook import pages

    assert pages.named(path, query) == page


def test_every_moved_address_of_app_py_has_its_new_page():
    from src.newlook import pages

    tree = ast.parse((ROOT / "app.py").read_text(encoding="utf-8"))
    said = {t.id: ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
            for t in n.targets if getattr(t, "id", "") in ("_MOVED", "_MOVED_TO")}
    for path in said["_MOVED"]:
        if path != "stock":
            assert pages.named(path, {}) == said["_MOVED_TO"].get(path, "Actions").lower(), path


def test_configuration_has_left_the_menu_and_its_old_address_opens_the_fold_on_the_screener(frame):
    """S366, the user's decision of 30 December: a fold on the Screener takes its question, and the old address leads there."""
    from src.newlook import pages

    assert pages.named("configuration", {}) == "screener" and pages.named("configuration", {"stock": "ITC"}) == "stock"
    frame.begin()
    sent = frame.sent[0][1]
    assert sent["part"] == {"configuration": "f-order"} and "configuration" not in [m[0] for m in sent["menu"]] and sent["moved"]["configuration"] == "screener"
    text = {p: "".join((STATIC / "pages" / p / f"page.{k}").read_text(encoding="utf-8") for k in ("html", "js")) for p in ("screener", "backtest")}
    assert '<details class="qa fold" id="f-order">' in text["screener"]
    assert 'href="backtest#rule"' in text["screener"] and 'id="rule"' in text["backtest"]       # where its rules and limits went


def test_a_page_not_built_and_one_asked_for_in_todays_form_stay_todays(frame, monkeypatch):
    frame.st.query_params["look"] = "today"
    assert frame.begin() is None and not frame.sent
    frame.st.query_params.clear()
    monkeypatch.setattr(frame.pages, "asked", lambda: "sectors")
    assert frame.begin() is None and not frame.sent


def test_the_frame_is_sent_first_and_starts_afresh_after_todays_page(frame):
    assert frame.begin("the mark").page.name == "market"
    kind, data = frame.sent[0]
    assert kind == "frame" and data["page"] == "market" and data["afresh"] == "" and data["keep"]["mark"] == "the mark"
    assert list(data["pages"]) == ["market"] and [m[0] for m in data["menu"]] == list(frame.pages.MENU)
    with pytest.MonkeyPatch.context() as m:
        m.setattr(frame.pages, "asked", lambda: "a page that is still today's")
        assert frame.begin() is None
    frame.begin()
    assert frame.sent[1][1]["afresh"] == "market"
    frame.begin()       # the next run is the same as the first again: nothing for the browser to do
    assert frame.sent[2][1] == {**data, "keep": None}


@pytest.mark.parametrize("before", ["off", "owner", "a fault"])
def test_a_tab_left_open_while_the_switch_moves_to_on_is_loaded_afresh(frame, monkeypatch, before):
    """Without it the page at the launch stayed on its loading picture for every reader who had the site open."""
    real = new_look.importlib.import_module
    if before == "a fault":
        monkeypatch.setattr(new_look.importlib, "import_module", lambda name: 1 / 0)
    monkeypatch.setenv(new_look.NAME, "on" if before == "a fault" else before)
    assert new_look.begin(lambda: False) is None and not frame.sent
    monkeypatch.setenv(new_look.NAME, "on")
    monkeypatch.setattr(new_look.importlib, "import_module", lambda name: frame if name == "src.newlook.frame" else real(name))
    assert new_look.begin(lambda: False).page.name == "market"
    assert new_look.begin(lambda: False).page.name == "market"
    assert [data["afresh"] for _, data in frame.sent] == ["market", ""]      # once, not at every press


# ── 4. The figures ───────────────────────────────────────────────────────────
def test_the_same_figures_are_the_same_bytes(frame):
    frame.mount("market", {"a": 1.5, "as_of": "2026-12-24"})
    frame.mount("market", {"a": 1.5, "as_of": "2026-12-24"})
    frame.mount("market", {"a": 1.6, "as_of": "2026-12-24"})
    one, two, other = (d for _, d in frame.sent)
    assert one == two != other
    head, data = _told(one)
    assert head == {"page": "market", "asked": {}, "v": head["v"], "as_of": "2026-12-24"} and data["a"] == 1.5


def test_numpy_figures_pass_and_a_missing_one_must_be_none(frame):
    import numpy as np

    frame.mount("market", {"n": np.int64(3), "x": np.float64(.25), "gone": None})
    assert _told(frame.sent[-1][1])[1] == {"n": 3, "x": .25, "gone": None}
    with pytest.raises(ValueError):
        frame.mount("market", {"x": float("nan")})


def _figures(monkeypatch, made):
    class Module:
        @staticmethod
        def figures(site):
            return made(site)
    monkeypatch.setattr("importlib.import_module", lambda name: Module)


def test_a_page_whose_figures_fail_says_so_in_its_own_words(frame, monkeypatch, log):
    look = frame.begin()
    _figures(monkeypatch, lambda site: site.no_such_thing)
    look.draw(prices=None)
    head, data = _told(frame.sent[-1][1])
    assert head["sorry"] == "No prices today." and data is None
    assert b"no_such_thing" not in frame.sent[-1][1]                    # the reader never gets it, the log does
    assert any("figures of market could not be made" in x and "no_such_thing" in x for x in log)


def test_the_last_good_figures_stand_in_under_their_date(frame, monkeypatch):
    look = frame.begin()
    _figures(monkeypatch, lambda site: {"a": site.a, "as_of": "2026-12-24"})
    look.draw(a=1)
    look.failed("what today's page would say")
    head, data = _told(frame.sent[-1][1])
    assert head["sorry"] and head["as_of"] == "2026-12-24" and data["a"] == 1


def test_a_page_that_hangs_on_the_address_never_shows_anothers_figures(frame, monkeypatch):
    page = frame.pages.Page("stock", "Stock", asks=("stock",))
    frame.st.query_params["stock"] = "ITC"
    frame.mount(page, {"a": 1})
    assert _told(frame.sent[-1][1])[0]["asked"] == {"stock": "ITC"} and not frame._GOOD


# ── 5. What app.py does with it, and the files ───────────────────────────────
def test_what_a_page_mounts_beside_its_figures_comes_after_them(frame, monkeypatch):
    """A page that asks the server something (Backtest) brings its own component; most pages have none, and one whose figures fail still has it."""
    done = []
    monkeypatch.setattr(frame, "mount", lambda page, data, **k: done.append(data["n"]))
    monkeypatch.setattr(frame, "_figures", lambda page, head, packed=b"", kind="figures": done.append(kind))
    look = frame.Look(frame.pages.Page("market", "Market"))
    for module, want in ((SimpleNamespace(figures=lambda site: {"n": 1}), [1]), (SimpleNamespace(figures=lambda site: {"n": 2}, beside=lambda: done.append("beside")), [2, "beside"]),
                         (SimpleNamespace(figures=lambda site: 1 / 0, beside=lambda: done.append("beside")), ["figures", "beside"])):
        monkeypatch.setattr(look, "_module", lambda module=module: module)
        done.clear()
        look.draw()
        assert done == want
    script = (Path(__file__).resolve().parents[1] / "static" / "newlook" / "frame.js").read_text(encoding="utf-8")
    assert all(w in script for w in ("newlook-ask", "newlook-told", "setTriggerValue", "run.told(c)"))


def test_app_py_keeps_todays_css_off_a_new_page_and_its_errors_go_to_the_page():
    text = (ROOT / "app.py").read_text(encoding="utf-8")
    assert text.count("new_look.begin(owner_mode)") == 1
    assert "if not _look:\n    inject_custom_css()" in text and "if not _look:\n    _editorial_style()" in text
    assert text.index("new_look.begin(") < text.index("inject_custom_css()\n") < text.index("load_all_data(selected_indices")
    before = text[:text.index("# ── Navigation")]
    assert not re.findall(r"^\s+st\.error\(", before, flags=re.M)       # a new page has no box for them


def test_the_two_styles_never_meet():
    new = "".join((STATIC / f).read_text(encoding="utf-8") for f in ("frame.css", "theme.css"))
    old = (ROOT / "src" / "ui" / "page.css").read_text(encoding="utf-8")
    assert "#nl" not in old and "newlook" not in old
    assert "data:font" not in new                                       # the letters are files, not built into a page
    for f in re.findall(r"url\(\.\./fonts/([^)]+)\)", new):
        assert (ROOT / "static" / "fonts" / f).exists(), f
    from src.newlook import pages
    assert {f"../fonts/{x.rsplit('/', 1)[1]}" for x in pages.LETTERS} == set(re.findall(r"url\((\.\./fonts/[^)]+)\)", new))


def test_a_drawing_comes_apart_into_its_parts():
    sys.path.insert(0, str(ROOT / "scripts"))
    import newlook_from_drawing as cut

    big = json.dumps({"rows": list(range(900))})
    drawing = ("<html><head><style>/* theme */ .a{} .b{color:red}</style></head><body class=\"fam\">"
               "<a href=\"../fin_market/market.html#stuck\">x</a><a href=\"../fin_dashboard/dashboard.html?list=a\">y</a>"
               "<script>(()=>{'use strict';\nconst T=1;\nconst D=" + big + ",E=2;go(`../fin_stock/stock.html?s=${c}`);\n})();</script></body></html>")
    got = cut.cut(drawing, "/* theme */ .a{}", "const T=1;")
    assert got["css"] == ".b{color:red}\n"
    assert 'data-body="fam"' in got["html"] and 'href="market#stuck"' in got["html"] and 'href="./?list=a"' in got["html"]
    assert got["js"] == "const D=FIGURES.D,E=2;go(`stock?stock=${c}`);\n" and got["figures"]["D"] == json.loads(big)


def test_streamlit_still_has_what_the_frame_leans_on():
    """An update of Streamlit that renames a box, or drops its own listener for Back, fails here and not on the site."""
    import streamlit
    from streamlit.runtime.pages_manager import PagesManager

    js = "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in (Path(streamlit.__file__).parent / "static").rglob("*.js"))
    if not js:
        pytest.skip("Streamlit's frontend bundle is not installed")
    ours = "".join((STATIC / f).read_text(encoding="utf-8") for f in ("frame.css", "frame.js"))
    names = set(re.findall(r"(?:\.|testid=)(st[A-Z]\w+)", ours))
    assert len(names) > 8 and not [n for n in names if not re.search(rf"[`\"' ]{n}[`\"' $]", js)]
    for part in ("addEventListener(`popstate`", "findPageByUrlPath(document.location.pathname)", "setTriggerValue", "parentElement"):
        assert part in js, part
    for name in ("intended_page_script_hash", "intended_page_name", "get_pages"):
        assert hasattr(PagesManager, name), name


# ── 6. The browser's half, in node ───────────────────────────────────────────
def _node(body: str) -> dict:
    if NODE is None:
        pytest.skip("node is not installed")
    js = (STATIC / "frame.js").read_text(encoding="utf-8").replace("export default c =>", "globalThis.enter = c =>")
    done = subprocess.run([NODE, "--input-type=module", "-e", js + "\n" + body], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-800:]
    return json.loads(done.stdout.strip().splitlines()[-1])


def test_the_browser_reads_an_address_as_the_server_does():
    from src.newlook import pages

    cases = [("/", ""), ("/~/+/", ""), ("/market", "#stuck"), ("/~/+/breadth", ""), ("/screener", "?stock=ITC"), ("/configuration", "")]
    got = _node(f"S.set = {{moved: {json.dumps(pages.MOVED)}, pages: {{stock: {{asks: ['stock']}}, market: {{asks: []}}}}}};"
                f"console.log(JSON.stringify({json.dumps(cases)}.map(([p, q]) => {{const u = new URL('https://x.y' + p + q); return [pageOf(u), keyOf(u)]}})))")
    query = [{"stock": "ITC"} if "stock" in q else {} for _, q in cases]
    assert [g[0] for g in got] == [pages.named(p.rsplit("/", 1)[1], q) for (p, _), q in zip(cases, query, strict=True)]
    assert got[2][1] == "market" and got[4][1] == "stock|ITC"           # one share's figures are never another's


def test_the_readers_old_list_is_found_once_and_never_changed():
    got = _node("""
      const kept = {mt_watchlist_v1: 'ITC,SBIN', mt_holdings_v1: 'ITC@410.5,INFY'}, wrote = [];
      globalThis.localStorage = {getItem: k => kept[k] ?? null, setItem: (k, v) => {wrote.push(k); kept[k] = String(v)}};
      globalThis.location = {href: 'https://x.y/market'}; globalThis.history = {};
      adopt(); const first = kept.watch;
      kept.watch = JSON.stringify(JSON.parse(kept.watch).filter(x => x.c !== 'SBIN')); adopt(); const second = kept.watch;
      kept.mt_watchlist_v1 = 'ITC,SBIN,LT'; adopt();
      const codes = t => JSON.parse(t).map(x => x.c + (x.h ? '*' : ''));
      console.log(JSON.stringify({first: codes(first), second: codes(second), third: codes(kept.watch), mine: JSON.parse(kept.mine), old: [kept.mt_watchlist_v1, kept.mt_holdings_v1], wrote: [...new Set(wrote)]}))""")
    assert got["first"] == ["ITC*", "INFY*", "SBIN"] and got["mine"] == ["ITC", "INFY"]
    assert got["second"] == ["ITC*", "INFY*"]                           # taken off here, it does not come back
    assert got["third"] == ["ITC*", "INFY*", "LT"]                      # added since on one of today's pages
    assert got["old"] == ["ITC,SBIN,LT", "ITC@410.5,INFY"] and not any(k.startswith("mt_") for k in got["wrote"])


def test_a_page_asks_the_frame_whether_newer_figures_come():
    """The frame marks FIGURES itself (frame.js, `_busy`), not what a page keeps inside it: five pages looked inside, so a first part said
    "could not be read" and last evening's prices were called late while the new ones were on their way (1 January 2027)."""
    wrong = [(p.parent.name, m) for p in sorted((ROOT / "static" / "newlook" / "pages").glob("*/page.js"))
             for m in re.findall(r"[\w$.]+\._busy", p.read_text(encoding="utf-8")) if m != "FIGURES._busy"]
    assert wrong == []


def test_only_a_page_that_means_it_has_a_part_beside_its_figures():
    """frame.draw calls a page's `beside()` after its figures. Portfolio had a helper of that name with four arguments, and the page ended with an
    error from the day the frame learned the word (found by the smoke test of 1 January 2027)."""
    for path in sorted((ROOT / "src" / "newlook" / "figures").glob("*.py")):
        for f in ast.parse(path.read_text(encoding="utf-8")).body:
            if isinstance(f, ast.FunctionDef) and f.name == "beside":
                assert not f.args.args and not f.args.posonlyargs, f"{path.name}: beside() is the frame's word and is called with nothing; give the helper another name"


def test_only_the_frame_brings_a_reader_back_to_his_place():
    """Firefox brought him there as well, softly, and its way was added to the frame's own jump: 4 to 759 px too far, on five pages, once in ten
    runs of the browsers' check (1 January 2027). The wish to be left alone is kept with each address, and Safari forgets it with every tap on a tab: it is
    told again wherever the reader rests. newlook_check.mjs plays Firefox's part and Safari's in every browser."""
    js = (STATIC / "frame.js").read_text(encoding="utf-8")
    assert "const alone = () => {history.scrollRestoration = 'manual'};" in js and "S.own = history.scrollRestoration; alone();" in js
    assert re.search(r"const mark = \(\) => \{try \{alone\(\); [^\n]*history\.replaceState\(", js) and "function leave() {history.scrollRestoration = S.own;" in js
    assert "scrollBy(" not in js, "a move counted from where the browser is on its way adds up with that way; jump() to a height instead"


def test_the_line_that_the_rest_has_not_come_goes_when_it_comes():
    """A page shown before all its figures were here told so a minute later even when the rest had come, "Load again" over a whole page: the clock
    of 60 seconds was stopped only by a draw that began from the grey places (the Guide on a cold server, 1 January 2027)."""
    got = _node("""{
      const line = {hidden: true}, other = {toggleAttribute() {}, setAttribute() {}, classList: {add() {}}}, clock = new Map(); let now = 0, n = 0, told = 0;
      globalThis.setTimeout = (f, ms = 0, ...a) => {clock.set(++n, [now + ms, f, a]); return n}; globalThis.clearTimeout = i => {clock.delete(i)};
      const on = s => {now += s * 1000; for (const [i, [t, f, a]] of [...clock]) if (t <= now && clock.delete(i)) f(...a)};
      globalThis.document = {}; const find = q => q === '#ld-line' ? line : other;
      globalThis.location = {href: 'https://x.y/guide', pathname: '/guide', search: '', hash: ''};
      globalThis.history = {}; globalThis.scrollTo = () => {};
      menu = land = names = keepShape = header = asItCame = putBack = itself = () => {}; scope = () => ({end() {}, names: {}}); place = () => () => {}; bar = () => {told++};
      tell = (html, o) => {line.hidden = false; line.said = html};
      const get = (key, busy) => {S.kept.set(key, {data: {}, busy, as_of: '2026-12-31'}); S.key = key; draw()}, seen = () => line.hidden ? '' : line.said;
      const first = key => {stop(); S.drawn = ''; S.body = {}; S.html = ''; S.run = () => null; S.root = {className: 'ld', querySelector: find}; line.hidden = true}, out = {};
      for (const busy of ['part', 'old']) {
        first(); get(busy, busy); const at = [seen()]; on(20); told = 0; get(busy, ''); at.push(seen(), told); on(4); at.push(told); on(90); out[busy] = [...at, seen()];
        first(); get(busy, busy); on(9); out['read ' + busy] = seen() !== ''; on(50); const before = seen(); on(2); out['never ' + busy] = [before, seen()];
      }
      console.log(JSON.stringify(out))}""")
    # what is said while the figures are on their way; then, when they are here, nothing, neither at once nor a minute later. The address is told to
    # the page around three times after each draw, as before
    assert got["part"] == ["The rest of this page is still being read.", "", 1, 3, ""]
    assert got["old"] == ["Newer figures are being read. Until they are here, this is the page of 31 December.", "", 1, 3, ""]
    assert got["never part"] == ["The rest of this page is still being read.", "The rest has not come yet."]          # the truth is still told
    # the page stands and names its day: after ten seconds the line leaves it alone until the minute is over
    assert got["read old"] and got["never old"] == ["", "Newer figures have not come yet."]


def test_what_follows_a_change_of_width_waits_for_the_next_frame():
    """Safari: "ResizeObserver loop completed with undelivered notifications", on Backtest, three times on 2 January. One rule in the frame, none in a page."""
    script = (ROOT / "static" / "newlook" / "frame.js").read_text(encoding="utf-8")
    assert "ResizeObserver: Later," in script and "super((...a) => requestAnimationFrame(() => alive(fn)(...a)))" in script
