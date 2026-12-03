"""The QA scripts must expect the pages the app actually renders.

Production QA drove every viewport looking for a "Multi-Strategy" tab that was
deleted when the alternative ranking systems were removed. The tab was gone on
purpose; the probe's expectation was not updated with it, so the workflow
reported production broken on every run from 20 Aug onward -- for a tab nobody
wanted. A check that fails for a reason nobody acts on stops being read, which
is worse than not having it.

Parsed rather than imported: these scripts pull in playwright at module scope.
"""
import ast
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
QA_SCRIPTS = ["scripts/production_qa.py", "scripts/cold_start_probe.py"]


def _app_tabs() -> list[str]:
    """The page titles the app renders, in order: its st.Page(title=...) calls.

    The names are the app's public surface -- the probes click them by name --
    so these titles and the probes' TABS lists must agree. (The app moved from
    `st.tabs([...])` to `st.navigation`/`st.Page` so that only the active page
    executes; the st.tabs reading kept here for the migration could no longer
    run and went on 2 Dec 2026, S264 T02-019.)
    """
    tree = ast.parse((ROOT / "app.py").read_text(encoding="utf-8"))

    pages = [
        kw.value.value
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "Page"
        for kw in node.keywords
        if kw.arg == "title"
        and isinstance(kw.value, ast.Constant)
        and isinstance(kw.value.value, str)
    ]
    assert pages, "app.py declares no st.Page(title=...) pages"
    return pages


def _script_tabs(path: str) -> list[str]:
    """The pages a probe walks: its TABS, taken from src.ui.page_titles (S264 C11-002: no list of its own)."""
    tree = ast.parse((ROOT / path).read_text(encoding="utf-8"))
    imported = [a for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module == "src.ui.page_titles"
                for a in n.names if a.name == "PAGE_TITLES" and a.asname == "TABS"]
    assigned = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == "TABS" for t in n.targets)]
    assert imported and not assigned, f"{path} keeps its own TABS list instead of importing PAGE_TITLES"
    from src.ui.page_titles import PAGE_TITLES
    return list(PAGE_TITLES)


def _title_tuples(path: str) -> list[int]:
    """Lines holding a literal list or tuple of page titles (a copy of PAGE_TITLES)."""
    tree = ast.parse((ROOT / path).read_text(encoding="utf-8"))
    return [n.lineno for n in ast.walk(tree) if isinstance(n, (ast.List, ast.Tuple))
            and {"Dashboard", "Screener", "Guide"} <= {e.value for e in n.elts if isinstance(e, ast.Constant)}]


@pytest.mark.parametrize("path", QA_SCRIPTS + ["src/ui/components.py", "scripts/headless_smoke.py"])
def test_no_copy_of_the_page_titles_outside_page_titles(path):
    assert not _title_tuples(path), f"{path} retypes the page titles: lines {_title_tuples(path)}"
    assert _title_tuples("src/ui/page_titles.py"), "the guard reads no titles in the one definition"


def test_the_menu_reads_the_one_list_and_it_imports_nothing_the_probes_lack():
    import subprocess
    import sys

    from src.ui import components
    from src.ui.page_titles import PAGE_TITLES
    assert components.PAGE_TITLES is PAGE_TITLES and components._QUICK_PAGES is PAGE_TITLES
    assert list(PAGE_TITLES) == _app_tabs()
    # The probes' workflows install requests and playwright only: the import must pull in no app dependency.
    code = ("import sys; import src.ui.page_titles as p; "
            "bad = sorted(m for m in ('streamlit', 'pandas', 'numpy') if m in sys.modules); "
            "assert not bad, bad; print(len(p.PAGE_TITLES))")
    out = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, timeout=60)
    assert out.returncode == 0 and out.stdout.strip() == "11", out.stderr


def test_the_app_still_declares_its_tabs_somewhere_we_can_read():
    tabs = _app_tabs()
    assert len(tabs) >= 5
    assert "Screener" in tabs


def test_every_page_is_declared_with_an_explicit_title_and_url_path():
    """Order and naming are the probes' contract; url_path is the reader's.

    A page without an explicit `url_path` takes one derived from the function
    name, so renaming a private helper would change a shareable URL.
    """
    tree = ast.parse((ROOT / "app.py").read_text(encoding="utf-8"))
    pages = [
        node for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "Page"
    ]
    # An assert, not a skip: a skip would drop this check silently if the pages went.
    assert pages, "app.py declares no st.Page(...) pages"
    # The default page is served at "/" whatever url_path it declares: a
    # declared "home" was ignored and /home showed "Page not found" (8 Nov 2026),
    # so it declares none and /home is a redirect. Every other page needs one.
    missing = [
        ast.unparse(p)[:60] for p in pages
        if not ({"title", "url_path"} <= {kw.arg for kw in p.keywords}
                or ({"title", "default"} <= {kw.arg for kw in p.keywords}
                    and "url_path" not in {kw.arg for kw in p.keywords}))
    ]
    assert not missing, f"pages missing title or url_path: {missing}"
    defaults = [p for p in pages
                if any(kw.arg == "default" for kw in p.keywords)]
    assert len(defaults) == 1, (
        f"exactly one page must be default=True; found {len(defaults)}"
    )


@pytest.mark.parametrize("script", QA_SCRIPTS)
def test_qa_script_expects_exactly_the_tabs_the_app_renders(script):
    assert _script_tabs(script) == _app_tabs()


@pytest.mark.parametrize("script", QA_SCRIPTS)
def test_no_qa_script_still_looks_for_a_removed_system(script):
    """Same guard as test_removed_systems_stay_removed, for the probes."""
    assert "Multi-Strategy" not in _script_tabs(script)
