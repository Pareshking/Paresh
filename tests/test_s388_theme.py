"""S354: one theme file for all new pages. A page's own files hold no colour and no size of letters, only the theme's names
(static/newlook/theme.css); so a change of the theme reaches every page. The full reading of a drawing was theme_check.js
(docs/archive/S354_THEME/src); this one keeps the site's pages."""
from __future__ import annotations

import re
from pathlib import Path

import pytest

STATIC = Path(__file__).resolve().parents[1] / "static" / "newlook"
PAGES = sorted(p.parent.name for p in (STATIC / "pages").glob("*/page.json"))
HEX = r"(?<![\w&])#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})(?![\w-])"
MADE = r"(?<![\w-])(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch)\("
NAMED = (r"(?<![\w-])(?:white|black|red|green|blue|orange|yellow|gr[ae]y|teal|navy|purple|pink|brown|silver|gold|maroon|olive|crimson|"
         r"(?:dark|light|pale|medium|deep)(?:gr[ae]y|red|green|blue|orange))(?![\w-])")
# Names a script or a rule sets for its own part: not colours, not sizes of letters.
SCRIPT_SETS = {"w0", "w1", "w2", "navh", "gauge", "ld-asof"}


def bare(text: str) -> str:
    return re.sub(r"/\*.*?\*/", "", text, flags=re.S)


def rules(css: str) -> list[tuple[str, str, tuple[tuple[str, str], ...]]]:
    """(the @media it stands in, its selector, its declarations) of every rule, in order."""
    out, held, text = [], [], ""
    for ch in bare(css):
        if ch == "{":
            held.append(" ".join(text.split()))
            text = ""
        elif ch == "}":
            name = held.pop()
            if not name.startswith("@") or name.startswith("@font-face"):
                said = [d.split(":", 1) for d in re.split(r";(?![^(]*\))", text) if ":" in d]
                out.append((" ".join(held), name, tuple((a.strip(), " ".join(b.split())) for a, b in said)))
            text = ""
        elif ch == ";" and not held:
            text = ""
        else:
            text += ch
    return out


def css_faults(css: str) -> list[str]:
    bad = []
    for _, name, said in rules(css):
        for what, value in said:
            if re.search(f"{HEX}|{MADE}", value) or re.search(NAMED, re.sub(r"var\([^)]*\)|\"[^\"]*\"|'[^']*'", "", value), re.I):
                bad.append(f"colour: {name} {{{what}:{value}}}")
            if what == "font-size" and not re.fullmatch(r"inherit|var\(--(?:fx?|picx?)-[\w-]+\)", value):   # no em either: .8 of a small word is smaller than the smallest (S354)
                bad.append(f"size of letters: {name} {{{what}:{value}}}")
            if what == "font" and value != "inherit":
                bad.append(f"size of letters: {name} {{{what}:{value}}}")
    return bad


def script_faults(js: str) -> list[str]:
    """In a script and in the markup: a colour as a value, a size of letters as a number. A size worked out from the picture's width
    (`${fz}px`) is the one thing a name cannot say."""
    js, bad = bare(js), []
    painted = r"(?:fill|stroke|color|background)[\"'\s]*[:=][\"'`\s]*"
    for m in re.finditer(HEX, js):
        if re.search(r"\d", m[0]) or re.search(painted + "$", js[max(0, m.start() - 30):m.start()]):
            bad.append(f"colour: {js[max(0, m.start() - 40):m.end()]!r}")
    for m in re.finditer(rf"{MADE}\s*[\d.$]|{painted}{NAMED}", js):
        bad.append(f"colour: {js[max(0, m.start() - 40):m.end()]!r}")
    for m in re.finditer(r"font-size=?[:\"]\s*(\$\{(?:[^{}]|\{[^{}]*\})*\}|[^;\"'`$]*)", js):
        value = re.sub(r"'[^']*'", "", m[1])
        if not m[1].startswith("var(") and (not value.startswith("${") or re.search(r"(?<![\w.])\d{2,}", value)):
            bad.append(f"size of letters: {m[0]!r}")
    bad += [f"size of letters: {m[0]!r}" for m in re.finditer(r"\bfontSize\b.{0,20}|\.style\.font\b.{0,20}", js)]
    return bad


def test_the_reading_itself_finds_what_it_must():
    wrong = [".a{color:#123456}", ".a{color:#FFF}", ".a{background:linear-gradient(red,var(--ink))}", ".a{border:1px solid rgb(1 2 3/.4)}",
             ".a{font-size:1rem}", ".a{font-size:14px}", ".a{font:400 1rem/1.5 Anek}", "@media (max-width:22.4em){.a{font-size:.8rem}}",
             ".a{font-size:clamp(1rem,2vw,3rem)}", ".a{font-size:.8em}", ".a{font-size:1.1em}"]
    assert all(css_faults(c) for c in wrong), [c for c in wrong if not css_faults(c)]
    right = ".a #add{color:var(--ink);font-size:var(--f-min);background:color-mix(in srgb,var(--fill) 24%,transparent)} .b{font-size:inherit;fill:none;white-space:nowrap}"
    assert css_faults(right) == []
    wrong = ["`style=\"fill:#E08C0A\"`", "[[a,'#3FA3C8']]", "`stroke:rgb(234 245 243/.2)`", "'fill:white'", "`style=\"font-size:15px\"`",
             "`style=\"font-size:${sm?14:15}px\"`", "e.style.fontSize='15px'", "<text font-size=\"14\">"]
    assert all(script_faults(c) for c in wrong), [c for c in wrong if not script_faults(c)]
    right = "$('#b1');`<use href=\"#i-right\"/>`;`style=\"font-size:var(--pic-name)\"`;`font-size:var(${sm?'--pic-name':'--picx-17'})`;`font-size:${fz.toFixed(1)}px`"
    assert script_faults(right) == []


@pytest.mark.parametrize("page", PAGES)
def test_no_colour_and_no_size_of_letters_is_written_in_a_page(page):
    folder = STATIC / "pages" / page
    bad = css_faults((folder / "page.css").read_text(encoding="utf-8"))
    for kind in ("js", "html"):
        bad += [f"page.{kind}: {t}" for t in script_faults((folder / f"page.{kind}").read_text(encoding="utf-8"))]
    assert bad == []


@pytest.mark.parametrize("page", PAGES)
def test_every_name_a_page_uses_is_in_the_theme(page):
    text = "".join((STATIC / "pages" / page / f"page.{k}").read_text(encoding="utf-8") for k in ("css", "js", "html"))
    theme = (STATIC / "theme.css").read_text(encoding="utf-8")
    known = set(re.findall(r"--([\w-]+)\s*:", bare(theme) + bare(text))) | set(re.findall(r"['\"`]--([\w-]+)['\"`]\s*,", text)) | SCRIPT_SETS
    assert {n for n in re.findall(r"var\(--([\w-]+)", bare(text)) if n} - known == set()


@pytest.mark.parametrize("page", PAGES)
def test_no_page_carries_a_copy_of_the_theme(page):
    """A rule that says word for word what the theme says already is a copy: a later change of the theme would not reach that page."""
    held = {(where, name): dict(said) for where, name, said in rules((STATIC / "theme.css").read_text(encoding="utf-8"))}
    copies = [f"{where} {name}" for where, name, said in rules((STATIC / "pages" / page / "page.css").read_text(encoding="utf-8"))
              if said and dict(said).items() <= held.get((where, name), {}).items()]
    assert copies == []
