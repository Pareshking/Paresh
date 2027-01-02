"""S457: the monthly run that makes data/backtest_page.json. It counts only when a month has closed, waits for a late input, and never puts a shorter,
broken or older file, or one whose past moved without a corrected price, in the place of the one that is there."""
from __future__ import annotations

import copy
import json
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from scripts import backtest_page_month as bm
from src.core.market_time import INDIA_TZ
from tests.test_own_test_engine import SECTORS, Files, membership, prices

ROOT = Path(__file__).resolve().parents[1]
FLOW = ROOT / ".github" / "workflows" / "backtest_page.yml"
NEW = json.loads((ROOT / "data" / "backtest_page.json").read_text(encoding="utf-8"))
LAST = pd.Timestamp(NEW["F"]["last"])


@pytest.fixture(autouse=True)
def _made_elsewhere(monkeypatch, tmp_path_factory):
    """The page's reader writes the purchases and lists as files for the browser."""
    from src.newlook import pages
    monkeypatch.setattr(pages, "STATIC", tmp_path_factory.mktemp("static"))


def at(text: str) -> datetime:
    return datetime.fromisoformat(text).replace(tzinfo=INDIA_TZ)


def month_before(new: dict = NEW) -> dict:
    """The file as it stood a month earlier, made from today's: its last month taken away."""
    old = copy.deepcopy(new)
    end = new["lists"][-2][0]
    weeks = sum(w <= end for w in new["w"])
    old["w"] = [*new["w"][:weeks], end] if new["w"][weeks - 1] != end else new["w"][:weeks]
    for k in bm.WEEKS:
        old[k] = [x[:len(old["w"])] for x in new[k]]
    for k in ("months", "me", "ixme", "near", "starts", "lists", "ord"):
        old[k] = new[k][:-1]
    old["years"] = [y for y in new["years"] if str(y[0]) <= end[:4]]
    if new["years"][-1][1] > 1:             # the year goes on without its last month
        old["years"][-1] = [new["years"][-1][0], new["years"][-1][1] - 1, *new["years"][-1][2:]]
    old["buys"] = [b for b in new["buys"] if b[1] < end]
    old["F"]["last"] = old["about"]["prices_to"] = end
    return old


def counted(**changed) -> dict:
    """With what a file was counted, made up: two shares."""
    shares = {"AAA": [300, 1200, -50_000, 4, 30, 0], "BBB": [300, -900, 41_000, 0, 30, 1]}
    return {"to": "2026-11-30", "shares": shares, "sectors": ["Chemicals", "Power"], "years": {"2014": [10.0, 1.0, 1], "2015": [11.0, 0.5, 2], "2016": [9.0, -1.0, 1]},
            "index": {"nifty_500": [300, 800, -9000]}, "program": "one", **changed}


def old_and_now(of: str = "2015", **now) -> tuple[dict, dict]:
    """(the old file, what was read for the new one), the old one's figures of `of` another by a point."""
    old = month_before()
    old["about"]["inputs"] = counted()
    if of:
        k = next(i for i, m in enumerate(old["months"]) if m[0] == f"{of}-06")
        was = old["months"][k]
        old["months"][k] = [was[0], was[1] + 1.0, *was[2:]]
        y = next(i for i, v in enumerate(old["years"]) if str(v[0]) == of)
        v = old["years"][y]
        factor = (1 + (was[1] + 1) / 100) / (1 + was[1] / 100)
        old["years"][y] = [*v[:2], 100 * ((1 + v[2] / 100) * factor - 1), *v[3:]]
    return old, counted(**now)


CORRECTED = {"shares": {"AAA": [300, 1200, -50_000, 4, 30, 0], "BBB": [300, -950, 39_000, 0, 30, 1]}, "years": {"2014": [10.0, 1.0, 1], "2015": [11.2, 0.48, 2], "2016": [9.0, -1.0, 1]}}


