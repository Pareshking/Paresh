"""S420: the companies whose accounts we have not: the list, the read of their pages on a stand-in of the site (a small server on 127.0.0.1, so that no
test asks the real one), the checks of a page, and the count of how far it is. The pages are made by hand, but for the quarters of TCS, which are a page
as the site gave it (tests/fixtures)."""
from __future__ import annotations

import inspect
import json
import socket
import threading
import time
from collections import Counter
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

import pandas as pd
import pytest
import yaml

from scripts import r2_publish
from scripts import screener_companies as companies
from scripts import screener_earnings as weekly
from scripts import screener_missing as job
from scripts import screener_pages_keep as keep
from src.engine.index_universe import all_ever_members
from src.engine.membership import members_on
from tests import _r2_stub as stub
from tests.test_s359_companies import YEARS, page, section

ROOT = Path(__file__).resolve().parents[1]
TODAY = date(2027, 6, 1)
ENDS = ["2025-03-31", "2025-06-30", "2025-09-30", "2025-12-31", "2026-03-31", "2026-06-30", "2026-09-30", "2026-12-31", "2027-03-31"]


# ── who is missing ────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def wanted():
    return job.wanted("abcd")


def test_each_company_is_on_the_list_once_and_none_that_we_have_or_that_is_listed_under_another_part(wanted):
    have, listed = set(job.with_accounts()), set(job.listed())
    assert len({m.code for m in wanted}) == len(wanted) and not {m.code for m in wanted} & have
    assert all((m.code in listed) == (m.part == "b") for m in wanted)
    assert [p for p, _ in Counter(m.part for m in wanted).items()] == list("abcd")           # in the order of the read
    assert {m.code for m in wanted if m.part == "b"} == listed - have - set(job.SAME)
    assert not set(job.SAME) & {m.code for m in wanted}


def test_every_code_of_the_indices_comes_to_a_company_we_have_or_to_one_on_the_list(wanted):
    have, on = set(job.with_accounts()), {m.code for m in wanted}
    codes = job.Codes(set(job.listed()) | have)
    assert {codes.follow(s) for s in all_ever_members()} <= have | on
    assert set(job.SAME.values()) <= have | on
    five = job.index_history("nifty_500")
    gone = {m.code for m in wanted if m.part == "a"}
    for y in job.JUNES:
        assert {codes.follow(s) for s in members_on(five, f"{y}-06-30")} - have - set(job.listed()) <= gone


def test_a_merger_is_not_followed_and_a_new_name_is(wanted):
    by = {m.code: m for m in wanted}
    assert by["HDFC"].part == "a" and "merged" in by["HDFC"].why and "Junes" in by["HDFC"].why          # it had accounts of its own until 2023
    assert by["STER"].part == "c"
    codes = job.Codes({"TMPV", "BAJAJNIV", "FEL", "FELDVR", "LLOYDSME"})
    assert [codes.follow(c) for c in ("TATAMTRDVR", "MAHSCOOTER", "FELDVR", "LLOYDMETAL", "FUTUREVENT")] == ["TMPV", "BAJAJNIV", "FEL", "LLOYDSME", "FCONSUMER"]


def test_the_most_wanted_come_first_and_each_has_a_reason_a_name_and_an_address(wanted):
    of_500 = [int(m.why.split(" on ")[1].split(" of ")[0]) for m in wanted if m.part == "a" and " Junes since" in m.why and " on " in m.why]
    assert of_500 == sorted(of_500, reverse=True) and of_500[0] >= 8
    assert all(m.why and m.tries for m in wanted) and all(m.names for m in wanted if m.part != "d")
    taken = set(job.with_accounts()) | set(job.listed())
    assert not {a for m in wanted if m.part != "b" for a in m.tries} & taken                  # the page of a company we have is asked for under its own name only
    assert next(m for m in wanted if m.code == "HINVDIR").tries[0] == "id/1272648"            # one the site has under a number of its own


# ── the site's stand-in ───────────────────────────────────────────────────────

def whole(name: str, *, quarters=True, **more) -> str:
    """A company's page: its name, its quarters, its yearly tables up to March 2026 (131 in the year: 30 + 32 + 34 + 35)."""
    q = section("quarters", ENDS, {"Sales&nbsp;+": [300, 350, 380, 380, 390, 400, 410, 420, 430], "Net Profit&nbsp;+": [30, 30, 32, 34, 35, 36, 37, 38, 39], "EPS in Rs": [1] * 9}) if quarters else ""
    return f'<title>{name} share price | Key Insights</title><div id="top"><h1 class="h2">{name}</h1></div>' + more.pop("first", q) + page(**more)


