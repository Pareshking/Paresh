"""S278: the rehearsal's synthetic sessions (scripts/rehearse_january.py)."""
from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    mod = importlib.util.module_from_spec(spec)
    sys.modules.setdefault(spec.name, mod)
    spec.loader.exec_module(mod)
    return mod


rj = _load("s278_rehearse", "rehearse_january.py")
rci = _load("s278_rehearse_ci", "rehearse_ci.py")


def _holidays(tmp_path, rows):
    p = tmp_path / "holidays.csv"
    pd.DataFrame(rows, columns=["date", "description", "special_session", "source"]).to_csv(p, index=False)
    return p


def test_sessions_skip_weekends_and_holidays_and_name_an_uncovered_year(tmp_path):
    hol = _holidays(tmp_path, [["2026-12-25", "Christmas", "", "x"]])
    days, uncovered = rj.sessions("2026-12-23", "2027-01-01", hol)
    assert [d.strftime("%m-%d") for d in days] == ["12-24", "12-28", "12-29", "12-30", "12-31", "01-01"]
    assert uncovered == [2027]


def test_a_wide_frame_gains_copies_of_its_last_row_and_keeps_the_rest(tmp_path):
    idx = pd.DatetimeIndex(["2026-12-03", "2026-12-04"])
    cols = pd.MultiIndex.from_tuples([("AAA", "Close"), ("AAA", "Volume")])
    f = pd.DataFrame([[10.0, 5.0], [11.0, 6.0]], index=idx, columns=cols)
    g = rj.extend_wide(f, [pd.Timestamp("2026-12-04"), pd.Timestamp("2026-12-07"), pd.Timestamp("2026-12-08")])
    assert list(g.index.strftime("%m-%d")) == ["12-03", "12-04", "12-07", "12-08"]
    assert g.loc["2026-12-08", ("AAA", "Close")] == 11.0 and g.loc["2026-12-07", ("AAA", "Volume")] == 6.0
    pd.testing.assert_frame_equal(g.iloc[:2], f)


def test_the_made_up_step_depends_only_on_the_name_and_the_date():
    days = [pd.Timestamp("2026-12-30"), pd.Timestamp("2026-12-31"), pd.Timestamp("2027-01-01")]
    a, b = rj.path("AAA", days, 0.015), rj.path("AAA", days[1:], 0.015)
    assert len(set(a.round(12))) == 3  # 30 Dec, 31 Dec and 1 Jan all differ: a fill a session off shows
    assert (rj.path("AAA", days, 0.015) == a).all() and not (rj.path("BBB", days, 0.015) == a).all()
    assert a[1] / a[0] == pytest.approx(b[0])  # the same step on 31 Dec whatever the start
    assert (rj.path("AAA", days, 0.0) == 1).all()


def test_a_wide_frame_moves_prices_but_not_volumes():
    idx = pd.DatetimeIndex(["2026-12-04"])
    cols = pd.MultiIndex.from_tuples([("AAA", "Close"), ("AAA", "Volume")])
    f = pd.DataFrame([[100.0, 5.0]], index=idx, columns=cols)
    days = [pd.Timestamp("2026-12-07"), pd.Timestamp("2026-12-08")]
    g = rj.extend_wide(f, days, 0.015)
    assert list(g[("AAA", "Close")].iloc[1:]) == pytest.approx(list(100 * rj.path("AAA", days, 0.015)))
    assert (g[("AAA", "Volume")] == 5.0).all()


def test_an_index_moves_the_same_under_each_files_name():
    f = pd.DataFrame({"date": ["2026-12-04"], "index": ["nifty50"], "close": [100.0], "source": ["nse"]})
    days = [pd.Timestamp("2026-12-07")]
    g = rj.extend_long(f, days, "index", 0.015, rj.benchmark_index_names())
    assert g["close"].iloc[-1] == pytest.approx(100 * rj.path("nifty_50", days, 0.015)[0])


