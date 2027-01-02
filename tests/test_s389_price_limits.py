"""S389: each share's price limits and the closes at one: the exchange's files, the count from prices alone, the nightly run, the reader."""
import json
from pathlib import Path

import pandas as pd
import pytest

from scripts import build_price_limits as job
from src.engine import limit_study
from src.loaders import price_limits as pl

pytestmark = pytest.mark.usefixtures("warnings_heard")           # tests/conftest.py

# lines of the exchange's own files of 29 December 2026 (limits of 30 December), with only the columns that are read
SECURITIES = b"""FinInstrmId,TckrSymb,SctySrs,IssdCptl,PricRg,DelFlg
1,RATNAVEER,EQ,8.39263500000000E+07,257.45-284.55,N
2,BAFNAPH,BE,2.36563350000000E+07,621.35-646.65,N
3,CUPID,EQ,1.34466070000000E+09,341.40-417.20,N
4,NEAGI,EQ,1.00000000000000E+06,3062.00-3384.20,N
5,GONE,EQ,1.00000000000000E+06,1.00-2.00,Y
6,BONDX,GS,1.00000000000000E+06,90.00-110.00,N
7,ODD,EQ,1.00000000000000E+06,,N
"""
LIMITS = b"""Symbol,Series,Security Name,Band,Remarks
RATNAVEER,EQ,RATNAVEER PRECISION,5,"-"
BAFNAPH,BE,BAFNA PHARMACEUTICALS LIMITED,2,"-"
CUPID,EQ,CUPID LIMITED,No Band,"-"
NEAGI,EQ,NEAGI,5,"-"
"""


def day(d, rows):
    return pd.DataFrame(rows, columns=["symbol", "series", "prev_close", "high", "low", "close", "volume"]).assign(date=pd.Timestamp(d))


def test_the_exchanges_two_files():
    r, b = pl.read_ranges(SECURITIES), pl.read_bands(LIMITS)
    assert list(r["symbol"]) == ["RATNAVEER", "BAFNAPH", "CUPID", "NEAGI"]          # deleted, bond, no range: out
    assert r.set_index("symbol").loc["RATNAVEER", ["low", "high", "shares"]].tolist() == [257.45, 284.55, 83926350]
    assert b.set_index("symbol")["band"].to_dict() | {"CUPID": None} == {"RATNAVEER": 5, "BAFNAPH": 2, "CUPID": None, "NEAGI": 5}
    for read in (pl.read_ranges, pl.read_bands):
        with pytest.raises(ValueError):
            read(b"a,b\n1,2\n")
        with pytest.raises(ValueError):
            read(b"<html>This site is not accessible in your region</html>")


def test_who_closed_at_a_limit():
    rows = day("2026-12-30", [
        ("RATNAVEER", "EQ", 271.0, 257.45, 257.45, 257.45, 900),        # one price all day, the lowest
        ("BAFNAPH", "BE", 634.0, 646.65, 640.0, 646.65, 5491),          # it moved, and closed at the highest
        ("CUPID", "EQ", 379.3, 381.85, 273.0, 341.40, 10**6),           # futures on it: no fixed limit, whatever its close
        ("NEAGI", "EQ", 3223.1, 3384.2, 3300.0, 3384.0, 16),            # it touched the limit and closed under it
        ("NEW", "EQ", 100.0, 105.0, 105.0, 105.0, 10)])                 # in neither file: not known
    e = pl.at_limit(rows, pl.read_ranges(SECURITIES), pl.read_bands(LIMITS))
    assert e[["symbol", "side", "all_day", "by"]].values.tolist() == [["RATNAVEER", "L", 1, "x"], ["BAFNAPH", "H", 0, "x"]]
    assert pl.at_limit(rows.assign(volume=0), pl.read_ranges(SECURITIES), pl.read_bands(LIMITS)).empty        # no trade, no close