@pytest.fixture
def site(monkeypatch):
    """What it answers: `pages` by code, 404 for any other; from request `refuse_at` on it refuses as `kind` says."""
    class Site:
        pages, asked, refuse_at, kind, hits = {}, [], None, "429", "[]"
    here = Site()
    here.pages, here.asked = {}, []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def give(self, status, text="", **head):
            body = text.encode()
            self.send_response(status)
            for k, v in head.items():
                self.send_header(k, v)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            path = unquote(self.path)
            here.asked.append((time.monotonic(), path))
            if path.startswith("/login/"):
                return self.give(200, '<form action="/login/"><input name="username"><input type="password" name="password"></form>')
            if here.refuse_at and len(here.asked) >= here.refuse_at:
                if here.kind == "login":
                    return self.give(302, Location="/login/?next=/")
                return self.give(200, "<title>Just a moment...</title>") if here.kind == "person" else self.give(int(here.kind), "no")
            if path.startswith("/api/"):
                return self.give(200, here.hits)
            code = path.removeprefix("/company/").removesuffix("consolidated/").strip("/")
            return self.give(200, here.pages[code]) if code in here.pages else self.give(404, "no such page")
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, args=(.05,), daemon=True).start()
    monkeypatch.setattr(weekly, "BASE", f"http://127.0.0.1:{server.server_port}")
    for name in ("no_proxy", "NO_PROXY"):
        monkeypatch.setenv(name, "127.0.0.1")
    refused = socket.socket.connect

    def connect(sock, address):
        """tests/conftest.py refuses every address, as a program on this machine may hand a request on: this one server, at its own port, is let through."""
        return super(socket.socket, sock).connect(address) if address == server.server_address else refused(sock, address)
    monkeypatch.setattr(socket.socket, "connect", connect)
    yield here
    server.shutdown()
    server.server_close()


@pytest.fixture
def at_once(monkeypatch):
    slept = []
    monkeypatch.setattr(weekly.time, "sleep", slept.append)
    return slept


def five() -> list[job.Missing]:
    return [job.Missing(c, "b", "listed on NSE", [f"{c.title()} Works Limited"], [c]) for c in ("AAA", "BBB", "CCC", "DDD", "EEE")]


def run(tmp_path, todo, cache="pages", **k):
    said = {"pages": 1200, "minutes": 100, "pause": 1.5, "today": TODAY, "state_path": str(tmp_path / "state.json"), "out": str(tmp_path / "out.csv")} | k
    return job.ask(str(tmp_path / cache), todo, said.pop("pages"), said.pop("minutes"), said.pop("pause"), **said)


def companies_of(site) -> list[str]:
    return [p.split("/")[2] for _, p in site.asked if p.startswith("/company/")]


def test_one_page_at_a_time_and_a_second_and_a_half_between_two(site, tmp_path):
    """The one test that waits: 0.2 seconds are asked for, and 1.5 are kept."""
    for m in five():
        site.pages[m.code] = whole(m.names[0])
    run(tmp_path, five()[:3], pause=.2)
    times = [t for t, _ in site.asked]
    assert companies_of(site) == ["AAA", "BBB", "CCC"] and all(b - a >= 1.5 for a, b in zip(times, times[1:]))


@pytest.mark.parametrize("kind", ["403", "429", "login", "person"])
def test_the_first_refusal_ends_the_run_and_no_later_one_goes_on_by_itself(site, tmp_path, at_once, capsys, kind):
    for m in five():
        site.pages[m.code] = whole(m.names[0])
    site.refuse_at, site.kind = 3, kind
    run(tmp_path, five())
    assert companies_of(site)[:3] == ["AAA", "BBB", "CCC"] and len(companies_of(site)) == 3 and "::error::The site stopped the read" in capsys.readouterr().out
    assert set(json.loads((tmp_path / "pages" / "manifest.json").read_text())) == {"AAA", "BBB"} and (tmp_path / "pages" / weekly.REFUSED).exists()
    assert json.loads((tmp_path / "state.json").read_text())["refused"]
    asked, site.refuse_at = len(site.asked), None
    assert run(tmp_path, five()) == 1 and len(site.asked) == asked                            # the next run says why it asks for nothing
    assert run(tmp_path, five(), go_on=True) == 0
    assert companies_of(site)[3:] == ["CCC", "DDD", "EEE"] and json.loads((tmp_path / "state.json").read_text())["refused"] is None