def test_a_long_file_extends_only_the_series_still_current():
    f = pd.DataFrame({"date": ["2026-12-03", "2026-12-04", "2026-11-02"], "index": ["tm", "tm", "gone"],
                      "close": [1.0, 2.0, 9.0], "source": ["nse", "nse", "nse"]})
    g = rj.extend_long(f, [pd.Timestamp("2026-12-07")], "index")
    new = g.iloc[len(f):]
    assert new.to_dict("records") == [{"date": "2026-12-07", "index": "tm", "close": 2.0, "source": "rehearsal"}]


def test_prepare_writes_only_into_a_marked_sandbox(tmp_path):
    with pytest.raises(SystemExit, match="not a rehearsal sandbox"):
        rj.prepare(tmp_path, tmp_path / "s.parquet", tmp_path / "c.parquet", "2026-12-30")


def test_no_workflow_runs_the_rehearsal():
    for wf in (ROOT / ".github" / "workflows").glob("*.yml"):
        text = wf.read_text(encoding="utf-8")
        for script in ("rehearse_january", "rehearse_ci", "rehearse_pages"):
            assert script not in text, (wf.name, script)


# --- Rehearsal 0's harness gaps (S278): the inputs prepare now carries forward ---

def _plan(days):
    return lambda last: [d for d in days if d > last]


def test_caps_on_the_last_date_move_with_their_price_and_older_rows_keep_theirs():
    caps = pd.DataFrame({"Symbol": ["AAA", "BBB", "OLD"], "MarketCap": [100.0, 200.0, 50.0],
                         "AsOf": ["2026-12-04", "2026-12-04", "2026-11-20"], "Source": ["nse", "nse", "nse"]})
    days = [pd.Timestamp("2026-12-07"), pd.Timestamp("2026-12-08")]
    out, moved = rj.extend_caps(caps, _plan(days), 0.015)
    assert moved == 2
    assert out.loc[0, "MarketCap"] == pytest.approx(100.0 * rj.path("AAA", days, 0.015)[-1])
    assert list(out["AsOf"]) == ["2026-12-08", "2026-12-08", "2026-11-20"]
    assert list(out["Source"]) == ["rehearsal", "rehearsal", "nse"]
    assert out.loc[2, "MarketCap"] == 50.0 and caps.loc[0, "AsOf"] == "2026-12-04"  # the input is not changed


def test_highs_rise_only_where_a_new_close_passes_them_and_a_delisted_stock_does_not_stop_the_run():
    highs = pd.DataFrame({"Symbol": ["AAA", "BBB", "GONE"], "ATH": [110.0, 500.0, 90.0],
                          "ATHDate": ["2025-01-02", "2024-06-03", "2023-03-01"], "AsOf": ["2026-12-04"] * 3})
    idx = pd.DatetimeIndex(["2026-12-04", "2026-12-07", "2026-12-08"])
    cols = pd.MultiIndex.from_tuples([("AAA", "Close"), ("BBB", "Close"), ("GONE", "Close")])
    store = pd.DataFrame([[100.0, 400.0, float("nan")], [120.0, 410.0, float("nan")], [115.0, 420.0, float("nan")]],
                         index=idx, columns=cols)
    out, raised = rj.extend_highs(highs, store)
    assert raised == 1
    assert out.loc[0, ["ATH", "ATHDate"]].tolist() == [120.0, "2026-12-07"]
    assert out.loc[1, "ATH"] == 500.0 and out.loc[2, "ATH"] == 90.0
    assert set(out["AsOf"]) == {"2026-12-08"}


def _balanced(frame, buy, sell, net):
    assert (frame[buy] - frame[sell]).round(2).tolist() == frame[net].round(2).tolist()


