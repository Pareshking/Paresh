"""S264 batch B (4 Dec 2026): one test per finding fixed in code, each failing on 97722ce.

X00-001 the header docstring says what the QA checks send; C11-030 nse_collect's run_check takes no Yahoo
path; C01-013 importing the settings makes no folder, and the market-cap cache makes its own; C02-026 the
index-closes export finds rows the frozen history lacks or holds with other values; C04-046 a freeze bundle
stores run_backtest's defaults and replays under them; C04-050 a unit for every percent-like column
run_backtest returns; C14-023 the mid-breadth volatility gate ranks within the day's members; C10-047
TradingView's label changes kept with their date, and the cap reads the label in force at each signal.
"""
from __future__ import annotations

import ast
import importlib.util
import inspect
import os
import subprocess
import sys
import textwrap
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]


def _calls_with(path: Path, func: str) -> list[ast.Call]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return [n for n in ast.walk(tree) if isinstance(n, ast.Call)
            and ((isinstance(n.func, ast.Name) and n.func.id == func)
                 or (isinstance(n.func, ast.Attribute) and n.func.attr == func))]


# ── X00-001: the QA checks send a browser User-Agent; the docstring said they name themselves ────────

def test_the_header_docstring_says_the_qa_checks_send_a_browser_user_agent():
    from scripts import _streamlit_nav
    from src.core import http_headers

    doc = " ".join(http_headers.__doc__.split())
    assert "so the app's logs can tell them from readers" not in doc
    assert "QA_USER_AGENT" in doc and "do not name themselves" in doc
    # What it says is true: the checks' User-Agent is a browser's and carries no name of ours.
    assert "Chrome/136" in _streamlit_nav.QA_USER_AGENT
    assert "umiya" not in _streamlit_nav.QA_USER_AGENT.lower()


# ── C11-030: run_check's Yahoo argument, always None, is gone ────────────────────────────────────

def test_run_check_takes_the_nse_prices_and_the_screener_path_only():
    from scripts import nse_collect

    assert list(inspect.signature(nse_collect.run_check).parameters) == ["nse_prices", "screener_path"]
    calls = _calls_with(ROOT / "scripts" / "nse_collect.py", "run_check")
    assert calls and all(len(c.args) + len(c.keywords) == 2 for c in calls)


# ── C01-013: importing the settings creates no folder; the cache writer makes its own ────────────

def test_importing_the_settings_creates_no_data_folder(tmp_path):
    target = tmp_path / "never_made"
    env = {**os.environ, "UMIYA_DATA_DIR": str(target), "PYTHONDONTWRITEBYTECODE": "1"}
    code = f"import sys; sys.path.insert(0, {str(ROOT)!r}); import src.core.config as c; print(c.DATA_DIR)"
    out = subprocess.run([sys.executable, "-c", code], env=env, cwd=tmp_path, capture_output=True, text=True,
                         timeout=120)
    assert out.returncode == 0, out.stderr
    assert out.stdout.strip() == str(target)
    assert not target.exists()


def test_the_market_cap_cache_makes_its_folder_when_it_writes(tmp_path, monkeypatch):
    from datetime import date

    from src.loaders import mcap_loader

    cache = tmp_path / "missing" / "mcap_nse.parquet"
    monkeypatch.setattr(mcap_loader, "MCAP_PR_FILE", str(cache))
    monkeypatch.setattr(mcap_loader, "REPO_MCAP_FILE", str(tmp_path / "no_repo_file.csv"))
    monkeypatch.setattr(mcap_loader, "recent_trading_days", lambda *a, **k: [date(2026, 12, 3)])
    monkeypatch.setattr(mcap_loader, "_fetch_mcap_from_pr_zip", lambda td: {"TCS": 1.2e13})
    caps = mcap_loader.fetch_market_caps(["TCS"], force_refresh=True)
    assert caps["TCS"] == pytest.approx(1.2e13)
    assert cache.is_file()
    assert pd.read_parquet(cache)["TradeDate"].tolist() == ["2026-12-03"]


# ── C02-026: rows the frozen history lacks, or holds with other values, are found ────────────────

