"""The theme lives in src/ui/tokens.py (owner, 7 Nov 2026: change it in one place)."""
from __future__ import annotations

import re
import tomllib
from functools import cache
from pathlib import Path

import pytest

from src.ui.tokens import FONTS, PALETTE, C, css_root, resolve
from tests._colour import contrast

ROOT = Path(__file__).resolve().parents[1]


def _code(d):
    """The Python and the stylesheets under d: page.css is the page CSS since S138 I6."""
    return sorted([*d.rglob("*.py"), *d.rglob("*.css")])


UI = [p for p in _code(ROOT / "src" / "ui") if p.name != "tokens.py"] + [ROOT / "app.py"]
SRC = _code(ROOT / "src") + [ROOT / "app.py"]


# One reading of the code per rule (S264 T04-015: four tests scanned the same files for the same two things, over
# different file sets, two of them in the locale's encoding). Each test below asks its question of one of these.

@cache
def _lines(paths: tuple[Path, ...]) -> tuple[tuple[Path, int, str], ...]:
    """Every line of `paths`, read as UTF-8."""
    return tuple((p, n, line) for p in paths for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1))


@cache
def _theme_vars() -> tuple[tuple[Path, int, str, str], ...]:
    """Every `var(--<kind>-<name>)` the app's code writes (src/ and app.py): (file, line, kind, name)."""
    return tuple((p, n, kind, name) for p, n, line in _lines(tuple(SRC))
                 for kind, name in re.findall(r"var\(--(c|fs|sp|r|sh)-([A-Za-z0-9_-]+)", line))


@cache
def _hex_literals() -> tuple[tuple[Path, int, str, str], ...]:
    """Every six-digit hex colour written in the UI outside tokens.py: (file, line, colour, the line)."""
    return tuple((p, n, h.upper(), line) for p, n, line in _lines(tuple(UI))
                 for h in re.findall(r"#[0-9A-Fa-f]{6}\b", line))


def test_every_colour_the_ui_reads_from_c_is_in_the_palette():
    # The var(--c-…) names are test_every_colour_variable_used_is_a_palette_token's, over all of src/ (S264 T04-015:
    # this test also asked it of the UI alone, with an exemption for hyphenated aliases that the alias layer's
    # removal on 8 Nov had already ended).
    unknown = sorted({(p.name, n) for p, _, line in _lines(tuple(UI))
                      for n in re.findall(r"\bC\.([a-z0-9_]+)\b", line) if n not in PALETTE})
    assert not unknown, unknown


def test_no_theme_variable_is_defined_as_itself():
    # theme.py once had "--c-caution: var(--c-caution);" after the move to tokens:
    # a self-reference is invalid CSS, so every caution colour on the site was
    # transparent (the dashboard's Watch bar showed it, 7 Nov).
    for p in UI:
        src = p.read_text(encoding="utf-8")
        assert not re.search(r"--c-([a-z0-9_-]+):\s*var\(--c-\1\)", src), p.name


def test_no_palette_colour_is_written_out_by_hand_in_the_ui():
    # Even on a line marked "noqa: colour" (the next test's one exception): a palette colour is its token.
    by_hex = {v.upper() for v in PALETTE.values()}
    found = sorted(f"{p.name}:{n} {h}" for p, n, h, _ in _hex_literals() if h in by_hex)
    assert not found, found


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


def test_every_text_grey_is_readable_on_white_and_the_subtle_fill():
    """WCAG AA for small text, 4.5:1 (audit F29): the faint grey was 3.5:1."""
    from src.ui.tokens import PALETTE
    for name in ("ink", "ink_2", "text_2", "muted", "muted_2", "faint", "up", "down", "caution"):
        for ground in ("white", "subtle"):
            assert contrast(PALETTE[name], PALETTE[ground]) >= 4.5, (name, ground)


def test_no_colour_literals_outside_the_tokens():
    """Audit F77: every colour is a token, so one file changes the theme."""
    offenders = sorted({f"{p.name}:{n}" for p, n, _, line in _hex_literals() if "noqa: colour" not in line})
    assert not offenders, offenders


def test_every_colour_variable_used_is_a_palette_token():
    """A second, kebab-case naming (--c-text-primary, --c-bull-tint) lived in an
    alias layer inside the stylesheet (design audit, 8 Nov 2026). It resolved on
    the page but not in a chart or a framed table, where tokens.resolve() reads
    PALETTE and raises KeyError on an unknown name. One naming now."""
    used = {}
    for p, n, kind, name in _theme_vars():
        if kind == "c":
            used.setdefault(name, f"{p.relative_to(ROOT)}:{n}")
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
        found = re.findall(r"font-size:\s*[\d.]+px", (ui / name).read_text(encoding="utf-8"))
        assert len(found) <= allowed, (
            f"{name}: {len(found)} literal font sizes, budget {allowed}. "
            f"Use var(--fs-…) from src/ui/tokens.py: {found[allowed:]}")
    views = sum(len(re.findall(r"font-size:\s*[\d.]+px", f.read_text(encoding="utf-8")))
                for f in (ui / "views").glob("*.py"))
    assert views <= 39, f"views carry {views} literal font sizes, budget 39"


def test_every_theme_variable_used_is_defined():
    """A size, space, corner or shadow variable that PALETTE's siblings do not
    define would resolve to nothing in a framed table or a chart. The colours
    are test_every_colour_variable_used_is_a_palette_token's (S264 T04-015:
    one test per rule)."""
    from src.ui import tokens

    groups = {"fs": tokens.TYPE, "sp": tokens.SPACE, "r": tokens.RADIUS, "sh": tokens.SHADOW}
    unknown = {}
    for p, n, kind, name in _theme_vars():
        if kind in groups and name not in groups[kind]:
            unknown[f"--{kind}-{name}"] = f"{p.relative_to(ROOT)}:{n}"
    assert not unknown, f"theme variables that tokens.py does not define: {unknown}"
