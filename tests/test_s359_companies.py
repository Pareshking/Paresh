"""S359: a company's yearly accounts, cash, loans and owners: the reader of its page, the store, and the one read of every company. The pages here are
small tables made by hand, of companies that do not exist."""
from __future__ import annotations

import json
from collections import Counter
from datetime import date

import pandas as pd
import pytest

from scripts import screener_companies as job
from scripts import screener_earnings as weekly
from src.loaders import screener_company as reader


def section(name: str, heads: list, rows: dict, basis: str = "Consolidated") -> str:
    """`heads`: "2026-03-31", or ("2026-03-31", "Mar 2026 18m"), or "TTM"."""
    ths = "".join(f'<th data-date-key="{h[0]}">{h[1]}</th>' if isinstance(h, tuple) else "<th>TTM</th>" if h == "TTM" else f'<th data-date-key="{h}">{h}</th>' for h in heads)
    trs = "".join(f"<tr><td class='text'>{k}</td>" + "".join(f"<td>{v}</td>" for v in vs) + "</tr>" for k, vs in rows.items())
    return f'<section id="{name}"><h2>{name}</h2><p>{basis} Figures in Rs. Crores</p><table><thead><tr><th></th>{ths}</tr></thead><tbody>{trs}</tbody></table></section>'


YEARS = ["2024-03-31", "2025-03-31", "2026-03-31"]


def page(basis: str = "Consolidated", owners: bool = True, **more) -> str:
    parts = {
        "profit-loss": section("profit-loss", [*YEARS, "TTM"], {"Sales&nbsp;+": ["1,000", "1,200", "1,500", "1,600"], "OPM %": ["20%"] * 4, "Other Income&nbsp;+": [10, 12, "-5", 14],
                               "Interest": [20, 21, 25, 30], "Profit before tax": [150, 180, 175, 270], "Tax %": ["25%"] * 4, "Net Profit&nbsp;+": [112, 135, 131, 202], "EPS in Rs": [1.12, 1.35, 1.31, 2.02]}, basis),
        "balance-sheet": section("balance-sheet", [*YEARS, "2026-09-30"], {"Equity Capital": [10] * 4, "Reserves": [500, 600, 700, 800], "Borrowings&nbsp;+": [200, 210, 260, 180], "Investments": ["", 5, 6, 7]}, basis),
        "cash-flow": section("cash-flow", YEARS, {"Cash from Operating Activity&nbsp;+": [100, "-20", 220], "Cash from Financing Activity&nbsp;+": [-30, 60, -90], "Free Cash Flow": [40, "-80", 100], "CFO/OP": ["50%"] * 3}, basis),
        "ratios": section("ratios", YEARS, {"Debtor Days": [40, 41, 42], "ROCE %": ["18%", "19%", "17%"]}, basis),
        "shareholding": section("shareholding", ["2026-06-30", "2026-09-30"], {"Promoters&nbsp;+": ["50.10%", "49.02%"], "FIIs&nbsp;+": ["10.00%", "11.50%"], "DIIs&nbsp;+": ["5.00%", "5.00%"], "No. of Shareholders": ["10,000", "9,500"]}, ""),
    }
    if not owners:
        parts.pop("shareholding")
    return "<div id='top'></div>" + "".join((parts | more).values())


def at(got: reader.Company, part: str, day: str) -> dict:
    return next(r for r in got.rows if r["part"] == part and r["period_end"] == day)


# ── the reader ────────────────────────────────────────────────────────────────

def test_the_five_tables_are_one_row_a_date():
    got = reader.parse_company(page(), "2026-09-30")
    assert not got.unknown and not got.missing
    r = at(got, "accounts", "2026-03-31")
    assert (r["sales"], r["sales_label"], r["other_income"], r["borrowings"], r["cash_operating"], r["roce_pct"], r["months"], r["basis"]) == (1500, "Sales", -5, 260, 220, 17, 12, "consolidated")
    assert at(got, "accounts", "2025-03-31")["cash_free"] == -80                     # a number below nothing
    assert at(got, "accounts", "2024-03-31").get("investments") is None              # an empty cell is no nought
    half = at(got, "accounts", "2026-09-30")
    assert half["borrowings"] == 180 and half["months"] is None and half.get("sales") is None      # the half year has what it owes, not what it earned
    assert at(got, "twelve_months", "2026-09-30")["pbt"] == 270                      # the column without a date is dated by the last quarter
    assert at(got, "owners", "2026-09-30")["founders"] == 49.02 and at(got, "owners", "2026-06-30")["holders"] == 10000