def test_the_flow_files_gain_a_balanced_seeded_row_per_day():
    days = [pd.Timestamp("2026-12-07"), pd.Timestamp("2026-12-08")]
    flows = pd.DataFrame({"date": ["2026-12-04"] * 2, "category": ["FII/FPI", "DII"], "buy": [1000.0, 900.0],
                          "sell": [1100.0, 800.0], "net": [-100.0, 100.0], "fetched_at": ["x", "x"]})
    f = rj.extend_flows(flows, days).iloc[2:]
    assert len(f) == 4 and set(f["category"]) == {"FII/FPI", "DII"}
    assert f["fetched_at"].iloc[0] == "2026-12-07T14:45:00Z"
    _balanced(f, "buy", "sell", "net")
    pd.testing.assert_frame_equal(rj.extend_flows(flows, days), rj.extend_flows(flows, days))
    nsdl = pd.DataFrame({"date": ["2026-12-04"], "exchange_buy": [500.0], "exchange_sell": [600.0],
                         "exchange_net": [-100.0], "primary_net": [5.0], "equity_net": [-95.0],
                         "equity_net_usd_mn": [-11.4], "source": ["nsdl"]})
    n = rj.extend_nsdl(nsdl, days).iloc[1:]
    assert list(n["date"]) == ["2026-12-07", "2026-12-08"] and set(n["source"]) == {"rehearsal"}
    _balanced(n, "exchange_buy", "exchange_sell", "exchange_net")
    assert (n["equity_net_usd_mn"] / n["equity_net"]).round(3).tolist() == [0.12, 0.12]
    dii = pd.DataFrame({"kind": ["month", "day"], "period": ["2026-11", "2026-12-04"], "buy": [9.0, 3.0],
                        "sell": [8.0, 2.0], "net": [1.0, 1.0], "scope": ["NSE", "NSE"]})
    d = rj.extend_dii(dii, days[:1]).iloc[2:]
    assert d.iloc[0][["kind", "period", "scope"]].tolist() == ["day", "2026-12-07", "NSE"]
    assert rj.extend_flows(flows, []) is flows and rj.extend_nsdl(nsdl, []) is nsdl and rj.extend_dii(dii, []) is dii


def test_a_stamp_is_re_dated_in_the_form_it_holds():
    meta = {"timestamp": "2026-12-04T15:02:11+00:00", "fetched_on": "2026-12-04", "last_synced": "04 Dec 2026, 20:32",
            "last_attempt": "04 Dec 2026, 20:32", "other": "kept"}
    out = rj.restamp(meta, ("timestamp", "fetched_on", "absent"), "2026-12-30")
    assert out == {"timestamp": "2026-12-30T16:00:00+00:00", "fetched_on": "2026-12-30",
                   "last_synced": "30 Dec 2026, 21:30", "last_attempt": "30 Dec 2026, 21:30", "other": "kept"}
    assert meta["fetched_on"] == "2026-12-04"


# --- The night step and the app's environment ---

def test_the_backtest_reference_reads_the_long_file_as_the_last_sunday_run_did():
    close = pd.DataFrame({"AAA": range(6)}, index=pd.DatetimeIndex(
        ["2026-12-23", "2026-12-24", "2026-12-28", "2026-12-29", "2026-12-30", "2026-12-31"]))
    assert rj.last_sunday_cut(close, "2026-12-30 23:00").index.max() == pd.Timestamp("2026-12-24")
    assert rj.last_sunday_cut(close, "2026-12-27").index.max() == pd.Timestamp("2026-12-24")  # Sunday itself
    assert rj.last_sunday_cut(close, "2027-01-04").index.max() == pd.Timestamp("2026-12-31")


