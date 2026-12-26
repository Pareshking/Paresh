"""The Backtest opens on the rule the live system now uses (S329, 25 Dec 2026): sold below the 200D EMA or past rank 90, from
the January 2027 book. Before, the page, Configuration's boxes and the weekly stored tests stayed on the rule to December
2026, and the stored figures did not say which rule they were made with."""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.engine import after_tax
from src.engine import backtest_page as bp
from src.engine import backtest_rules as br
from src.engine.backtester import run_backtest
from src.engine.track_record import LATER_EXIT, LATER_FROM, SHADOWS, TRACK_RECORD_CONFIG, live_config
from src.ui import backtest_snapshot as snapshot
from src.ui import rule_settings as rs
from src.ui.views import backtest_rules_view as rv
from src.ui.views import backtest_view as bv
from src.ui.views.dashboard_home_view import html_of
from tests._synthetic import index_walk, walk
from tests.test_backtest_page import _fake_run
from tests.test_backtest_research_options import _form

ROOT = Path(__file__).resolve().parents[1]
CAPS = (TRACK_RECORD_CONFIG["stock_cap"], TRACK_RECORD_CONFIG["sector_cap"])


def _h(**kw) -> dict:
    return {"key": "nifty_500", "name": "Nifty 500", "start": pd.Period("2010-01", "M"), "end": pd.Period("2013-04", "M"),
            "first": pd.Period("2010-01", "M"), "latest": pd.Period("2013-04", "M"), "floor": 0.0, "unlabelled": 0,
            "priced": 9, "to_latest": True, "moved": None, **kw}


def _opening() -> dict:
    """The settings the page's own form opens with. The score's weights are Configuration's, and the form's test page gives it
    five equal ones: the site's own are put in."""
    return {**_form().session_state["_probe_settings"], "weights": tuple(TRACK_RECORD_CONFIG["config_weights"])}


def _text(parts) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"</?span[^>]*>", "", html_of(parts))))


# ── 1. The run the page opens on, and Configuration's boxes ──────────────────


def test_the_form_opens_on_the_live_rule_and_that_is_the_default_run():
    s = _opening()
    assert (s["exit_ema_period"], s["buffer_n"]) == (LATER_EXIT["exit_ema_period"], LATER_EXIT["buffer_n"]) == (200, 90)
    assert (s["ema_period"], s["high_pct"], s["top_n"]) == (50, 0.8, 20)                     # buying is unchanged
    assert bv.is_default(s, _h(), *CAPS) and bv.live_rule_note(s) == ""
    old = {**s, "exit_ema_period": None, "buffer_n": 40}
    assert not bv.is_default(old, _h(), *CAPS)                                               # the run it opened on before
    assert bv.is_default(old, _h(), *CAPS, TRACK_RECORD_CONFIG) and "by the rule to December 2026" in bv.live_rule_note(old)
    assert not bv.is_default({**s, "exit_ema_period": None}, _h(), *CAPS)                    # the buying average is not the 200D


def test_the_default_is_the_live_config_and_the_practice_records_base_did_not_move():
    assert live_config(LATER_FROM) == bp.DEFAULT_CONFIG == {**TRACK_RECORD_CONFIG, **LATER_EXIT}
    assert TRACK_RECORD_CONFIG["buffer_n"] == 40 and "exit_ema_period" not in TRACK_RECORD_CONFIG
    assert (rs.live()["cfg_r_exit_ema"], rs.live()["cfg_r_keep"]) == (200, 90)


# ── 2. The one-click sets ────────────────────────────────────────────────────

_BOX = {"cfg_r_top_n": "top_n", "cfg_r_keep": "buffer_n", "cfg_r_ema": "ema_period", "cfg_r_exit_ema": "exit_ema_period",
        "cfg_r_skip": "score_skip", "cfg_r_no_buy": "no_buy_index"}


def _asks(name: str) -> dict:
    """What the boxes hold after a set is picked, in run_backtest's words."""
    boxes = {**rs.live(), **rs.PRESETS[name]}
    out = {v: boxes[k] for k, v in _BOX.items()}
    return {**out, "no_buy_index": out["no_buy_index"] or None, "high_pct": round(1 - boxes["cfg_r_52w"] / 100, 9)}


def _record(cfg: dict) -> dict:
    return {"top_n": cfg["top_n"], "buffer_n": cfg["buffer_n"], "ema_period": cfg["ema_period"],
            "exit_ema_period": cfg.get("exit_ema_period"), "score_skip": cfg.get("score_skip", 0),
            "no_buy_index": cfg.get("no_buy_index"), "high_pct": cfg["high_pct"]}


