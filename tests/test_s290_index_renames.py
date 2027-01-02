"""S290 (7 Dec 2026): nine renamed NSE indices joined under one key, the stored rows re-keyed
on the next run, and High Beta 50's half-level rows of Jul 2014 left out of the app's copy.
Rows are NSE's own, from its all-indices files of the dates named."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.loaders import nse_indices as ni

ROOT = Path(__file__).resolve().parents[1]
HEAD = ("Index Name,Index Date,Open Index Value,High Index Value,Low Index Value,Closing Index Value,"
        "Points Change,Change(%),Volume,Turnover (Rs. Cr.),P/E,P/B,Div Yield\n")

# NSE's files of 6 and 9 Nov 2015, 7 and 8 Feb 2013, 26 and 29 Apr 2024, 19 and 22 Jun 2020.
SEAMS = {
    "nifty_cpse": ("CPSE,06-11-2015,2083.45,2083.45,2057.5,2072.75,-16.45,-.79,25194206,720.7,11.3,1.83,3.64",
                   "Nifty CPSE,09-11-2015,2032,2068.05,2029.3,2060.8,-11.95,-.58,12598170,402.29,11.42,1.86,3.73"),
    "nifty_shariah_25": ("CNX Shariah25,06-11-2015,-,-,-,3247.09,-34.97,-1.07,27618237,3212.14,26.53,4.58,1.13",
                         "Nifty Shariah 25,09-11-2015,-,-,-,3243.55,-3.53,-.11,28239456,2773.1,26.82,4.69,1.14"),
    "nifty50_shariah": ("S&P CNX Nifty Shariah,07-02-2013,-,-,-,1280.93,-3.66,-.29,31702523,1976.34,18.54,3.61,1.51",
                        "CNX Nifty Shariah,08-02-2013,-,-,-,1271.79,-9.15,-0.71,41632729,2408.59,18.41,3.59,1.52"),
    "nifty_india_corporate_group_index_tata_group_25_cap": (
        "Nifty Tata Group 25% Cap,26-04-2024,16355.1,16390.95,16210.5,16243.7,-46.9,-.29,104095706,5013.1,45.39,6.84,.89",
        "Nifty India Corporate Group Index - Tata Group 25% Cap,29-04-2024,16347.6,16448.05,16295.95,16378.35,"
        "134.65,.83,87961092,4923.38,45.76,6.9,.89"),
    "nifty100_esg_sector_leaders": (
        "Nifty100 ESG Sector Leaders,19-06-2020,-,-,-,1781.79,19.71,1.12,554066321,37039.06,27.09,3.56,1.55",
        "Nifty100 ESG Sector Leaders - Old,22-06-2020,-,-,-,1794.09,12.3,.69,412028450,24371.48,27.28,3.59,1.54"),
}


def _file(*rows: str) -> bytes:
    return (HEAD + "\n".join(rows) + "\n").encode()


def _store(rows: list[str], aliases: dict[str, str]) -> pd.DataFrame:
    store = None
    for r in rows:
        store = ni.merge(store, ni.parse_file(_file(r), aliases))
    return store


@pytest.mark.parametrize("key", sorted(SEAMS))
def test_each_renamed_index_joins_its_new_name_with_a_continuous_seam(key):
    al = ni.load_aliases()
    store = _store(list(SEAMS[key]), al)
    assert set(store["key"]) == {key}
    seam = ni.seams(store)
    assert len(seam) == 1 and bool(seam.iloc[0]["continuous"]), seam


def test_the_committed_table_names_all_nine_and_each_key_is_a_stock_index():
    al = ni.load_aliases()
    stock = ni.stock_index_keys()
    expected = {
        "CPSE": "nifty_cpse",
        "S&P CNX Nifty Shariah": "nifty50_shariah", "CNX Nifty Shariah": "nifty50_shariah",
        "S&P CNX 500 Shariah": "nifty500_shariah", "CNX 500 Shariah": "nifty500_shariah",
        "CNX Shariah25": "nifty_shariah_25",
        "Nifty Mahindra Group": "nifty_india_corporate_group_index_mahindra_group",
        "Nifty Aditya Birla Group": "nifty_india_corporate_group_index_aditya_birla_group",
        "Nifty Tata Group": "nifty_india_corporate_group_index_tata_group",
        "Nifty Tata Group 25% Cap": "nifty_india_corporate_group_index_tata_group_25_cap",
        "Nifty100 ESG Sector Leaders - Old": "nifty100_esg_sector_leaders",
    }
    for name, key in expected.items():
        assert ni.key_for(name, al) == key, name
        assert key in stock, key
    t = pd.read_csv(ni.ALIASES, dtype=str)
    rows = t[t["name_raw"].isin(expected)]
    assert len(rows) == len(expected) and rows["evidence"].str.contains("S290").all()


def test_stored_rows_under_an_old_name_are_re_keyed_once():
    # Stored before the alias was added: CPSE is its own key, so Nifty CPSE starts on 9 Nov 2015.
    old = _store(list(SEAMS["nifty_cpse"]), {})
    assert set(old["key"]) == {"cpse", "nifty_cpse"}
    out, moved = ni.rekey(old, ni.load_aliases())
    assert set(out["key"]) == {"nifty_cpse"} and len(out) == len(old)
    assert moved.to_dict("records") == [{"key": "cpse", "new_key": "nifty_cpse", "rows": 1,
                                         "first": pd.Timestamp("2015-11-06"), "last": pd.Timestamp("2015-11-06")}]
    again, moved2 = ni.rekey(out, ni.load_aliases())
    assert moved2.empty and again.equals(out)


def test_a_re_key_that_would_print_an_index_twice_in_a_session_is_refused():
    both = _store(["CPSE,06-11-2015,-,-,-,2072.75,-16.45,-.79,1,1,11.3,1.83,3.64",
                   "Nifty CPSE,06-11-2015,-,-,-,2072.75,-16.45,-.79,1,1,11.3,1.83,3.64"], {})
    with pytest.raises(ValueError, match="twice in one session"):
        ni.rekey(both, ni.load_aliases())


def test_the_collector_keeps_the_stored_keys_when_the_re_key_is_refused(capsys):
    import importlib.util
    spec = importlib.util.spec_from_file_location("collect_nse_indices", ROOT / "scripts" / "collect_nse_indices.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    both = _store(["CPSE,06-11-2015,-,-,-,2072.75,-16.45,-.79,1,1,11.3,1.83,3.64",
                   "Nifty CPSE,06-11-2015,-,-,-,2072.75,-16.45,-.79,1,1,11.3,1.83,3.64"], {})
    out, n = mod.rekey_stored(both, ni.load_aliases())
    assert n == 0 and out.equals(both)
    assert "NOT re-keyed" in capsys.readouterr().out
    fine = _store(list(SEAMS["nifty_cpse"]), {})
    out, n = mod.rekey_stored(fine, ni.load_aliases())
    assert n == 1 and "REKEY cpse -> nifty_cpse rows=1 2015-11-06 to 2015-11-06" in capsys.readouterr().out


HIGH_BETA = ["CNX High Beta,11-07-2014,-,-,-,1842.37,-110.23,-5.65,534954685,7558.39,13.65,1.05,1.59",
             "CNX High Beta,14-07-2014,-,-,-,933.3,-909.08,-49.34,348116599,5557.6,13.72,1.04,1.56",
             "CNX High Beta,01-08-2014,-,-,-,944.61,-9.3,-0.98,476830692,7201.02,13.92,1.05,1.53",
             "CNX High Beta,04-08-2014,-,-,-,1916.77,27.56,1.46,279650372,4725.94,14.16,1.07,1.51"]


def test_high_beta_at_half_its_level_is_left_out_of_the_apps_copy_but_kept_in_the_store():
    store = _store(HIGH_BETA, ni.load_aliases())
    assert len(store) == 4  # the store keeps what NSE printed
    rows = ni.drop_withheld(store)
    assert [f"{d:%Y-%m-%d}" for d in rows["date"]] == ["2014-07-11", "2014-08-04"]
    # 4 Aug's points change puts NSE's own 1 Aug close at twice the printed one, to a paisa.
    assert abs((1916.77 - 27.56) - 2 * 944.61) <= 0.011


def test_the_withheld_table_lists_high_beta_14_jul_to_1_aug_2014_with_evidence():
    w = ni.withheld()
    assert list(w["key"]) == ["nifty_high_beta_50", "nifty100_low_volatility_30", "nifty100_equal_weight"]          # the last two: F113
    assert (w["first"].iloc[0], w["last"].iloc[0]) == (pd.Timestamp("2014-07-14"), pd.Timestamp("2014-08-01"))
    assert "1889.21" in w["evidence"].iloc[0] and "nifty_high_beta_50" in ni.stock_index_keys()


def test_a_withheld_row_the_frozen_history_still_holds_is_named_removed(tmp_path):
    store = _store(HIGH_BETA, ni.load_aliases())
    keys = {"nifty_high_beta_50"}
    held = tmp_path / "h.parquet"
    ni.compact(store, keys, withheld_path=tmp_path / "none.csv").to_parquet(held, index=False)
    # Without a replacement table (S297 fills these days from niftyindices.com).
    got = ni.unfrozen_changes(store, history=held, replaced_path=tmp_path / "none.csv")
    assert sorted((f"{d:%Y-%m-%d}", w) for d, _, w in got.itertuples(index=False)) == [
        ("2014-07-14", "removed"), ("2014-08-01", "removed")]


def test_a_re_keyed_night_rolls_the_apps_copy_into_its_history_file():
    text = (ROOT / ".github" / "workflows" / "nse_indices.yml").read_text(encoding="utf-8")
    assert "id: collect" in text and "steps.collect.outputs.rekeyed" in text
    assert "--store nse_indices.parquet --freeze" in text
    assert "data/nse_indices_recent.csv data/nse_indices_history.parquet" in text
    collector = (ROOT / "scripts" / "collect_nse_indices.py").read_text(encoding="utf-8")
    assert '_step_output("rekeyed", rekeyed)' in collector
