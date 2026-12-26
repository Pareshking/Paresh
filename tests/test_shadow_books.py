"""The two shadow records of 19 Nov 2026 (owner: "Both, separately"; TODO S144).

Near-high 90% and Breadth + long lookback, beside the Recommendation, never
traded. The live records and the Recommendation must not move because of them.
"""
from __future__ import annotations

import importlib.util
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from src.engine.extra_universe import SYSTEM_750
from src.engine.track_record import (
    LEDGER_PATH,
    SHADOWS,
    TRACK_RECORD_CONFIG,
    breadth_on,
    config_fingerprint,
    overlay_month,
)

ROOT = Path(__file__).resolve().parents[1]


def _updater():
    spec = importlib.util.spec_from_file_location("update_track_record",
                                                  ROOT / "scripts" / "update_track_record.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_each_book_changes_only_its_own_settings():
    live = TRACK_RECORD_CONFIG
    changed = {k: {x for x in live if SHADOWS[k].config[x] != live[x]} for k in ("high90", "breadth_long")}
    assert changed == {"high90": {"high_pct"}, "breadth_long": {"high_pct", "config_weights"}}
    assert SHADOWS["high90"].config["high_pct"] == 0.90
    assert SHADOWS["breadth_long"].config["config_weights"] == [0.0, 0.10, 0.20, 0.30, 0.40]
    assert SHADOWS["breadth_long"].breadth_rule == (0.60, 0.50)
    assert SHADOWS["high90"].breadth_rule is None


def test_every_book_has_its_own_ledger_fingerprint_and_start():
    paths = {b.ledger_path for b in SHADOWS.values()}
    assert len(paths) == len(SHADOWS) and LEDGER_PATH not in paths
    assert all(p.name.startswith("track_record") for p in paths)       # the workflow's git add
    prints = {config_fingerprint(**b.config) for b in SHADOWS.values()}
    assert len(prints) == len(SHADOWS)
    assert config_fingerprint(**TRACK_RECORD_CONFIG) not in prints
    for key in ("high90", "breadth_long"):
        assert SHADOWS[key].inception == pd.Period("2026-12", freq="M")


def test_the_updater_picks_each_book_and_keeps_shadow_alone_as_the_recommendation():
    mod = _updater()
    assert mod.record_setup(SYSTEM_750, shadow=True)[3] == SHADOWS["recommendation"].config
    for key in ("high90", "breadth_long"):
        system, ledger, start, cfg = mod.record_setup(SYSTEM_750, shadow=key)
        assert (Path(ledger), start, cfg) == (SHADOWS[key].ledger_path, SHADOWS[key].inception,
                                              SHADOWS[key].config)
    with pytest.raises(SystemExit):
        mod.record_setup(SYSTEM_750, shadow="nope")


def _closes(above: int, below: int, days: int = 260):
    idx = pd.bdate_range("2026-01-01", periods=days)
    up = np.linspace(100, 150, days)
    down = np.linspace(150, 100, days)
    cols = {f"U{i}": up for i in range(above)} | {f"D{i}": down for i in range(below)}
    return pd.DataFrame(cols, index=idx)


def test_breadth_is_the_share_of_members_above_their_200_day_average():
    px = _closes(above=70, below=40)
    members = {"schema_version": 2, "index": "nifty_500",
               "baseline": {"date": "2025-12-31", "symbols": list(px.columns)}, "changes": [], "aliases": {}}
    got = breadth_on(px, members, px.index[-1])
    assert got == pytest.approx(70 / 110)
    assert breadth_on(_closes(30, 20), {**members, "baseline": {"date": "2025-12-31",
                      "symbols": list(_closes(30, 20).columns)}}, px.index[-1]) is None   # < 100 names
    assert breadth_on(px, None, px.index[-1]) is None


def test_the_breadth_note_names_the_average_breadth_on_takes():
    """S243's Portfolio table prints each note from 2 Jan 2027. Rehearsal 2 (24 Dec 2026) found "200-day average" there,
    which glossary rule 11 forbids; the word must also be the right one: breadth_on takes a simple mean, so SMA.

    The closes below sit between their 200-day SMA and EMA: above the SMA, below the EMA."""
    from src.engine.track_record import BREADTH_DMA
    assert BREADTH_DMA == 200 and "200D SMA" in SHADOWS["breadth_long"].note
    path = np.r_[np.full(150, 100.0), np.full(49, 300.0), 165.0]
    px = pd.DataFrame({f"S{i}": path for i in range(110)}, index=pd.bdate_range("2026-01-01", periods=len(path)))
    members = {"schema_version": 2, "index": "nifty_500",
               "baseline": {"date": "2025-12-31", "symbols": list(px.columns)}, "changes": [], "aliases": {}}
    sma, ema = path[-200:].mean(), pd.Series(path).ewm(span=200, adjust=False).mean().iloc[-1]
    assert sma < path[-1] < ema
    assert breadth_on(px, members, px.index[-1]) == 1.0   # above the SMA: an EMA rule would read 0


def _glossary_match_rules() -> dict[str, re.Pattern]:
    """The label rules of scripts/glossary_audit.mjs written as `t => t.match(/.../flags)`, as Python patterns, so the
    test and the audit that reads the pages cannot drift. The two rules written as functions (1 "the market", 4 "bps")
    read sentences, not labels, and are left out."""
    audit = (ROOT / "scripts" / "glossary_audit.mjs").read_text()
    rules = {}
    for line in audit.splitlines():
        head, sep, rest = line.partition("': t => t.match(/")
        if not sep:
            continue
        body, flags = re.match(r"(.*)/([gimsuy]*)\)", rest).groups()
        rules[head.strip().lstrip("'")] = re.compile(body, (re.I if "i" in flags else 0) | (re.M if "m" in flags else 0))
    return rules


def test_no_shadow_name_or_note_breaks_a_glossary_label_rule():
    """S243's Portfolio table prints each shadow's name and note (rehearsal 2 found glossary 11 broken there)."""
    rules = _glossary_match_rules()
    assert len(rules) >= 12 and any(k.startswith("11 ") for k in rules), sorted(rules)
    for book in SHADOWS.values():
        for text in (book.name.replace(" (shadow)", ""), book.note):
            found = {k: r.findall(text) for k, r in rules.items() if r.findall(text)}
            assert not found, (book.key, text, found)


def test_the_overlay_month_is_kept_daily_at_its_exposure_and_pays_the_switch():
    idx = pd.bdate_range("2026-11-25", "2026-12-31")
    curve = pd.Series(np.linspace(100, 110, len(idx)), index=idx)
    dec = pd.Period("2026-12", freq="M")
    full = overlay_month(curve, dec, 1.0, 1.0, cash_yield=0.0, switch_cost=0.0)
    nov_end = curve[curve.index.month == 11].iloc[-1]
    assert full == pytest.approx(curve.iloc[-1] / nov_end - 1)
    half = overlay_month(curve, dec, 0.5, 1.0, cash_yield=0.0, switch_cost=0.003)
    daily = pd.concat([curve[curve.index.month == 11].iloc[-1:], curve[curve.index.month == 12]]).pct_change().dropna()
    assert half == pytest.approx(float(np.prod(1 + 0.5 * daily)) * (1 - 0.5 * 0.003) - 1)
    assert 0 < half < full


def test_the_overlay_sits_beside_the_engines_month():
    mod = _updater()
    idx = pd.bdate_range("2026-01-01", "2026-12-31")
    px = pd.DataFrame({f"S{i}": np.linspace(100, 90 + i, len(idx)) for i in range(150)}, index=idx)
    members = {"schema_version": 2, "index": "nifty_500",
               "baseline": {"date": "2025-12-31", "symbols": list(px.columns)}, "changes": [], "aliases": {}}
    curve = pd.Series(np.linspace(100, 120, len(idx)), index=idx)
    ledger = {"months": {"2026-12": {"strategy": 0.05, "benchmark": 0.01, "alpha": 0.04}}}
    lines = mod.add_overlay(ledger, ["2026-12"], SHADOWS["breadth_long"], curve, px, members)
    entry = ledger["months"]["2026-12"]
    assert entry["strategy"] == 0.05, "the engine's month (ledger parity) is never touched"
    ov = entry["overlay"]
    assert ov["signal"] == "2026-11-30" and ov["exposure"] in (0.5, 1.0) and ov["strategy"] is not None
    assert lines and "overlay 2026-12" in lines[0]
    assert mod.add_overlay(ledger, ["2026-12"], SHADOWS["high90"], curve, px, members) == []


def test_the_first_overlay_month_pays_no_switch_and_later_ones_do(monkeypatch):
    """S311 D3: the record's first month left a 100% book it never held (15 bps at 50% invested)."""
    mod = _updater()
    idx = pd.bdate_range("2026-01-01", "2027-02-26")
    px = pd.DataFrame({"A": 1.0}, index=idx)
    curve = pd.Series(np.linspace(100, 130, len(idx)), index=idx)
    book, (threshold, low) = SHADOWS["breadth_long"], SHADOWS["breadth_long"].breadth_rule
    month = lambda: {"strategy": 0.05, "benchmark": 0.01, "alpha": 0.04}   # noqa: E731
    dec, jan = pd.Period("2026-12", "M"), pd.Period("2027-01", "M")

    monkeypatch.setattr(mod, "breadth_on", lambda *a: threshold - 0.1)      # weak breadth: `low` invested
    ledger = {"months": {"2026-12": month()}}
    mod.add_overlay(ledger, ["2026-12"], book, curve, px, None)
    first = ledger["months"]["2026-12"]["overlay"]
    assert first["exposure"] == low
    assert first["strategy"] == round(overlay_month(curve, dec, low, low), 6)
    assert first["strategy"] > overlay_month(curve, dec, low, 1.0)

    monkeypatch.setattr(mod, "breadth_on", lambda *a: threshold + 0.1)      # breadth back: the switch is paid
    ledger["months"]["2027-01"] = month()
    mod.add_overlay(ledger, ["2027-01"], book, curve, px, None)
    assert ledger["months"]["2027-01"]["overlay"]["strategy"] == round(overlay_month(curve, jan, 1.0, low), 6)

    gap = {"months": {"2026-11": {**month(), "overlay": {"exposure": low}}, "2027-01": month()}}
    monkeypatch.setattr(mod, "breadth_on", lambda *a: threshold - 0.1)
    mod.add_overlay(gap, ["2027-01"], book, curve, px, None)                # a month without an overlay between
    assert gap["months"]["2027-01"]["overlay"]["strategy"] == round(overlay_month(curve, jan, low, 1.0), 6)


def test_the_monthly_job_freezes_both_books_after_the_live_records():
    wf = yaml.safe_load((ROOT / ".github/workflows/monthly_track_record.yml").read_text(encoding="utf-8"))
    steps = next(iter(wf["jobs"].values()))["steps"]
    names = [s.get("name", "") for s in steps]
    i = names.index("Freeze the near-high and breadth shadow records")
    assert names.index("Freeze the shadow record") < i < names.index("Commit the ledger")
    run = steps[i]["run"]
    assert "--shadow \"$BOOK\"" in run and "high90 breadth_long" in run and '|| echo "::warning::Shadow record $BOOK' in run


# ── Every book, from SHADOWS itself (S264 T04-007) ──
# The step tests above read the workflow's text for the books they name; these take the books from SHADOWS, so a
# book added there and left out of the monthly job, or set up from another book's settings, fails here. A shadow
# step that fails does not fail the job (the live records are committed after it), by design: it leaves a
# ::warning:: annotation naming the book on the run's summary page.

def _shadow_steps() -> dict[str, tuple[str, str]]:
    """{book key: (step name, run)} for each monthly-job step that freezes a shadow book."""
    wf = yaml.safe_load((ROOT / ".github" / "workflows" / "monthly_track_record.yml").read_text(encoding="utf-8"))
    out: dict[str, tuple[str, str]] = {}
    for step in wf["jobs"]["freeze"]["steps"]:
        run = step.get("run", "")
        if "update_track_record.py --shadow" not in run:
            continue
        loop = re.search(r"for BOOK in ([\w ]+); do", run)
        keys = loop.group(1).split() if loop else (re.findall(r"--shadow ([a-z0-9_]+)", run) or ["recommendation"])
        out.update({k: (step["name"], run) for k in keys})
    return out


def _closes_and_members():
    idx = pd.bdate_range("2026-01-01", "2026-12-31")
    px = pd.DataFrame({f"S{i}": np.linspace(100, 90 + i, len(idx)) for i in range(150)}, index=idx)
    members = {"schema_version": 2, "index": "nifty_500",
               "baseline": {"date": "2025-12-31", "symbols": list(px.columns)}, "changes": [], "aliases": {}}
    return px, members, pd.Series(np.linspace(100, 120, len(idx)), index=idx)


@pytest.mark.parametrize("key", sorted(SHADOWS))
def test_every_book_is_set_up_from_its_own_settings_and_frozen_by_the_monthly_job(key):
    book, mod = SHADOWS[key], _updater()
    system, ledger, start, cfg = mod.record_setup(SYSTEM_750, shadow=True if key == "recommendation" else key)
    assert (system, Path(ledger), start, cfg) == (SYSTEM_750, book.ledger_path, book.inception, book.config)
    cfg["prices"] = "changed"                                      # a copy: the run writes its price basis into it
    assert book.config.get("prices") != "changed"
    px, members, curve = _closes_and_members()
    ledger_doc = {"months": {"2026-12": {"strategy": 0.05}}}
    lines = mod.add_overlay(ledger_doc, ["2026-12"], book, curve, px, members)
    assert bool(lines) == bool(book.breadth_rule)
    assert ("overlay" in ledger_doc["months"]["2026-12"]) == bool(book.breadth_rule)
    assert ledger_doc["months"]["2026-12"]["strategy"] == 0.05      # the engine's month is never touched
    steps = _shadow_steps()
    assert key in steps, f"no step of the monthly job freezes the {key} book"
    name, run = steps[key]
    assert re.search(r'\|\| echo "::warning::Shadow record[^"]*freeze failed', run), name
    wf = yaml.safe_load((ROOT / ".github" / "workflows" / "monthly_track_record.yml").read_text(encoding="utf-8"))
    names = [s.get("name", "") for s in wf["jobs"]["freeze"]["steps"]]
    assert names.index("Freeze newly closed months") < names.index(name) < names.index("Commit the ledger")


def test_at_full_exposure_the_overlay_is_the_engines_own_month_first_month_included():
    """Rehearsal of 19 Nov 2026: the first month came back n/a (no close before it)."""
    from src.engine.track_record import calendar_month_returns

    idx = pd.bdate_range("2026-10-01", "2026-11-30")
    curve = pd.Series(100 * np.cumprod(1 + np.sin(np.arange(len(idx))) / 100), index=idx)
    engine = calendar_month_returns(curve)
    for period in engine.index:
        got = overlay_month(curve, period, 1.0, 1.0, cash_yield=0.0, switch_cost=0.0)
        assert got == pytest.approx(float(engine.loc[period]))


# ── Skip 5 (owner, 20 Nov 2026: "Record skip 5 as a shadow book"; TODO S160) ──

def test_skip5_changes_only_the_score_date_and_starts_with_the_december_book():
    from src.engine.track_record import run_backtest_kwargs

    book = SHADOWS["skip5"]
    live = TRACK_RECORD_CONFIG
    assert {k: v for k, v in book.config.items() if live.get(k, object()) != v} == {"score_skip": 5}
    assert book.breadth_rule is None
    assert book.inception == pd.Period("2026-12", freq="M")
    assert book.ledger_path.name == "track_record_shadow_skip5.json"
    # The engine receives it; the live record runs with 0, and its configuration
    # (hence every frozen month's fingerprint) does not carry the key at all.
    assert run_backtest_kwargs(book.config)["score_skip"] == 5
    assert run_backtest_kwargs(live)["score_skip"] == 0
    assert "score_skip" not in live
    for other in ("recommendation", "high90", "breadth_long"):
        assert "score_skip" not in SHADOWS[other].config


def test_the_updater_picks_skip5():
    system, ledger, start, cfg = _updater().record_setup(SYSTEM_750, shadow="skip5")
    assert (Path(ledger), start, cfg) == (SHADOWS["skip5"].ledger_path, pd.Period("2026-12", freq="M"),
                                          SHADOWS["skip5"].config)


def test_the_monthly_job_freezes_skip5_after_the_other_shadows():
    wf = yaml.safe_load((ROOT / ".github/workflows/monthly_track_record.yml").read_text(encoding="utf-8"))
    steps = next(iter(wf["jobs"].values()))["steps"]
    names = [s.get("name", "") for s in steps]
    i = names.index("Freeze the skip-5 shadow record")
    assert names.index("Freeze the near-high and breadth shadow records") < i < names.index("Commit the ledger")
    run = steps[i]["run"]
    assert "--shadow skip5" in run and '|| echo "::warning::Shadow record skip5' in run


# ── Loose exits (owner, 28 Nov 2026: "Both (a) and (b) as separate shadows"; TODO S243) ──

def test_loose_exit_books_change_only_the_keep_rules_and_start_with_the_december_book():
    from src.engine.track_record import run_backtest_kwargs

    live = TRACK_RECORD_CONFIG
    want = {"loose_exit": {"exit_ema_period": 200, "buffer_n": 90},
            "loose_exit_skip5": {"exit_ema_period": 200, "buffer_n": 90, "score_skip": 5}}
    for key, diff in want.items():
        book = SHADOWS[key]
        assert {k: v for k, v in book.config.items() if live.get(k, object()) != v} == diff
        assert book.breadth_rule is None
        assert book.inception == pd.Period("2026-12", freq="M")
        assert book.ledger_path.name == f"track_record_shadow_{key}.json"
        kw = run_backtest_kwargs(book.config)
        assert (kw["exit_ema_period"], kw["buffer_n"]) == (200, 90)
    # The buying rules stay the live record's; the live record keeps its one EMA.
    assert SHADOWS["loose_exit"].config["ema_period"] == live["ema_period"]
    assert run_backtest_kwargs(live)["exit_ema_period"] is None
    assert "exit_ema_period" not in live
    for other in ("recommendation", "high90", "breadth_long", "skip5"):
        assert "exit_ema_period" not in SHADOWS[other].config


def test_the_updater_picks_the_loose_exit_books():
    for key in ("loose_exit", "loose_exit_skip5"):
        system, ledger, start, cfg = _updater().record_setup(SYSTEM_750, shadow=key)
        assert (Path(ledger), start, cfg) == (SHADOWS[key].ledger_path, SHADOWS[key].inception, SHADOWS[key].config)


def test_the_monthly_workflow_freezes_the_loose_exit_books_without_failing_the_job():
    text = (Path(__file__).resolve().parents[1] / ".github/workflows/monthly_track_record.yml").read_text()
    step = text[text.index("Freeze the loose-exit shadow records"):]
    step = step[: step.index("- name:", 10)] if "- name:" in step[10:] else step
    assert "loose_exit loose_exit_skip5" in step and "--shadow" in step and '|| echo "::warning::Shadow record $BOOK' in step
    assert text.index("Freeze the skip-5 shadow record") < text.index("Freeze the loose-exit shadow records") \
        < text.index("Commit the ledger")


# ── Rule-search candidates B and E (owner, 9 Dec 2026: "A"; TODO S292) ──

_S292 = {"mid25": "mid|25|3x|EMA200|20%|monthly", "long20": "long|20|3x|EMA200|30%|drift"}
# The settings a search label sets; the rest of a book is the live record's.
_SEARCH_KEYS = ("config_weights", "top_n", "buffer_n", "ema_period", "high_pct", "stock_cap",
                "hold_cap", "buy_size", "weight_reset_months")


def _search_kwargs(label: str) -> dict:
    import sys

    research = str(ROOT / "scripts" / "research")
    sys.path.insert(0, research)
    try:
        import candidates_check
        import strategy_search
        return strategy_search.kwargs(candidates_check.parse(label))
    finally:
        sys.path.remove(research)


@pytest.mark.parametrize("key", sorted(_S292))
def test_each_rule_search_book_runs_the_settings_its_search_label_names(key):
    from src.engine.track_record import run_backtest_kwargs

    want = _search_kwargs(_S292[key])
    got = run_backtest_kwargs(SHADOWS[key].config)
    for k in _SEARCH_KEYS:
        assert got[k] == (tuple(want[k]) if k == "weight_reset_months" and want[k] else want[k]), (key, k)
    assert SHADOWS[key].inception == pd.Period("2027-01", freq="M")
    assert SHADOWS[key].breadth_rule is None
    assert SHADOWS[key].ledger_path.name == f"track_record_shadow_{key}.json"


def test_rule_search_books_change_only_their_search_settings():
    live = TRACK_RECORD_CONFIG
    changed = {k: {x for x, v in SHADOWS[k].config.items() if live.get(x, object()) != v} for k in _S292}
    assert changed["mid25"] == {"config_weights", "top_n", "buffer_n", "ema_period",
                                "hold_cap", "hold_cap_from", "buy_size", "weight_reset_months"}
    assert changed["long20"] == {"config_weights", "buffer_n", "ema_period", "high_pct"}
    # B resets every holding each month: no drift rule, so no forward-dated companions to drop.
    assert all(SHADOWS["mid25"].config[k] is None
               for k in ("hold_cap", "hold_cap_from", "buy_size", "weight_reset_months"))


def test_the_monthly_job_freezes_the_rule_search_books_after_the_loose_exit_books():
    text = (ROOT / ".github/workflows/monthly_track_record.yml").read_text(encoding="utf-8")
    assert "for BOOK in mid25 long20 best_mix; do" in text
    assert text.index("Freeze the loose-exit shadow records") < text.index("Freeze the rule-search shadow records") \
        < text.index("Commit the ledger")
