"""The theme lives in src/ui/tokens.py (owner, 7 Nov 2026: change it in one place)."""
from __future__ import annotations

import re
import tomllib
from pathlib import Path

import pytest

from src.ui.tokens import FONTS, PALETTE, C, css_root, resolve

ROOT = Path(__file__).resolve().parents[1]


def _code(d):
    """The Python and the stylesheets under d: page.css is the page CSS since S138 I6."""
    return sorted([*d.rglob("*.py"), *d.rglob("*.css")])


UI = [p for p in _code(ROOT / "src" / "ui") if p.name != "tokens.py"] + [ROOT / "app.py"]


def test_every_colour_name_the_ui_uses_is_in_the_palette():
    names = set()
    for p in UI:
        names |= set(re.findall(r"var\(--c-([a-z0-9_]+)\)", p.read_text(encoding="utf-8")))
    # --c-bg, --c-text-primary and the like are aliases defined in theme.py's own :root.
    unknown = {n for n in names - set(PALETTE) if "-" not in n}
    assert not unknown, unknown
    for p in UI:
        for n in re.findall(r"\bC\.([a-z0-9_]+)\b", p.read_text(encoding="utf-8")):
            assert n in PALETTE, (p.name, n)


def test_no_theme_variable_is_defined_as_itself():
    # theme.py once had "--c-caution: var(--c-caution);" after the move to tokens:
    # a self-reference is invalid CSS, so every caution colour on the site was
    # transparent (the dashboard's Watch bar showed it, 7 Nov).
    for p in UI:
        src = p.read_text(encoding="utf-8")
        assert not re.search(r"--c-([a-z0-9_-]+):\s*var\(--c-\1\)", src), p.name


def test_no_palette_colour_is_written_out_by_hand_in_the_ui():
    by_hex = {v.upper() for v in PALETTE.values()}
    for p in UI:
        found = {h.upper() for h in re.findall(r"#[0-9A-Fa-f]{6}\b", p.read_text(encoding="utf-8"))}
        assert not (found & by_hex), (p.name, sorted(found & by_hex))


def test_resolve_writes_colours_in_and_refuses_an_unknown_name():
    # The fonts are written in too (S264 C07-010): a frame defines no --font-…, so var(--font-mono) was a dead rule.
    assert resolve("a{color:var(--c-up)} b{x:var(--font-mono)}") == f"a{{color:{C.up}}} b{{x:{FONTS['mono']}}}"
    with pytest.raises(KeyError):
        resolve("var(--c-not_a_colour)")
    with pytest.raises(KeyError):
        resolve("var(--font-not_a_face)")
    assert css_root().startswith(":root {") and f"--c-ink: {C.ink};" in css_root()


