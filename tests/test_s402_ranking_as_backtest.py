"""S375, S402: the live ranking and the record treat a payout of a tenth of the price or more, and a company split off, as the Backtest's price file
does, behind one setting, config.RANKING_AS_BACKTEST. Off, every frame is today's."""
import importlib
import json

import numpy as np
import pandas as pd
import pytest

from scripts import sync_nse_prices as sync
from src.core import config
from src.engine import pipeline
from src.loaders import nse_adjusted as na
from src.loaders import nse_prices as npx
from src.loaders import price_source as ps
from src.loaders.nse_bundle import classify_purpose


@pytest.fixture(params=[True, False], ids=["on", "off"])
def setting(request, monkeypatch):
    monkeypatch.setattr(config, "RANKING_AS_BACKTEST", request.param)
    return request.param


@pytest.fixture
def on(monkeypatch):
    monkeypatch.setattr(config, "RANKING_AS_BACKTEST", True)


def frame(closes, name="AAA", start="2026-01-05"):
    return pd.DataFrame({name: np.asarray(closes, dtype=float)}, index=pd.bdate_range(start, periods=len(closes)))


def acts(close, *rows):
    return pd.DataFrame([{"symbol": close.columns[0], "series": "EQ", "ex_date": close.index[i], "purpose": text, "face_value": 10.0,
                          **classify_purpose(text)} for i, text in rows])


def payout(screener_after):
    """(days, Screener's closes: 100, then `screener_after` from the ex-date, NSE's closes with a payout of a fifth taken out)"""
    days = pd.bdate_range("2026-08-24", periods=20)
    nse = pd.DataFrame({"X": [80.0] * 20}, index=days)
    nse.attrs["payouts"] = [("X", str(days[10].date()), 0.8)]
    return days, pd.DataFrame({"X": [100.0] * 10 + [screener_after] * 10}, index=days), nse


def split_off(screener):
    """TRIVENI, 22 to 24 July 2026, in short: the ex-date's fall, two days locked at the 5% limit, then free trading."""
    raw = frame([400, 400, 300, 285, 270.75, 275, 280])
    nse, report = npx.adjusted_close(raw, acts(raw, (2, "Demerger")), ["AAA"])
    nse.attrs["demergers"] = report["demergers"]
    return frame(screener), nse


def test_a_large_payout_comes_out_of_screeners_closes_once():
    days, scr, nse = payout(80.0)
    out, report = ps.take_out_payouts(scr, nse)
    assert report["applied"] == [f"X {days[10].date()}"] and (out["X"] == 80.0).all()
    assert scr["X"].iloc[0] == 100.0, "the caller's frame is not touched"
    again, report = ps.take_out_payouts(out, nse)
    assert again is out and report["already out"], "Screener, or a first pass, already did it"
    _, odd, nse = payout(90.0)
    same, report = ps.take_out_payouts(odd, nse)
    assert same is odd and report["unclear"], "a step that is not the payout's is left alone and named"
    assert ps.take_out_payouts(scr, None)[0] is scr


def test_a_split_off_is_valued_as_the_backtest_values_it():
    # Screener's own estimate: 290 a share before, so the locked days read as a fall of 6.6%
    scr, nse = split_off([288, 290, 300, 285, 270.75, 275, 280])
    out, report = ps.value_demergers(scr, nse)
    r = out["AAA"].pct_change()
    assert report["applied"] == ["AAA 2026-01-07"] and r.iloc[2:5].abs().max() < 1e-6
    assert r.iloc[1] == pytest.approx(290 / 288 - 1) and r.iloc[5] == pytest.approx(275 / 270.75 - 1), "every other day is Screener's"
    assert out["AAA"].iloc[4:].tolist() == [270.75, 275, 280] and scr["AAA"].iloc[1] == 290
    again, report = ps.value_demergers(out, nse)
    assert again is out and report["already out"]
    raw, nse = split_off([400, 400, 300, 285, 270.75, 275, 280])                                # Screener has not taken it out yet
    assert ps.value_demergers(raw, nse)[0]["AAA"].iloc[1] == pytest.approx(270.75)
    odd, nse = split_off([900, 900, 300, 285, 270.75, 275, 280])                                # another fault: left, named
    same, report = ps.value_demergers(odd, nse)
    assert same is odd and report["unclear"]


def _ranked(scr, nse):
    chosen = ps.PriceFrames(adj_close=scr, close=scr, high=scr, low=scr, volume=scr * 0 + 1, source="screener", intraday=False, notes=[])
    return ps.keep_and_fill(chosen, list(scr), nse, weekly_fill=False)