def test_the_read_of_every_company_stops_at_the_same_word():
    """One site, one stop: the read of every company (S359) writes and reads the same file."""
    of = [inspect.signature(f).parameters["state_path"].default for f in (job.ask, companies.every)]
    assert of == [companies.STATE, companies.STATE]


def test_one_that_is_not_found_gets_a_line_and_the_run_goes_on(site, tmp_path, at_once):
    gone = job.Missing("OLDMILL", "a", "in the Nifty 500", ["Old Mill Limited", "Older Mill Limited"], ["NEWMILL", "OLDMILL", "512345"])
    number = job.Missing("NUMBER", "c", "once in an index", ["Number Seven Limited"], ["NUMBER", "507777"])
    site.pages = {"507777": whole("Number Seven Ltd"), "AAA": whole("Aaa Works Ltd")}
    run(tmp_path, [gone, number, five()[0]])
    assert [p for _, p in site.asked][:4] == [f"/company/{c}/consolidated/" for c in ("NEWMILL", "OLDMILL", "512345")] + ["/api/company/search/?q=Old Mill&v=3"]
    told, years, _ = job.judge(str(tmp_path / "pages"), {m.code: m for m in (gone, number, *five())}, set(), TODAY)
    told = told.set_index("code")
    assert told.at["OLDMILL", "why_not"] == "the site has no page under NEWMILL or OLDMILL or 512345, nor by the name Old Mill Limited"
    assert told.at["NUMBER", "years"] == 3 and told.at["AAA", "years"] == 3 and set(years["symbol"]) == {"NUMBER", "AAA"}


def test_a_fault_of_the_line_is_asked_for_again_and_a_missing_page_is_not(site, tmp_path, at_once):
    site.pages = {m.code: whole(m.names[0]) for m in five()[2:]}
    site.refuse_at, site.kind = 2, "503"
    run(tmp_path, five()[:2])
    site.refuse_at, site.asked = None, []
    run(tmp_path, five())
    assert "AAA" not in companies_of(site) and companies_of(site)[0] == "BBB"


def test_a_run_ends_at_its_number_of_pages_and_the_next_asks_only_for_the_rest(site, tmp_path, at_once, capsys):
    site.pages = {m.code: whole(m.names[0]) for m in five()}
    run(tmp_path, five(), pages=2)
    assert companies_of(site) == ["AAA", "BBB"] and "3 companies are left" in capsys.readouterr().out
    run(tmp_path, five())
    run(tmp_path, five())
    assert companies_of(site) == ["AAA", "BBB", "CCC", "DDD", "EEE"]


def test_a_dry_run_says_what_it_would_ask_for_and_asks_for_nothing(site, tmp_path, at_once, capsys):
    assert run(tmp_path, five(), dry_run=True, pages=3) == 0
    out = capsys.readouterr().out
    assert not site.asked and f"AAA: {weekly.BASE}/company/AAA/consolidated/" in out and "... and 2 more in later runs" in out
    assert "5 left: 5 to 10 requests, 0 to 0 minutes at 1.5 s" in out and not list((tmp_path / "pages").glob("*")) and not (tmp_path / "state.json").exists()


def test_a_code_with_a_sign_in_it_and_a_page_under_a_number(site, tmp_path, at_once):
    site.pages = {"S&S": whole("S and S Power Ltd"), "id/77": whole("Direct Ltd")}
    todo = [job.Missing("S&S", "b", "", ["S & S Power Limited"], ["S&S"]), job.Missing("DIRECT", "c", "", ["Direct Limited"], ["id/77", "DIRECT"])]
    run(tmp_path, todo)
    told, _, _ = job.judge(str(tmp_path / "pages"), {m.code: m for m in todo}, set(), TODAY)
    assert list(told["years"]) == [3, 3]


# ── the pages on R2, and the stores they fill ─────────────────────────────────