# ── is there anything to do ───────────────────────────────────────────────────

def test_a_closed_month_is_counted_on_its_first_sunday_and_only_once():
    yes, last, words = bm.due("2026-12-31", at("2027-01-31T12:07"))
    assert yes and last == pd.Timestamp("2027-01-29") and "29 January 2027" in words
    no, _, words = bm.due("2027-01-29", at("2027-02-07T12:07"))
    assert not no and "nothing to do" in words
    assert not any(bm.due("2026-12-31", at(f"2027-01-{d:02d}T12:07"))[0] for d in (3, 10, 17, 24))


def test_a_month_is_over_when_its_last_evening_has_settled():
    assert not bm.due("2026-12-31", at("2027-01-29T22:00"))[0]
    assert bm.due("2026-12-31", at("2027-01-29T22:31"))[0]


def test_the_same_month_again_only_when_asked():
    assert bm.due("2026-12-31", at("2027-01-10T12:07"), again=True)[:2] == (True, pd.Timestamp("2026-12-31"))
    assert bm.due("2026-12-31", at("2027-01-31T12:07"), again=True)[1] == pd.Timestamp("2027-01-29"), "a month that closed goes before"


def test_the_first_sunday_after_a_months_last_session_is_the_6th_at_the_latest():
    """src/core/datasets.py lets the file trail until the 6th: an issue on the 7th is then never for a month whose Sunday is still to come."""
    for day in pd.date_range("2027-01-01", "2031-12-31", freq="W-SUN"):
        have = bm.closed(at(f"{day - pd.Timedelta(days=7):%Y-%m-%d}T12:07"))
        if bm.due(str(have.date()), at(f"{day:%Y-%m-%d}T12:07"))[0]:
            last = bm.closed(at(f"{day:%Y-%m-%d}T12:07"))
            assert day.to_period("M") == last.to_period("M") or day.day <= 6, (day, last)


# ── late, cut off, held back ──────────────────────────────────────────────────

def folder(tmp_path, monkeypatch, close_to="2027-01-29", thin=0) -> Path:
    days = pd.bdate_range("2026-11-02", close_to)
    frame = pd.DataFrame(100.0, index=days, columns=[f"S{i}" for i in range(50)])
    if thin:
        frame.iloc[-1, thin:] = np.nan
    from src.engine.owntest import files
    from src.loaders import nse_long
    for name in (nse_long.CLOSE_FILE, nse_long.VALUE_FILE):
        frame.to_parquet(tmp_path / name)
    for name in (files.EARLY, files.EARLY_VALUE):
        frame.set_axis(pd.bdate_range("2009-11-02", periods=len(frame))).to_parquet(tmp_path / name)
    monkeypatch.setenv("BACKTEST_PAGE_FILES", str(tmp_path))
    real = bm.ends()
    own = {"NSE’s long price file", "The traded value beside it", *bm.EARLY}
    monkeypatch.setattr(bm, "ends", lambda: [(n, ask if n in own else lambda: pd.Timestamp("2027-01-29")) for n, ask in real])
    return tmp_path


def test_all_there(tmp_path, monkeypatch):
    folder(tmp_path, monkeypatch)
    told = bm.inputs(pd.Timestamp("2027-01-29"))
    assert any("NSE’s long price file: to 29 January 2027." in t for t in told) and len(told) == 12


def test_an_input_a_month_old_is_named(tmp_path, monkeypatch, capsys):
    folder(tmp_path, monkeypatch, close_to="2026-12-31")
    assert bm.main(["inputs", "--last", "2027-01-29"]) == 1
    said = capsys.readouterr().out
    assert "::error::NSE’s long price file: the last day is 31 December 2026, before the month’s last session, 29 January 2027." in said and "keeps the file it has" in said