def test_the_ranking_and_the_record_read_one_price(setting):
    """The record blends Screener in by itself (nse_prices.blend_screener): without the same rule there, a page ranks on one price and the book on another."""
    for made, before, treated in ((payout(80.0)[1:], 100.0, 80.0), (split_off([290, 290, 300, 285, 270.75, 275, 280]), 290.0, 270.75)):
        scr, nse = made
        name = scr.columns[0]
        ranked = _ranked(scr.copy(), nse)
        assert ranked.close[name].iloc[0] == pytest.approx(treated if setting else before) and not ranked.middle_errors
        assert bool([n for n in ranked.notes if "taken out of" in n or "split off valued" in n]) is setting
        store = pd.concat({(name, "Close"): scr[name]}, axis=1)
        steps = {k: nse.attrs.get(k, []) for k in ("payouts", "demergers")} if setting else {}
        record, report = npx.blend_screener(nse, store, **steps)
        assert record[name].to_numpy() == pytest.approx(ranked.close[name].to_numpy(), rel=1e-6)
        assert ("as_the_backtest" in report) is setting


def test_a_fault_in_the_treatment_costs_it_never_the_ranking(on, monkeypatch):
    monkeypatch.setattr(ps, "value_demergers", lambda *a: 1 / 0)
    _, scr, nse = payout(80.0)
    ranked = _ranked(scr, nse)
    assert ranked.close["X"].iloc[0] == 100.0 and ranked.middle_errors, "loud: scripts/check_ranking_frames.py refuses to publish it"


def _store(tmp_path, actions):
    close = frame([640, 647.55, 606.35, 588.45])
    close.to_parquet(tmp_path / npx.CLOSES_FILE)
    rows = acts(close, *actions)
    sync.keep_actions(rows, {"AAA"}, today_fv={}).to_parquet(tmp_path / "actions.parquet")
    (tmp_path / "notes.json").write_text("{}")
    return tmp_path


def test_free_preference_shares_are_a_payout_only_while_the_setting_is_on(tmp_path, setting, monkeypatch):
    """SIYSIL, 21 August 2026: seven preference shares of Rs 10 free for every share, a tenth of its price."""
    where = _store(tmp_path, ((2, "Scheme Of Arrangement - Bonus Ncrps 4:1"), (2, "Scheme Of Arrangement - Bonus Ncrps 3:1")))
    data = npx.load(where)
    out, report = npx.adjusted_close(data["closes"], data["actions"], ["AAA"], notes=data["notes"])
    assert len(report["payouts"]) == int(setting)
    assert out["AAA"].iloc[2] / out["AAA"].iloc[1] == pytest.approx((606.35 + 70 * setting) / 647.55, rel=1e-4)
    if setting:                 # switched back, the rows a night kept are not read: off is today's basis at once
        monkeypatch.setattr(config, "RANKING_AS_BACKTEST", False)
        monkeypatch.setattr(npx.once, "of", lambda _key, make: make())
        assert "bonus_preference" not in set(npx.load(where)["actions"]["kind"])


def test_the_frame_from_nse_carries_what_was_taken_out(tmp_path, setting, monkeypatch):
    where = _store(tmp_path, ((2, "Demerger"),))
    monkeypatch.setattr(npx, "load", lambda *_a, _load=npx.load: _load(where))
    got = npx.middle_close(["AAA"])
    assert list(got.attrs.get("demergers", [])) == ([("AAA", "2026-01-07", "2026-01-07", pytest.approx(606.35 / 647.55))] if setting else [])
    got.to_parquet(tmp_path / "again.parquet")                  # a frame with these can be stored: they are text and numbers


def test_a_table_made_with_one_setting_is_not_served_with_the_other(monkeypatch):
    monkeypatch.setattr(config, "RANKING_AS_BACKTEST", False)
    off = pipeline.pipeline_version()
    monkeypatch.setattr(config, "RANKING_AS_BACKTEST", True)
    assert pipeline.pipeline_version() != off


def test_the_settings_are_in_the_code_and_the_environment_can_turn_them(monkeypatch):
    """The night's jobs and the app read one place; UMIYA_... is for the app alone, in a hurry (docs/archive/S402_ONE_FILE_2027-01.md)."""
    was = {k: getattr(config, k) for k in ("ONE_PRICE_FILE", "RANKING_AS_BACKTEST")}
    try:
        for text, want in (("0", False), ("1", True)):
            monkeypatch.setenv("UMIYA_ONE_PRICE_FILE", text)
            monkeypatch.setenv("UMIYA_RANKING_AS_BACKTEST", text)
            fresh = importlib.reload(config)
            assert (want, want) == (fresh.ONE_PRICE_FILE, fresh.RANKING_AS_BACKTEST)
    finally:
        monkeypatch.undo()
        importlib.reload(config)
        for k, v in was.items():
            setattr(config, k, v)