def test_a_row_it_does_not_know_is_dropped_and_counted_and_never_guessed():
    got = reader.parse_company(page(**{"balance-sheet": section("balance-sheet", YEARS, {"Borrowings": [1, 2, 3], "Owed to the moon": [7, 8, 9]})}), None)
    assert got.unknown == Counter({("balance-sheet", "owed to the moon"): 1})
    assert at(got, "accounts", "2026-03-31")["borrowings"] == 3 and 9 not in [v for v in at(got, "accounts", "2026-03-31").values()]


def test_a_banks_page_has_other_rows():
    got = reader.parse_company(page(**{"profit-loss": section("profit-loss", YEARS, {"Revenue": [90, 95, 99], "Financing Profit": [9, 9, 9], "Financing Margin %": ["1%"] * 3, "Net Profit": [5, 6, 7]}),
                                       "balance-sheet": section("balance-sheet", YEARS, {"Deposits": [800, 850, 900], "Borrowing": [50, 60, 70]}),
                                       "ratios": section("ratios", YEARS, {"ROE %": ["12%", "13%", "14%"]})}))
    r = at(got, "accounts", "2026-03-31")
    assert (r["sales"], r["sales_label"], r["deposits"], r["borrowings"], r["roe_pct"]) == (99, "Revenue", 900, 70, 14) and not got.unknown


def test_a_company_alone_a_year_of_the_company_alone_and_a_year_of_another_length():
    assert {r["basis"] for r in reader.parse_company(page("Standalone")).rows if r["part"] == "accounts"} == {"standalone"}
    heads = [("2018-03-31", "Mar 2018 (S)"), ("2019-03-31", "Mar 2019"), ("2020-09-30", "Sep 2020 18m")]
    got = reader.parse_company(page(**{"profit-loss": section("profit-loss", heads, {"Sales": [1, 2, 3]}), "cash-flow": section("cash-flow", heads, {"Cash from Operating Activity": [1, 2, 3]})}))
    assert at(got, "accounts", "2018-03-31")["basis"] == "standalone" and at(got, "accounts", "2019-03-31")["basis"] == "consolidated"
    assert at(got, "accounts", "2020-09-30")["months"] == 18


def test_a_new_listing_has_no_owners_and_an_empty_table_is_named():
    got = reader.parse_company(page(owners=False, ratios=section("ratios", YEARS, {"ROCE %": ["", "", ""]})))
    assert got.missing == ["ratios", "shareholding"] and not [r for r in got.rows if r["part"] == "owners"]
    assert reader.parse_company("<html>nothing here</html>").rows == []


# ── the store ─────────────────────────────────────────────────────────────────

def rows(text: str, symbol: str = "AAA", read: str = "2027-01-09") -> pd.DataFrame:
    return reader.frame([{"symbol": symbol, "read": read, **r} for r in reader.parse_company(text, "2026-09-30").rows])


def test_a_figure_that_changed_keeps_its_first_reading_and_the_same_page_changes_nothing(tmp_path):
    first = reader.merge(None, rows(page()), "2027-01-09")
    reader.write(first, tmp_path / "s.parquet", "2027-01-09")
    stored = pd.read_parquet(tmp_path / "s.parquet")                                  # days and categories, as the job gets them back
    again = reader.merge(stored, rows(page(), read="2027-01-16"), "2027-01-16")
    assert len(again) == len(first) and again["superseded_on"].isna().all() and set(again["read"]) == {"2027-01-16"}
    other = page(**{"cash-flow": section("cash-flow", YEARS, {"Cash from Operating Activity": [100, -20, 230], "Cash from Financing Activity": [-30, 60, -90], "Free Cash Flow": [40, -80, 100]})})
    moved = reader.merge(again, rows(other, read="2027-01-23"), "2027-01-23")
    both = moved[(moved["part"] == "accounts") & (moved["period_end"] == "2026-03-31")]
    assert list(both["cash_operating"]) == [220, 230] and list(both["superseded_on"].fillna("")) == ["2027-01-23", ""] and len(moved) == len(first) + 1
    assert len(reader.merge(moved, rows(other, read="2027-01-30"), "2027-01-30")) == len(moved)


