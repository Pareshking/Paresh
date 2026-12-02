"""Every CSS class our stylesheets name is drawn by something (S264 C06-022, C08-040; 2 Dec 2026).

The code audit of 2 Dec found many of page.css's and HOME_CSS's classes drawn by nothing; measured the same day, 93 of
page.css's 165 class names and 42 of HOME_CSS's 147: rules for the removed Exit watch, the old Actions rows, the Sectors
leaderboard, the top-50 cards and the v6-v8 Dashboard, read by every maintainer as if they were live, and styles for
st.metric, st.tabs, the sidebar and st.dataframe, which the app never calls. They went on 2 Dec 2026
(`docs/PENDING_DELETIONS.md`). This test keeps it so: a rule whose class nothing emits fails here, as
`test_css_test_ids_exist.py` does for a Streamlit test id that has gone.

"Drawn" is read from the source. A class is drawn when it is a word in a Python string literal (not a stylesheet, not a
docstring: a variable called `mo` does not draw `.mo`) or in our own JavaScript, or when it is built from a stem of at
least two parts (`"dh-sz-" + k`, `f"dh-g-{cls}"`); a one-part stem such as `dh-{cls}` would excuse every class of a page,
so it does not count. The rendered pages were read the same day (every page, in all four systems and on a phone): none of
the removed classes is in any page's markup, and every class this test calls dead was absent from all of them.
"""

from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE_CSS = ROOT / "src" / "ui" / "page.css"
WORD = re.compile(r"(?<![\w-])[A-Za-z_][\w-]*")
STEM = re.compile(r"([A-Za-z_][\w-]*-[\w-]*-)$")   # two parts or more, ending in "-"

# Streamlit's own class names, which no source of ours writes, and the call that makes Streamlit emit each.
STREAMLIT_CLASSES = {
    "stApp": "every page", "stMain": "every page", "block-container": "every page", "element-container": "every element",
    "stMarkdown": "st.markdown", "stButton": "st.button", "stDownloadButton": "st.download_button",
    "stFormSubmitButton": "st.form_submit_button",
}
# Streamlit widgets whose test ids page.css may style only while the app calls them. `column` is the container's id
# before Streamlit 1.4x (now `stColumn`), so nothing emits it; `metric-container` is st.metric's older one.
WIDGET_TEST_IDS = {
    "stTabs": r"\.tabs\(", "stSidebar": r"\.sidebar\b", "stSidebarContent": r"\.sidebar\b",
    "stSidebarNav": r"""position\s*=\s*["']sidebar""", "stMetric": r"\.metric\(", "stMetricLabel": r"\.metric\(",
    "stMetricValue": r"\.metric\(", "stMetricDelta": r"\.metric\(", "stDataFrame": r"\.(dataframe|data_editor)\(",
    "stTable": r"\.table\(", "stDialog": r"\.dialog\b", "column": r"(?!)", "metric-container": r"\.metric\(",
}


def _str_value(node: ast.AST) -> str | None:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr):
        return "".join(v.value if isinstance(v, ast.Constant) else "{}" for v in node.values)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        a, b = _str_value(node.left), _str_value(node.right)
        return a + b if a is not None and b is not None else None
    return None