def test_the_night_runs_the_daily_syncs_writers_in_order():
    labels = [s[0] for s in rj.night_steps(False)]
    assert labels == ["nano list", "membership history", "precompute 750", "precompute nano, combined, 1000, 500",
                      "750 timeline", "the two Total Market timelines agree", "former-member prices",
                      "breadth, signal tests, qualified now"]
    # The daily sync's step 2b, before the 750's precompute as scripts/sync_data.py runs it (rehearsal 2, 24 Dec: without
    # it the 1000 was ranked on 30 Dec on its list from before ind_prs11122026.pdf).
    assert "update_membership_history" in rj.MEMBERSHIP and "main()" in rj.MEMBERSHIP
    # As .github/workflows/daily_sync.yml runs it, after the list (rehearsal 1, 15 Dec: without it the 31 Dec pages
    # had no prices for the names the Ultra Nano list drops, and read Nano's December as +2.8% against +3.96%).
    assert rj.night_steps(False)[6][1] == ["scripts/sync_former_member_prices.py", "--only-if-out-of-date"]
    # The 750's own timeline (the top level of data/membership_history.json, which its record reads), as the daily sync
    # writes and checks it (rehearsals r7 and r8, 24-25 Dec: without it a Total Market list that follows NSE's notice
    # moved the 750's rankings but not its record, and the January book sold a name the 30 Dec Actions page kept).
    assert rj.night_steps(False)[4][1] == ["scripts/build_membership_history.py"]
    assert rj.night_steps(False)[5][1] == ["scripts/build_membership_history.py", "--check-copies"]
    sync = (Path(rj.ROOT) / ".github/workflows/daily_sync.yml").read_text(encoding="utf-8")
    assert sync.index("build_extra_universe.py") < sync.index("scripts/sync_data.py") \
        < sync.index("run: python scripts/build_membership_history.py ||") \
        < sync.index("python scripts/build_membership_history.py --check-copies") \
        < sync.index("sync_former_member_prices.py --only-if-out-of-date")
    full = rj.night_steps(True, Path("/c/ref.parquet"))
    assert [s[0] for s in full][8:] == ["momentum's record", "backtest reference"]
    assert full[-1][1] == ["scripts/build_backtest_reference.py", "--long", "/c/ref.parquet"]
    assert "fetch_market_caps" in rj.PRECOMPUTE_750 and "_precompute_rankings" in rj.PRECOMPUTE_750


def _nano_repo(tmp_path):
    """A repository's worth of the files the month-end Nano list reads: caps for two dates (only the last is one
    day of caps), a band with a stock the caps file lacks, NSE's equity list, the Total Market and a Nifty 1000."""
    data = tmp_path / "data"
    (data / "indices").mkdir(parents=True)
    (data / "reference" / "nse").mkdir(parents=True)
    pd.DataFrame({"Symbol": ["BIGCO", "MIDCO", "OLDCO", "NOLIST"],
                  "MarketCap": [3.0e11, 1.5e10, 9.0e10, 2.0e10],
                  "AsOf": ["2026-12-30", "2026-12-30", "2026-12-20", "2026-12-30"],
                  "Source": "rehearsal"}).to_csv(data / "nse_market_caps.csv", index=False)
    pd.DataFrame({"Symbol": ["MIDCO", "BANDCO"], "Series": ["EQ", "BE"], "MarketCapCr": [999.0, 1200.0],
                  "State": "eligible", "AsOf": "2026-12-11"}).to_csv(data / "indices" / "ind_ultra_nano_band.csv",
                                                                     index=False)
    (data / "reference" / "nse" / "equity_l.csv").write_text(
        "SYMBOL,NAME OF COMPANY, SERIES, DATE OF LISTING\n"
        "BIGCO,Big Co Limited,EQ,01-JAN-2000\nMIDCO,Mid Co Limited,EQ,01-JAN-2000\n"
        "BANDCO,Band Co Limited,EQ,01-JAN-2000\nOLDCO,Old Co Limited,EQ,01-JAN-2000\n")
    (data / "nse_trading_days.json").write_text(json.dumps({"trading_days": ["2026-12-29", "2026-12-30"]}))
    return data


def test_the_offline_caps_are_one_day_of_the_files_plus_the_band(tmp_path):
    _nano_repo(tmp_path)
    caps = rj.offline_caps(tmp_path).set_index("symbol")
    assert sorted(caps.index) == ["BANDCO", "BIGCO", "MIDCO", "NOLIST"]  # OLDCO's cap is of another day
    assert caps.loc["MIDCO", "mcap"] == 1.5e10  # the moved caps file wins over the band's real figure
    assert caps.loc["BANDCO", "mcap"] == 1200.0 * 1e7 and caps.loc["BANDCO", "series"] == "BE"  # the band's series
    assert caps.loc["BIGCO", "series"] == "EQ" and caps.loc["BIGCO", "security"] == "Big Co Limited"
    assert pd.isna(caps.loc["NOLIST", "series"])  # not on NSE's equity list: the list's screen leaves it out