@pytest.fixture
def r2(monkeypatch):
    """The repository's own store over the tests' stand-in of it: nothing leaves the process."""
    from src.storage import publish as storage_publish
    from src.storage import r2 as storage_r2
    adapter = stub.archive(stub.Client())
    for where in (storage_publish, storage_r2):
        monkeypatch.setattr(where, "R2Archive", lambda _config: adapter)
    monkeypatch.setattr(storage_r2.R2Config, "from_env", classmethod(lambda cls: None))

    def put(path, dataset):
        r2_publish.publish(Path(path), dataset=dataset, source="test", key_root=f"archive/{dataset}", pipeline_version="test", skip_if_published=True)
    return put


def stores(tmp_path) -> tuple[str, str]:
    """Both stores with one company that was read before."""
    cache = tmp_path / "before"
    cache.mkdir()
    (cache / "OLD__consolidated.html").write_text(whole("Old Ltd"))
    (cache / "manifest.json").write_text(json.dumps({"OLD": {"status": 200, "read": "2027-05-20", "consolidated_url": "https://example.test/company/OLD/consolidated/"}}))
    newest = weekly.filed_quarter(TODAY)
    q, c = str(tmp_path / "quarters.parquet"), str(tmp_path / "companies.parquet")
    rows, _ = companies.rows_of(str(cache), newest, "2027-05-20")
    companies.company.write(companies.company.merge(None, rows, "2027-05-20"), c, "2027-05-20")
    weekly.write_store(weekly.merge(None, weekly.page_rows(str(cache), "2027-05-20", "", newest), "2027-05-20"), q, "2027-05-20")
    return q, c


def test_the_pages_come_back_from_r2_and_what_is_kept_is_not_asked_for_again(site, tmp_path, at_once, r2):
    site.pages = {m.code: whole(m.names[0]) for m in five()[:4]}                              # the last one has no page
    q, c = stores(tmp_path)
    r2(q, weekly.R2_DATASET)
    r2(c, companies.R2_DATASET)
    who = {m.code: m for m in five()}
    for cache in ("one", "two", "three"):                                                     # three runs on three new machines
        run(tmp_path, five(), cache=cache, pages=3, from_r2=True)
        keep.pack([str(tmp_path / cache)], str(tmp_path / "p.parquet"))
        r2(tmp_path / "p.parquet", job.PAGES)
        assert job.build(str(tmp_path / cache), q, c, True, who, today=TODAY, out=str(tmp_path / "out.csv"), have={"OLD"}) == 0
        r2(q, weekly.R2_DATASET)
        r2(c, companies.R2_DATASET)
    assert companies_of(site) == ["AAA", "BBB", "CCC", "DDD", "EEE"]
    got = companies.read_store(None, True)
    assert set(got["symbol"]) == {"OLD", "AAA", "BBB", "CCC", "DDD"} and got["superseded_on"].isna().all() and not got.duplicated(["symbol", "part", "period_end"]).any()
    quarters = weekly.read_store(None, True, "")
    assert quarters.groupby("symbol", observed=True).size().to_dict() == dict.fromkeys(["OLD", "AAA", "BBB", "CCC", "DDD"], len(ENDS))
    told = job.read_out(str(tmp_path / "out.csv")).set_index("code")
    assert list(told.columns) == job.COLUMNS[1:] and told.at["EEE", "why_not"].startswith("the site has no page under EEE") and told.at["AAA", "note"] == ""
    assert (told.at["AAA", "years_from"], told.at["AAA", "years_to"], told.at["AAA", "years"], told.at["AAA", "quarters"]) == ("2024-03-31", "2026-03-31", 3, 9)


def test_a_run_without_the_pages_kept_asks_for_nothing(site, tmp_path, at_once):
    """The lines say that five were read; a machine that has not their pages would ask for all of them again."""
    pd.DataFrame([{"code": "AAA", "years": 3, "why_not": ""}, {"code": "BBB", "why_not": f"{job.NO_ANSWER} (HTTP 503): asked for again"}], columns=job.COLUMNS).to_csv(tmp_path / "out.csv", index=False)
    assert run(tmp_path, five()) == 1 and not site.asked