_HEAD = (b"Index Name,Index Date,Open Index Value,High Index Value,Low Index Value,Closing Index Value,"
         b"Points Change,Change(%),Volume,Turnover (Rs. Cr.),P/E,P/B,Div Yield\n")


def test_rows_dated_within_the_frozen_history_that_it_lacks_or_differs_on_are_named(tmp_path):
    from src.loaders import nse_indices as ni

    keys = {"nifty_50": "nifty_50"}
    frozen = ni.parse_file(_HEAD + b"Nifty 50,19-11-2026,-,-,-,25700.00,1,1,1,1,21.0,3.6,1.3\n"
                                   b"Nifty 50,20-11-2026,-,-,-,25800.60,1,1,1,1,21.02,3.6,1.3\n", keys)
    h, r = tmp_path / "h.parquet", tmp_path / "r.csv"
    ni.write_compact(frozen, freeze=True, history=h, recent=r)
    assert ni.unfrozen_changes(frozen, history=h).empty
    # The store later gains an older session and a corrected close, and a new session after the history.
    store = ni.parse_file(_HEAD + b"Nifty 50,18-11-2026,-,-,-,25650.00,1,1,1,1,20.9,3.6,1.3\n"
                                  b"Nifty 50,19-11-2026,-,-,-,25700.00,1,1,1,1,21.0,3.6,1.3\n"
                                  b"Nifty 50,20-11-2026,-,-,-,25811.00,1,1,1,1,21.02,3.6,1.3\n"
                                  b"Nifty 50,23-11-2026,-,-,-,25900.10,1,1,1,1,21.10,3.6,1.3\n", keys)
    got = ni.unfrozen_changes(store, history=h)
    assert [(d.strftime("%Y-%m-%d"), k, w) for d, k, w in got.itertuples(index=False)] == [
        ("2026-11-18", "nifty_50", "new"), ("2026-11-20", "nifty_50", "changed")]
    assert ni.unfrozen_changes(store, history=tmp_path / "absent.parquet").empty