def test_the_nano_list_is_built_by_the_real_script_on_the_offline_caps(tmp_path, monkeypatch):
    import scripts.build_extra_universe as build
    import src.storage.r2 as r2

    data = _nano_repo(tmp_path)
    (data / "indices" / "ind_niftytotalmarket_list.csv").write_text("Symbol\nBIGCO\n")
    (data / "indices" / "ind_nifty1000_list.csv").write_text("Symbol\nBIGCO\n")
    for name, rel in (("LIST_PATH", "indices/ind_nanocap_list.csv"), ("HISTORY_PATH", "nanocap_membership.json"),
                      ("TOTAL_MARKET", "indices/ind_niftytotalmarket_list.csv"),
                      ("NIFTY_1000", "indices/ind_nifty1000_list.csv"), ("BAND", "indices/ind_ultra_nano_band.csv"),
                      ("TV_FILE", "nse_tv_classification.csv"), ("EQUITY_LIST", "reference/nse/equity_l.csv")):
        monkeypatch.setattr(build, name, data / rel)
    monkeypatch.setattr(build, "NIFTY_1000_MIN", 1)
    monkeypatch.setattr(build, "ist_today", lambda: pd.Timestamp("2026-12-30").date())
    # Nor is this made-up history judged by the machine's date (S309 L3): from 22:30 IST on 28 Jan 2027 the list then
    # due is January's, and main() would answer 2 (S311, found by running the suite on a rehearsed 2 Feb).
    monkeypatch.setattr(build, "due_signal_day", lambda now=None: None)
    history = {"schema_version": 1, "months": {"2026-11-30": {"effective_from": "2026-12-01", "count": 1,
                                                              "symbols": ["MIDCO"]}}}
    (data / "nanocap_membership.json").write_text(json.dumps(history))
    real_archive = r2.R2Archive

    assert rj.nano_list(tmp_path) == 0
    month = json.loads((data / "nanocap_membership.json").read_text())["months"]["2026-12-30"]
    assert month["effective_from"] == "2027-01-01" and month["rule"] == "ultra_nano"  # the 30 Dec signal's list
    assert month["symbols"] == ["MIDCO", "BANDCO"]  # ₹1,000 Cr and more outside the Nifty 1000
    assert r2.R2Archive is real_archive  # R2 is answered only inside the call
    assert rj.nano_list(tmp_path) == 0  # not rebuilt while its day is on file


def test_the_sandbox_holds_no_storage_keys_and_reads_its_own_files(monkeypatch):
    for k in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "R2_BUCKET", "R2_ENDPOINT"):
        monkeypatch.setenv(k, "secret")
    env = rj.night_env(Path("/c"), "http://127.0.0.1:8765/")
    assert not [k for k in env if k.startswith(("AWS_", "R2_"))]
    assert env["UMIYA_DATA_DIR"] == "/c" and env["UMIYA_NSE_LONG_URL"] == "http://127.0.0.1:8765"
    assert env["UMIYA_SCREENER_URL"] == "http://127.0.0.1:8765/screener_prices.parquet"
    assert env["UMIYA_RANKINGS_URL"] == "http://127.0.0.1:8765/rankings.parquet"


def test_the_rankings_url_moves_all_four_systems_and_unset_keeps_the_release(monkeypatch):
    from src.core import config
    from src.loaders import ranking_store

    release = (f"https://github.com/{config.PRICE_SNAPSHOT_REPO}/releases/download/{config.PRICE_SNAPSHOT_TAG}")
    monkeypatch.setattr(ranking_store, "RANKINGS_SNAPSHOT_URL", f"{release}/rankings.parquet")
    assert ranking_store.snapshot_url() == f"{release}/rankings.parquet"
    assert ranking_store.snapshot_url("nano") == f"{release}/rankings_nano.parquet"  # as before S278
    monkeypatch.setattr(ranking_store, "RANKINGS_SNAPSHOT_URL", "http://127.0.0.1:8765/rankings.parquet")
    assert [ranking_store.snapshot_url(s) for s in ("750", "nano", "combined", "1000")] == [
        "http://127.0.0.1:8765/rankings.parquet", "http://127.0.0.1:8765/rankings_nano.parquet",
        "http://127.0.0.1:8765/rankings_combined.parquet", "http://127.0.0.1:8765/rankings_1000.parquet"]


