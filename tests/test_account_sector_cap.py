"""The canonical account carries the 5% stock / 40% industry caps (owner, 2 Oct 2026).

Before that decision, record_run passed no sector map, so run_backtest's industry
cap (30% then) never bound and the account held 40-60% in one industry while
Actions and the research backtest applied 30%. The same decision moved the
defaults from 30% to 40% (CHANGELOG); run_backtest's default is 40% now.
"""
import ast
import inspect
import pathlib
import textwrap

import pandas as pd

from src.engine import backtester as bt
from src.engine import model_record
from src.engine.model_record import record_sector_map
from src.engine.track_record import TRACK_RECORD_CONFIG, run_backtest_kwargs
from src.loaders import former_members


def test_pinned_config_carries_the_caps():
    assert TRACK_RECORD_CONFIG["stock_cap"] == 0.05
    assert TRACK_RECORD_CONFIG["sector_cap"] == 0.40


def _index_file(tmp_path, monkeypatch, rows: dict[str, str]) -> None:
    """A small index file in place of the shipped one, so membership changes cannot move these tests
    (S264 T01-004: they read the live list and failed, or passed doing nothing, as names came and went)."""
    path = tmp_path / "ind_niftytotalmarket_list.csv"
    pd.DataFrame({"Symbol": list(rows), "Industry": list(rows.values())}).to_csv(path, index=False)
    monkeypatch.setattr(former_members, "INDEX_FILE", path)


def test_current_members_keep_their_nse_index_industry(tmp_path, monkeypatch):
    # industry_for re-labels current members from TradingView; for CPPLUS, SIGMAADV and
    # STLTECH it disagreed with the index file the ranking and Actions read. A label
    # TradingView cannot produce shows which of the two won.
    nse = {"RELIANCE": "Index label A", "TCS": "Index label B", "INFY": "Index label B"}
    _index_file(tmp_path, monkeypatch, nse)
    assert record_sector_map(["RELIANCE", "TCS"]) == {"RELIANCE": "Index label A", "TCS": "Index label B"}
    assert record_sector_map(list(nse)) == nse


def test_former_members_still_get_a_label(tmp_path, monkeypatch):
    """A name off the index is placed by NSE's past sector or TradingView, not left as its own group."""
    _index_file(tmp_path, monkeypatch, {"RELIANCE": "Oil Gas & Consumable Fuels", "TCS": "Information Technology"})
    gone = "CIGNITITEC"
    label = record_sector_map([gone])[gone]
    # industry_map names an unplaced stock "Unlabelled · <symbol>", which is never empty: the old
    # `assert label` could not fail.
    assert label and not label.startswith("Unlabelled"), label


def _run_backtest_call(func):
    """The run_backtest call inside `func`, as syntax rather than as text.

    Still a source check -- running record_run_uncached needs the whole price
    and membership stack -- but it reads the call, so it survives the
    arguments being passed through track_record.run_backtest_kwargs instead of
    being spelled out at the call site, and still fails if one goes missing.
    """
    tree = ast.parse(textwrap.dedent(inspect.getsource(func)))
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id == "run_backtest"):
            return node
    raise AssertionError(f"{func.__name__} does not call run_backtest")


def test_record_run_passes_the_caps_and_a_sector_map():
    call = _run_backtest_call(model_record.record_run_uncached)
    starred = [ast.unparse(k.value) for k in call.keywords if k.arg is None]
    named = {k.arg for k in call.keywords if k.arg}
    assert "run_backtest_kwargs(cfg)" in starred
    # The map is bound first (S198 (e)): record_cap gives the labels and their history together, so Nano Cap's
    # books before the January 2027 switch keep the labels they were capped under.
    tree = ast.parse(textwrap.dedent(inspect.getsource(model_record.record_run_uncached)))
    bound = {t.id for n in ast.walk(tree) if isinstance(n, ast.Assign)
             and ast.unparse(n.value).startswith(("record_cap(", "record_sector_map("))
             for tgt in n.targets for t in (tgt.elts if isinstance(tgt, ast.Tuple) else [tgt])
             if isinstance(t, ast.Name)}
    assert any(k.arg == "sector_map" and (ast.unparse(k.value).startswith("record_sector_map(")
                                          or ast.unparse(k.value) in bound)
               for k in call.keywords), named
    # And the shared block really carries the caps through to the engine.
    kw = run_backtest_kwargs(TRACK_RECORD_CONFIG)
    assert kw["stock_cap"] == TRACK_RECORD_CONFIG["stock_cap"] == 0.05
    assert kw["sector_cap"] == TRACK_RECORD_CONFIG["sector_cap"] == 0.40
    # Every key it supplies is an argument run_backtest accepts, so a renamed
    # setting cannot be swallowed by **kwargs or raise only in production.
    params = inspect.signature(bt.run_backtest.__wrapped__).parameters
    assert set(kw) <= set(params), set(kw) - set(params)


def test_the_freeze_script_and_the_live_replay_run_one_configuration():
    """The monthly freeze and the app's replay must agree argument for argument.

    They each used to spell the sixteen settings out, so a new rule could be
    added to one and not the other and a frozen month would replay under
    different rules than it was struck under.
    """
    freeze = pathlib.Path(inspect.getsourcefile(model_record)).parents[2] / "scripts" / "update_track_record.py"
    tree = ast.parse(freeze.read_text(encoding="utf-8"))
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call)
             and isinstance(n.func, ast.Name) and n.func.id == "run_backtest"]
    assert len(calls) == 1
    spread = [ast.unparse(k.value) for k in calls[0].keywords if k.arg is None]
    # S185: the freeze binds the arguments to a name first, so the month's evidence
    # bundle records exactly what was passed; that name must hold run_backtest_kwargs(cfg).
    bound = {t.id for n in ast.walk(tree) if isinstance(n, ast.Assign)
             and ast.unparse(n.value) == "run_backtest_kwargs(cfg)"
             for t in n.targets if isinstance(t, ast.Name)}
    assert "run_backtest_kwargs(cfg)" in spread or any(s in bound for s in spread)


def test_ledger_months_are_struck_under_the_capped_config():
    import json
    from src.engine.track_record import LEDGER_PATH
    ledger = json.loads(pathlib.Path(LEDGER_PATH).read_text(encoding="utf-8"))
    # The latest STRATEGY rebuild; a benchmark-only correction re-strikes no month.
    last = [r for r in ledger["rebuilds"] if r.get("kind") != "benchmark_correction"][-1]
    # The months it struck carry its config; a month frozen since carries the config that governs
    # it, which a forward-dated rule (the EMA warm-up from the December 2026 book) changes (S264).
    from src.engine.track_record import TRACK_RECORD_CONFIG, config_fingerprint_for_month
    assert {ledger["months"][k]["config"] for k in last["months"]} == {last["config"]}
    assert all(m["config"] == config_fingerprint_for_month(dict(TRACK_RECORD_CONFIG), k)
               for k, m in ledger["months"].items())
    # The cap is in the fingerprint, so no month was struck under the old 30% (a note's text proved nothing).
    assert all(m["config"] != config_fingerprint_for_month({**TRACK_RECORD_CONFIG, "sector_cap": 0.30}, k)
               for k, m in ledger["months"].items())