def kept(tmp_path, pages: dict[str, str], name="kept", read="2027-06-01", **entry) -> str:
    cache = tmp_path / name
    cache.mkdir()
    for s, text in pages.items():
        (cache / f"{s}__consolidated.html").write_text(text)
    (cache / "manifest.json").write_text(json.dumps({s: {"status": 200, "read": read, "consolidated_url": f"https://example.test/company/{s}/consolidated/", **entry.get(s, {})} for s in pages}))
    return str(cache)


def test_a_store_that_is_not_found_is_not_replaced(tmp_path):
    cache = kept(tmp_path, {"AAA": whole("Aaa Works Ltd")})
    who = {m.code: m for m in five()}
    q, c = stores(tmp_path)
    Path(c).unlink()
    before = Path(q).read_bytes()
    assert job.build(cache, q, c, False, who, today=TODAY, out=str(tmp_path / "out.csv"), have=set()) == 1
    assert Path(q).read_bytes() == before and not Path(c).exists() and not (tmp_path / "out.csv").exists()


def test_a_page_of_another_form_writes_nothing(tmp_path):
    who = {m.code: m for m in five()}
    q, c = stores(tmp_path)
    cache = kept(tmp_path, {m.code: f'<div id="top"><h1>{m.names[0]}</h1></div>' for m in five()})
    assert job.build(cache, q, c, False, who, today=TODAY, out=str(tmp_path / "out.csv"), have=set()) == 1 and not (tmp_path / "out.csv").exists()


def test_an_older_page_does_not_take_the_place_of_a_newer_reading(tmp_path):
    """The weekly job read the company after this page was kept."""
    q, c = stores(tmp_path)
    cache = kept(tmp_path, {"OLD": whole("Old Ltd", first=section("quarters", ENDS, {"Sales": [1] * 9, "Net Profit": [2] * 9}))}, read="2027-05-19")
    assert job.build(cache, q, c, False, {"OLD": job.Missing("OLD", "b", "", ["Old Limited"], ["OLD"])}, today=TODAY, out=str(tmp_path / "out.csv"), have=set()) == 0
    got = pd.read_parquet(q)
    assert len(got) == len(ENDS) and got["superseded_on"].isna().all() and got["net_profit"].min() == 30


# ── what a page must be ───────────────────────────────────────────────────────

def line(tmp_path, text, part="a", names=("Aaa Works Limited",), have=frozenset(), on_nse=frozenset(), **entry) -> dict:
    cache = kept(tmp_path, {"AAA": text}, name=f"k{len(list(tmp_path.iterdir()))}", AAA=entry)
    told, years, quarters = job.judge(cache, {"AAA": job.Missing("AAA", part, "", list(names), ["AAA"])}, set(have), TODAY, on_nse)
    assert told["years"].notna().all() or years.empty and quarters.empty                     # no figure of a page with a fault is taken
    return told.iloc[0].fillna("").to_dict()


def test_the_page_as_the_site_gave_it_and_its_years_near_their_quarters(tmp_path):
    """The quarters of TCS as the site has them, and its two years as we hold them: 48,797 and 49,454 crore."""
    real = (ROOT / "tests" / "fixtures" / "screener_quarters_TCS.html").read_text(encoding="utf-8")
    years = section("profit-loss", ["2024-03-31", "2025-03-31", "2026-03-31"], {"Sales": ["240,893", "255,324", "267,021"], "Net Profit": ["46,099", "48,797", "49,454"]})
    head = '<div id="top"><h1>Tata Consultancy Services Ltd</h1></div>'
    got = line(tmp_path, head + real + years, names=["Tata Consultancy Services Limited"])
    assert (got["years"], got["quarters"], got["years_to"], got["why_not"], got["note"]) == (3, 13, "2026-03-31", "", "")
    got = line(tmp_path, head + real + years.replace("49,454", "59,454"), names=["Tata Consultancy Services Limited"])
    assert got["note"] == "profit of the year to 2026-03-31 59454, its four quarters 49454" and got["years"] == 3


@pytest.mark.parametrize(("more", "why"), [
    ({"first": section("quarters", ENDS, {"Sales": [1] * 9, "Net Profit": [1] * 9}).replace("Crores", "Lakhs")}, "quarters: not said to be in crore"),
    ({"first": section("quarters", [*ENDS[:-1], ENDS[-2]], {"Sales": [1] * 9, "Net Profit": [1] * 9})}, "quarters: a date twice"),
    ({"profit-loss": section("profit-loss", YEARS[::-1], {"Sales": [1, 2, 3], "Net Profit": [1, 2, 3]})}, "profit-loss: dates out of order"),
    ({"balance-sheet": section("balance-sheet", YEARS, {"Borrowings": [1, 2, 3]}).replace("Crores", "Millions")}, "balance-sheet: not said to be in crore")])
