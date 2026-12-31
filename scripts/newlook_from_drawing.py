"""From the drawings to the site (S388): the theme's files, and a drawn page taken apart into the parts the frame loads.

    python scripts/newlook_from_drawing.py theme  <theme/src>                       the theme and its letters into static/
    python scripts/newlook_from_drawing.py page   <name> <drawing.html> [--to APP]  page.html, page.css, page.js, page.json
    python scripts/newlook_from_drawing.py tryout <APP copy> <name>=<drawing.html> ...

`page` is where a page's builder starts: the parts are the drawing's own, its links are the site's addresses, and every
large table of figures in its script has become FIGURES.<its name>. figures.json beside them holds the drawing's
figures, to compare the built page with; it is never committed. `tryout` makes a copy of the app with drawn pages in it,
their figures standing in for the site's: for looking and measuring, never for readers.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MENU = ("dashboard", "actions", "screener", "portfolio", "market", "indices", "sectors", "watchlist", "backtest", "data",
        "guide", "stock")
BIG = 2000      # a value in a script longer than this is a table of figures
LETTERS = (("%%ANEK%%", "anek.woff2", "anek-latin.woff2"), ("%%ANEKRS%%", "anek-rs.woff2", "anek-rupee.woff2"))


def site_links(text: str) -> str:
    """The drawings' files as the site's addresses: ../fin_market/market.html#stuck -> market#stuck."""
    def one(m: re.Match) -> str:
        name = m[1].removesuffix("_whole")
        if name not in MENU:
            return m[0]
        if name == "stock":
            return "stock?stock=" if m[2] == "?s=" else "stock" + m[2]
        return ("./" if name == "dashboard" else name) + m[2]
    return re.sub(r"(?:\.\./)+(?:\w+/)*(\w+)\.html(\?s=|)", one, text)


def take_theme(src: Path, app: Path = ROOT) -> None:
    """theme.css and theme.js, changed in two places only: where the letters lie, and a share's address."""
    out = app / "static" / "newlook"
    out.mkdir(parents=True, exist_ok=True)
    css = (src / "theme.css").read_text(encoding="utf-8")
    for mark, name, ours in LETTERS:
        if css.count(f"data:font/woff2;base64,{mark}") != 1:
            raise SystemExit(f"theme.css does not hold {mark} once: its letters changed, look before taking it")
        css = css.replace(f"data:font/woff2;base64,{mark}", f"../fonts/{ours}")
        shutil.copyfile(src / name, app / "static" / "fonts" / ours)
    js, n = re.subn(r"^const toShare=.*$", "const toShare=c=>'stock?stock='+encodeURIComponent(c);",
                    (src / "theme.js").read_text(encoding="utf-8"), flags=re.M)
    if n != 1:
        raise SystemExit("theme.js does not hold toShare once: look before taking it")
    (out / "theme.css").write_text(css, encoding="utf-8")
    (out / "theme.js").write_text(js, encoding="utf-8")


def _figures_out(js: str) -> tuple[str, dict]:
    """The script with its tables of figures taken out, and the tables by name."""
    held, out, at, read = {}, [], 0, json.JSONDecoder()
    for m in re.finditer(r"(?:const |let |,)([A-Za-z_$][\w$]*)=(?=[{\[])", js):
        if m.end() < at:
            continue
        try:
            value, end = read.raw_decode(js, m.end())
        except ValueError:
            continue
        if end - m.end() >= BIG:
            held[m[1]] = value
            out += [js[at:m.end()], f"FIGURES.{m[1]}"]
            at = end
    return "".join(out) + js[at:], held