def test_worked_out_from_prices_alone():
    """Real days: Ratnaveer 22 to 24 December 2026, IRB 12 February 2024 (rounded to the nearest step), a ₹1 share whose one step is 5%."""
    e = pl.worked_out(pd.concat([
        day("2026-12-22", [("RATNAVEER", "EQ", 514.55, 514.0, 411.65, 411.65, 10)]), day("2026-12-23", [("RATNAVEER", "EQ", 411.65, 329.35, 329.35, 329.35, 10)]),
        day("2024-02-12", [("IRB", "EQ", 68.45, 69.2, 61.6, 61.6, 10), ("PENNY", "EQ", 1.0, 1.0, .95, .95, 10), ("TWO", "EQ", 100.0, 101.0, 98.0, 98.0, 10),
                           ("TWOBE", "BE", 100.0, 101.0, 98.0, 98.0, 10), ("ORDINARY", "EQ", 100.0, 101.0, 94.9, 94.9, 10), ("UP", "EQ", 100.0, 110.0, 101.0, 110.0, 10),
                           ("NOT_AT_LOW", "EQ", 100.0, 101.0, 94.0, 95.0, 10)])]))
    assert e[["symbol", "side", "all_day"]].values.tolist() == [["RATNAVEER", "L", 0], ["RATNAVEER", "L", 1], ["IRB", "L", 0], ["TWOBE", "L", 0], ["UP", "H", 0]]
    assert set(e["by"]) == {"c"}


def pack(tmp_path: Path, days, extra=(), drop=()) -> Path:
    """A raw daily file: 120 quiet shares, and what a test adds."""
    out = []
    for n, d in enumerate(days):
        quiet = [(f"Q{i}", "EQ", 100.0, 102.0, 99.0, 101.0, 1000 + n + i) for i in range(120)]
        out.append(day(d, quiet))
    out += [day(*x) for x in extra]
    p = tmp_path / "pack.parquet"
    pd.concat(out).to_parquet(p, index=False)
    return p


FALL = [("RATNAVEER", "EQ", 271.0, 257.45, 257.45, 257.45, 900)]


def asked(files):
    def ask(url):
        for key, body in files.items():
            if key in url:
                if isinstance(body, Exception):
                    raise body
                return body
        return None
    return ask


def run(tmp_path, p, monkeypatch, files=None):
    monkeypatch.setattr(job, "LEAST_SHARES", 2)
    monkeypatch.setattr(job, "study", lambda *a, **k: None)
    monkeypatch.setattr(job.Evening, "__init__", lambda self, ask=None: self.__dict__.update(ask=asked(files or {}), held={}, closed=False))
    assert job.main(["--pack", str(p), "--out", str(tmp_path)] + ([] if files is not None else ["--no-fetch"])) == 0
    return {k: tmp_path / k for k in ("at_limit.csv", "at_limit_history.parquet", "price_limits.json")}


def test_the_nightly_run(tmp_path, monkeypatch):
    days = ["2026-12-28", "2026-12-29"]
    out = run(tmp_path, pack(tmp_path, days, [("2026-12-29", [("HUBTOWN", "EQ", 150.0, 142.5, 142.5, 142.5, 9)])]), monkeypatch)
    hist = pd.read_parquet(out["at_limit_history.parquet"])
    assert hist["symbol"].tolist() == ["HUBTOWN"] and pd.read_csv(out["at_limit.csv"]).empty
    before = out["at_limit_history.parquet"].read_bytes()
    # the next evening: the exchange's limits of the 29th decide the 30th; a listed-today share comes in, one gone to delivery only is dated
    p = pack(tmp_path, [*days, "2026-12-30"], [("2026-12-29", [("HUBTOWN", "EQ", 150.0, 142.5, 142.5, 142.5, 9)]), ("2026-12-30", FALL + [("BAFNAPH", "BE", 634.0, 640.0, 630.0, 640.0, 5)]),
                                              ("2026-12-29", [("BAFNAPH", "EQ", 634.0, 640.0, 630.0, 634.0, 5)])])
    files = {"security_29122026": SECURITIES, "sec_list_29122026": LIMITS, "security_30122026": SECURITIES, "sec_list_30122026": LIMITS}
    out = run(tmp_path, p, monkeypatch, files)
    assert out["at_limit_history.parquet"].read_bytes() == before                                  # written once
    assert pd.read_csv(out["at_limit.csv"]).values.tolist() == [["2026-12-30", "RATNAVEER", "EQ", "L", 1, "x"]]
    held = json.loads(out["price_limits.json"].read_text())
    assert held["as_of"] == "2026-12-30" and held["shares"]["RATNAVEER"] == ["EQ", 5, 83926350, None]
    assert held["shares"]["BAFNAPH"] == ["BE", 2, 23656335, "2026-12-30"] and held["shares"]["Q1"] == ["EQ", None, None, None]
    # a second run of the same evening changes nothing
    same = {k: v.read_bytes() for k, v in out.items()}
    assert {k: v.read_bytes() for k, v in run(tmp_path, p, monkeypatch, files).items()} == same


