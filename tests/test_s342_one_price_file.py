"""S342 A: one adjusted price file, 1997 to date (scripts/build_price_history.py, src/loaders/price_history.py), and the list of actions."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest
import yaml

from scripts import build_price_history as bh
from scripts import check_long_publish as clp
from scripts import r2_retention
from src.engine import early_history as eh
from src.core import config
from src.loaders import nse_early, nse_long, nse_prices, price_actions
from src.loaders import price_history as ph
from src.ui.views import backtest_view as bv

ROOT = Path(__file__).resolve().parents[1]
DAYS = pd.bdate_range("2006-01-02", "2011-12-30")
OLD, NEW = DAYS[DAYS < "2010-01-01"], DAYS[DAYS >= "2008-01-01"]


@pytest.fixture
def two(tmp_path):
    """(early closes, long closes): A split 1:2 in 2011, B is only in the long file, C ended in 2009, D has no session in both."""
    rng = np.random.default_rng(342)
    px = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, .02, (len(DAYS), 4)), axis=0)), index=DAYS, columns=list("ABCD"))
    early = px.loc[OLD, ["A", "C", "D"]].copy()
    early.loc["2009-03-10":"2009-03-12", "A"] = np.nan
    early.loc["2007-01-01":, "D"] = np.nan
    early.loc["2009-06-01":, "C"] = np.nan
    long = px.loc[NEW, ["B", "A", "D"]].copy()
    long["A"] *= .5
    long.loc["2009-03-05":"2009-03-12", "A"] = np.nan          # 5, 6 and 9 Mar: BSE dealt in it, only the early file has them
    long.loc[:"2010-12-31", "D"] = np.nan
    return early.astype("float32"), long.astype("float32")


def _build(two, folder: Path, **report) -> dict:
    early, long = two
    folder.mkdir(exist_ok=True)
    early.to_parquet(folder / ph.EARLY_CLOSE)
    (early * 0 + 7).assign(ALL=1000.0).astype("float32").to_parquet(folder / ph.EARLY_VALUE)
    return bh.build(long, (long * 0 + 3).astype("float32"), {"last_session": str(NEW[-1].date()), "symbols_priced": 3, "built": "x", **report}, folder, folder)


@pytest.fixture
def published(two, tmp_path, monkeypatch):
    _build(two, tmp_path)
    monkeypatch.setattr(nse_long, "_fetch", lambda name, *_a, **_k: tmp_path / name)
    return tmp_path


def test_an_early_price_is_on_todays_basis_and_none_is_lost(two):
    early, long = two
    out, facts = bh.close(early, long)
    np.testing.assert_allclose(out.loc["2006", "A"], early.loc["2006", "A"] * .5, rtol=1e-6)
    pd.testing.assert_series_equal(out.loc[NEW, "B"], long["B"], check_names=False, check_freq=False, check_index_type=False)
    assert facts["days_of_2008_and_2009_only_the_early_file_has"] == {"A": 3} and out.loc["2009-03-10":"2009-03-12", "A"].isna().all()
    np.testing.assert_allclose(out.loc["2009-03-05":"2009-03-09", "A"], early.loc["2009-03-05":"2009-03-09", "A"] * .5, rtol=1e-6)
    assert facts["no_session_to_scale_by"] == {"D": {"last_early": "2006-12-29", "first_long": "2011-01-03"}}
    assert facts["companies_that_ended_before_2010"] == 1 and facts["sessions"] == len(DAYS) and facts["companies"] == 4
    assert facts["the_two_files_in_2008_and_2009"]["largest_difference"] < 1e-6


def test_it_equals_what_the_page_joined_at_run_time(two):
    early, long = two
    out, _ = bh.close(early, long)
    old, _ = eh.join_close(early, long)
    new, _ = eh.join_close(out.loc[out.index < eh.JOIN, early.columns], out.loc[NEW, long.columns])
    pd.testing.assert_frame_equal(new[old.columns], old, check_freq=False, check_index_type=False, check_names=False, rtol=1e-6)


def test_a_share_back_after_a_gap_is_on_todays_basis(two):
    """D is halved by a split after it came back: its early prices are too, once a sourced row says nothing happened in the gap."""
    early, long = two
    first, last = long["D"].first_valid_index(), early["D"].last_valid_index()
    then = float(long.at[first, "D"])
    long["D"] *= .5
    row = pd.DataFrame([("D", str(last.date()), str(first.date()), then, 1.0)], columns=["ticker", "last_early", "first_long", "close_then", "factor_in_gap"])
    got, facts = bh.close(early, long, gaps=row)
    assert got["D"].loc[:last].dropna().to_numpy() == pytest.approx(early["D"].dropna().to_numpy() * .5, rel=1e-5)
    assert facts["scaled_across_a_gap"] == {"D": .5} and not facts["no_session_to_scale_by"]
    got, facts = bh.close(early, long, gaps=row.assign(first_long="2011-02-01"))      # another gap: named, not scaled
    assert facts["no_session_to_scale_by"].keys() == {"D"} and got.at[last, "D"] == pytest.approx(float(early.at[last, "D"]))


def test_every_gap_row_has_its_source():
    rows = pd.read_csv(bh.GAPS)
    assert not rows.isna().any().any() and rows["ticker"].is_unique and (rows["last_early"] < rows["first_long"]).all()


def test_nothing_is_written_when_an_action_is_in_one_file_only(two, tmp_path):
    early, long = two
    long.loc[:"2008-11-28", "A"] *= .995
    with pytest.raises(ValueError, match="A 0.5"):
        _build((early, long), tmp_path)
    assert not list(tmp_path.glob("nse_history_*"))


def test_a_build_that_would_lose_an_early_price_stops(two, monkeypatch):
    early, long = two
    monkeypatch.setattr(bh, "scale", lambda e, lng: (pd.DataFrame(0.0, index=e.index, columns=["A", "D"]), {}))
    with pytest.raises(ValueError, match="prices of the early file are not in the result"):
        bh.close(early, long)


def test_a_reader_from_2008_reads_one_of_the_two_blocks(published, two, monkeypatch):
    file = pq.ParquetFile(published / ph.CLOSE_FILE)
    assert file.metadata.num_row_groups == 2 and ph.blocks(file, first=ph.SPLIT) == [1] and ph.blocks(file, last=ph.SPLIT) == [0]
    asked = []
    real = pq.ParquetFile.read_row_groups
    monkeypatch.setattr(pq.ParquetFile, "read_row_groups", lambda self, groups, **k: asked.append(groups) or real(self, groups, **k))
    close, none, report = ph.load()
    assert asked == [[1]] and none is None and list(close.columns) == ["B", "A", "D"] and close.index[0] == NEW[0]
    assert report["symbols_priced"] == 3 and report["history"]["sessions"] == len(DAYS)
    old = ph.before_2010()
    assert list(old.columns) == ["A", "C", "D"] and old.index[-1] == OLD[-1] and old.attrs["revision"] == report["revision"]


def test_the_money_of_2008_and_2009_is_the_early_files(published):
    value = ph.load_value()
    assert "ALL" not in value and "C" not in value
    assert value.loc["2009-12-31", "A"] == 7 and value.loc["2010-01-01", "A"] == 3 and value.loc["2009-12-31", "B"] == 3
    old = ph.before_2010(ph.VALUE_FILE)
    assert (old["ALL"] == 1000).all() and nse_early.share(old)["A"].iloc[0] == pytest.approx(7000)


def _old(two, folder: Path) -> None:
    """The two files of today beside the one: what a reader gets with the setting off."""
    early, long = two
    early.to_parquet(folder / nse_early.CLOSE_FILE)
    (early * 0 + 7).assign(ALL=1000.0).astype("float32").to_parquet(folder / nse_early.VALUE_FILE)
    long.to_parquet(folder / nse_long.CLOSE_FILE)
    (long * 0 + 3).astype("float32").to_parquet(folder / nse_long.VALUE_FILE)
    (folder / nse_long.REPORT_FILE).write_text('{"built": "old"}')


@pytest.fixture
def both(two, published, monkeypatch):
    """Both makings on one disk; the fetch says which file was asked for."""
    _old(two, published)
    asked = []
    monkeypatch.setattr(nse_long, "_fetch", lambda name, *_a, **_k: asked.append(name) or published / name)
    monkeypatch.setattr(nse_long, "_from_r2", lambda name, cache, *a, **k: (asked.append(name) or published / name, None))
    return asked


def _set(monkeypatch, on: bool) -> None:
    monkeypatch.setattr(config, "ONE_PRICE_FILE", on)
    for read in (bv._long_file, bv._early_close, bv._early_value, bv._long_value):
        read.clear()


def _frames():
    return bv._early_frames(bv._early_close(), bv._long_file()[0], list("ABCD"), .5, 0.0)


def test_every_reader_gets_the_one_file_by_the_doors_it_used(both, two, monkeypatch):
    """S402: one setting behind nse_long and nse_early, so no page or job has a way of its own to the prices."""
    early, long = two
    _set(monkeypatch, True)
    close, value, report = nse_long.load()
    assert set(both) == {ph.CLOSE_FILE, ph.VALUE_FILE} and report["history"]["companies"] == 4
    assert list(close) == list(long) and close.index[0] == NEW[0] and list(value) == list(long)
    pd.testing.assert_frame_equal(nse_long.load_columns(["A", "C", "X"], start="2010-06-01"), close[["A"]]["2010-06-01":])
    assert nse_long.load_columns(["C"]) is None, "C ended before 2010: no reader of the years from 2008 is given it"
    pd.testing.assert_frame_equal(nse_long.load_value(), value)
    assert list(nse_early.close()) == list(early) and "ALL" in nse_early.value()
    assert nse_long.names(Path("/nowhere")) == []
    both.clear()
    _set(monkeypatch, False)
    assert nse_long.load()[2] == {"built": "old"} and nse_early.close() is not None and nse_long.load_value() is not None
    nse_long.load_columns(["A"])
    assert not set(both) & set(ph.R2_DATASETS)


def test_the_names_on_disk_are_those_of_the_file_the_site_reads(both, published, two, monkeypatch):
    _set(monkeypatch, True)
    assert nse_long.held_closes(published) == ph.CLOSE_FILE and nse_long.names(published) == ["B", "A", "D"]
    _set(monkeypatch, False)
    assert nse_long.held_closes(published) == nse_long.CLOSE_FILE and nse_long.names(published) == ["B", "A", "D"]
    _set(monkeypatch, True)
    (published / ph.CLOSE_FILE).unlink()
    assert nse_long.held_closes(published) == nse_long.CLOSE_FILE


def test_the_night_takes_the_one_file_for_a_file_its_page_names_hold(published, monkeypatch):
    """S402: a page that opens a file the night does not know is left out, and the site would make every page itself (scripts/newlook_night.py)."""
    from scripts import newlook_night as night

    for on in (True, False):
        _set(monkeypatch, on)
        assert nse_long.held_closes(published) in night.OWN


def test_the_run_is_the_same_on_the_one_file_as_on_the_two(both, monkeypatch):
    _set(monkeypatch, False)
    old = _frames()
    _set(monkeypatch, True)
    new = _frames()
    pd.testing.assert_frame_equal(new[0][old[0].columns], old[0], check_freq=False, check_index_type=False, check_names=False, rtol=1e-6)
    pd.testing.assert_frame_equal(new[1][old[1].columns], old[1], check_freq=False, check_index_type=False, check_names=False)
    assert new[2] == old[2]


def test_while_the_one_file_cannot_be_had_the_old_two_are_read(both, published, monkeypatch):
    """Between the merge and the first build the file is on neither R2 nor the release: no page may lose its prices (S388)."""
    _set(monkeypatch, False)
    old = nse_long.load()[0], nse_long.load_value(), nse_early.close(), nse_early.value(), nse_long.load_columns(["A"])
    for name in ph.R2_DATASETS:
        (published / name).unlink()
    _set(monkeypatch, True)
    new = nse_long.load()[0], nse_long.load_value(), nse_early.close(), nse_early.value(), nse_long.load_columns(["A"])
    for a, b in zip(old, new, strict=True):
        pd.testing.assert_frame_equal(a, b)


def test_two_blocks_of_two_builds_are_put_on_one_basis(published, two, monkeypatch):
    """The page keeps each block for an hour of its own: a split of the night between them is scaled by the join (early_history.join_close)."""
    _set(monkeypatch, True)
    before = bv._early_close()
    early, long = two
    long = long.copy()
    long["A"] *= .2                                              # A split again overnight
    _build((early, long), published)
    after = bv._long_file()
    assert before.attrs["revision"] != after[2]["revision"]
    joined, _ = eh.join_close(before, after[0])
    whole, _ = eh.join_close(ph.before_2010(), after[0])
    pd.testing.assert_frame_equal(joined, whole, rtol=1e-6)


def test_a_smaller_or_mixed_file_is_not_published(two, tmp_path):
    early, long = two
    _build(two, tmp_path / "old")
    _build(two, tmp_path / "new")
    assert clp.history_problems(tmp_path / "new", tmp_path / "old") == []
    assert clp.history_problems(tmp_path / "new", tmp_path / "none", first_build=True) == [] != clp.history_problems(tmp_path / "new", tmp_path / "none")
    _build((early, long.iloc[:-1]), tmp_path / "short")
    assert "sessions" in clp.history_problems(tmp_path / "short", tmp_path / "old")[0]
    (tmp_path / "short" / ph.VALUE_FILE).write_bytes((tmp_path / "old" / ph.VALUE_FILE).read_bytes())
    assert "not of one build" in clp.history_problems(tmp_path / "short", tmp_path / "old")[0]


def test_a_close_of_the_long_file_that_is_another_here_stops_the_publish(two, tmp_path):
    """The Saturday audits read the long file: they speak for this one only while it holds the very same closes."""
    _build(two, tmp_path)
    early, long = two
    long.to_parquet(tmp_path / nse_long.CLOSE_FILE)
    assert clp.history_problems(tmp_path, tmp_path) == []
    long = long.copy()
    long.iloc[700, 0] *= 1.0001
    long.to_parquet(tmp_path / nse_long.CLOSE_FILE)
    assert clp.history_problems(tmp_path, tmp_path) == [f"1 closes of {nse_long.CLOSE_FILE} are others in {ph.CLOSE_FILE}, or not in it: the audits would not speak for it"]


def test_a_close_of_nought_stops_the_publish(two, tmp_path):
    early, long = two
    _build(two, tmp_path / "old")
    long = long.copy()
    long.iloc[700, 0] = 0.0
    _build((early, long), tmp_path / "new")
    assert clp.history_problems(tmp_path / "new", tmp_path / "old") == [f"{ph.CLOSE_FILE} has a close of nought or below for {long.columns[0]}"]


def test_the_job_publishes_it_with_the_long_file_before_anything_reads_it():
    steps = yaml.safe_load((ROOT / ".github/workflows/nse_long_prices.yml").read_text(encoding="utf-8"))["jobs"]["build"]["steps"]
    at = {s["id"]: i for i, s in enumerate(steps) if s.get("id")}
    assert at["size"] < at["reads"] < at["history"] < at["release"] < at["r2"] < at["breadth"]
    build = steps[at["history"]]
    assert build["continue-on-error"] is True and build["run"].index("build_price_history.py") < build["run"].index("--history")
    assert "nse_history_close.parquet" in steps[at["release"]]["run"] and "prices/nse_history_${kind}" in steps[at["r2"]]["run"]
    assert not any("delete-asset" in s.get("run", "") and "history" in s.get("run", "") for s in steps)
    said = next(s for s in steps if s.get("name") == "Say when the one price file was not published")["run"]
    assert "steps.reads.outputs.one" in said and "exit 1" in said
    for dataset in ph.R2_DATASETS.values():
        assert r2_retention.KEEP_LATEST_ONLY[dataset] == 2 and r2_retention.RETAINED_DATASETS[dataset] == f"archive/{dataset}"


# ── The list of actions ──────────────────────────────────────────────────────


@pytest.fixture
def listed():
    """A company with an early bonus and demerger, then a split, a payout and a correction of the long file."""
    days = pd.bdate_range("2007-01-01", "2012-12-31")
    base = pd.Series(np.linspace(400, 500, len(days)), index=days)
    steps = {"2007-03-01": .5, "2007-06-01": .8, "2011-02-01": .2, "2012-02-01": .75, "2012-06-01": .9}
    traded = base.copy()
    for day, f in steps.items():
        traded[traded.index >= day] *= f
    early = pd.DataFrame({"company": "A", "date": days, "close": traded.to_numpy()}).query("date < '2010-01-01'")
    early["factor"] = [np.prod([f for d, f in steps.items() if pd.Timestamp(d) > t and d < "2010"]) for t in early["date"]]
    table = pd.DataFrame({"date": pd.to_datetime(["2007-03-01", "2007-06-01"]), "ticker": "A", "factor": [.5, float(traded["2007-06-01"] / traded["2007-05-31"])],
                          "action": ["bonus 1:1", "demerger of its paper business"], "source": ["a list", "a report"], "note": [np.nan, "F99"]})
    early["factor"] = [np.prod([r.factor for r in table.itertuples() if r.date > t]) for t in early["date"]]
    before = float(traded["2012-01-31"])
    nse = pd.DataFrame({"symbol": "A", "series": "EQ", "kind": ["split", "dividend"], "ex_date": pd.to_datetime(["2011-02-01", "2012-02-01"]),
                        "purpose": ["Face Value Split Rs 10 To Rs 2", f"Dividend Rs {before * .25:.2f} Per Share"], "price_factor": [.2, np.nan]})
    notes = {"corrections": [{"symbol": "A", "before": "2012-06-01", "factor": .9, "evidence": "Bonus 1:9 no list has (F77)"}]}
    raw = traded[traded.index >= "2008-01-01"].to_frame("A")
    return early, table, nse, notes, raw


def _merged(listed):
    early, table, nse, notes, raw = listed
    detail: dict = {}
    close, _ = nse_prices.adjusted_close(raw, nse, ["A"], notes=notes, detail=detail)
    demergers = pd.DataFrame(columns=["symbol", "ex_date", "ratio", "source"])
    rows = price_actions.merge(price_actions.early_rows(table, early, {"A": "A"}), price_actions.long_rows(detail, nse, notes, demergers, ["A"]), {"A": raw.index[0]})
    whole, _ = bh.close((early.set_index("date")["close"] * early.set_index("date")["factor"]).to_frame("A").astype("float32"), close)
    printed = pd.concat([early.set_index("date")["close"], raw["A"]])
    return rows, whole, printed[~printed.index.duplicated()].to_frame("A").reindex(whole.index)


def test_the_rows_give_every_factor_of_the_file(listed):
    rows, whole, printed = _merged(listed)
    assert list(rows.columns) == price_actions.COLUMNS and rows["taken_out"].sum() == 5
    assert rows["file"].tolist() == ["early", "early", "long", "long", "long"] and rows["finding"].tolist() == ["", "F99", "", "", "F77"]
    assert rows["kind"].tolist() == ["bonus", "demerger", "split", "dividend", "bonus"] and rows["per_cent"].iloc[3] == pytest.approx(25, abs=.05)
    assert rows["formula"].tolist() == ["the ratio in the terms", "C/P", "the ratio in the terms", "C/(C+D)", "as given"]
    paid = rows.iloc[3]
    assert paid["factor"] == pytest.approx(paid["close_ex"] / (paid["close_ex"] + paid["amount"])) and paid["close_before"] == printed["A"][:"2012-01-31"].iloc[-1]
    assert price_actions.unnamed(rows, whole.astype(float), printed).empty
    first = float(whole["A"].iloc[0] / printed["A"].iloc[0])
    assert float(rows.loc[rows["taken_out"], "factor"].prod()) == pytest.approx(first, rel=1e-5)


def test_the_formula_is_read_from_the_row():
    assert price_actions.formula_of("dividend", .85, 100, 90, 15) == "(P-D)/P" and price_actions.formula_of("dividend", 90 / 105, 100, 90, 15) == "C/(C+D)"
    assert price_actions.formula_of("dividend", .7, 100, 90, 15) == price_actions.formula_of("dividend", .85, 100, 90, np.nan) == "as given"


def test_a_step_without_a_row_is_named(listed):
    rows, whole, printed = _merged(listed)
    left = price_actions.unnamed(rows.drop(index=2), whole.astype(float), printed)
    assert left["session"].tolist() == [pd.Timestamp("2011-02-01")] and left["left_over"].iloc[0] == pytest.approx(.2, rel=1e-3)


def test_every_action_before_2010_has_a_kind_and_a_company():
    actions = pd.read_csv(ROOT / "nse_index_rebuild/pre2010/actions.csv", parse_dates=["date"])
    other = [w for w in actions["action"] if price_actions.kind_of(w) == "other"]
    assert len(other) <= 5, other          # three say only "taken out in the long file"


def test_the_rupees_of_a_payout_are_read_from_its_words():
    for words, rupees in (("special dividend of 1,000%, Rs 100 a share", "100"), ("special dividend of 40% (Rs 4 a share)", "4"), ("final dividend Rs 2.7, ex 2001-07-17", "2.7")):
        assert price_actions._RUPEES.search(words).group(1) == rupees


def test_the_report_of_a_build_travels_in_the_file(published):
    meta = json.loads(pq.read_schema(published / ph.CLOSE_FILE).metadata[ph.META])
    assert meta["ended"] == ["C"] and meta["report"] == json.loads((published / ph.REPORT_FILE).read_text())
