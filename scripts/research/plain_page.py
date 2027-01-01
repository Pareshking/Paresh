"""One new page as a folder of plain files that opens from any static file server, without Streamlit (S394, a trial; nothing is put online).

    python scripts/research/plain_page.py --out DIR                        Market, its figures made here by the page's own code
    python scripts/research/plain_page.py --out DIR --night pages.zip      the same from the night's file (scripts/newlook_night.py --out)
    python scripts/research/plain_page.py --out DIR --page guide
    python -m http.server 8602 --directory DIR

The page's own files, the theme and frame.js go in as they are. A short script in index.html stands where the site's server stood: it hands frame.js
the same two messages (src/newlook/frame.py, `begin` and `mount`), the second byte for byte what the server sends.

    index.html            the header and the tabs, so that there are words before any script runs; asked for anew on each visit
    files/, figures/      each under a name made from what it holds: kept by the browser, and an open page of yesterday never meets a script of today
    fonts/                the two files of letters
    app/static/newlook/   the pieces of some pages' figures (src/newlook/lib/pieces.py), under the addresses the figures name
    _headers              how long a browser may keep what, for the hosts that read such a file

Files of an earlier run in DIR stay there for KEEP_S: who has yesterday's page open can still load them. A link to a page that is not in the folder
opens it on the site.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

SITE = "https://paresh.streamlit.app/"
KEEP_S = 3 * 86400
HEADERS = """/*
  X-Content-Type-Options: nosniff
/
  Cache-Control: no-cache
/index.html
  Cache-Control: no-cache
""" + "".join(f"/{d}/*\n  Cache-Control: public, max-age=31536000, immutable\n" for d in ("files", "figures", "app"))

INDEX = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · Paresh Patel</title>
<link rel="icon" href="data:,">
<link rel="stylesheet" href="{frame_css}">
<link rel="stylesheet" href="{theme_css}">
<link rel="stylesheet" href="{page_css}" id="first-css">
<link rel="modulepreload" href="{frame_js}">
{ahead}
</head>
<body class="{body}">
<div id="here"><div id="nl" class="ld first">{header}<main></main></div></div>
<noscript><p style="padding:2rem">This page draws its figures in the browser and needs JavaScript.</p></noscript>
<script type="module">
const SET = {told}, SITE = {site}, FIGURES = {figures}, here = document.getElementById('here'), first = here.firstElementChild;
/* a link to a page that is not in this folder: to the site. `look=today` is frame.js's way to a page's earlier form, which only the site has */
const aim = e => {{
  const a = e.target.closest?.('a[href]'); if (!a) return;
  const u = new URL(a.href), base = location.pathname.replace(/[^/]*$/, ''); if (u.origin !== location.origin || !u.pathname.startsWith(base)) return;
  const word = u.pathname.slice(base.length), page = SET.moved[word] ?? word;
  if (word && !SET.pages[page] || u.searchParams.has('look')) a.href = SITE + (SET.pages[page] ? page : word) + u.search + u.hash;
}};
for (const t of ['pointerover', 'pointerdown', 'focusin', 'click']) document.addEventListener(t, aim, {{capture: true, passive: true}});
/* the header that stood here from the first moment goes when the frame's own takes its place, in the same picture */
new MutationObserver((_, o) => {{const r = [...here.children].find(e => e !== first); if (r?.querySelector('header, #ld-line:not([hidden])')) {{o.disconnect(); first.remove(); document.getElementById('first-css').remove()}}}}).observe(here, {{childList: true, subtree: true}});
const sorry = () => new TextEncoder().encode(JSON.stringify({sorry}) + '\\n');
try {{
  const run = (await import({frame_js_from_here})).default, send = data => run({{data, parentElement: here, setTriggerValue() {{}}}});
  send(SET);
  send(await fetch(FIGURES).then(r => r.ok ? r.arrayBuffer() : Promise.reject(Error(r.status + ' ' + FIGURES))).then(b => new Uint8Array(b)).catch(e => {{console.error(e); return sorry()}}));
}} catch (e) {{
  console.error(e); first.innerHTML = '<p style="padding:2rem;font:1.1rem/1.5 sans-serif">This page could not be loaded just now. <a href="">Load it again</a>, or see it on <a href="' + SITE + '">the site</a>.</p>'; first.className = '';
}}
</script>
</body>
</html>
"""


def put(out: Path, folder: str, name: str, body: bytes) -> str:
    """The file's address, its name made from what it holds."""
    stem, end = name.rsplit(".", 1)
    at = out / folder / f"{stem}.{hashlib.sha256(body).hexdigest()[:12]}.{end}"
    at.parent.mkdir(parents=True, exist_ok=True)
    at.write_bytes(body)            # also when it is there: its time says that it is still in use
    return at.relative_to(out).as_posix()