def test_a_date_the_page_no_longer_shows_stays_and_another_company_is_not_touched():
    stored = reader.merge(None, pd.concat([rows(page()), rows(page(), "BBB")]), "2027-01-09")
    later = page(**{"cash-flow": section("cash-flow", YEARS[1:], {"Cash from Operating Activity": [-20, 220], "Cash from Financing Activity": [60, -90], "Free Cash Flow": [-80, 100]})})
    out = reader.merge(stored, rows(later, read="2027-02-20"), "2027-02-20")
    assert set(out[out["symbol"] == "BBB"]["read"]) == {"2027-01-09"} and len(out[out["symbol"] == "BBB"]) == len(stored) / 2


def test_the_pages_copy_has_the_readings_of_now_and_the_last_dates_only():
    quarters = [f"{y}-{m}" for y in range(2022, 2027) for m in ("03-31", "06-30", "09-30", "12-31")]
    text = page(shareholding=section("shareholding", quarters, {"Promoters": ["50%"] * len(quarters)}, ""))
    show = reader.for_pages(reader.merge(None, rows(text), "2027-01-09"))
    assert list(show.columns) == reader.PAGE_COLUMNS and (show["part"] == "owners").sum() == reader.QUARTERS and show["period_end"].max() == "2026-12-31"
    assert "debtor_days" not in show


# ── the first refusal ends it ─────────────────────────────────────────────────

class Answer:
    def __init__(self, status=200, text="<div id=\"top\"></div>"):
        self.status_code, self.text, self.headers = status, text, {}


@pytest.mark.parametrize("answer", [Answer(429), Answer(403), Answer(200, "<title>Just a moment...</title>"), Answer(200, "please solve the captcha")])
def test_a_refusal_is_not_tried_again(monkeypatch, answer):
    asked = []
    monkeypatch.setattr(weekly.requests, "get", lambda url, **k: asked.append(url) or answer)
    with pytest.raises(weekly.Blocked):
        weekly.once("https://example.test/company/AAA/")
    assert len(asked) == 1


def test_a_company_page_that_names_a_captcha_is_no_refusal(monkeypatch):
    monkeypatch.setattr(weekly.requests, "get", lambda url, **k: Answer(200, '<div id="top">Captcha Makers Ltd</div>'))
    assert weekly.once("https://example.test/").status_code == 200


def test_the_weekly_read_leaves_word_that_it_was_refused(monkeypatch, tmp_path):
    def refuse(*a, **k):
        raise weekly.Blocked("HTTP 429 on x")
    monkeypatch.setattr(weekly, "_consolidated_path", refuse)
    monkeypatch.setattr(weekly.time, "sleep", lambda s: None)
    monkeypatch.setattr(weekly, "company_ids", lambda *a, **k: {}, raising=False)
    said = weekly.fetch(str(tmp_path), 0, None, ["AAA"], {}, "2026-09-30")
    assert "429" in said and "429" in (tmp_path / weekly.REFUSED).read_text()


# ── the one read of every company ─────────────────────────────────────────────

SATURDAY = date(2027, 1, 9)


@pytest.fixture
def world(tmp_path, monkeypatch):
    """A list of six companies, and a site that answers `site.each` of them in a run, or refuses."""
    class Site:
        each, refuse, asked, text = 99, None, [], page()

        def fetch(self, cache, pause, limit, symbols, labels, newest, get=None, minutes=None):
            assert get is weekly.once and pause >= 1.5
            (tmp_path / cache).mkdir(exist_ok=True)
            got = {}
            for s in symbols[:self.each]:
                self.asked = [*self.asked, s]
                got[s] = {"status": 200, "read": "2027-01-09", "consolidated_url": f"https://example.test/company/{s}/consolidated/"}
                (tmp_path / cache / f"{s}__consolidated.html").write_text(self.text)
            (tmp_path / cache / "manifest.json").write_text(json.dumps(got))
            return self.refuse
    site = Site()
    monkeypatch.setattr(job, "company_data", lambda cache, manifest, newest: ({}, dict.fromkeys(manifest, "consolidated")))
    monkeypatch.setattr(weekly, "today_list", lambda path: {"EEE"})
    universe = (lambda: ["AAA", "BBB", "CCC", "DDD", "EEE", "FFF"]), (lambda: {})
    state = tmp_path / "state.json"

    def run(name, day=SATURDAY, **k):
        cache, store = str(tmp_path / name), str(tmp_path / "store.parquet")
        job.every(cache, k.pop("read", None), False, store, 100, 1.5, k.pop("go_on", False), k.pop("now", False), today=day, state_path=str(state), fetch=site.fetch, universe=universe, csv=str(tmp_path / "pages.csv"))
        done = job.build([cache], store, False, csv=str(tmp_path / "pages.csv"), today=day, universe=universe, state_path=str(state))
        return done, json.loads(state.read_text()) if state.exists() else None
    return site, run, tmp_path