def test_a_price_file_cut_off_is_named(tmp_path, monkeypatch):
    path = folder(tmp_path, monkeypatch) / "nse_long_close.parquet"
    path.write_bytes(path.read_bytes()[:-400])
    with pytest.raises(bm.No, match="NSE’s long price file: could not be read"):
        bm.inputs(pd.Timestamp("2027-01-29"))


def test_an_input_without_a_day_is_no_input(tmp_path, monkeypatch):
    """A file of the checkout that is missing or broken reads as empty (benchmark_store.read, nse_indices.read_compact)."""
    folder(tmp_path, monkeypatch)
    there = bm.ends()
    monkeypatch.setattr(bm, "ends", lambda: [*there[:3], ("The closes of the Nifty 500", lambda: bm._last(pd.Series(dtype=float, index=pd.DatetimeIndex([])))), *there[4:]])
    with pytest.raises(bm.No, match="The closes of the Nifty 500: could not be read"):
        bm.inputs(pd.Timestamp("2027-01-29"))


def test_a_last_day_with_few_shares_is_not_a_days_closes(tmp_path, monkeypatch):
    folder(tmp_path, monkeypatch, thin=20)
    with pytest.raises(bm.No, match="a close for 20 shares on 29 January 2027, where 50 are usual"):
        bm.inputs(pd.Timestamp("2027-01-29"))


def test_prices_held_back_by_their_own_checks_are_not_counted_from(tmp_path, monkeypatch):
    (folder(tmp_path, monkeypatch) / bm.HOLD).write_text("{}")
    with pytest.raises(bm.No, match="held back"):
        bm.inputs(pd.Timestamp("2027-01-29"))


def test_each_input_of_the_checkout_gives_its_day():
    """The asks themselves, on the files in the repository: none of them may fail for a reason of its own."""
    asks = {n: ask for n, ask in bm.ends() if "closes of" in n or "dividends" in n or "lists" in n}
    assert len(asks) == 6 and all(ask() >= pd.Timestamp("2026-12-31") for ask in asks.values())


# ── the new file ──────────────────────────────────────────────────────────────

def test_a_whole_new_month_is_taken():
    old = month_before()
    told = bm.check(old, NEW, LAST, None)
    assert f"({len(old['months'])} months)" in told[-1] and "as it was" in told[-1]
    assert f"| {NEW['months'][-1][0]} |" in bm.table(old, NEW)


def test_the_same_month_again_is_taken():
    assert bm.check(NEW, NEW, LAST, None)


@pytest.mark.parametrize("fault, says", [
    (lambda d: d.pop("sets"), "sets had a figure and has none now"),
    (lambda d: d["F"].update(ix=None), "F.ix had a figure"),
    (lambda d: d["own"]["tries"].popitem(), "had a figure and has none now"),
    (lambda d: d.update(buys=d["buys"][:900]), "buys has 900 rows"),
    (lambda d: d.update(chg=d["chg"][:-1]), "chg has 164 rows, before 165"),
    (lambda d: d["line"].__setitem__(0, d["line"][0][:-5]), "cut off"),
    (lambda d: d["luck"]["none"].update(tries=400), "random picks are not as many"),
    (lambda d: d["F"].update(last="2026-12-30"), "ends on 30 December 2026"),
    (lambda d: d["months"].__setitem__(40, ["1999-01", *d["months"][40][1:]]), "not every month from"),
    (lambda d: d["months"].__setitem__(-1, [d["months"][-1][0], None, *d["months"][-1][2:]]), "no believable figure"),
    (lambda d: d["months"].__setitem__(-1, [*d["months"][-1][:3], d["months"][-1][3] + 2]), "does not agree"),
    (lambda d: d["F"]["taxed3"]["w"].__setitem__(0, "2024-01-05"), "after tax run from 5 January 2024"),
    (lambda d: d.update(codes=d["codes"][:-1]), "The page cannot read the new file"),
])
def test_a_broken_file_is_refused(fault, says):
    new = copy.deepcopy(NEW)
    fault(new)
    with pytest.raises(bm.No, match=says):
        bm.check(month_before(), new, LAST, None)