def test_streamlit_config_repeats_the_tokens_exactly():
    theme = tomllib.loads((ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8"))["theme"]
    assert theme["primaryColor"] == C.ink
    assert theme["textColor"] == C.ink
    assert theme["backgroundColor"] == C.ground
    assert theme["secondaryBackgroundColor"] == C.subtle
    assert theme["borderColor"] == C.rule_strong
    assert theme["greenColor"] == C.up and theme["redColor"] == C.down
    assert theme["orangeColor"] == C.caution


@pytest.mark.parametrize("module", ["screener_table", "lw_chart"])
def test_framed_documents_are_sent_resolved(module):
    src = (ROOT / "src" / "ui" / f"{module}.py").read_text(encoding="utf-8")
    calls = re.findall(r"st\.iframe\((.*)", src)
    assert calls and all(c.startswith("resolve(") for c in calls), calls


def _lum(h: str) -> float:
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def _contrast(a: str, b: str) -> float:
    x, y = sorted((_lum(a), _lum(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def test_every_text_grey_is_readable_on_white_and_the_subtle_fill():
    """WCAG AA for small text, 4.5:1 (audit F29): the faint grey was 3.5:1."""
    from src.ui.tokens import PALETTE
    for name in ("ink", "ink_2", "text_2", "muted", "muted_2", "faint", "up", "down", "caution"):
        for ground in ("white", "subtle"):
            assert _contrast(PALETTE[name], PALETTE[ground]) >= 4.5, (name, ground)


def test_no_colour_literals_outside_the_tokens():
    """Audit F77: every colour is a token, so one file changes the theme."""
    import re
    from pathlib import Path
    ui = Path(__file__).resolve().parent.parent / "src" / "ui"
    offenders = []
    for f in _code(ui):
        if f.name == "tokens.py":
            continue
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if re.search(r"#[0-9A-Fa-f]{6}\b", line) and "noqa: colour" not in line:
                offenders.append(f"{f.name}:{n}")
    assert not offenders, offenders


def test_every_colour_variable_used_is_a_palette_token():
    """A second, kebab-case naming (--c-text-primary, --c-bull-tint) lived in an
    alias layer inside the stylesheet (design audit, 8 Nov 2026). It resolved on
    the page but not in a chart or a framed table, where tokens.resolve() reads
    PALETTE and raises KeyError on an unknown name. One naming now."""
    import re
    from pathlib import Path

    from src.ui.tokens import PALETTE

    root = Path(__file__).resolve().parents[1] / "src"
    used = {}
    for f in _code(root):
        for n, line in enumerate(f.read_text().splitlines(), 1):
            for name in re.findall(r"var\(--c-([A-Za-z0-9_-]+)", line):
                used.setdefault(name, f"{f.relative_to(root)}:{n}")
    unknown = {k: v for k, v in used.items() if k not in PALETTE}
    assert not unknown, f"colour variables that PALETTE does not define: {unknown}"


def test_the_theme_file_is_the_only_place_sizes_are_set():
    """src/ui/tokens.py is the theme (owner, 9 Nov 2026: "a theme file like
    WordPress has, so one can do all the changes globally"). The stylesheet
    had 345 hardcoded type sizes; what is left is the display end, which is
    judged one heading at a time. This guard lets that number fall, never
    rise, so the next change goes through the theme."""
    import re
    from pathlib import Path

    ui = Path(__file__).resolve().parents[1] / "src" / "ui"
    budget = {  # file -> the most literal font sizes it may still carry
        "theme.py": 0, "page.css": 0, "page_kit.py": 0, "components.py": 0, "screener_table.py": 0,
    }
    for name, allowed in budget.items():
        found = re.findall(r"font-size:\s*[\d.]+px", (ui / name).read_text())
        assert len(found) <= allowed, (
            f"{name}: {len(found)} literal font sizes, budget {allowed}. "
            f"Use var(--fs-…) from src/ui/tokens.py: {found[allowed:]}")
    views = sum(len(re.findall(r"font-size:\s*[\d.]+px", f.read_text()))
                for f in (ui / "views").glob("*.py"))
    assert views <= 39, f"views carry {views} literal font sizes, budget 39"


def test_every_theme_variable_used_is_defined():
    """A size, space, corner or shadow variable that PALETTE's siblings do not
    define would resolve to nothing in a framed table or a chart."""
    import re
    from pathlib import Path

    from src.ui import tokens

    groups = {"c": tokens.PALETTE, "fs": tokens.TYPE, "sp": tokens.SPACE,
              "r": tokens.RADIUS, "sh": tokens.SHADOW}
    root = Path(__file__).resolve().parents[1] / "src"
    unknown = {}
    for f in _code(root):
        for n, line in enumerate(f.read_text().splitlines(), 1):
            for kind, name in re.findall(r"var\(--(c|fs|sp|r|sh)-([A-Za-z0-9_]+)", line):
                if name not in groups[kind]:
                    unknown[f"--{kind}-{name}"] = f"{f.relative_to(root)}:{n}"
    assert not unknown, f"theme variables that tokens.py does not define: {unknown}"