# --- CI's page checks on the sandbox (gap 8) and the page reader (gaps 5 and 6) ---

def test_ci_checks_are_read_from_the_workflow_and_point_at_the_sandbox(tmp_path):
    run = rci.page_step()
    commands = rci.ci_commands(run, "http://127.0.0.1:8611/", str(tmp_path))
    flat = run.replace("\\\n", " ")
    assert len(commands) == sum(1 for line in flat.splitlines() if line.strip().startswith("node scripts/"))
    words = [w for c in commands for w in c]
    assert not [w for w in words if "8501" in w or "$" in w]
    scripts = {c[1] for c in commands}
    assert {"scripts/check_dashboard_requirements.mjs", "scripts/number_format_audit.mjs",
            "scripts/glossary_audit.mjs", "scripts/layout_audit.mjs", "scripts/link_crawl.mjs"} <= scripts
    wl = [c for c in commands if "docs/WATCHLIST_REQUIREMENTS.md" in c][0]
    assert wl[2].startswith("http://127.0.0.1:8611/watchlist?wl=CUPID,")
    nf = [c for c in commands if c[1] == "scripts/number_format_audit.mjs"][0]
    assert nf[2:4] == ["--save", f"{tmp_path}/page_text"]
    crawl = [c for c in commands if c[1] == "scripts/link_crawl.mjs"][0]
    assert crawl[crawl.index("--systems") + 1] == "750,1000,nano,combined"  # as the scheduled run
    assert crawl[crawl.index("--out") + 1] == f"{tmp_path}/links"


def test_a_ci_command_with_a_variable_the_replay_does_not_know_stops_it():
    with pytest.raises(SystemExit, match="unknown variable"):
        rci.ci_commands("node scripts/layout_audit.mjs $NEW_THING/ 412", "http://x", "/o")


def test_the_page_reader_names_every_page_and_reads_the_words_a_page_must_not_show():
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed")
    js = f"""
const m = await import({json.dumps((ROOT / "scripts" / "rehearse_pages.mjs").as_uri())});
console.log(JSON.stringify({{
  pages: m.PAGES, systems: m.SYSTEMS, widths: m.WIDTHS,
  urls: [m.readUrl('http://h:1/', '', '750'), m.readUrl('http://h:1', 'actions', 'nano'),
         m.readUrl('http://h:1', 'stock?stock=SANSERA', 'combined')],
  found: [m.findings('Nano Cap, Ananth'), m.findings('P/E nan'), m.findings('Late: Market caps · 4 Dec'),
          m.findings('Traceback (most recent call last) undefined')],
}}));
"""
    done = subprocess.run([node, "--input-type=module", "-e", js], capture_output=True, text=True, check=True,
                          timeout=60, cwd=ROOT,  # without the global modules: the reader's rules need no Playwright
                          env={k: v for k, v in os.environ.items() if k != "NODE_PATH"})
    got = json.loads(done.stdout.strip().splitlines()[-1])
    menu = set(re.findall(r'st\.Page\(_page_\w+, title="[^"]+", url_path="(\w+)"\)', (ROOT / "app.py").read_text()))
    assert len(menu) >= 10 and set(got["pages"]) == menu | {"", "stock?stock=SANSERA"}  # every page in the menu
    assert got["systems"] == ["750", "nano", "1000", "combined"] and got["widths"] == [412, 1400]
    assert got["urls"] == ["http://h:1/", "http://h:1/actions?sys=nano", "http://h:1/stock?stock=SANSERA&sys=combined"]
    assert got["found"] == [[], ["nan"], ["Late:"], ["Traceback", "undefined"]]


def test_each_change_is_switched_off_on_its_one_line():
    for rel, line in rj.CHANGES.values():
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert text.count(line) == 1, f"{rel}: the off run edits {line!r}, which is not there exactly once"
        off = rj.switch_off(text, line)
        assert rj.moved(line) in off and line not in off and rj.OFF_YEAR in rj.moved(line)
        assert off.count("\n") == text.count("\n")