def test_a_file_that_ends_in_the_middle_of_a_month_or_before_the_old_one_is_refused():
    new, day = copy.deepcopy(NEW), "2026-12-15"
    new["F"]["last"] = new["about"]["prices_to"] = new["w"][-1] = day
    with pytest.raises(bm.No, match="in the middle of a month"):
        bm.to_the_month(month_before(), new, pd.Timestamp(day))
    with pytest.raises(bm.No, match="before the one it would replace"):
        bm.to_the_month(NEW, month_before(), pd.Timestamp(month_before()["F"]["last"]))


def test_a_file_cut_off_is_refused(tmp_path, capsys):
    path = tmp_path / "backtest_page.json"
    path.write_text(json.dumps(NEW)[:400_000])
    assert bm.main(["check", str(path), "--last", str(LAST.date())]) == 1
    assert "could not be read: it is missing or cut off" in capsys.readouterr().out


# ── the past ──────────────────────────────────────────────────────────────────

def test_a_past_that_moved_is_taken_when_a_corrected_price_explains_it():
    old, now = old_and_now(**CORRECTED)
    told = " ".join(bm.check(old, NEW, LAST, now))
    assert "others now for 1 share, from 2015 on: BBB." in told and "the first in June 2015" in told and "Corrected prices explain it." in told


@pytest.mark.parametrize("of, now, says", [
    ("2015", {}, "no price of a share on the list before was corrected"),
    ("2014", CORRECTED, "the first price that is another is of 2015, and the figures move before it"),
    ("2015", {**CORRECTED, "index": {"nifty_500": [300, 900, -9000]}}, r"the index’s closes of the past are others too \(nifty_500\)"),
    ("2015", {**CORRECTED, "shares": {**CORRECTED["shares"], "AAA": [300, 1200, -50_000, 4, 29, 0]}}, r"the lists of members of the past are others too \(AAA\)"),
    ("2015", {**CORRECTED, "sectors": ["Chemicals", "Metals"]}, r"the sectors of the past are others too \(BBB\)"),
])
def test_a_past_that_moved_for_another_reason_is_refused_and_can_be_accepted(of, now, says):
    old, now = old_and_now(of, **now)
    with pytest.raises(bm.No, match=says):
        bm.check(old, NEW, LAST, now)
    assert "Accepted by hand: the list of 2015 was mended" in bm.check(old, NEW, LAST, now, "the list of 2015 was mended")[-1]


def test_purchases_of_the_past_cannot_change_while_its_months_stand():
    new = copy.deepcopy(NEW)
    k = next(i for i, b in enumerate(new["buys"]) if b[2] and b[2] < "2020")
    new["buys"][k][3] += 5
    with pytest.raises(bm.No, match="no month before moved, and of the .* purchases finished by then 1 have"):
        bm.check(month_before(), new, LAST, None)


def test_a_past_that_moved_and_a_file_that_does_not_say_with_what_it_was_counted():
    old, now = old_and_now()
    del old["about"]["inputs"]
    with pytest.raises(bm.No, match="does not say with which prices it was counted"):
        bm.check(old, NEW, LAST, now)


def test_a_past_that_moved_far_is_looked_at_by_a_person(monkeypatch):
    old, now = old_and_now(**CORRECTED)
    monkeypatch.setattr(bm, "YEAR_MOST", 0.5)
    with pytest.raises(bm.No, match="a year moved by more than 0.5 points"):
        bm.check(old, NEW, LAST, now)


def test_a_hand_cannot_accept_a_broken_file():
    new = copy.deepcopy(NEW)
    new["buys"] = new["buys"][:100]
    with pytest.raises(bm.No, match="shorter"):
        bm.check(month_before(), new, LAST, None, "I want it")


# ── with what it was counted ──────────────────────────────────────────────────