def cut(drawing: str, theme_css: str, theme_js: str) -> dict:
    """A drawn page (one file, no network) as its parts: html, css, js, figures, and whether it brings the theme's script."""
    css = re.search(r"<style[^>]*>(.*?)</style>", drawing, re.S)[1]
    end_css = theme_css.rstrip()[-80:]
    own = end_css not in css
    if not own:
        css = css.split(end_css, 1)[1]
    else:   # the Dashboard as drawn: its own copy of the theme, with the letters built in; the site's file has them
        css = re.sub(r"@font-face\{[^}]*\}", "", css)
    scripts = re.findall(r"<script([^>]*)>(.*?)</script>", drawing, re.S)
    js = re.sub(r"^\(\(\)=>\{\s*'use strict';\n?|\}\)\(\);\s*$", "", scripts[-1][1].strip())
    if not own:
        head = theme_js.strip()
        if head not in js:
            raise SystemExit("the drawing holds another theme.js than the one taken: draw it again with this theme first")
        js = js.replace(head, "", 1)
    figures = {}
    for attrs, text in scripts[:-1]:
        if "application/json" in attrs:
            name = re.search(r'id="(\w+)"', attrs)[1]
            figures[name] = json.loads(text)
            js = re.sub(rf"JSON\.parse\(document\.getElementById\('{name}'\)\.textContent\)", f"FIGURES.{name}", js)
    js, tables = _figures_out(site_links(js))
    body = re.search(r"<body([^>]*)>(.*)</body>", drawing, re.S)
    html = re.sub(r"<script.*?</script>|<noscript.*?</noscript>", "", body[2], flags=re.S)
    # The drawings' own preview bar: its script reads it, so it stays, unseen, until the page's builder takes both out.
    html = html.replace('<aside id="pv"', '<aside hidden id="pv"')
    cls = re.search(r'class="([^"]*)"', body[1])
    return {"html": f'<div data-body="{cls[1] if cls else ""}" hidden></div>\n{site_links(html).strip()}\n',
            "css": css.strip() + "\n", "js": js.strip() + "\n", "figures": figures | tables, "own_theme": own}


def take_page(name: str, drawing: Path, app: Path, theme: Path) -> dict:
    parts = cut(drawing.read_text(encoding="utf-8"), (theme / "theme.css").read_text(encoding="utf-8"),
                (theme / "theme.js").read_text(encoding="utf-8"))
    out = app / "static" / "newlook" / "pages" / name
    out.mkdir(parents=True, exist_ok=True)
    for kind in ("html", "css", "js"):
        (out / f"page.{kind}").write_text(parts[kind], encoding="utf-8")
    told = {"title": name.capitalize(), "what": "Reading the closing prices.",
            "sorry": f"The figures of {name.capitalize()} could not be read just now, so none are shown.", "asks": []}
    if parts["own_theme"]:
        told["own_theme"] = True
    if not (out / "page.json").exists():
        (out / "page.json").write_text(json.dumps(told, indent=2) + "\n", encoding="utf-8")
    return parts["figures"]


STAND_IN = '''"""Stand-in: the drawing's own figures (scripts/newlook_from_drawing.py tryout). Never for readers."""
import json
from pathlib import Path


def figures(site):
    return json.loads(Path(__file__).with_suffix(".json").read_text(encoding="utf-8"))
'''


def tryout(to: Path, pages: list[tuple[str, Path]], theme: Path) -> None:
    """A copy of the app at `to` with these drawn pages, on their drawings' figures."""
    if (ROOT in to.resolve().parents) or to.resolve() == ROOT:
        raise SystemExit("the copy must lie outside the repository")
    for part in ("app.py", ".streamlit", "src", "r2", "static", "data", "nse_index_rebuild"):
        a, b = ROOT / part, to / part
        if a.is_dir():
            shutil.copytree(a, b, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
        else:
            b.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(a, b)
    for name, drawing in pages:
        figures = take_page(name, drawing, to, theme)
        (to / "src" / "newlook" / "figures" / f"{name}.py").write_text(STAND_IN, encoding="utf-8")
        (to / "src" / "newlook" / "figures" / f"{name}.json").write_text(
            json.dumps(figures, ensure_ascii=False), encoding="utf-8")
        print(name, {k: len(json.dumps(v)) for k, v in figures.items()})


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--theme", type=Path, help="the drawings' theme/src (for page and tryout)")
    sub = p.add_subparsers(dest="do", required=True)
    a = sub.add_parser("theme")
    a.add_argument("src", type=Path)
    a = sub.add_parser("page")
    a.add_argument("name", choices=MENU)
    a.add_argument("drawing", type=Path)
    a.add_argument("--to", type=Path, default=ROOT)
    a = sub.add_parser("tryout")
    a.add_argument("to", type=Path)
    a.add_argument("pages", nargs="+", help="name=drawing.html")
    o = p.parse_args(argv)
    if o.do == "theme":
        return take_theme(o.src)
    if o.theme is None:
        p.error("--theme is needed: the theme/src the drawing was made with")
    if o.do == "page":
        figures = take_page(o.name, o.drawing, o.to, o.theme)
        (o.to / "static" / "newlook" / "pages" / o.name / "figures.json").write_text(json.dumps(figures), encoding="utf-8")
        return None
    return tryout(o.to, [(n, Path(f)) for n, f in (x.split("=", 1) for x in o.pages)], o.theme)


if __name__ == "__main__":
    sys.exit(main())