def test_an_off_run_moves_the_year_and_names_the_constant_or_config_key():
    assert rj.moved('X_FROM = "2027-01"') == 'X_FROM = "2099-01"'
    assert rj.moved('    "window_rule_from": "2026-12-30",') == '    "window_rule_from": "2099-12-30",'
    assert rj.constant('SWITCH_BOOK = pd.Timestamp("2027-01-01")') == "SWITCH_BOOK"
    assert rj.constant('    "window_rule_from": "2026-12-30",') == "window_rule_from"
    assert rj.constant('    "nse_sector_cap_from": "2027-01",') == "nse_sector_cap_from"
    assert set(rj.CHANGES) == {"s245", "whole_share", "s198e", "s211", "s226", "s329"}
    assert set(rj.REBUILT_BY_NIGHT) <= set(rj.CHANGES)


def test_switching_off_a_line_that_is_missing_or_doubled_stops():
    line = 'X_FROM = "2027-01"'
    with pytest.raises(SystemExit, match="found 0"):
        rj.switch_off("Y = 1\n", line)
    with pytest.raises(SystemExit, match="found 2"):
        rj.switch_off(f"{line}\n{line}\n", line)


def test_readers_name_the_files_that_use_a_constant_its_own_when_it_reads_it_again(tmp_path):
    (tmp_path / "src" / "engine").mkdir(parents=True)
    (tmp_path / "scripts").mkdir()
    (tmp_path / "src" / "engine" / "cal.py").write_text('FROM = "2027-01"\n')
    (tmp_path / "src" / "engine" / "use.py").write_text("from src.engine.cal import FROM\n")
    (tmp_path / "scripts" / "other.py").write_text("x = 1\n")
    assert rj.readers(tmp_path, "FROM", "src/engine/cal.py") == ["src/engine/use.py"]
    (tmp_path / "src" / "engine" / "cal.py").write_text('FROM = "2027-01"\n\ndef f(m, rule=FROM):\n    pass\n')
    assert rj.readers(tmp_path, "FROM", "src/engine/cal.py") == ["src/engine/cal.py", "src/engine/use.py"]


def _book(system, rows, fill):
    return pd.DataFrame([{"system": system, "Symbol": s, "Weight %": w, "Shares": n, "fill_date": fill}
                         for s, w, n in rows])


def test_the_book_difference_names_entries_exits_and_moved_weights():
    on = pd.concat([_book("750", [("A", 5.0, 100), ("B", 5.0, 50), ("C", 5.0, 10)], "2026-12-31"),
                    _book("nano", [("N", 5.0, 7)], "2026-12-31")])
    off = pd.concat([_book("750", [("A", 5.0, 100), ("B", 4.0, 50), ("D", 6.0, 9)], "2026-12-31"),
                     _book("nano", [("N", 5.0, 8)], "2026-12-31")])
    text = "\n".join(rj.book_diff(on, off))
    assert "only on (1): C" in text and "only off (1): D" in text
    assert "B: weight 5.00% on, 4.00% off" in text and "A:" not in text
    assert "N: weight 5.00% on, 5.00% off; shares 7 on, 8 off" in text  # same weight, another whole share


def test_across_fill_dates_the_difference_counts_weight_drift_and_does_not_compare_shares():
    on = _book("750", [("A", 5.0, 100), ("B", 5.0, 10)], "2026-12-31")
    off = _book("750", [("A", 5.0, 97), ("B", 5.3, 10)], "2027-01-01")
    text = "\n".join(rj.book_diff(on, off))
    assert "fill 2026-12-31" in text and "fill 2027-01-01" in text
    assert "at another weight: 1 of 2, the largest gap 0.30 points" in text and "shares are not compared" in text
    assert "B: weight" not in text  # drift between two fills is counted, not listed name by name


def test_books_refuses_a_sandbox_whose_store_is_not_served(tmp_path):
    (tmp_path / rj.MARKER).write_text("x")
    with pytest.raises(SystemExit, match="nothing serves"):
        rj.books(tmp_path, tmp_path / "cache", "http://127.0.0.1:9", tmp_path / "out.csv", ["750"])


