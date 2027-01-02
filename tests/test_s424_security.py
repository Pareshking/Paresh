"""S424: what a visitor or a link hands in never comes out as code on a page, and a workflow never puts a stranger's words into a shell line."""
from __future__ import annotations

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
BACKTEST = (ROOT / "static/newlook/pages/backtest/page.js").read_text(encoding="utf-8")


def test_the_rules_of_a_test_that_came_with_a_link_are_escaped_where_they_are_written():
    """A link "?tests=" holds names and rules of somebody else. The names were escaped, the rules stood raw in the button that copies them."""
    written = re.findall(r'data-r="\$\{(.*?)\}"', BACKTEST)
    assert len(written) == 2 and all(w.startswith("esc(") for w in written), written


def test_a_link_brings_only_what_can_be_a_test():
    line = next(x for x in BACKTEST.splitlines() if "L.slice(0,200).forEach" in x)
    refused = re.search(r"/\[(.*?)\]/\.test\(r\)", line)
    assert refused and all(sign in refused[1] for sign in "<>\"'&"), line[:300]


def test_no_shell_line_of_a_workflow_holds_words_a_stranger_can_write():
    """The title, the branch or the text of a pull request or an issue go through `env:`, never into `run:` itself."""
    bad = []
    for f in sorted((ROOT / ".github/workflows").glob("*.yml")):
        for name, job in yaml.safe_load(f.read_text(encoding="utf-8"))["jobs"].items():
            for step in job.get("steps", []):
                for said in re.findall(r"\$\{\{(.*?)\}\}", step.get("run") or ""):
                    if re.search(r"head_ref|inputs\.|\.(title|body|message|name|email|ref|label|login|head_branch|display_title)\b", said):
                        bad.append((f.name, name, said.strip()))
    assert not bad


def test_a_word_every_object_knows_is_no_list_and_no_set():
    """?list=constructor was taken for a list and Actions could not draw itself; ?test=1~set_constructor for a ready set (S424, step 2)."""
    from tests.test_s388_second_reader import cut, said

    theme = (ROOT / "static/newlook/theme.js").read_text(encoding="utf-8")
    line = next(x for x in theme.splitlines() if x.startswith("const listWord="))
    got = said("const location={search:''};" + line + "\nconst out=['constructor','toString','__proto__','small','TOTAL','nano'].map(x=>listAsked(x));", [{}])[0]
    assert got == [None, None, None, "small", "tm", "small"]
    unpack = cut("backtest", "function unpack(t)", "\nconst b64=")
    got = said("const RB={old:{}},SB={},BIG=[],valid=()=>true;" + unpack + "\nconst out=['1~set_constructor','1~set_old'].map(t=>unpack(t).d.set);", [{}])[0]
    assert got == [None, "old"]


def test_the_servers_refusal_is_printed_as_text():
    page = (ROOT / "static/newlook/pages/backtest/page.js").read_text(encoding="utf-8")
    assert "esc(m.words||'')" in page and "esc(cap(m.words))" in page
