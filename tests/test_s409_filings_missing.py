"""S409: the parts of the filed profits (nse_result_parts.csv) missing, empty or with its heading alone: the one profit rule counts on our own file."""
import pandas as pd
import pytest

from src.loaders import result_parts
from src.newlook.lib import profits


@pytest.mark.parametrize("text", [None, "", ",".join(result_parts.COLUMNS) + "\n", "not,a,table\n1,2,3\n"])
def test_without_the_filings_the_rule_counts_on_our_own_file(tmp_path, text):
    ours = pd.read_csv(profits.QUARTERS).query("symbol == 'ITC'")
    ours.to_csv(tmp_path / "screener_quarters.csv", index=False)
    if text is not None:
        (tmp_path / result_parts.FILE.name).write_text(text, encoding="utf-8")
    q = profits.read(tmp_path / "screener_quarters.csv")
    assert len(q) == len(ours) and "f_net" not in q
    got = profits.counted(q)
    assert not got["told"].any() and got["core"].equals(got["ours"])
    end = q["quarter_end"].max()
    assert result_parts.known({"ITC"}, end, tmp_path / result_parts.FILE.name)[0] == 0
    assert set(profits.growth(q, end).columns) == set(profits.growth(q, None).columns)


def test_without_any_result_four_quarters_together_are_an_empty_table(tmp_path):
    q = profits.read(tmp_path / "screener_quarters.csv")
    assert q.empty and profits.quarter_of(q, "2026-12-31") is None
    assert len(profits.wide(q).four().index) == 0