def _export(tmp_path, monkeypatch, capsys, held_text: bytes, store_text: bytes, *flags: str):
    """The export script on a frozen history made from `held_text` and a store of `store_text`."""
    import importlib.util

    from src.loaders import nse_indices as ni

    spec = importlib.util.spec_from_file_location("export_ni", ROOT / "scripts" / "export_nse_indices_compact.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    keys = {"nifty_50": "nifty_50"}
    monkeypatch.setattr(mod.ni, "COMPACT_HISTORY", tmp_path / "h.parquet")
    monkeypatch.setattr(mod.ni, "COMPACT_RECENT", tmp_path / "r.csv")
    ni.write_compact(ni.parse_file(_HEAD + held_text, keys), freeze=True,
                     history=tmp_path / "h.parquet", recent=tmp_path / "r.csv")
    ni.parse_file(_HEAD + store_text, keys).to_parquet(tmp_path / "s.parquet", index=False)
    monkeypatch.setattr(sys, "argv", ["x", "--store", str(tmp_path / "s.parquet"), *flags])
    capsys.readouterr()
    return mod.main(), capsys.readouterr().out


_HELD = (b"Nifty 50,19-11-2026,-,-,-,25700.00,1,1,1,1,21.0,3.6,1.3\n"
         b"Nifty 50,20-11-2026,-,-,-,25800.60,1,1,1,1,21.02,3.6,1.3\n")
_NEXT = b"Nifty 50,23-11-2026,-,-,-,25900.10,1,1,1,1,21.10,3.6,1.3\n"


def test_a_changed_or_new_row_inside_the_frozen_history_is_refused_and_the_rest_written(tmp_path, monkeypatch,
                                                                                     capsys):
    store = (b"Nifty 50,18-11-2026,-,-,-,25650.00,1,1,1,1,20.9,3.6,1.3\n"
             + _HELD.replace(b"25800.60", b"25811.00") + _NEXT)
    code, out = _export(tmp_path, monkeypatch, capsys, _HELD, store)
    assert code == 3
    errors = [x for x in out.splitlines() if x.startswith("::error::")]
    assert "nifty_50 2026-11-18: not held -> close 25650.00" in errors[0]
    assert "nifty_50 2026-11-20: close 25800.6 -> 25811.0" in errors[1]
    assert out.rstrip().splitlines()[-1].startswith("::error::2 row(s) refused")
    held = pd.read_parquet(tmp_path / "h.parquet")
    assert held["close"].tolist() == [25700.00, 25800.60]
    assert pd.read_csv(tmp_path / "r.csv")["date"].tolist() == ["2026-11-23"]


def test_a_change_of_under_a_paisa_is_not_refused_and_a_paisa_is(tmp_path, monkeypatch, capsys):
    code, out = _export(tmp_path, monkeypatch, capsys, _HELD, _HELD.replace(b"25800.60", b"25800.609") + _NEXT)
    assert code == 0 and "::error::" not in out
    code, out = _export(tmp_path, monkeypatch, capsys, _HELD, _HELD.replace(b"25800.60", b"25800.61") + _NEXT)
    assert code == 3


def test_a_freeze_takes_the_intended_correction(tmp_path, monkeypatch, capsys):
    store = _HELD.replace(b"25800.60", b"25811.00")
    code, out = _export(tmp_path, monkeypatch, capsys, _HELD, store, "--freeze")
    assert code == 0 and "::error::" not in out
    assert pd.read_parquet(tmp_path / "h.parquet")["close"].tolist() == [25700.00, 25811.00]


def test_the_indices_job_fails_for_a_refusal_only_after_the_commit():
    import yaml

    job = yaml.safe_load((ROOT / ".github" / "workflows" / "nse_indices.yml").read_text(encoding="utf-8"))
    steps = job["jobs"]["collect"]["steps"]
    names = [s.get("name", "") for s in steps]
    fail = names.index("Fail when a change to a stored or frozen figure was refused")
    assert fail == len(steps) - 1 > names.index("Commit the app's copy")
    assert steps[fail]["if"] == "steps.compact.outputs.refused == '1' || steps.collect.outputs.restated != ''"
    assert steps[names.index("Add the new sessions (refuses to change a stored close)")]["id"] == "collect"
    write = steps[names.index("Write the app's copy (sessions after the frozen history file)")]
    assert write["id"] == "compact" and "refused=1" in write["run"]


# ── C04-046: a bundle stores run_backtest's defaults, and replays under them ─────────────────────

def _bundle(**extra) -> bytes:
    from src.engine import freeze_bundle as fb
    from src.engine.track_record import TRACK_RECORD_CONFIG, run_backtest_kwargs

    idx = pd.bdate_range("2026-10-01", periods=5)
    frame = pd.DataFrame({"AAA": np.linspace(100, 104, 5)}, index=idx)
    return fb.build(system="750", month="2026-10", as_of=idx[-1], frame=frame,
                    benchmark=pd.Series(np.linspace(10, 11, 5), index=idx), membership=None,
                    screener_store=b"", screener_source="test", kwargs=run_backtest_kwargs(TRACK_RECORD_CONFIG),
                    sector_map={"AAA": "Banks"}, actions=[], backtest_months=1, cfg={}, fingerprint="f",
                    results={}, book=[], code_sha="c", **extra)


def test_a_bundle_stores_the_defaults_the_freeze_did_not_pass():
    from src.engine import freeze_bundle as fb

    meta = fb.read(_bundle())["meta"]
    assert meta["bundle_version"] >= 2
    defaults = meta["run_backtest"]["defaults"]
    # A setting the record does not pass (fill_rule_from and gap_returns_from were, until it passed them).
    assert defaults["score_method"] == "sharpe"
    assert not set(defaults) & set(meta["run_backtest"]["kwargs"])
    assert not {"prices_hash", "sector_map", "sector_before", "backtest_months"} & set(defaults)
    assert not any(k.startswith("_") for k in defaults)


def test_replay_uses_the_stored_defaults_and_an_old_bundle_its_arguments_only(monkeypatch):
    from src.engine import backtester
    from src.engine import freeze_bundle as fb

    bundle = fb.read(_bundle())
    meta = bundle["meta"]
    meta["run_backtest"]["defaults"]["ath_min_years"] = 7.5  # not the code's: the stored one wins
    seen = {}

    class Seen(Exception):
        pass

    def spy(*args, **kwargs):
        seen.update(kwargs)
        raise Seen

    monkeypatch.setattr(backtester, "run_backtest", spy)
    with pytest.raises(Seen):
        fb.replay(bundle)
    assert seen["ath_min_years"] == 7.5
    assert isinstance(seen["weight_reset_months"], tuple)          # passed as a tuple, restored as one
    # A version 1 bundle stored no defaults: its arguments alone, the code's defaults for the rest, except a
    # rule added since that would reach its months, replayed as the code ran before it (S185 phase 2).
    old = {"as_of": meta["as_of"], "run_backtest": {k: v for k, v in meta["run_backtest"].items()
                                                    if k not in ("defaults", "tuple_defaults")}}
    after = (pd.Timestamp(meta["as_of"]) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    assert fb.run_kwargs(old) == {**meta["run_backtest"]["kwargs"],
                                  **{k: tuple(meta["run_backtest"]["kwargs"][k])
                                     for k in meta["run_backtest"]["tuple_kwargs"]},
                                  **{k: after for k in fb.AS_BEFORE_ADDED
                                     if k not in meta["run_backtest"]["kwargs"]}}


# ── C04-050: every percent-like column run_backtest returns has a stated unit ────────────────────

@pytest.fixture(scope="module")
def units_run():
    from src.engine.backtester import run_backtest
    from tests._synthetic import walk

    px = walk(760, 40, 7, end="2026-09-03", drift=0, vol=1, additive=True)
    return run_backtest("s264_units", px, top_n=20, rebal_freq=21, ema_period=20, high_pct=0.0, cost_bps=30.0,
                        buffer_n=30)


def test_every_percent_like_column_returned_has_a_unit(units_run):
    from src.engine.backtester import COLUMN_UNITS
    from src.ui.theme import percent_unit

    for table, units in COLUMN_UNITS.items():
        frame = units_run[table]
        assert isinstance(frame, pd.DataFrame) and set(units) <= set(frame.columns), table
        assert set(units.values()) <= {"fraction", "scaled"}
        # The table and the formatter agree, so a page prints each as it is stored.
        assert {c: percent_unit(c) for c in units} == units, table
    for name, frame in units_run.items():
        if isinstance(frame, pd.DataFrame):
            pct = {c for c in frame.columns if "%" in str(c) or percent_unit(c)}
            assert pct <= set(COLUMN_UNITS.get(name, {})), (name, pct - set(COLUMN_UNITS.get(name, {})))


def test_the_units_match_what_the_numbers_hold(units_run):
    m, lb, ct = units_run["monthly"], units_run["live_book"], units_run["closed_trades"]
    # Fractions: a month's net chains to the curve; a trade's return is exit over entry less one.
    eq = units_run["equity_curve"]
    assert (1 + m["Strategy Net"]).prod() == pytest.approx(eq.iloc[-1] / eq.iloc[0])
    assert (lb["Price Now"] / lb["Entry Price"] - 1).to_numpy() == pytest.approx(lb["Return %"].to_numpy())
    assert (ct["Exit Price"] / ct["Entry Price"] - 1).to_numpy() == pytest.approx(ct["Return %"].to_numpy())
    # Scaled: 30 bps of a turnover in percent is the cost drag in percent; a 1/20 weight reads 5.
    assert (m["Turnover %"] * 30 / 1e4).to_numpy() == pytest.approx(m["Cost Drag %"].to_numpy())
    assert ct["Entry Weight %"].max() == pytest.approx(100 / 20)
    assert 50 < lb["Weight %"].sum() <= 100 + 1e-9


# ── C14-023: the volatility gate ranks within the day's members with a close in the window ───────

def _research(name: str):
    research = ROOT / "scripts" / "research"
    if str(research) not in sys.path:
        sys.path.insert(0, str(research))
    spec = importlib.util.spec_from_file_location(f"research_{name}", research / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _gate_frames():
    idx = pd.bdate_range("2025-01-01", periods=300)
    names = ["A", "B", "C", "D", "E", "F", "G", "GONE"]
    close = pd.DataFrame(100.0, index=idx, columns=names)
    close.iloc[:100, close.columns.get_loc("GONE")] = 50.0
    close.iloc[100:, close.columns.get_loc("GONE")] = np.nan     # left the market: no close in the window
    day = idx[-1]
    vol = pd.DataFrame(np.nan, index=idx, columns=names)
    vol.loc[day] = [1, 2, 3, 4, 5, 10, 11, 0.0]                   # F, G trade but are not members; GONE is flat
    membership = {"baseline": {"date": "2024-01-01", "symbols": ["A", "B", "C", "D", "E", "GONE"]}, "changes": []}
    return close, vol, membership, day


def test_the_gate_blocks_the_most_volatile_fifth_of_the_days_members():
    mod = _research("midbreadth_lowvol")
    close, vol, membership, day = _gate_frames()
    gate, no_record = mod.calm_gate(close, vol, membership, [day])
    assert no_record == []
    assert dict(gate.loc[day]) == {"A": True, "B": True, "C": True, "D": True, "E": False,   # a fifth of five
                                   "F": True, "G": True, "GONE": True}                        # not ranked
    # The 28 Nov rank over every column: GONE's 0 counted as calmest, and F and G took E's place.
    old = vol.rank(axis=1, pct=True) <= 0.80
    assert bool(old.loc[day, "E"]) and not old.loc[day, ["F", "G"]].any()


def test_a_day_before_the_membership_record_ranks_every_name_with_a_close_and_is_counted():
    mod = _research("midbreadth_lowvol")
    close, vol, _, day = _gate_frames()
    gate, no_record = mod.calm_gate(close, vol, {"baseline": {"date": "2030-01-01", "symbols": []}}, [day])
    assert no_record == [day]
    assert not gate.loc[day, ["F", "G"]].any() and gate.loc[day, ["A", "E", "GONE"]].all()


def test_the_null_blocks_only_names_the_gate_ranks():
    mod = _research("midbreadth_lowvol")
    close, vol, membership, day = _gate_frames()
    for seed in range(20):
        rg, _ = mod.calm_gate(close, vol, membership, [day], rng=np.random.default_rng(seed))
        assert rg.loc[day, ["F", "G", "GONE"]].all()


# ── C10-047: TradingView's label changes kept with their date; the cap reads the label in force ──

def test_label_changes_are_appended_with_their_date_and_no_change_is_none(tmp_path):
    from src.loaders import tv_loader

    path = tmp_path / "changes.csv"
    assert tv_loader.read_changes(str(path)).empty                    # none recorded: no file needed
    assert tv_loader.record_changes([("AAA", ("Finance", "Banks"), ("Finance", "Banks"))], "2026-12-04",
                                    str(path)) == 0
    assert not path.exists()
    assert tv_loader.record_changes([("AAA", ("Finance", "Banks"), ("Utilities", "Power")),
                                     ("BBB", (np.nan, ""), ("Retail Trade", "Apparel"))], "2026-12-04", str(path)) == 2
    assert tv_loader.record_changes([("AAA", ("Utilities", "Power"), ("Finance", "Banks"))], "2026-12-11",
                                    str(path)) == 1
    got = tv_loader.read_changes(str(path))
    assert list(got.columns) == tv_loader.CHANGE_COLUMNS
    assert got.values.tolist() == [
        ["2026-12-04", "AAA", "Finance", "Banks", "Utilities", "Power"],
        ["2026-12-04", "BBB", "", "", "Retail Trade", "Apparel"],
        ["2026-12-11", "AAA", "Utilities", "Power", "Finance", "Banks"]]


def test_the_labels_in_force_on_a_day_undo_every_later_change():
    from src.loaders import tv_loader

    tv = pd.DataFrame({"Symbol": ["AAA", "BBB", "CCC"], "TV_Sector": ["Finance", "Retail Trade", "Utilities"],
                       "TV_Industry": ["Banks", "Apparel", "Power"]})
    changes = pd.DataFrame([["2026-12-04", "AAA", "Finance", "Banks", "Utilities", "Power"],
                            ["2026-12-04", "BBB", "", "", "Retail Trade", "Apparel"],
                            ["2026-12-11", "AAA", "Utilities", "Power", "Finance", "Banks"]],
                           columns=tv_loader.CHANGE_COLUMNS)

    def at(day):
        f = tv_loader.labels_as_of(tv, changes, day)
        return {s: (a, b) for s, a, b in f.itertuples(index=False)}

    assert at("2026-12-03") == {"AAA": ("Finance", "Banks"), "BBB": ("", ""), "CCC": ("Utilities", "Power")}
    assert at("2026-12-04") == at("2026-12-10") == {"AAA": ("Utilities", "Power"), "BBB": ("Retail Trade", "Apparel"),
                                                    "CCC": ("Utilities", "Power")}
    assert at("2026-12-11") == {"AAA": ("Finance", "Banks"), "BBB": ("Retail Trade", "Apparel"),
                                "CCC": ("Utilities", "Power")}
    assert tv_loader.labels_as_of(tv, changes.iloc[0:0], "2020-01-01") is tv


def test_a_former_members_industry_is_voted_from_the_labels_of_the_day(tmp_path):
    from src.loaders import former_members, tv_loader

    index_file = tmp_path / "index.csv"
    pd.DataFrame({"Symbol": ["M1", "M2", "M3"], "Industry": ["Banks NSE", "Power NSE", "Power NSE"]}).to_csv(
        index_file, index=False)
    tv_file = tmp_path / "tv.csv"
    pd.DataFrame({"Symbol": ["M1", "M2", "M3", "LEFT"], "TV_Sector": ["Finance", "Utilities", "Utilities", "Utilities"],
                  "TV_Industry": ["Banks", "Power", "Power", "Power"]}).to_csv(tv_file, index=False)
    changes = tmp_path / "changes.csv"
    tv_loader.record_changes([("LEFT", ("Finance", "Banks"), ("Utilities", "Power"))], "2026-12-11", str(changes))
    kw = dict(tv_file=tv_file, index_file=index_file, changes_file=changes)
    assert former_members.industry_for(["LEFT"], **kw) == {"LEFT": "Power NSE"}               # today's label
    assert former_members.industry_for(["LEFT"], as_of="2026-12-10", **kw) == {"LEFT": "Banks NSE"}
    assert former_members.industry_for(["LEFT"], as_of="2026-12-11", **kw) == {"LEFT": "Power NSE"}


def test_a_blank_label_is_no_vote_and_places_no_one(tmp_path, monkeypatch):
    """S264 C02-034: the reconcile now leaves a new stock's labels blank for classify_missing. read_csv reads
    every blank as the one NaN, so on 97722ce blank rows pooled into one vote: a blank stock took another blank
    stock's NSE industry, and a blank industry hid the sector's vote. Today's file has no blank row."""
    from src.loaders import former_members

    monkeypatch.setattr(former_members, "_nifty_1000_industries", lambda: {})
    index_file = tmp_path / "index.csv"
    pd.DataFrame({"Symbol": ["M1", "M2", "M3"], "Industry": ["Banks NSE", "Power NSE", "Power NSE"]}).to_csv(
        index_file, index=False)
    tv_file = tmp_path / "tv.csv"
    tv_file.write_text("Symbol,TV_Sector,TV_Industry\nM1,,\nM2,Utilities,Power\nM3,Utilities,Power\n"
                       "NEWCO,,\nOLDCO,Utilities,\n")
    assert former_members.industry_for(["NEWCO", "OLDCO"], tv_file=tv_file, index_file=index_file) == {
        "NEWCO": "Other", "OLDCO": "Power NSE"}


def test_no_recorded_change_means_no_history_and_the_same_replay(tmp_path, monkeypatch):
    from src.engine import backtest_page as bp
    from src.engine.backtester import run_backtest
    from src.loaders import tv_loader
    from tests._synthetic import walk

    monkeypatch.setattr(tv_loader, "TV_CLASSIFICATION_CHANGES_FILE", str(tmp_path / "none.csv"))
    assert bp.industry_history(["AAA"], {"AAA": "Banks"}) == {}
    px = walk(400, 30, 3, end="2026-09-03", drift=0, vol=1, additive=True)
    sec = {c: ("A" if i < 15 else f"G{i}") for i, c in enumerate(px.columns)}
    kw = dict(top_n=20, rebal_freq=21, ema_period=20, high_pct=0.0, cost_bps=30.0, buffer_n=30, sector_map=sec)
    a = run_backtest("s264_c10_047_none", px, **kw)
    b = run_backtest("s264_c10_047_empty", px, sector_before={}, **kw)
    pd.testing.assert_series_equal(a["equity_curve"], b["equity_curve"])
    pd.testing.assert_frame_equal(a["tradebook"], b["tradebook"])


def test_the_cap_groups_each_signal_by_the_labels_in_force_then():
    from src.engine.backtester import run_backtest
    from tests._synthetic import walk

    px = walk(760, 40, 7, end="2026-09-03", drift=0, vol=1, additive=True)
    cols = list(px.columns)
    today = {c: ("A" if i < 20 else f"G{i}") for i, c in enumerate(cols)}    # 20 names in one industry: 8 kept
    before = {c: f"B{i}" for i, c in enumerate(cols)}                          # until 1 Jun, each its own
    kw = dict(top_n=20, rebal_freq=21, ema_period=20, high_pct=0.0, cost_bps=30.0, buffer_n=30, sector_map=today)
    res = run_backtest("s264_c10_047_pit", px, sector_before={"2026-06-01": before}, **kw)
    tb = res["tradebook"]
    held = tb[tb["Action"].str.contains("BUY|HOLD")]
    sig = {ps: pd.Timestamp(ps) for ps in held["Period Start"].unique()}
    in_a = held.assign(a=held["Symbol"].map(today).eq("A")).groupby("Period Start")["a"].sum()
    # A book bought after a June signal is capped at 8 of 20 under today's labels; before, more were allowed.
    assert all(n <= 8 for ps, n in in_a.items() if sig[ps] >= pd.Timestamp("2026-07-01"))
    assert any(n > 8 for ps, n in in_a.items() if sig[ps] < pd.Timestamp("2026-06-02"))
    # The labels shown are today's either way.
    assert set(res["live_book"]["Industry"]) <= set(today.values())


def test_the_record_portfolio_backtest_and_freeze_replays_pass_the_history():
    from src.engine import model_record, portfolio_history
    from src.ui.views import backtest_view

    for func in (model_record.record_run_uncached, portfolio_history.portfolio_months, backtest_view._run):
        tree = ast.parse(textwrap.dedent(inspect.getsource(func)))
        calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "run_backtest"]
        assert calls and all(any(k.arg == "sector_before" for k in c.keywords) for c in calls), func.__name__
    for script in ("update_track_record.py", "build_backtest_reference.py"):
        calls = _calls_with(ROOT / "scripts" / script, "run_backtest")
        assert any(any(k.arg == "sector_before" for k in c.keywords) for c in calls), script


def test_a_bundle_keeps_the_history_and_replays_with_it(monkeypatch):
    from src.engine import backtester
    from src.engine import freeze_bundle as fb

    history = {"2026-12-11": {"AAA": "Banks NSE"}}
    bundle = fb.read(_bundle(sector_before=history))
    assert bundle["meta"]["run_backtest"]["sector_before"] == history
    seen = {}

    def spy(*args, **kwargs):
        seen.update(kwargs)
        raise RuntimeError("seen")

    monkeypatch.setattr(backtester, "run_backtest", spy)
    with pytest.raises(RuntimeError, match="seen"):
        fb.replay(bundle)
    assert seen["sector_before"] == history
    # A bundle built before 4 Dec holds none: today's labels for every month, as it was struck.
    del bundle["meta"]["run_backtest"]["sector_before"]
    with pytest.raises(RuntimeError, match="seen"):
        fb.replay(bundle)
    assert seen["sector_before"] is None


def test_classify_missing_dates_what_both_its_runs_write():
    """The weekly refresh and the nightly fill each record their changes, into the configured file."""
    calls = _calls_with(ROOT / "scripts" / "classify_missing.py", "record_changes")
    assert len(calls) == 2
    assert all(ast.unparse(c.args[-1]) == "TV_CLASSIFICATION_CHANGES_FILE" for c in calls)
    assert all(ast.unparse(c.args[1]) == "india_today()" for c in calls)
