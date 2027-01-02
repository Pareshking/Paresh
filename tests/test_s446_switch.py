"""The Nifty 500 as the fourth list of the switch (S446, part B): on every page that has one, in the same order, under one word in an address."""
import json
import re
import shutil
import subprocess

import pytest

from src.newlook import pages

NODE = shutil.which("node")
THEME = (pages.STATIC / "theme.js").read_text(encoding="utf-8")
WITH_SWITCH = ("dashboard", "actions", "portfolio", "screener")


@pytest.mark.parametrize("page", WITH_SWITCH)
def test_the_switch_names_four_lists_in_one_order(page):
    html = (pages.STATIC / f"pages/{page}/page.html").read_text(encoding="utf-8")
    labels = re.findall(r'<input type="radio" name="list" value="(\w+)"[^>]*><span>([^<]+)', html)
    assert [name.strip() for _, name in labels] == ["Total Market", "Nifty 1000", "Nifty 500", "Smaller"]
    assert labels[2][0] in ("n500", "nifty_500")


def test_every_page_writes_and_reads_the_same_word():
    if NODE is None:
        pytest.skip("node is not installed")
    line = next(x for x in THEME.splitlines() if x.startswith("const listWord="))
    asked = ["nifty500", "NIFTY500", "n500", "nifty_500", "500", "nifty501", ""]
    done = subprocess.run([NODE, "-e", f"globalThis.location={{search:''}};{line}console.log(JSON.stringify([['tm','n1000','n500','small'].map(listWord),{json.dumps(asked)}.map(listAsked)]))"],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-500:]
    assert json.loads(done.stdout) == [["total", "nifty1000", "nifty500", "small"], ["n500"] * 5 + [None, None]]


def test_four_whole_names_have_room_on_a_small_phone():
    """Measured with the site's letters: one row from 320 px on. Without the narrower letters the last name stands outside at 360 px."""
    css = (pages.STATIC / "theme.css").read_text(encoding="utf-8")
    assert "@media (max-width:47.99em){.pick .seg{flex-wrap:wrap}}" in css
    assert re.search(r"max-width:23\.9em\)\{\.pick \.seg label>span\{font-stretch:88%", css) and re.search(r"max-width:22\.4em\)\{\.pick \.seg label>span\{font-stretch:78%", css)