def test_the_kinds_read_are_named_once():
    assert set(na.READ_KINDS) - set(na.BASIS_KINDS) == {"bonus_preference"}


# ── a payout or a split-off in the month that is still running (F2 of the second reading, 2 January 2027) ──
# The two-year NSE closes are extended once a month, after the evening the buy and sell list is made for. Until then the last night's build names the step.
MONTH = pd.bdate_range("2026-11-02", "2026-12-31")
CHECK = MONTH[-2]                       # the evening the list is made for


def running_month(monkeypatch, tmp_path, raw, actions, known_to):
    """middle_close as it is read when the two-year closes end on `known_to`, and last night's build on the check evening."""
    from src.loaders import nse_long

    night = raw.loc[:CHECK]
    close, report = npx.adjusted_close(night, actions, list(raw.columns))
    report["late_closes"] = nse_long.late_closes(close, report)
    path = tmp_path / nse_long.REPORT_FILE
    path.write_text(json.dumps(report, default=str))
    monkeypatch.setattr(nse_long, "report_path", lambda *a, **k: path)
    monkeypatch.setattr(npx, "load", lambda *a: {"closes": raw.loc[:known_to], "actions": actions, "notes": {}})
    return npx.middle_close(list(raw.columns))


@pytest.mark.parametrize("what", ["payout", "split-off", "split-off at its limit over the month's end"])
def test_the_list_and_the_record_take_the_same_step_out_of_the_running_month(what, on, monkeypatch, tmp_path):
    rng = np.random.default_rng(7)
    walk = lambda: 400 * np.cumprod(1 + rng.normal(0.001, 0.01, len(MONTH)))  # noqa: E731
    raw = pd.DataFrame({"AAA": walk(), "BBB": walk()}, index=MONTH)
    ends = pd.Timestamp("2026-11-30")
    if what == "payout":
        at = MONTH.get_loc(pd.Timestamp("2026-12-15"))
        raw.iloc[at:, 0] *= 0.85
        text, screener = f"DIVIDEND - RS {raw['AAA'].iloc[at - 1] * 0.15:.2f} PER SHARE", raw.copy()      # Screener leaves a dividend in
    else:
        at = MONTH.get_loc(pd.Timestamp("2026-12-15" if what == "split-off" else "2026-11-30"))
        raw.iloc[at, 0] = raw["AAA"].iloc[at - 1] * 0.7
        raw.iloc[at + 1, 0] = round(raw["AAA"].iloc[at] * 0.95, 2)
        raw.iloc[at + 2, 0] = round(raw["AAA"].iloc[at + 1] * 0.95, 2)
        raw.iloc[at + 3:, 0] *= raw["AAA"].iloc[at + 2] / raw["AAA"].iloc[at + 3] * 1.01
        text, screener = "Demerger", raw.copy()
    actions = acts(raw, (at, text))
    plan, _ = ps.as_the_backtest(screener.loc[:CHECK], running_month(monkeypatch, tmp_path, raw, actions, ends))
    record, done = ps.as_the_backtest(screener.loc[:CHECK], running_month(monkeypatch, tmp_path, raw, actions, CHECK))
    assert done["payouts"] or done["demergers"], "the record takes the step out"
    pd.testing.assert_frame_equal(plan, record, rtol=1e-6)
    assert plan["AAA"].iloc[-1] / plan["AAA"].iloc[at - 1] > 0.9, "no fall its holder did not have"
    assert plan["BBB"].equals(screener.loc[:CHECK, "BBB"]), "no other share changes"


def test_without_last_nights_report_the_ranking_is_made_as_before_and_it_is_said(on, monkeypatch, caplog):
    from src.loaders import nse_long

    raw = pd.DataFrame({"AAA": np.linspace(100, 120, len(MONTH))}, index=MONTH)
    monkeypatch.setattr(npx, "load", lambda *a: {"closes": raw, "actions": acts(raw, (5, "Dividend - Rs 1")), "notes": {}})
    monkeypatch.setattr(nse_long, "report_path", lambda *a, **k: None)
    assert "later" not in npx.middle_close(["AAA"]).attrs
    assert "nightly price build" in caplog.text


def test_only_the_steps_of_the_last_months_travel_in_the_report():
    from src.loaders import nse_long

    days = pd.bdate_range("2026-01-01", "2026-12-31")
    close = pd.DataFrame({"OLD": 1.0, "NEW": 2.0, "NONE": 3.0}, index=days)
    got = nse_long.late_closes(close, {"payouts": [("OLD", days[40], 0.8), ("NEW", days[-10], 0.8)], "demergers": [("GONE", days[-5], days[-3], 0.7)]})
    assert list(got) == ["NEW"] and len(got["NEW"]) == 10 + nse_long.LATE_BEFORE