def test_a_refusal_a_broken_file_and_the_night_after(tmp_path, monkeypatch, capsys):
    days = ["2026-12-28", "2026-12-29"]
    run(tmp_path, pack(tmp_path, days, [("2026-12-28", [("HUBTOWN", "EQ", 150.0, 142.5, 142.5, 142.5, 9)])]), monkeypatch)
    p = pack(tmp_path, [*days, "2026-12-30"], [("2026-12-30", FALL)])
    out = run(tmp_path, p, monkeypatch, {"NSE_CM": job.Refused("HTTP 403"), "sec_list": LIMITS})
    assert pd.read_csv(out["at_limit.csv"]).values.tolist() == [["2026-12-30", "RATNAVEER", "EQ", "L", 1, "c"]]       # from prices, and it says so
    assert "HTTP 403" in capsys.readouterr().out
    out = run(tmp_path, p, monkeypatch, {"NSE_CM": b"<html>no</html>", "sec_list": b"Symbol,Series,Band\nA,EQ,5\n"})
    assert pd.read_csv(out["at_limit.csv"])["by"].tolist() == ["c"]
    out = run(tmp_path, p, monkeypatch, {"NSE_CM": SECURITIES, "sec_list": LIMITS})
    assert pd.read_csv(out["at_limit.csv"])["by"].tolist() == ["x"]                                                    # asked for again
    held = json.loads(out["price_limits.json"].read_text())["shares"]["RATNAVEER"]
    run(tmp_path, p, monkeypatch, {"NSE_CM": job.Refused("HTTP 403")})
    assert json.loads(out["price_limits.json"].read_text())["shares"]["RATNAVEER"] == held                             # what was not given stays


def test_a_holiday_the_raw_file_repeats_is_no_session(tmp_path):
    a = pd.read_parquet(pack(tmp_path, ["2026-12-24"]))
    raw = pd.concat([a, a.assign(date=pd.Timestamp("2026-12-25")), a.assign(date=pd.Timestamp("2026-12-28"), volume=a["volume"] + 1), a.head(5).assign(date=pd.Timestamp("2026-12-26"))])
    assert [f"{d:%d}" for d in pl.sessions(raw)] == ["24", "28"]


def test_since_when_every_trade_is_delivered():
    r = pd.concat([day(f"2026-12-{d}", [("A", s, 1, 1, 1, 1, 1), ("NEW", "BE", 1, 1, 1, 1, 1)]) for d, s in ((21, "BE"), (22, "EQ"), (23, "BE"), (24, "BZ"))])
    assert pl.delivery_since(r) == {"A": ("BZ", pd.Timestamp("2026-12-23")), "NEW": ("BE", pd.Timestamp("2026-12-21"))}


def write(tmp_path, as_of="2026-12-30", limits_of="2026-12-30"):
    ev = pd.DataFrame([("2026-12-24", "RATNAVEER", "EQ", "L", 1, "c"), ("2026-12-29", "OLDNAME", "EQ", "L", 0, "x"), ("2026-12-30", "RATNAVEER", "EQ", "L", 1, "x"),
                       ("2026-12-29", "RATNAVEER", "EQ", "L", 0, "x"), ("2026-12-30", "UPPER", "EQ", "H", 1, "x")], columns=pl.COLUMNS)
    ev.head(1).assign(date=pd.to_datetime(ev["date"].head(1))).to_parquet(tmp_path / "h.parquet", index=False)
    ev.iloc[1:].to_csv(tmp_path / "r.csv", index=False)
    job.write_state(tmp_path / "s.json", pd.Timestamp(as_of), {"RATNAVEER": ["EQ", 5, 83926350, None], "STLTECH": ["BE", 5, 10, "2026-05-14"]},
                    limits_of and pd.Timestamp(limits_of), pd.Timestamp(as_of))
    return dict(recent=tmp_path / "r.csv", history=tmp_path / "h.parquet", now=tmp_path / "s.json")


