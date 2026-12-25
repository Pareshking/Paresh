"""S269: the NSE indices collector asks for the store's last day again.

NSE's ind_close_all file for 3 Dec 2026 held 146 rows when the nightly run read it at 22:03 IST (run 47151847076)
and 169 later. The collector asked only for days after the store's last, so the 23 it lacked (Nifty Capital Goods,
Nifty Telecommunications, the Nifty Next 100 among them) would have stayed missing for good, and the Sectors page
read "–" for them. The first test fails on the code before the fix."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
HEAD = ("Index Name,Index Date,Open Index Value,High Index Value,Low Index Value,Closing Index Value,"
        "Points Change,Change(%),Volume,Turnover (Rs. Cr.),P/E,P/B,Div Yield\n")


def _collector():
    spec = importlib.util.spec_from_file_location("collect_nse_indices_s269", ROOT / "scripts" / "collect_nse_indices.py")
    c = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(c)
    return c


def _file(day: str, closes: dict[str, float]) -> bytes:
    d = pd.Timestamp(day)
    return (HEAD + "".join(f"{name},{d:%d-%m-%Y},-,-,-,{close},1,.01,1,1,20,3,1\n"
                           for name, close in closes.items())).encode()


FULL_2 = {"Nifty 50": 25700.0, "Nifty Capital Goods": 16050.0, "Nifty Telecommunications": 3590.0}
SHORT_3 = {"Nifty 50": 25648.5}
FULL_3 = {"Nifty 50": 25648.5, "Nifty Capital Goods": 16154.4, "Nifty Telecommunications": 3606.14}


def _store(c, path: Path, files: dict[str, dict[str, float]]) -> pd.DataFrame:
    al = c.ni.load_aliases()
    store = pd.concat([c.ni.parse_file(_file(d, f), al, pd.Timestamp(d)) for d, f in files.items()], ignore_index=True)
    store = store.assign(derived=False)[c.ni.STORE_COLUMNS]
    store.to_parquet(path, index=False)
    return store


def _run(c, monkeypatch, path: Path, answers: dict[str, dict[str, float] | None], until: str) -> int:
    asked = []

    def fetch(day):
        asked.append(pd.Timestamp(day))
        f = answers.get(f"{day:%Y-%m-%d}")
        return None if f is None else _file(f"{day:%Y-%m-%d}", f)

    monkeypatch.setattr(c, "_fetch", fetch)
    monkeypatch.setattr(sys, "argv", ["collect_nse_indices.py", "--store", str(path), "--fetch", "--until", until])
    code = c.main()
    c.asked = asked
    return code


def test_the_last_stored_day_is_asked_again_and_the_indices_it_lacked_are_added(tmp_path, monkeypatch, capsys):
    c = _collector()
    path = tmp_path / "nse_indices.parquet"
    _store(c, path, {"2026-12-02": FULL_2, "2026-12-03": SHORT_3})
    assert _run(c, monkeypatch, path, {"2026-12-03": FULL_3}, "2026-12-03") == 0
    assert c.asked == [pd.Timestamp("2026-12-03")]
    got = pd.read_parquet(path).set_index(["date", "key"])["close"]
    d3 = pd.Timestamp("2026-12-03")
    assert got[(d3, "nifty_capital_goods")] == 16154.4 and got[(d3, "nifty_telecommunications")] == 3606.14
    assert got[(d3, "nifty_50")] == 25648.5 and len(got) == 6
    assert "lacks" not in capsys.readouterr().out          # the day is whole now: no warning


def test_a_short_session_is_asked_again_after_a_later_day_was_stored(tmp_path, monkeypatch, capsys):
    # The nightly run before the fix stored 4 Dec whole on top of a short 3 Dec: the next run still asks for 3 Dec.
    c = _collector()
    path = tmp_path / "nse_indices.parquet"
    _store(c, path, {"2026-12-02": FULL_2, "2026-12-03": SHORT_3, "2026-12-04": FULL_3 | {"Nifty 50": 25700.25}})
    assert _run(c, monkeypatch, path, {"2026-12-03": FULL_3, "2026-12-04": FULL_3 | {"Nifty 50": 25700.25}},
                "2026-12-04") == 0
    assert c.asked == [pd.Timestamp("2026-12-03"), pd.Timestamp("2026-12-04")]
    got = pd.read_parquet(path).set_index(["date", "key"])["close"]
    assert got[(pd.Timestamp("2026-12-03"), "nifty_capital_goods")] == 16154.4 and len(got) == 9
    assert "lacks" not in capsys.readouterr().out


def test_a_short_session_older_than_the_window_is_not_asked_again(tmp_path, monkeypatch):
    c = _collector()
    path = tmp_path / "nse_indices.parquet"
    days = [d for d in pd.bdate_range("2026-11-02", "2026-11-20")]      # 15 sessions
    files = {f"{d:%Y-%m-%d}": (SHORT_3 if i == 1 else FULL_2) for i, d in enumerate(days)}
    _store(c, path, files)
    assert len(days) > c.SHORT_WINDOW + 2
    _run(c, monkeypatch, path, {}, "2026-11-20")
    # 3 Nov is short against 2 Nov, but 4 Nov listed them all again: no session in the window lacks one.
    assert c.asked == [pd.Timestamp("2026-11-20")]


def test_a_day_still_short_after_the_second_read_is_a_warning(tmp_path, monkeypatch, capsys):
    c = _collector()
    path = tmp_path / "nse_indices.parquet"
    _store(c, path, {"2026-12-02": FULL_2})
    assert _run(c, monkeypatch, path, {"2026-12-02": FULL_2, "2026-12-03": SHORT_3}, "2026-12-03") == 0
    said = capsys.readouterr().out
    assert ("::warning::NSE's file for 03 Dec 2026 lacks 2 of the indices it listed on 02 Dec 2026 "
            "(nifty_capital_goods, nifty_telecommunications); the next run asks for 03 Dec 2026 again") in said


def test_a_stored_day_nse_no_longer_answers_for_is_not_a_gap(tmp_path, monkeypatch, capsys):
    c = _collector()
    path = tmp_path / "nse_indices.parquet"
    _store(c, path, {"2026-12-02": FULL_2, "2026-12-03": FULL_3})
    # 3 Dec, already stored, is a 404 now; 4 Dec has a file. Storing 4 Dec leaves nothing behind.
    assert _run(c, monkeypatch, path, {"2026-12-04": FULL_3 | {"Nifty 50": 25700.25}}, "2026-12-04") == 0
    assert "NOT written" not in capsys.readouterr().out
    got = pd.read_parquet(path)
    assert sorted(got["date"].dt.day.unique()) == [2, 3, 4] and len(got) == 9


def test_a_second_read_that_changes_a_stored_close_keeps_it_and_stores_the_rest(tmp_path, monkeypatch, capsys):
    # S322 G2: it refused the whole night, and the last stored day is asked again, so every later night too.
    c = _collector()
    path, out = tmp_path / "nse_indices.parquet", tmp_path / "out"
    monkeypatch.setenv("GITHUB_OUTPUT", str(out))
    _store(c, path, {"2026-12-02": FULL_2, "2026-12-03": FULL_3})
    answers = {"2026-12-03": FULL_3 | {"Nifty 50": 25650.0}, "2026-12-04": FULL_3 | {"Nifty 50": 25700.25}}
    assert _run(c, monkeypatch, path, answers, "2026-12-04") == 0
    said = capsys.readouterr().out
    assert "::error::Refused, NSE now gives nifty_50 2026-12-03 another close: 25648.5 -> 25650.0" in said
    got = pd.read_parquet(path).set_index(["date", "key"])["close"]
    assert got[(pd.Timestamp("2026-12-03"), "nifty_50")] == 25648.5          # never changed
    assert got[(pd.Timestamp("2026-12-04"), "nifty_50")] == 25700.25 and len(got) == 9
    assert "restated=1" in out.read_text()                                   # the workflow fails on this
