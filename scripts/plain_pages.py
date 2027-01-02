"""Writes new pages as plain web files, which any host can serve without Streamlit (S394, a trial; nothing is published by this script).

The page's own files and the frame are taken as they are (static/newlook/), the figures from the nightly job's file (scripts/newlook_night.py), so both
forms of a page show the same. scripts/plain_pages.js does in the browser what the app's server does for the frame. What is written into the folder:

    market.html, guide.html       one for each page asked for; the first one is index.html too
    app/static/...                the frame, the theme, the letters, each page's files, the files its rows lie in: under the site's own addresses
    figures/<page>-<mark>.bin     the newest figures, JSON packed, and the last good ones before them
    list.json                     which those are
    _headers, _redirects          for hosts that read them: what a browser may keep, and the addresses that are the live site's

When the night has no figures of a page, or older ones, those the folder holds stay, and the page shows them under their date. Figures made by other code than the
page's own are not used, as on the site; where that leaves a page without any, nothing in the folder is touched. When the newest file does not reach a reader, his
browser takes the one before it and says so.

    python scripts/plain_pages.py --out DIR                          # makes the figures first, as the night does
    python scripts/plain_pages.py --out DIR --night pages-....zip    # from the night's file
    python scripts/plain_pages.py --out DIR --pages market guide dashboard
"""
from __future__ import annotations

import argparse
import html
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
LIVE = "https://paresh.streamlit.app/"
KEEP = 2                    # the newest figures, and the last good ones before them
LONG = "public, max-age=31536000, immutable"        # everything but the pages themselves: its address changes with what it holds (the letters': when they are replaced)


def _copy(url: str, out: Path, to: str = "") -> str:
    """The file behind one of the site's addresses, put at the same address in `out`; the address."""
    at, _, mark = url.partition("?")
    there = out / (to or at)
    there.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / at.removeprefix("app/"), there)
    return (to or at) + (f"?{mark}" if mark else "")


def settings(names: list[str], out: Path) -> dict:
    """What the app's server tells the frame (src/newlook/frame.py, `begin`), for these pages alone; their files put in place."""
    from src.newlook import pages
    have = pages.built()
    told = {}
    for name in names:
        p, files = have[name], pages.files(have[name])
        # page.html under another ending: some hosts send every address that ends in .html on to one without it, one more way there and back
        files = {k: _copy(u, out, u.partition("?")[0].replace("page.html", "page.txt") if k == "html" else "") if u else "" for k, u in files.items()}
        told[name] = {"title": p.title, "what": p.what, "asks": p.asks, "sorry": p.sorry, "files": files}
    return {"page": names[0], "afresh": "", "keep": None,
            "theme": {k: _copy(pages.file_url(pages.STATIC / f"theme.{k}"), out) for k in ("css", "js")} | {"letters": [_copy(u, out) for u in pages.LETTERS]},
            "pages": told,
            "menu": [[n, have[n].title if n in have else n.capitalize(), pages.address(n)] for n in pages.MENU],
            "moved": pages.MOVED, "part": pages.PART}


def newer(name: str, held: list[dict], night: dict | None, out: Path) -> list[dict]:
    """The figures the page is to show, the newest first. What is held stays when the night has none, older ones, or a file that cannot be read."""
    from src.newlook import frame
    from src.newlook.lib import kept
    from src.newlook.lib import night as file
    held = [h for h in held if h["code"] == kept.code() and (out / h["at"]).is_file()]
    about = ((night or {}).get("list") or {}).get("pages", {}).get(name)
    if about is None or about["code"] != kept.code() or (held and about["as_of"] < held[0]["as_of"]):
        print(f"{name}: the night has no newer figures" + (f"; those of {held[0]['as_of']} stay." if held else ", and there are none to show."))
        return held
    try:
        v, packed = frame._pack(json.loads(file._part(night, f"{name}.json")))
        for folder, parts in about["made"].items():
            for part in parts:
                at = out / "app/static/newlook/made" / folder / part
                at.parent.mkdir(parents=True, exist_ok=True)
                at.write_bytes(file._part(night, f"made/{folder}/{part}"))
    except Exception as exc:  # noqa: BLE001 - what stands is good
        print(f"::warning::{name}: the night's figures cannot be read ({type(exc).__name__}: {exc}); " + (f"those of {held[0]['as_of']} stay." if held else "there are none to show."))
        return held
    at = f"figures/{name}-{v}.bin"
    (out / at).write_bytes(packed)
    new = {"v": v, "as_of": about["as_of"], "at": at, "code": about["code"], "made": sorted(about["made"])}
    print(f"{name}: figures of {new['as_of']}, {len(packed) / 1e3:.0f} KB packed.")
    return [new, *(h for h in held if h["as_of"] != new["as_of"])][:KEEP]