def test_the_books_step_is_python_that_reads_the_sandbox_it_runs_in():
    import ast
    ast.parse(rj.BOOKS)
    assert "serve/screener_prices.parquet" in rj.BOOKS and "current_book(" in rj.BOOKS
    assert "book_series(" in rj.BOOKS  # Portfolio's whole shares: the whole-share change shows there only


def _git(cwd, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args], cwd=cwd, check=True,
                   capture_output=True)


def test_an_off_copy_carries_the_code_the_sandbox_changed_and_not_its_data(tmp_path):
    """15 Dec: `off` built its copy from the commit alone, so every off run silently ran without the fixes the
    rehearsal was trying (the pins' rename fix: Nano's off books read 'stored books not held')."""
    sbx, dest = tmp_path / "sbx", tmp_path / "dest"
    for d in (sbx / "src", sbx / "data", sbx / "serve"):
        d.mkdir(parents=True)
    (sbx / "src" / "a.py").write_text("A = 1\n")
    (sbx / "src" / "b.py").write_text("B = 1\n")
    (sbx / "data" / "x.csv").write_text("x\n1\n")
    _git(sbx, "init", "-q")
    _git(sbx, "add", "-A")
    _git(sbx, "commit", "-q", "-m", "c")
    shutil.copytree(sbx, dest, ignore=shutil.ignore_patterns(".git"))
    (sbx / "src" / "a.py").write_text("A = 2\n")  # a fix being rehearsed
    (sbx / "src" / "b.py").unlink()
    (sbx / "src" / "new.py").write_text("N = 1\n")
    (sbx / "data" / "x.csv").write_text("x\n2\n")  # data/ is copied whole by off, not here
    (sbx / "serve" / "r.parquet").write_text("r")
    (sbx / rj.MARKER).write_text("sandbox\n")
    carried = rj.carry_code(sbx, dest)
    assert carried == ["src/a.py", "src/new.py", "src/b.py (deleted)"]
    assert (dest / "src" / "a.py").read_text() == "A = 2\n"
    assert (dest / "src" / "new.py").exists() and not (dest / "src" / "b.py").exists()
    assert (dest / "data" / "x.csv").read_text() == "x\n1\n"
    assert not (dest / "serve" / "r.parquet").exists() and not (dest / rj.MARKER).exists()


def test_backtest_requirement_16_reads_january_february_and_december():
    """Rehearsal 1, 2 Jan: the Backtest's year table holds whole years only in January (2026 complete, January kept
    out), so no "Jan–Feb"…"Jan–Nov" appeared and CI's requirement check failed from the first 2027 session. February's
    one-month part year is "Jan", named in the heading ("2027, to Jan, was ahead"). Each state must pass the row's real
    marker, and a page in mid-year whose part year is not named must still fail."""
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed")
    pages = {
        "jan": "3 · year by year lead over the nifty 500 total market 2026 january so far, to 1 jan 2027, … "
               "data to 31 dec 2026 · nse’s long price file, the last completed month",
        "feb": "lead over the nifty 500 total market 2027, to jan, was ahead. 2027 jan data to 29 jan 2027 · nse’s long price file",
        "dec": "lead over the nifty 500 total market 2026 jan–nov data to 30 nov 2026 · nse’s long price file",
        "unnamed": "lead over the nifty 500 total market 2026 data to 30 nov 2026 · nse’s long price file",
    }
    doc = ROOT / "docs" / "BACKTEST_REQUIREMENTS.md"
    js = (f"import {{ readFileSync }} from 'node:fs';\nimport * as m from '{(ROOT / 'scripts' / '_requirements.mjs').as_uri()}';\n"
          f"const row = m.parseRows(readFileSync({json.dumps(str(doc))}, 'utf8')).find(r => r.n === '16');\n"
          f"const pages = {json.dumps(pages)};\n"
          "const out = {};\n"
          "for (const [k, t] of Object.entries(pages)) out[k] = row.marker.split(' + ').every(p => p.split('|').some(a => m.seen(a, t)));\n"
          "console.log(JSON.stringify(out));")
    done = subprocess.run([node, "--input-type=module", "-e", js], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-800:]
    assert json.loads(done.stdout) == {"jan": True, "feb": True, "dec": True, "unnamed": False}