def test_nothing_is_asked_before_its_day(world):
    site, run, _ = world
    assert run("a", date(2027, 1, 2)) == (0, None) and site.asked == []
    run("b", date(2027, 1, 2), now=True)
    assert len(site.asked) == 6


def test_it_goes_on_where_it_stopped_and_asks_each_company_once(world):
    site, run, tmp = world
    site.each = 4
    done, state = run("a")
    assert done == 0 and state["left"] == 2 and state["refused"] is None and site.asked[0] == "EEE"        # the main list first
    done, state = run("b", date(2027, 1, 16))
    assert state["left"] == 0 and sorted(site.asked) == ["AAA", "BBB", "CCC", "DDD", "EEE", "FFF"]
    run("c", date(2027, 1, 23))
    assert len(site.asked) == 6 and pd.read_csv(tmp / "pages.csv")["symbol"].nunique() == 6


def test_after_a_refusal_no_run_goes_on_until_a_person_says_so(world):
    site, run, _ = world
    site.each, site.refuse = 2, "HTTP 429 on x, not tried again"
    _, state = run("a")
    assert state["left"] == 4 and "429" in state["refused"]
    run("b", date(2027, 1, 16))
    assert len(site.asked) == 2
    site.each, site.refuse = 99, None
    _, state = run("c", date(2027, 1, 23), go_on=True)
    assert len(site.asked) == 6 and state["refused"] is None


def test_a_week_in_which_the_site_refused_the_results_asks_nothing_more(world):
    site, run, tmp = world
    (tmp / "week").mkdir()
    (tmp / "week" / weekly.REFUSED).write_text("HTTP 429")
    run("a", read=str(tmp / "week"))
    assert site.asked == []


def test_a_page_of_another_form_writes_nothing_and_is_not_asked_for_again(world):
    site, run, tmp = world
    site.text = page(**{"cash-flow": "", "balance-sheet": ""})
    done, state = run("a")
    assert done == 1 and not (tmp / "pages.csv").exists() and "another form" in state["refused"]
    run("b", date(2027, 1, 16))
    assert len(site.asked) == 6


def test_a_company_without_such_tables_is_not_asked_for_every_week(world):
    site, run, tmp = world
    whole = site.fetch

    def fetch(cache, *a, **k):
        said = whole(cache, *a, **k)
        (tmp / "a" / "CCC__consolidated.html").write_text("<div id='top'></div>")
        return said
    site.fetch = fetch
    assert run("a")[1]["nothing"] == ["CCC"]
    run("b", date(2027, 1, 16))
    assert site.asked.count("CCC") == 1


def test_the_kept_pages_fill_an_empty_store_and_then_nothing_is_asked(world):
    """The pages read on 1 January and kept: `build` alone makes the store and the pages' copy, and the first Saturday asks for none of them again."""
    site, run, tmp = world
    kept = tmp / "kept"
    kept.mkdir()
    entry = {"status": 200, "read": "2027-01-01", "consolidated_url": "https://example.test/"}
    (kept / "manifest.json").write_text(json.dumps({**dict.fromkeys(["AAA", "BBB", "CCC", "DDD", "EEE"], entry), "FFF": {**entry, "status": 404}, "GONE": entry}))
    for s in ("AAA", "BBB", "CCC", "DDD", "EEE", "GONE"):
        (kept / f"{s}__consolidated.html").write_text(page())
    universe = (lambda: ["AAA", "BBB", "CCC", "DDD", "EEE", "FFF"]), (lambda: {})
    assert job.build([str(kept)], str(tmp / "store.parquet"), False, csv=str(tmp / "pages.csv"), today=date(2027, 1, 5), universe=universe, state_path=str(tmp / "state.json")) == 0
    show = pd.read_csv(tmp / "pages.csv")
    assert set(show["symbol"]) == {"AAA", "BBB", "CCC", "DDD", "EEE"} and set(show["read"]) == {"2027-01-01"}       # the day the page was read, not today
    assert json.loads((tmp / "state.json").read_text())["nothing"] == ["FFF"]
    run("a")
    assert site.asked == []


