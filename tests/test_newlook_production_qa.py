"""The parts of the new look's production QA (S388) that need no browser."""
from datetime import date

from scripts import newlook_production_qa as qa


def test_every_page_of_the_app_is_asked_for_and_the_built_ones_are_found():
    paths = qa.app_paths()
    assert "" in paths and "portfolio" in paths and "screener" in paths
    assert qa.built() <= {p.split("?")[0] for p in qa.asked()} and qa.asked()[:len(paths)] == paths


def test_the_records_months_are_compared_as_the_page_writes_them():
    record = {"months": {"2026-01": {"strategy": -0.002123}, "2026-04": {"strategy": 0.18778},
                         "2026-05": {"strategy": 0.0001}}}
    text = "April 2026\t+18.8%\t+10.9%\nJanuary 2026\t\u22120.3%\t\u22123.6%\nMay 2026\t0.0%\t0.0%\n"
    compared, wrong = qa.record_figures(text, record)
    assert compared == 3
    assert wrong == ["2026-01: the page shows \u22120.3%, the record holds \u22120.2%"]


def test_the_records_own_table_is_read_and_not_the_years_before_it():
    """Portfolio's picture of every month lists January 2024 to December 2025 too, as worked out: the check called that a wrong record."""
    text = ("Month\tThe list or rule\tKind\nJanuary 2026\t-0.2%\tworked out\nDecember 2025\t+1.0%\tworked out\n\n"
            "Month or quarter\tThe list\nJanuary 2026\t-0.2%\nFebruary 2026\t+0.7%\nJanuary to March\t-9.5%\nApril 2026\t+18.8%\n\nDecember 2024\tno row of it\n")
    assert qa.record_months(text) == ["January 2026", "February 2026", "April 2026"] and qa.record_months("nothing") == []


def test_one_date_of_the_prices_and_not_an_old_one():
    today = date(2026, 12, 31)
    assert qa.judge_dates({"a": "2026-12-30", "b": "2026-12-30"}, "2026-12-30", today) == []
    assert qa.judge_dates({"a": "2026-12-30", "b": "2026-12-29"}, "", today)
    assert qa.judge_dates({"a": "2026-12-29"}, "2026-12-30", today)
    assert qa.judge_dates({"a": "2026-12-01"}, "", today)
    # Backtest ends with a finished month: it may stand behind the others, but not for ever
    assert qa.judge_dates({"a": "2026-12-30", "backtest": "2026-11-30"}, "2026-12-30", today) == []
    assert len(qa.judge_dates({"a": "2026-12-30", "backtest": "2026-09-30"}, "2026-12-30", today)) == 1


def test_the_date_of_the_prices_is_read_off_the_header():
    assert qa.day_of("Prices to the close of Close of Wed 30\xa0Dec\xa02026") == "2026-12-30"
    assert qa.day_of("Tested on prices to Prices to 31\xa0December 2026") == "2026-12-31"
    assert qa.day_of("") == ""


def test_the_deep_links_asked_for_name_parts_the_pages_have():
    for page, part in qa.DEEP_LINKS:
        folder = qa.ROOT / "static" / "newlook" / "pages" / {"configuration": "screener"}.get(page, page)
        text = (folder / "page.html").read_text(encoding="utf-8") + (folder / "page.js").read_text(encoding="utf-8")
        assert f'id="{part}"' in text or f"ask('{part}'" in text or f"fig('{part}'" in text, f"{page}#{part}"
