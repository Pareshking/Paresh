"""S164 (staleness audit): the domestic-institutions tile reads NSE's own DII file, which runs a few sessions
behind; the days after it come from NSE's provisional all-exchange report, named as such and never added into
NSE's own total (the two cover different exchanges)."""
import re

import pandas as pd

from src.ui.views import dashboard_home_view as d

ROWS = pd.DataFrame({"date": ["2026-11-19", "2026-11-20", "2026-11-20", "2026-11-23", "2026-12-01"],
                     "category": ["DII", "DII", "FII/FPI", "DII", "DII"],
                     "net": [-100.0, -4859.8, 10308.4, -2760.12, 50.0]})


def test_days_after_nse_s_last_are_read_from_the_provisional_report(monkeypatch):
    monkeypatch.setattr(d, "_read_csv", lambda *a, **k: ROWS)
    net, days = d._dii_provisional_after(pd.Timestamp("2026-11-19"))
    assert round(net, 2) == -7619.92
    assert [f"{x:%d}" for x in days] == ["20", "23"]          # not 19 Nov (NSE's), not December


def test_nothing_after_the_last_day_gives_none(monkeypatch):
    rows = pd.DataFrame({"date": ["2026-11-19"], "category": ["DII"], "net": [-100.0]})
    monkeypatch.setattr(d, "_read_csv", lambda *a, **k: rows)
    assert d._dii_provisional_after(pd.Timestamp("2026-11-19")) is None


def test_the_tile_names_the_provisional_days(monkeypatch):
    """The flows section is rendered with NSE's own DII file ending 19 Nov and the provisional report
    carrying 20 and 23 Nov; the DII tile names those days (S264 T03-016: this grepped one f-string of
    the view, which a tile no longer rendered also met)."""
    from src.engine import dashboard_insights as di

    monkeypatch.setattr(d, "_read_csv", lambda *a, **k: ROWS)
    f = di.Flows(as_of=pd.Timestamp("2026-11-28"), mtd=21000.0, month_rank=5, months_in_record=120,
                 prior_record=("Sep 2024", 50000.0), last20=21000.0, last20_is_record=False, streak=1,
                 before=-1000.0, before_selling_months=7, monthly=[("Oct", 1.0), ("Nov", 2.0)],
                 trail20=[1000.0, 2000.0, 3000.0], since=pd.Timestamp("2016-01-01"),
                 month_from=pd.Timestamp("2026-11-03"))
    dii = (pd.Timestamp("2026-11-03"), pd.Timestamp("2026-11-19"), -12000.0, 13, 8)
    text = re.sub(r"<[^>]+>", "", d.html_of(d.section_flows(f, None, dii)))
    tile = text[text.index("Domestic institutions, 3 to 19 Nov, on NSE"):]
    assert f"Provisional, all exchanges, 20 and 23 Nov: sold {d.cr(7619.92).lstrip('+')}" in tile


def test_out_of_the_filters_is_the_site_s_word():
    from src.engine.dashboard_insights import rank_trail_word
    from src.ui.missing_words import OUT
    assert rank_trail_word([None, None, None], 20)[0] == OUT


def test_the_long_file_names_its_revision_in_the_page_metrics(tmp_path, monkeypatch):
    """S214: which revision the Backtest read, and whether it was held or downloaded, is in the page's
    hidden metrics, so production's answer is read from the site."""
    from src.core import startup_metrics as metrics
    from src.loaders import nse_long
    # A fresh fact table for this test: the note used to stay in the process-wide metrics, and later
    # tests reading public_snapshot() saw this test's revision (S264 T03-016).
    monkeypatch.setattr(metrics, "_facts", {})
    f = tmp_path / "nse_long_close.parquet"
    f.write_bytes(b"x")
    (tmp_path / "nse_long_close.parquet.revision").write_text("r2:abcdef0123456789abcdef", encoding="utf-8")
    nse_long._note_source("nse_long_close.parquet", f, "held")
    assert metrics.public_snapshot()["facts"]["nse_long_close_revision"] == "r2:abcdef0123456789abcde held"