def page(name: str, told: dict, figures: dict[str, list[dict]], live: str) -> str:
    """A page's index.html. All its files are named in the head, so that they come side by side and not one after another."""
    from src.newlook import pages
    mine, e = told["pages"][name], html.escape
    wanted = [(u, "fetch") for u in (mine["files"]["html"], mine["files"]["css"], mine["files"]["js"], told["theme"]["js"], *(h["at"] for h in figures[name][:1]))]
    ahead = [f'<link rel="preload" href="{e(u)}" as="{kind}" crossorigin>' for u, kind in wanted]
    ahead += [f'<link rel="preload" href="{e(u)}" as="font" type="font/woff2" crossorigin>' for u in told["theme"]["letters"]]
    frame = pages.file_url(pages.STATIC / "frame.js")
    data = json.dumps({"set": {**told, "page": name}, "live": live, "figures": {n: [{k: h[k] for k in ("v", "as_of", "at")} for h in hs] for n, hs in figures.items()}},
                      ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    script = (Path(__file__).with_suffix(".js")).read_text(encoding="utf-8").replace("./app/static/newlook/frame.js", f"./{frame}")
    css = (pages.STATIC / "frame.css").read_text(encoding="utf-8")
    there = live + ("" if name == "dashboard" else name)
    # the app's own <main> stands round the page's there too, and the frame finds by it what lies in the page's foot
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(mine["title"])} · Paresh Patel</title>
<meta name="robots" content="noindex"><link rel="canonical" href="{e(there)}"><link rel="icon" href="data:,">
<link rel="modulepreload" href="{e(frame)}"><link rel="preload" href="{e(told["theme"]["css"])}" as="style">
{chr(10).join(ahead)}
<style>{css}</style></head>
<body><main class="stMain" id="page"></main><noscript><p>This page needs JavaScript, as the <a href="{e(there)}">live site</a> does.</p></noscript>
<script type="application/json" id="plain">{data}</script>
<script type="module">
{script}</script></body></html>
"""


def build(out: Path, names: list[str], night: dict | None, live: str = LIVE) -> dict[str, list[dict]] | None:
    """The whole folder; the figures each page shows. None, and the folder as it was, when a page would have none."""
    from src.newlook import pages, route
    names = sorted(names, key=lambda n: n != "dashboard")       # "./" is the Dashboard on every page
    at = out / "list.json"
    before = json.loads(at.read_text(encoding="utf-8")) if at.exists() else {}
    for folder in ("figures", "app/static/newlook"):
        (out / folder).mkdir(parents=True, exist_ok=True)
    figures = {n: newer(n, before.get(n, []), night, out) for n in names}
    if not all(figures.values()):
        return None
    told = settings(names, out)
    _copy(pages.file_url(pages.STATIC / "frame.js"), out)
    for file, name in [("index", names[0]), *((n, n) for n in names)]:
        (out / f"{file}.html").write_text(page(name, told, figures, live), encoding="utf-8")
    (out / "_headers").write_text(f"/app/static/*\n  Cache-Control: {LONG}\n/figures/*\n  Cache-Control: {LONG}\n", encoding="utf-8")
    moves = [(u, pages.MOVED.get(u, u)) for u, _ in (*route.PAGES, *route.MOVED) if u and u not in names]
    (out / "_redirects").write_text("".join(f"/{u} /{to if to != 'dashboard' else ''} 301\n" if to in names else f"/{u} {live}{u} 302\n" for u, to in moves), encoding="utf-8")
    at.write_text(json.dumps(figures, indent=1), encoding="utf-8")
    was, stay = ([h for hs in d.values() for h in hs] for d in (before, figures))
    for path in {h["at"] for h in was} - {h["at"] for h in stay}:        # only what an earlier run of this script wrote down there
        (out / path).unlink(missing_ok=True)
    for folder in {m for h in was for m in h["made"]} - {m for h in stay for m in h["made"]}:
        shutil.rmtree(out / "app/static/newlook/made" / folder, ignore_errors=True)
    return figures


def _made(names: list[str], work: Path) -> Path:
    """The night's file with these pages, made here by the night's own run."""
    from scripts import newlook_night
    newlook_night.run(work / "night", only=names, jobs=1)
    return next((work / "night").glob("pages-*.zip"))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", type=Path, required=True, help="the folder to write; figures of an earlier run there are kept as the last good ones")
    ap.add_argument("--night", type=Path, help="the night's file of the pages; without it the figures are made here")
    ap.add_argument("--pages", nargs="+", default=["market"], help="the first one is index.html too")
    ap.add_argument("--live", default=LIVE, help="where the pages that are not here are")
    args = ap.parse_args()
    from src.newlook.lib import night as file
    with tempfile.TemporaryDirectory() as tmp:
        try:
            held = file._opened(args.night or _made(args.pages, Path(tmp)))
        except Exception as exc:  # noqa: BLE001
            print(f"::warning::the night's file cannot be read ({type(exc).__name__}: {exc}); what the folder holds stays.")
            held = None
        figures = build(args.out, args.pages, held, args.live)
    if figures is None:
        print("::error::there are no figures to show on a page; the folder stays as it was.")
        return 1
    files = [f.stat().st_size for f in args.out.rglob("*") if f.is_file()]
    print(f"{args.out}: {sum(files) / 1e6:.2f} MB, {len(files)} files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