def test_every_set_holds_the_settings_of_the_record_it_is_named_for():
    books = {s.name.replace(" (shadow)", ""): s.config for s in SHADOWS.values()}
    want = {"Live rules": live_config(LATER_FROM), "Rules to Dec 2026": TRACK_RECORD_CONFIG,
            **{n: books[n] for n in ("Recommendation", "Near-high 90%", "Skip 5 days", "Loose exits + skip 5 days", "Best mix")}}
    assert list(rs.PRESETS) == list(want)
    for name, cfg in want.items():
        assert _asks(name) == _record(cfg), name
        rest = {k for k in {**cfg, **bp.DEFAULT_CONFIG} if cfg.get(k) != bp.DEFAULT_CONFIG.get(k)} - set(_record(cfg))
        assert not rest, (name, rest)                        # nothing the boxes cannot hold


def test_the_two_records_that_sell_by_the_old_rule_say_it_and_loose_exits_is_offered_once():
    assert rs.OLD_EXIT_SETS == ["Near-high 90%", "Skip 5 days"]
    for name in rs.OLD_EXIT_SETS:
        assert (rs.PRESETS[name]["cfg_r_exit_ema"], rs.PRESETS[name]["cfg_r_keep"]) == (None, 40)
    assert "“Near-high 90%” and “Skip 5 days” sell by the rules to December 2026, as their records do." in rs.sets_help()
    assert "The shadow book “Loose exits” is not listed: its rules are the live rules now." in rs.sets_help()
    whole = [tuple(sorted({**rs.live(), **v}.items(), key=lambda kv: kv[0])) for v in rs.PRESETS.values()]
    assert len(set(whole)) == len(whole)                     # no two sets are the same rules
    names = [b.name for b in br.books() if not b.why_not]
    assert len(set(names)) == len(names) and not [n for n in names if n.startswith("Sell later")]


# ── 4. The stored tests: never another run's figures ─────────────────────────

ROWS = {"as_tested": 0.111, "nifty_500": 0.108, "monthly_reset": 0.212, "cost_60": 0.193, "cost_100": 0.174}


def _file(**kw) -> dict:
    """A stored reference with figures no other part of the page can show."""
    return {"long_last_session": "2026-12-24", "built": "2026-12-24", "rows": dict(ROWS), "window": ["2010-01-04", "2013-04-30"],
            "from_2012": {"as_tested": 0.2211, "cost_60": 0.2051},
            "review_days": {"early": [0, 4], "from": "2010-01-04", "to": "2013-04-30", "as_tested": [0.2347, 0.2119],
                            "to_december": [0.1879, 0.1763], "sell_later": [0.2463, 0.2281]},
            "after_tax": {"rule": 0.1676, "nifty_500": 0.1003, "rates": "STCG 20.8%"}, **kw}


STORED = ("21.2%", "19.3%", "17.4%", "16.8%", "23.5%", "21.2%", "24.6%", "18.8%")


@pytest.fixture
def page(monkeypatch, tmp_path):
    """The default page drawn over a stored file of the test's own."""
    monkeypatch.setattr(bv, "_store", lambda: None)
    monkeypatch.setattr(bv, "_pack", lambda p: p)
    s = _opening()

    def draw(ref: dict | None) -> tuple[str, list]:
        path = tmp_path / "ref.json"
        path.unlink(missing_ok=True)
        if ref is not None:
            path.write_text(json.dumps(ref), encoding="utf-8")
        monkeypatch.setattr(bv, "REFERENCE", path)
        res, bench = _fake_run()
        close = pd.DataFrame({"A": np.ones(900)}, index=res["equity_curve"].index)
        assert bv.is_default(s, _h(), *CAPS)
        f = bv.gather(res, s, _h(close=close), bench, True)
        parts = bv.section_depends(f) + rv.section_days(f) + bv.section_trust(f)
        return _text(parts), [r["vals"][0] for p in parts if getattr(p, "kind", "") == "trows" for r in p.spec["rows"]]
    return draw


@pytest.mark.parametrize("ref", [
    None, _file(), _file(settings={**bp.default_run(), "exit_ema_period": None, "buffer_n": 40}),
    _file(settings={**bp.default_run(), "cost_bps": 25.0})], ids=["no file", "a file that does not say", "the old rule", "another cost"])
def test_a_stored_file_of_another_run_reads_as_not_worked_out_yet(page, ref):
    text, bars = page(ref)
    assert "The tests of costs, the rebalance rule and tax are not worked out yet for these rules." in text
    assert "Other review days are not worked out yet for these rules." in text
    assert text.count("The weekly test runs on Sunday; until then there is no figure to show for these rules.") == 2
    assert not bars and not [x for x in STORED if x in text]
    assert "These settings are not the default" not in text and "the two after-tax rows" not in text


def test_a_stored_file_of_this_run_is_shown(page):
    text, bars = page(_file(settings=bp.default_run()))
    assert "not worked out yet" not in text and "16.8%" in bars and "19.3%" in bars
    assert "On five review days the rule made between 21.2% and 23.5% a year." in text
    assert "This rule was ahead of the rule to December 2026 (sell below the 50D EMA, keep to rank 40) on 2 of the 2 days." in text
    assert "except the two after-tax rows" in text