def record(px: pd.DataFrame, last="2023-08-31") -> dict:
    from src.engine.owntest import panel as pn
    return bm.counted_with(pn.Panel(px, membership(), SECTORS, tables=Files()), last)


def test_a_later_split_is_no_correction_and_later_days_change_nothing():
    px = prices()
    then = record(px)
    split = px.copy()
    split["S05"] /= 7.0                                     # every close before a split of 2023, as the price file carries it
    assert (d := bm.other_inputs(then, record(split)))["prices"] == [] and d["since"] is None
    longer = pd.concat([px, px.iloc[-1:].set_axis([px.index[-1] + pd.Timedelta(days=1)]) * 1.1])
    from src.engine.owntest import panel as pn
    p = pn.Panel(longer, membership(), SECTORS)
    q = pn.Panel(px, membership(), SECTORS)
    assert bm.counted_with(p, "2023-08-31") == bm.counted_with(q, "2023-08-31")


def test_one_corrected_close_is_found_with_its_share_and_its_year():
    px, mended = prices(), prices().copy()
    day = pd.Timestamp("2021-06-15")
    mended.loc[day, "S12"] *= 1.03
    got = bm.other_inputs(record(px), record(mended))
    assert got["prices"] == ["S12"] and got["since"] == 2021 and not got["lists"] and not got["sectors"] and not got["program"]
    event = px.copy()
    event.loc[:"2022-03-10", "S20"] *= 0.98                 # a dividend that was not taken out before
    got = bm.other_inputs(record(px), record(event))
    assert got["prices"] == ["S20"] and got["since"] == 2022


def test_a_share_under_a_new_code_is_the_same_share():
    then, now = counted(), counted()
    now["shares"] = {"AAA": now["shares"]["AAA"], "BBBNEW": now["shares"]["BBB"]}
    got = bm.other_inputs(then, now)
    assert got["renamed"] == {"BBB": "BBBNEW"} and not got["prices"] and not got["lists"]


# ── the job ───────────────────────────────────────────────────────────────────

def test_the_job_checks_before_it_writes_and_writes_one_file():
    flow = yaml.safe_load(FLOW.read_text(encoding="utf-8"))
    steps = flow["jobs"]["build"]["steps"]
    names = [s.get("name") for s in steps]
    order = ["Has a month closed that the file lacks?", "The prices, once", "Does every file it reads reach the month's end?", "The two long runs, side by side", "The figures",
             "May it take the old one's place?", "Commit"]
    assert [n for n in names if n in order] == order
    for s in steps[names.index("The prices, once"):names.index("Commit") + 1]:
        assert "steps.due.outputs.due == 'yes'" in s["if"], s["name"]
        assert not s.get("continue-on-error"), "a refusal is told"
    commit = steps[names.index("Commit")]
    assert "always()" not in commit["if"] and "cancelled()" not in commit["if"] and "inputs.trial != 'yes'" in commit["if"]
    writes = [line for s in steps for line in s.get("run", "").splitlines() if "data/" in line]
    assert writes and all("data/backtest_page.json" in line for line in writes)
    text = FLOW.read_text(encoding="utf-8")
    assert "secrets." not in text and "release upload" not in text, "it publishes nothing and needs no key"
    assert all(word not in text for word in ("update_track_record", "precompute", "model_book", "sync_data.py"))


def test_the_job_is_watched_and_never_started_by_the_catch_up():
    from src.core import datasets as ds
    d = ds.BY_FILE["data/backtest_page.json"]
    assert (d.writer, d.kind, d.lag, d.page) == ("backtest_page.yml", ds.MONTHLY, 1, False) and not ds.WRITERS[d.writer].dispatch
    assert ds.read_date(str(ROOT / d.file), d.how) == LAST
    allowed = {day: ds.months_allowed(d.lag, f"2027-02-{day:02d}") for day in (6, 7)}
    assert allowed == {6: 2, 7: 1}, "December's file is late from 7 February, a week after the Sunday it should have gone"