def test_a_page_with_a_fault_gives_no_figure(tmp_path, more, why):
    assert line(tmp_path, whole("Aaa Works Ltd", **more))["why_not"] == f"its page is not sound, no figure taken: {why}"


def test_the_page_of_another_company_gives_no_figure(tmp_path):
    other = {"consolidated_url": "https://example.test/company/BIGBANK/consolidated/"}
    assert line(tmp_path, whole("Big Bank Ltd"), **other)["why_not"] == "the page found is another company's, or its name could not be read: 'Big Bank Ltd'"
    assert line(tmp_path, whole("Big Bank Ltd"), have={"BIGBANK"}, **other)["why_not"] == "its page is that of BIGBANK, whose accounts we have"
    assert line(tmp_path, whole("Aaa Works Ltd"), on_nse={"BIGBANK"}, **other)["why_not"] == "its page is that of BIGBANK, read in its own line"       # a later company of the same name
    assert line(tmp_path, whole("AAA Works Ltd.", **{"profit-loss": "", "cash-flow": "", "ratios": ""}))["why_not"] == "its page has no yearly accounts"
    assert line(tmp_path, whole("Aaa Works Ltd"), names=[])["note"] == "no name of ours to compare the page's with: Aaa Works Ltd"


@pytest.mark.parametrize(("said", "ours", "same"), [
    ("GRUH Finance Ltd", "Gruh Finance Limited.", True), ("Alstom India Ltd(Merged)", "Alstom India Ltd.", True), ("Techno Electric & Engineering Company Ltd", "Techno Electric and Engineering Co. Ltd.", True),
    ("HSBC Invest Direct (India) Ltd", "HSBC InvestDirect (India) Limited", True), ("Bandhan Bank Ltd", "Andhra Bank", False), ("Tata Steel Ltd", "Tata Steel Bsl Limited", False),
    ("Indian Bank", "Allahabad Bank", False), ("State Bank of India", "State Bank of Travancore", False), ("ITC Ltd", "ITC Hotels Ltd.", False), ("", "Allahabad Bank", False)])
def test_a_page_is_known_by_its_name(said, ours, same):
    assert job.same_company(said, [ours]) is same


def test_the_checks_run_on_pages_kept_of_companies_we_have(tmp_path, capsys):
    """The 1,644 pages of 1 January 2027 on R2 need no request: the rules, the one of the name above all, can be tried on them before the first run."""
    cache = kept(tmp_path, {"TCS": whole("Tata Consultancy Services Ltd"), "INFY": whole("Another Name Ltd")})
    assert job.main(["check", "--cache", cache]) == 0
    out = capsys.readouterr().out
    assert "2 companies asked for: 1 with yearly accounts, 1 with a line why not" in out and "the page found is another company's" in out
    for bad in (["check"], ["ask", "--cache", str(ROOT / "pages")], ["build", "--cache", cache], ["list", "--parts", "x"]):
        with pytest.raises(SystemExit):
            job.main(bad)


# ── the pages' two copies ─────────────────────────────────────────────────────

def test_the_pages_files_do_not_grow_and_one_that_joins_a_list_is_in_them_without_a_visit(tmp_path, monkeypatch):
    """The new pages take the newest quarter that 6 of 10 companies of the file have: companies nobody reads each quarter must not be counted."""
    q, c = stores(tmp_path)
    monkeypatch.setattr(weekly, "MISSING_CSV", str(tmp_path / "out.csv"))
    who = {m.code: m for m in five()}
    assert job.build(kept(tmp_path, {"AAA": whole("Aaa Works Ltd"), "BBB": whole("Bbb Works Ltd")}), q, c, False, who, today=TODAY, out=str(tmp_path / "out.csv"), have={"OLD"}) == 0
    week = kept(tmp_path, {"OLD": whole("Old Ltd")}, name="week")
    for lists, shown in ((["OLD"], {"OLD"}), (["OLD", "BBB"], {"OLD", "BBB"})):
        universe = (lambda lists=lists: lists), (lambda: {})
        assert companies.build([week], c, False, csv=str(tmp_path / "companies.csv"), today=TODAY, universe=universe, state_path=str(tmp_path / "state.json")) == 0
        assert weekly.build(week, str(tmp_path / "quarters.csv"), str(tmp_path / "earnings.csv"), q, universe=lambda lists=lists: lists) == 0
        assert set(pd.read_csv(tmp_path / "companies.csv")["symbol"]) == set(pd.read_csv(tmp_path / "quarters.csv")["symbol"]) == shown
        assert set(pd.read_parquet(c)["symbol"]) == set(pd.read_parquet(q)["symbol"]) == {"OLD", "AAA", "BBB"}         # the stores keep all
    assert weekly.not_for_the_pages({"AAA"}, str(tmp_path / "none.csv")) == set()


