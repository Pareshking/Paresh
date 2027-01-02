"""Places where two figures of one thing stood beside each other on the new pages (S401, account A's look at every page, 1 January 2027)."""
import json
import re
import shutil
import subprocess
from pathlib import Path

import pandas as pd
import pytest

from src.newlook.lib import share_past as sp

PAGES = Path(__file__).resolve().parents[1] / "static" / "newlook" / "pages"
NODE = shutil.which("node")


def _js(page: str) -> str:
    return (PAGES / page / "page.js").read_text(encoding="utf-8")


@pytest.mark.skipif(NODE is None, reason="node is not here")
def test_a_price_in_times_of_profit_rounds_as_the_lists_do():
    """The exchange gives 20.65 for the Nifty 50. The list is sent 20.6501 and said 20.7; the picture is sent 20.65, which toFixed makes 20.6."""
    tm = re.search(r"const capOf=.*?;", _js("indices"), re.S)[0]
    tm = re.sub(r"/\*.*?\*/", "", tm, flags=re.S)
    code = f"const HELD={{rec:{{a:{{cap:100}}}}}};{tm}console.log(JSON.stringify([20.65,20.6501,20.64,8.05,100].map(v=>tm('a',v))))"
    assert json.loads(subprocess.run([NODE, "-e", code], capture_output=True, text=True, check=True).stdout) == ["20.7", "20.7", "20.6", "8.1", "over 100"]


def test_the_sizes_picture_counts_in_points_as_the_sentence_beside_it():
    """-3.14% against -0.62% is 2.5 points behind; one divided by the other is 2.6%."""
    d = pd.bdate_range("2025-12-31", periods=3)
    own, market = pd.Series([100, 105, 96.86], index=d), pd.Series([200, 204, 198.76], index=d)
    assert sp.points_ahead(own, market, d[0]).round(2).tolist() == [0.0, 3.0, -2.52]
    assert sp.points_ahead(own[1:], market, d[0]).empty                 # no level a year ago: no line
    words = _js("market")
    assert "hang('c-against',{beside:1,pt:1" in words                   # and the picture says points, not %


def test_the_order_of_a_table_is_one_the_reader_can_see():
    """Data sorted the stuck shares by a third count it does not show, Actions by the smaller of two columns without saying so."""
    assert "D.stuck.map(q=>[safe(q[1]),q[2],q[3]" in _js("data")           # in the order data.at_the_lowest gives: longest first, the first column (S444)
    assert "The first column is the smaller of its two falls, and the rows stand in its order" in _js("actions")


def test_a_picture_is_not_told_by_dark_and_light():
    """By night the larger part is the darker one."""
    assert not re.search(r"the (?:darker|lighter) (?:one|bar|part)", "".join(f.read_text(encoding="utf-8") for f in PAGES.glob("*/page.*")))