def test_the_reader(tmp_path):
    cal = pd.to_datetime(["2026-12-24", "2026-12-28", "2026-12-29", "2026-12-30"])
    a = pl.AtLimit("2026-12-30", cal, pd.DataFrame({"old": ["OLDNAME"], "new": ["NEWNAME"], "date": [pd.Timestamp("2026-12-30")]}), **write(tmp_path))
    assert a.known and a.on("RATNAVEER", "2026-12-30") == ("L", True) and a.on("RATNAVEER", "2026-12-28") is None and a.on("UPPER", "2026-12-30") == ("H", True)
    assert a.run("RATNAVEER") == 2 and a.run("RATNAVEER", all_day=True) == 1 and a.run("UPPER") == 0 and a.run("NOBODY") == 0
    assert [f"{d:%d}" for d in a.days("RATNAVEER")] == ["24", "29", "30"] and a.days("NEWNAME") == [pd.Timestamp("2026-12-29")]
    assert a.shares["STLTECH"] == {"series": "BE", "band": 5, "shares": 10, "delivery_since": "2026-05-14"}
    # asked for an evening the site does not hold yet: not known, which is not "none"
    late = pl.AtLimit("2026-12-31", cal, **write(tmp_path))
    assert not late.known and late.run("RATNAVEER") == 0


def test_an_evening_without_the_exchanges_lists_keeps_their_own_day(tmp_path, monkeypatch, capsys):
    """S430: the limits of the evening before were written under tonight's date, and nothing was said of a list that was simply not there."""
    days = ["2026-12-28", "2026-12-29"]
    both = {"security_29122026": SECURITIES, "sec_list_29122026": LIMITS}
    with_it = [("2026-12-29", [("RATNAVEER", "EQ", 271.0, 275.0, 270.0, 271.0, 900)])]
    run(tmp_path, pack(tmp_path, days, with_it), monkeypatch, both)
    held = json.loads((tmp_path / "price_limits.json").read_text())
    assert (held["as_of"], held["limits_of"], held["numbers_of"]) == ("2026-12-29",) * 3 and "not there" not in capsys.readouterr().out
    later = pack(tmp_path, [*days, "2026-12-30"], [*with_it, ("2026-12-30", FALL)])
    run(tmp_path, later, monkeypatch, both)
    said = capsys.readouterr().out
    assert "::warning::price limits: sec_list_30122026.csv is not there" in said and "NSE_CM_security_30122026.csv.gz is not there" in said
    held = json.loads((tmp_path / "price_limits.json").read_text())
    assert (held["as_of"], held["limits_of"], held["numbers_of"]) == ("2026-12-30", "2026-12-29", "2026-12-29")
    assert held["shares"]["RATNAVEER"] == ["EQ", 5, 83926350, None]                         # what was not given stays, under its own day
    later = pack(tmp_path, [*days, "2026-12-30", "2026-12-31"], [*with_it, ("2026-12-30", FALL), ("2026-12-31", FALL)])
    run(tmp_path, later, monkeypatch, both)
    held = json.loads((tmp_path / "price_limits.json").read_text())
    assert (held["as_of"], held["limits_of"]) == ("2026-12-31", "2026-12-29") and held["shares"]["RATNAVEER"][1] == 5      # a second evening without it
    run(tmp_path, later, monkeypatch, both | {"sec_list_31122026": LIMITS})                  # the list came late, the other did not
    s = pl.state(tmp_path / "price_limits.json")
    assert s["limits_of"] == pd.Timestamp("2026-12-31") > s["numbers_of"] and s["shares"]["RATNAVEER"]["band"] == 5