def test_the_committed_file_is_shown_only_when_it_says_it_is_this_run():
    """The file of 24 Dec 2026 holds the old rule's figures (20.7% a year as tested) and says nothing of its settings; the next
    run of the weekly job, on a Sunday, writes them."""
    ref = json.loads((ROOT / "data" / "backtest_reference.json").read_text(encoding="utf-8"))
    unsaid = {k: v for k, v in ref.items() if k != "settings"}
    assert not bp.is_default_reference(unsaid) and bp.is_default_reference({**unsaid, "settings": bp.default_run()})
    cron = re.search(r"cron: '(.+)'", (ROOT / ".github/workflows/backtest_reference.yml").read_text(encoding="utf-8")).group(1)
    assert cron.split()[-1] == "0" and "on Sunday" in bv.WEEKLY_TEST


def test_the_weekly_job_runs_the_live_rule_and_writes_down_its_settings(monkeypatch):
    import scripts.build_backtest_reference as ref

    days = pd.bdate_range("2009-12-01", "2013-05-10")
    curve, asked, taxed = index_walk(days, 3, drift=0.0006, vol=0.01, level=1.0), [], {}

    def run_backtest_(tag, _frame, **kw):
        asked.append((kw["exit_ema_period"], kw["buffer_n"]))
        return {"equity_curve": curve}

    def replay(*_a, cfg, **_k):
        taxed.update(cfg)
        return {"equity_curve": curve}, ({"value": after_tax.CAPITAL * 2}, {"after_liquidation": after_tax.CAPITAL * 1.8})
    monkeypatch.setattr(ref, "run_backtest", run_backtest_)
    monkeypatch.setattr(ref.after_tax, "run", replay)
    monkeypatch.setattr(ref.bp, "frame_for", lambda close, *_a, **_k: close)
    monkeypatch.setattr(ref, "_industries", lambda _c: {})
    monkeypatch.setattr(ref.benchmark_store, "history", lambda **_k: index_walk(days, 5, drift=0.0003, vol=0.01, level=5000))
    out = json.loads(json.dumps(ref.build(walk(len(days), 3, 1, index=days))))
    assert out["settings"] == bp.default_run() and bp.is_default_reference(out)
    assert (taxed["exit_ema_period"], taxed["buffer_n"]) == (200, 90)
    assert asked.count((None, 40)) == 5 and set(asked) == {(200, 90), (None, 40)}            # the old rule: five review days
    assert set(out["review_days"]) == {"early", "from", "to", "as_tested", br.TO_DECEMBER}


def test_the_tax_replay_sells_by_the_configs_own_average(monkeypatch):
    """after_tax.run built its settings from the config without the selling average, so the replay of the live rule would have
    sold by the 50-day one: another book than the run it is checked against, and the weekly job stops on that gap."""
    import src.engine.backtester as bt
    seen = {}

    def caught(_tag, _frame, **kw):
        seen.clear()
        seen.update(kw)
        raise RuntimeError("stop here")
    days = pd.bdate_range("2024-01-01", "2026-06-30")
    frame = walk(len(days), 3, 1, index=days)
    monkeypatch.setattr(after_tax.iu, "index_history", lambda key: {})
    monkeypatch.setattr(after_tax.iu, "ever_members", lambda m: set(frame.columns))
    monkeypatch.setattr(bt, "run_backtest", caught)
    for cfg, want in ((bp.DEFAULT_CONFIG, 200), (TRACK_RECORD_CONFIG, None)):
        with pytest.raises(RuntimeError, match="stop here"):
            after_tax.run(frame, None, "nifty_500", "2025-01-01", after_tax.LIVE_RULE, sector_map=lambda c: {}, cfg=cfg)
        assert seen.get("exit_ema_period") == want and seen["buffer_n"] == cfg["buffer_n"]
    assert run_backtest is not caught


def test_the_stored_default_page_is_never_another_rules_or_another_files(monkeypatch):
    """The page kept on the server (src/ui/backtest_snapshot.py) is keyed by the settings and the stored file's bytes: the old
    rule's page, and one drawn before the Sunday run wrote its file, are not served."""
    monkeypatch.setattr(snapshot, "code_fingerprint", lambda: "c")
    s = _opening()
    bench = pd.Series([1.0, 2.0], index=pd.bdate_range("2026-01-01", periods=2))
    inputs = {"key": "nifty_500"}
    key = lambda s_, ref: snapshot.key(s_, inputs, CAPS, bench, None, ref)  # noqa: E731
    before, after = json.dumps(_file()).encode(), json.dumps(_file(settings=bp.default_run())).encode()
    assert key(s, before) == key(dict(s), before)
    assert len({key(s, before), key(s, after), key(s, None), key({**s, "exit_ema_period": None, "buffer_n": 40}, before)}) == 4