def figures(name: str, out: Path, night_file: Path | None) -> dict:
    """What the page's own figures() gives; its pieces are written under `out`, where the figures name them."""
    import newlook_night

    from src.newlook import pages
    from src.newlook.lib import night, pieces
    made = out / pages.URL / "made"
    if night_file is None:
        pieces._made = lambda: made
        m = newlook_night._module(name)
        m.figures(newlook_night._site())
        return m.KEPT.made[m.KEPT.name][1]["data"]                      # without what only the owner sees (figures/data.py)
    with night_file.open("rb") as fh:
        sha = hashlib.file_digest(fh, "sha256").hexdigest()
    if night_file.stem.rsplit("-", 1)[-1] != sha[:32]:
        raise SystemExit(f"{night_file.name} is not what its name says")
    held = {"path": night_file, "list": json.loads(_read(night_file, night.LIST))}
    if name not in held["list"]["pages"]:
        raise SystemExit(f"{night_file.name} has no figures of {name}: {', '.join(held['list']['pages'])}")
    for folder, parts in held["list"]["pages"][name].get("made", {}).items():
        (made / folder).mkdir(parents=True, exist_ok=True)
        for p in parts:
            (made / folder / p).write_bytes(night._part(held, f"made/{folder}/{p}"))
    return json.loads(night._part(held, f"{name}.json"))


def _read(path: Path, name: str) -> bytes:
    import zipfile
    with zipfile.ZipFile(path) as z:
        return z.read(name)


def message(page, data: dict) -> tuple[str, bytes]:
    """(version, the figures as src/newlook/frame.py sends them: a line of JSON, then the figures packed)."""
    from src.newlook import frame
    packed = frame.text(data)
    version = hashlib.sha256(packed).hexdigest()[:16]
    head = {"page": page.name, "asked": dict.fromkeys(page.asks, ""), "v": version, "as_of": str(data.get("as_of") or "")}
    return version, json.dumps(head).encode() + b"\n" + gzip.compress(packed, compresslevel=6, mtime=0)


def sweep(out: Path) -> None:
    """Files no run has used for KEEP_S."""
    for p in [*(out / "files").glob("*"), *(out / "figures").glob("*")]:
        if time.time() - p.stat().st_mtime > KEEP_S:
            p.unlink()


def build(name: str, out: Path, data: dict, site: str = SITE) -> dict[str, int]:
    """Writes the folder; {file: bytes}. index.html goes in last: until then the folder shows the page that was there."""
    from src.newlook import pages
    have, static = pages.built(), pages.STATIC
    page = have[name]
    if page.asks:
        raise SystemExit(f"{name} asks the address for {', '.join(page.asks)}: one file would not do")
    own = static / "pages" / name
    html = (own / "page.html").read_text(encoding="utf-8")
    header, _ = html.split("<main>", 1)
    files = {k: put(out, "files", f"{name}{'-shapes' if k == 'shapes' else ''}.{end}", (own / f"{stem}.{end}").read_bytes())
             for k, stem, end in (("html", "page", "html"), ("css", "page", "css"), ("js", "page", "js"), ("shapes", "shapes", "json")) if (own / f"{stem}.{end}").is_file()}
    theme = {"css": put(out, "files", "theme.css", (static / "theme.css").read_bytes()), "js": put(out, "files", "theme.js", (static / "theme.js").read_bytes())}
    frame_js, frame_css = (put(out, "files", n, (static / n).read_bytes()) for n in ("frame.js", "frame.css"))
    (out / "fonts").mkdir(exist_ok=True)
    letters = []
    for address in pages.LETTERS:                     # theme.css names them as ../fonts/
        file = address.rsplit("/", 1)[1]
        shutil.copyfile(static.parent / "fonts" / file, out / "fonts" / file)
        letters.append(f"fonts/{file}")
    version, body = message(page, data)
    at = put(out, "figures", f"{name}.bin", body)
    told = {"page": name, "afresh": "", "keep": None, "theme": {**theme, "letters": letters},
            "pages": {name: {"title": page.title, "what": page.what, "asks": list(page.asks), "files": files}},
            "menu": [[n, have[n].title if n in have else n.capitalize(), "./" if n == name else site + pages.address(n).removeprefix("./")] for n in pages.MENU],
            "moved": {"": name, "index.html": name}}
    ahead = "\n".join([*(f'<link rel="preload" as="font" type="font/woff2" crossorigin href="{f}">' for f in letters),
                       *(f'<link rel="preload" as="fetch" crossorigin href="{f}">' for f in (at, theme["js"], files["js"], files["html"], files["css"]))])
    body_class = re.search(r'data-body="([^"]*)"', html)
    (out / "_headers").write_text(HEADERS, encoding="utf-8")
    index = INDEX.format(title=page.title, frame_css=frame_css, theme_css=theme["css"], page_css=files["css"], frame_js=frame_js, ahead=ahead,
                         body=body_class[1] if body_class else "", header=header, told=json.dumps(told, ensure_ascii=False).replace("</", "<\\/"),
                         site=json.dumps(site), figures=json.dumps(at), frame_js_from_here=json.dumps("./" + frame_js),
                         sorry=json.dumps({"page": name, "asked": {}, "v": "", "as_of": "", "sorry": page.sorry}))
    (out / ".index.html").write_text(index, encoding="utf-8")
    (out / ".index.html").replace(out / "index.html")
    sweep(out)
    print(f"{page.title}, figures {version} of {data.get('as_of')}")
    return {p.relative_to(out).as_posix(): p.stat().st_size for p in sorted(out.rglob("*")) if p.is_file()}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--page", default="market")
    ap.add_argument("--night", type=Path, help="the night's file of the pages; without it the figures are made here")
    ap.add_argument("--site", default=SITE, help="where the pages are that are not in the folder")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    wrote = build(args.page, args.out, figures(args.page, args.out, args.night), args.site)
    for name, size in wrote.items():
        print(f"{size:>9,}  {name}")
    print(f"{sum(wrote.values()):>9,}  in {len(wrote)} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