def test_a_changed_number_says_when_the_old_one_was_last_seen(tmp_path):
    """Not the evening before when the list did not come on it (S430)."""
    job.write_state(tmp_path / "s.json", pd.Timestamp("2026-12-30"), {s: ["EQ", 5, 100, None] for s in ("AAA", "BBB", "CCC")}, None, pd.Timestamp("2026-12-29"))
    (tmp_path / "c.csv").write_text("date,symbol,shares,before\n" + "".join(f"2026-12-28,{s},100,\n" for s in ("AAA", "BBB", "CCC")))
    now = {s: ["EQ", 5, 120 if s == "AAA" else 100, None] for s in ("AAA", "BBB", "CCC")}
    assert job.note_changes(tmp_path / "c.csv", pd.Timestamp("2026-12-31"), now, pl.state(tmp_path / "s.json"), set(now)) == 1
    assert pd.read_csv(tmp_path / "c.csv").iloc[-1].tolist() == ["2026-12-31", "AAA", 120, "2026-12-29"]


@pytest.mark.parametrize("limits_of", ["2026-12-29", "2026-12-31", None])
def test_the_limits_of_another_evening_are_told_to_no_page(tmp_path, limits_of):
    """Who must deliver, and the closes at a limit, are of the day's own prices and stay; a file written before S430 has no day for its limits."""
    paths = write(tmp_path, limits_of=limits_of)
    if limits_of is None:
        paths["now"].write_text(paths["now"].read_text().replace('"limits_of": null,\n', ""))
    a = pl.AtLimit("2026-12-30", None, **paths)
    assert {s: v["band"] for s, v in a.shares.items()} == {"RATNAVEER": None, "STLTECH": None}
    assert a.known and a.shares["STLTECH"]["delivery_since"] == "2026-05-14" and a.on("RATNAVEER", "2026-12-30") == ("L", True)
    assert a.limits_of == (limits_of and pd.Timestamp(limits_of))
    assert {v["band"] for v in pl.AtLimit("2026-12-30", None, **write(tmp_path)).shares.values()} == {5}


def test_missing_and_damaged_files(tmp_path, caplog):
    none = dict(recent=tmp_path / "no.csv", history=tmp_path / "no.parquet", now=tmp_path / "no.json")
    a = pl.AtLimit("2026-12-30", None, **none)
    assert not a.known and a.events.empty and a.days("X") == [] and a.shares == {} and pl.study(tmp_path / "no.json") == {} and not caplog.records
    paths = write(tmp_path)
    paths["now"].write_text('{"as_of": "2026-12-30", "shares": {"A": [1]')
    paths["history"].write_bytes(b"not a parquet file")
    a = pl.AtLimit("2026-12-30", None, **paths)
    assert not a.known and len(a.events) == 4 and len(caplog.records) == 2
    paths["recent"].write_text("date,what\n2026-12-30,x\n")
    assert pl.AtLimit("2026-12-30", None, **paths).events.empty
    (tmp_path / "study.json").write_text('{"one_price": null}')
    assert pl.study(tmp_path / "study.json") == {}


def test_what_became_of_them(monkeypatch):
    """Four cases by hand: one price then free, one price then stuck again, moved then free, and one that stopped trading (left out)."""
    d = pd.bdate_range("2026-12-01", periods=12)
    raw = pd.DataFrame([(x, s, "EQ", 5) for s in ("A", "B", "GONE") for i, x in enumerate(d) if s != "GONE" or i < 3], columns=["date", "symbol", "series", "volume"])
    ev = pd.DataFrame([(d[1], "A", "EQ", "L", 1, "c"), (d[4], "B", "EQ", "L", 1, "c"), (d[5], "B", "EQ", "L", 0, "c"), (d[2], "GONE", "EQ", "L", 1, "c"), (d[7], "A", "EQ", "H", 1, "c")], columns=pl.COLUMNS)
    monkeypatch.setattr(limit_study.index_universe, "index_history", lambda key: {"baseline": {"date": "2026-11-30", "symbols": ["A", "B"]}, "changes": []} if key == "nifty_smallcap_250" else None)
    o = limit_study.count(raw, ev, pd.DataFrame({"old": [], "new": []}))
    assert (o["one_price"], o["one_price_days"], o["moved"], o["moved_days"], o["shares"]) == (50, 2, 100, 1, 3)
    assert o["spells"] == {"n": 2, "companies": 2, "one": 50, "two": 50, "three_four": 0, "five": 0}
    assert limit_study.chain(pd.DataFrame({"old": ["A", "B", "X"], "new": ["B", "C", "X"]}), ["A", "X"]) == {"A": "C", "X": "X"}
