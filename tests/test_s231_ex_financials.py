"""S231 (owner, 25 Nov 2026; decided by benchmark, owner to confirm): Indices earnings with and without financials."""
from __future__ import annotations

import pandas as pd
import pytest

from src.engine import earnings_review as er
from src.ui.views import indices_view as iv
from src.ui.views.dashboard_home_view import html_of


def _two_scopes():
    """Nifty 500 rows for a complete Q1 FY27 and the Q2 FY27 still coming in, in both scopes."""
    rows = [{"quarter": q, "quarter_end": qe, "index": "Nifty 500", "measure": ms, "value_pct": v + bump,
             "members": 500 if scope == "all" else 400, "size": 500, "used": used, "complete": done, "scope": scope,
             "unclassified": 0, "as_of": "2026-11-28"}
            for scope, v in (("all", 12.0), ("ex_financials", 9.0))
            for q, qe, done, used, bump in (("Q1FY27", "2026-06-30", True, 495, 0.0),
                                            ("Q2FY27", "2026-09-30", False, 149, 1.0))
            for ms in ("pat_xoi_agg_yoy", "sales_agg_yoy")]
    return pd.DataFrame(rows)


def test_each_reader_takes_its_scope_from_a_small_file():
    """The readers on a fixture (S264 T03-023), so the rule is tested apart from the committed file."""
    df = _two_scopes()
    assert er.ours(df).values["Nifty 500"]["pat_agg_yoy"] == 12.0
    assert er.ours(df, scope="ex_financials").values["Nifty 500"]["pat_agg_yoy"] == 9.0
    assert er.partial(df, scope="ex_financials").values["Nifty 500"]["pat_agg_yoy"] == 10.0
    old = df[df["scope"] == "all"].drop(columns=["scope", "unclassified"])     # a file from before S231
    assert er.ours(old).values == er.ours(df).values and er.ours(old, scope="ex_financials") is None


@pytest.mark.live_data
def test_the_stored_file_pairs_every_all_row_with_an_ex_financials_row():
    """The committed file's invariants (rewritten weekly): both scopes, row for row, fewer members without
    financials, and few members unclassified."""
    df = pd.read_csv(er.OURS_PATH)
    assert set(df["scope"]) == {"all", "ex_financials"}
    a, x = df[df["scope"] == "all"], df[df["scope"] == "ex_financials"]
    assert len(a) == len(x)
    k = ["quarter", "index", "measure"]
    both = a.merge(x, on=k, suffixes=("_a", "_x"))
    assert len(both) == len(a)
    assert (both["members_x"] < both["members_a"]).all()          # every index holds some financials
    # a past member the classification file does not name stays in (1 of the 750's members in six quarters)
    assert (df["unclassified"] <= 0.01 * df["size"]).all()


@pytest.mark.live_data
def test_readers_take_a_scope_and_a_file_without_one_reads_as_all():
    old = pd.read_csv(er.OURS_PATH)
    old = old[old["scope"] == "all"].drop(columns=["scope", "unclassified"])
    assert er.ours(old).values == er.ours(scope="all").values
    assert er.ours(old, scope="ex_financials") is None
    assert er.ours(scope="ex_financials").values["Nifty 500"] != er.ours().values["Nifty 500"]


@pytest.mark.live_data
def test_the_page_says_which_companies_it_counts():
    lt = er.ours(scope="ex_financials")
    doc = html_of(iv.section_earnings(lt, None, "ex_financials"))
    assert "profit without financials" in doc and "Profit, all but financials" in doc
    assert "macro sector Financial Services (banks, NBFCs" in doc
    plain = html_of(iv.section_earnings(er.ours(), None))
    assert "without financials" not in plain.lower() and "Profit, all companies" in plain