class _Sources:
    """The stylesheets (page.css, every `*_CSS` string and `*_SELECTORS` list under src/) and what could draw a class:
    the words, built stems and widget keys of the Python string literals and of our own JavaScript."""

    def __init__(self) -> None:
        self.sheets: dict[str, str] = {"page.css": PAGE_CSS.read_text(encoding="utf-8")}
        self.words: set[str] = set()
        self.stems: set[str] = set()
        self.keys: set[str] = set()
        self.calls = ""   # the Python sources, for the widget calls
        for p in sorted([*ROOT.glob("src/**/*.py"), ROOT / "app.py"]):
            src = p.read_text(encoding="utf-8")
            self.calls += src
            self._read_python(f"{p.relative_to(ROOT)}", ast.parse(src))
        for p in sorted([*ROOT.glob("static/*.js"), *ROOT.glob("static/*.html")]):
            if "lightweight-charts" in p.name:   # the vendored chart library
                continue
            js = p.read_text(encoding="utf-8", errors="replace")
            self.words |= set(WORD.findall(js))
            self.stems |= set(re.findall(r"""(?<![\w-])([A-Za-z_][\w-]*-[\w-]*-)(?=\$\{|['"`]\s*\+)""", js))

    def _read_python(self, name: str, tree: ast.AST) -> None:
        skip: set[int] = set()
        for node in ast.walk(tree):
            body = getattr(node, "body", None)
            if (isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and body
                    and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant)):
                skip.add(id(body[0].value))   # a docstring describes; it draws nothing
            if isinstance(node, (ast.Assign, ast.AnnAssign)) and node.value is not None:
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                names = [t.id for t in targets if isinstance(t, ast.Name) and t.id.endswith(("_CSS", "_SELECTORS"))]
                css = None
                if names and names[0].endswith("_SELECTORS") and isinstance(node.value, (ast.Tuple, ast.List)):
                    # A list of selectors the code joins into a rule (theme.WARN_ICON_SELECTORS).
                    sel = [_str_value(v) for v in node.value.elts]
                    css = " ".join(f"{x} {{}}" for x in sel) if all(isinstance(x, str) for x in sel) else None
                elif names:
                    css = _str_value(node.value)
                if css is not None:
                    self.sheets[f"{name}:{names[0]}"] = css
                    skip |= {id(n) for n in ast.walk(node.value)}
            if isinstance(node, ast.keyword) and node.arg == "key":
                fixed = _str_value(node.value)
                head = fixed.split("{}")[0] if fixed is not None else ""
                if head:   # a key made wholly of a variable names no class
                    self.keys.add(head + ("*" if "{}" in fixed else ""))
        for node in ast.walk(tree):
            if id(node) in skip:
                continue
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                self.words |= set(WORD.findall(node.value))
            if isinstance(node, ast.JoinedStr):
                for part, nxt in zip(node.values, node.values[1:]):
                    if isinstance(part, ast.Constant) and isinstance(nxt, ast.FormattedValue):
                        self.stems |= set(STEM.findall(part.value))
            if (isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add) and isinstance(node.left, ast.Constant)
                    and isinstance(node.left.value, str) and id(node.left) not in skip):
                self.stems |= set(STEM.findall(node.left.value))

    def drawn(self, cls: str) -> bool:
        if cls in STREAMLIT_CLASSES or cls in self.words:
            return True
        if cls.startswith("st-key-"):   # Streamlit's class for a widget given key=...
            key = cls[len("st-key-"):]
            return key in self.keys or any(k.endswith("*") and key.startswith(k[:-1]) for k in self.keys)
        parts = cls.split("-")
        return any("-".join(parts[:i]) + "-" in self.stems for i in range(len(parts) - 1, 1, -1))


def _classes(css: str) -> set[str]:
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    out: set[str] = set()
    for sel in re.findall(r"([^{}]+)\{", css):
        if sel.strip().startswith("@"):
            continue
        sel = re.sub(r"\[[^\]]*\]", "", sel)   # attribute selectors ([class*="st-key-cfgsec_"]) name no class
        out |= set(re.findall(r"\.(-?[A-Za-z_][\w-]*)", sel))
    return out


def test_every_class_a_stylesheet_names_is_drawn_by_something():
    src = _Sources()
    assert len(src.sheets) > 5 and "src/ui/views/dashboard_home_view.py:HOME_CSS" in src.sheets, sorted(src.sheets)
    dead = {name: sorted(c for c in _classes(css) if not src.drawn(c)) for name, css in src.sheets.items()}
    dead = {k: v for k, v in dead.items() if v}
    assert not dead, ("CSS classes nothing draws (delete the rule, or say here what draws it): "
                      + "; ".join(f"{k}: {' '.join(v)}" for k, v in dead.items()))


def test_the_check_tells_a_drawn_class_from_a_dead_one():
    src = _Sources()
    assert src.drawn("dh-num")                    # class="dh-num ..." in a string
    assert src.drawn("dh-sz-micro")               # built: "dh-sz-" + k.lower()
    assert src.drawn("dh-g-up")                   # built: f"dh-g-{cls}"
    assert src.drawn("st-key-scr_toolbar")        # st.container(key="scr_toolbar")
    assert src.drawn("seg-strong")                # dash_charts.js: class="seg-${k}"
    assert not src.drawn("t50-card")              # the top-50 cards, removed
    assert not src.drawn("dh-card-strong")        # f"dh-{cls}" is a one-part stem: it excuses nothing
    assert not src.drawn("t50")                   # the Dashboard's variable `t50` is not a class


def test_page_css_styles_a_widget_only_while_the_app_calls_it():
    src = _Sources()
    css = re.sub(r"/\*.*?\*/", "", src.sheets["page.css"], flags=re.S)
    named = set(re.findall(r'data-testid="([A-Za-z-]+)"', css)) | _classes(css)
    unused = sorted(t for t, call in WIDGET_TEST_IDS.items() if t in named and not re.search(call, src.calls))
    assert not unused, f"page.css styles widgets the app never calls: {unused}"
