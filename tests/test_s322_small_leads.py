"""S322: the small leads the 23 Dec audits passed on (docs/PENDING_ALL.md section G)."""
import importlib.util
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _script(name: str):
    spec = importlib.util.spec_from_file_location(f"s322_{name}", ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_SYMBOLCHANGE = (b"NAME OF THE COMPANY,OLD SYMBOL,NEW SYMBOL,EFFECTIVE DATE\n"
                 b"Acme Limited,ACME,ACMENEW,30-OCT-2019\n")


def test_g9_the_heading_row_of_nses_symbol_changes_is_not_a_change(tmp_path):
    from src.loaders.nse_identity import symbol_changes

    path = tmp_path / "symbolchange.csv"
    path.write_bytes(_SYMBOLCHANGE)
    assert symbol_changes(path)["old"].tolist() == ["ACME"]
    sync = _script("sync_nse_reference")
    rows = sync.parse_csv(_SYMBOLCHANGE, sync.HEADERLESS["symbolchange.csv"])
    assert [r["old_symbol"] for r in rows] == ["ACME"]


def test_g1_a_month_ending_on_a_weekend_counts_from_its_last_session():
    import pandas as pd

    from src.engine import market_questions as mq

    days = pd.bdate_range("2026-01-01", "2027-01-29")     # 30-31 Jan 2027 is a weekend
    close = pd.Series(100.0, index=days)
    close[close.index >= "2027-01-01"] = 200.0            # January stands far above the ten months
    friday = pd.Timestamp("2027-01-29")
    assert mq.last_month_end(close, friday) == friday
    assert mq.ten_month_gap(close, friday) == mq.ten_month_today(close, friday)
    assert mq.ten_month_gap(close, friday) > 50
    # A session still to come in the month, or a benchmark a day behind: December's reading.
    for at in ("2027-01-28", "2027-01-29"):
        behind = close.loc[:"2027-01-28"]
        assert mq.last_month_end(behind, pd.Timestamp(at)) == pd.Timestamp("2026-12-31")
        assert mq.ten_month_gap(behind, pd.Timestamp(at)) == 0


def test_g3_a_newer_packs_emptied_recent_file_does_not_hide_the_checkouts_sessions(tmp_path, monkeypatch):
    import pandas as pd

    from src.loaders import nse_indices as ni

    def rows(*days):
        return pd.DataFrame([{"date": pd.Timestamp(d), "key": "nifty_50", "close": 1.0, "pe": 1.0, "pb": 1.0,
                              "div_yield": 1.0, "derived": False} for d in days], columns=ni.COMPACT_COLUMNS)

    history, recent, pack = tmp_path / "h.parquet", tmp_path / "r.csv", tmp_path / "pack.csv"
    rows("2026-12-01").to_parquet(history, index=False)       # the checkout: not yet pulled
    rows("2026-12-02", "2026-12-03").to_csv(recent, index=False)
    rows().to_csv(pack, index=False)                          # the pack built after a --freeze
    monkeypatch.setattr(ni, "_pack", lambda p: pack)
    got = ni.read_compact(history=history, recent=recent, replaced_path=tmp_path / "none.csv")
    assert [f"{d:%d}" for d in got["date"]] == ["01", "02", "03"]
    assert got["derived"].tolist() == [False] * 3


def test_g6_nses_earnings_review_is_named_once_it_is_due_and_not_held():
    import pandas as pd

    from src.engine import earnings_review as er

    held = pd.DataFrame([{"quarter": "Q1FY27", "issue": "Q1FY27", "index": "Nifty 50", "measure": "pat_agg_yoy",
                          "value_pct": 1.0, "published": "2026-09-16", "pdf_url": "x"}])
    assert er.overdue_review("2026-12-28", held) is None                # 30 Sep + 90 days is 29 Dec
    assert er.overdue_review("2026-12-29", held) == "Q2FY27"
    q4 = held.assign(quarter="Q4FY27", issue="Q4FY27")
    assert er.overdue_review("2027-09-28", q4) == "Q1FY28"
    script = (ROOT / "scripts" / "screener_earnings.py").read_text(encoding="utf-8")
    assert "_rules.overdue_review(today)" in script and "::warning::NSE's Corporate Earnings Review" in script


def test_g10_a_ranked_stock_ss_had_no_prices_for_is_asked_again_each_week(tmp_path, monkeypatch):
    import json

    sync = _script("sync_ss")
    asked = []

    def history(symbol, pages, **kw):
        asked.append(symbol)
        raise sync.ss.SSError(f"{symbol}: no prices")

    monkeypatch.setattr(sync.ss, "fetch_history", history)
    monkeypatch.setattr(sync.time, "sleep", lambda s: None)
    monkeypatch.setattr(sync, "universe", lambda: ["RANKED", "OTHER"])
    monkeypatch.setattr(sync, "ranked_names", lambda: {"RANKED"})
    monkeypatch.setattr(sync.ss, "INDEX_SYMBOLS", [])
    gone = {s: "SSError: x: no prices" for s in ("RANKED", "OTHER")}
    (tmp_path / "manifest.json").write_text(json.dumps({"symbols": {}, "failed": gone}))
    run = ["--stale-hours", "12", "--delay", "0", "--out", str(tmp_path)]
    assert sync.main(run) == 0 and asked == ["RANKED"]     # still none: not a failed run
    assert sync.main(run) == 0 and asked == ["RANKED"]     # the next round leaves it


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
@pytest.mark.parametrize("cells,ascending", [
    # Both show "2.00": the stored figures decide.
    ([("2.00", "2.004"), ("2.00", "1.996")], [1, 0]),
    ([("6 Nov 2026", None), ("Oct 2026", None), ("Apr 2026", None)], [2, 1, 0]),
    ([("28 Nov 2026 · 98%", None), ("5 Dec 2026 · 99%", None)], [0, 1]),
])
def test_g12_a_framed_table_sorts_by_what_the_cell_holds(cells, ascending):
    from src.ui import theme

    stub = ("let ready; const out = [];\n"
            f"const rows = {json.dumps(cells)}.map(([t, v], i) => ({{i, children: [{{innerText: t,"
            " querySelector: () => null, getAttribute: () => v}]}));\n"
            "const th = {addEventListener: (e, f) => { th.click = f; }, querySelector: () => null, setAttribute() {},"
            " removeAttribute() {}, appendChild() {}};\n"
            "const tbody = {querySelectorAll: () => rows, appendChild: r => out.push(r.i)};\n"
            "const table = {querySelectorAll: () => [th], querySelector: () => tbody};\n"
            "globalThis.document = {addEventListener: (e, f) => { ready = f; }, querySelector: () => table,"
            " createElement: () => ({})};\n")
    body = theme._SORT_SCRIPT.split("<script>", 1)[1].split("</script>", 1)[0]
    script = stub + body + "\nready(); th.click(); console.log(JSON.stringify(out));"
    got = subprocess.run([shutil.which("node"), "-e", script], capture_output=True, text=True, check=True).stdout
    assert json.loads(got) == ascending


def test_g12_a_figures_cell_carries_its_stored_value():
    import numpy as np

    from src.ui import theme

    assert theme._with_stored_value('<td class="td-right">2.00</td>', np.float64(1.996)).startswith(
        '<td data-v="1.996" class="td-right">')
    for val in ("1 Dec 2026", True, float("nan"), float("inf"), None):
        assert theme._with_stored_value('<td class="x">a</td>', val) == '<td class="x">a</td>'