OLD = ["2015-03-31", "2016-03-31", "2017-03-31"]


def ended() -> str:
    """The page of a group that lost its last subsidiary in 2017: its quarters may run on, its accounts do not."""
    return page(**{n: section(n, OLD, rows) for n, rows in (("profit-loss", {"Sales": [1, 2, 3]}), ("balance-sheet", {"Borrowings": [7, 8, 9]}), ("cash-flow", {"Cash from Operating Activity": [1, 2, 3]}), ("ratios", {"ROCE %": [1, 2, 3]}))})


def test_a_group_without_subsidiaries_is_read_from_the_page_of_the_company_alone(monkeypatch, tmp_path):
    assert reader.stopped(reader.parse_company(ended()).rows, "2026-09-30") and not reader.stopped(reader.parse_company(page()).rows, "2026-09-30")
    asked = []
    monkeypatch.setattr(weekly, "_consolidated_path", lambda sym, *a, **k: ("/company/AAA/consolidated/", type("R", (), {"status_code": 200, "text": ended(), "url": "https://example.test/company/AAA/consolidated/"})()))
    monkeypatch.setattr(weekly, "parse_quarters", lambda text: type("Q", (), {"rows": {"2026-09-30": 1}, "mixed": lambda self: False})())
    monkeypatch.setattr(weekly, "_get", lambda url, *a: asked.append(url) or type("R", (), {"status_code": 200, "text": page("Standalone")})())
    monkeypatch.setattr(weekly.time, "sleep", lambda s: None)
    monkeypatch.setattr(weekly, "load_ids", lambda *a, **k: {})
    weekly.fetch(str(tmp_path / "c"), 0, None, ["AAA"], {}, "2026-09-30")
    assert asked == ["https://example.test/company/AAA/"]
    monkeypatch.setattr(job, "company_data", lambda cache, manifest, newest: ({}, dict.fromkeys(manifest, "consolidated")))
    got, told = job.rows_of(str(tmp_path / "c"), "2026-09-30", "2027-01-09")
    assert got["period_end"].max() == "2026-09-30" and set(got[got["part"] == "accounts"]["basis"]) == {"standalone"} and told["alone"] == []


def test_a_page_kept_from_before_that_rule_is_asked_for_once_more(world):
    site, run, tmp = world
    whole = site.fetch
    site.text = ended()
    assert sorted(run("a")[1]["alone"]) == ["AAA", "BBB", "CCC", "DDD", "EEE", "FFF"]

    def fetch(cache, pause, limit, symbols, *a, **k):
        said = whole(cache, pause, limit, symbols, *a, **k)
        got = json.loads((tmp / "b" / "manifest.json").read_text())
        for s in got:
            got[s]["standalone_url"] = "https://example.test/"
        (tmp / "b" / "manifest.json").write_text(json.dumps(got))
        (tmp / "b" / "AAA__standalone.html").write_text(page("Standalone"))
        return said
    site.fetch = fetch
    assert run("b", date(2027, 1, 16))[1]["alone"] == []              # asked for once: where the company alone has no newer accounts either, that is what there is
    run("c", date(2027, 1, 23))
    assert len(site.asked) == 12 and pd.read_csv(tmp / "pages.csv").query("symbol == 'AAA'")["borrowings"].max() == 260


def test_a_week_that_finds_no_store_does_not_take_companies_off_the_page(world):
    """The pages' copy was merged before the first filling was on R2: a store of this week's few companies would replace all the others."""
    site, run, tmp = world
    run("a")
    text = (tmp / "pages.csv").read_text()
    (tmp / "store.parquet").unlink()
    site.each = 1
    pd.DataFrame({"symbol": [f"OLD{i}" for i in range(9)]}).to_csv(tmp / "pages.csv", index=False)
    text = (tmp / "pages.csv").read_text()
    assert run("b", date(2027, 1, 16))[0] == 1 and (tmp / "pages.csv").read_text() == text and not (tmp / "store.parquet").exists()