# ── how far it is ─────────────────────────────────────────────────────────────

def table(text: str) -> dict[str, list[str]]:
    return {cells[0]: cells[1:] for row in text.splitlines() if row.startswith("| ") and (cells := [c.strip() for c in row.strip("|").split("|")])}


def test_the_count_of_each_june(tmp_path, capsys, wanted):
    assert job.done("abc", str(tmp_path / "none.csv")) is False
    before = table(capsys.readouterr().out)
    assert all(before[str(y)][0] == "500" for y in job.JUNES) and int(before["2015"][1]) >= 405 and int(before["2026"][1]) >= 495
    assert before["2015"][4] == "no" and before["2026"][4] == "yes"
    a = [m for m in wanted if m.part == "a"]
    rows = [{"code": m.code, "years_from": "2014-03-31", "years_to": "2026-03-31", "years": 13, "quarters": 0, "why_not": ""} for m in a[:-1]] + [{"code": a[-1].code, "why_not": "the site has no page under X"}]
    pd.DataFrame(rows, columns=job.COLUMNS).to_csv(tmp_path / "out.csv", index=False)
    job.done("abc", str(tmp_path / "out.csv"))
    after = table(capsys.readouterr().out)
    assert after["a: left the Nifty 500 since 2015, gone"] == [str(len(a)), str(len(a) - 1), "1", "0"]
    gone = int(before["2015"][3].split(" / ")[0])
    assert gone - 1 <= int(after["2015"][1]) - int(before["2015"][1]) <= gone


def test_done_is_said_when_every_company_has_accounts_or_a_line(tmp_path, capsys, monkeypatch, wanted):
    rows = [{"code": m.code, "years_from": "2014-03-31", "years_to": "2026-03-31", "years": 13, "quarters": 0, "why_not": ""} for m in wanted if m.part != "d"]
    pd.DataFrame(rows, columns=job.COLUMNS).to_csv(tmp_path / "out.csv", index=False)
    assert job.done("abc", str(tmp_path / "out.csv")) is True and "Done: yes" in capsys.readouterr().out


# ── the workflow ──────────────────────────────────────────────────────────────

def test_the_workflow_is_started_by_a_person_only_and_keeps_the_pages_first():
    folder = ROOT / ".github" / "workflows"
    text = (folder / "screener_missing.yml").read_text(encoding="utf-8")
    said = yaml.safe_load(text)
    started = said[True]                                # yaml reads the word "on" as true
    assert list(started) == ["workflow_dispatch"] and started["workflow_dispatch"]["inputs"]["dry_run"]["default"] is True and started["workflow_dispatch"]["inputs"]["go_on"]["default"] is False
    others = [f.name for f in folder.glob("*.yml") if f.name != "screener_missing.yml" and "screener_missing" in f.read_text(encoding="utf-8")]
    assert others == []                                 # and no other workflow starts it
    week = yaml.safe_load((folder / "screener_earnings.yml").read_text(encoding="utf-8"))
    assert said["concurrency"] == week["concurrency"]   # both write the same two stores
    steps = said["jobs"]["read"]["steps"]
    names = [s.get("name", "") for s in steps]
    assert names.index("Keep the pages") < names.index("Check the pages and add their accounts to the two stores") < names.index("Commit and push the line of each company")
    writing = [s for s in steps if "r2_publish" in s.get("run", "") or "build" in s.get("run", "") or "commit_and_push" in s.get("run", "")]
    assert len(writing) == 5 and all("!inputs.dry_run" in s["if"] for s in writing)
