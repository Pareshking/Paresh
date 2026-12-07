"""A sync that fetched nothing must not stamp itself as a sync.

On 2026-08-29 all five constituent downloads failed -- fifteen requests, not a
byte of index data -- and the job still wrote "last_synced: 29 Aug 2026, 01:04"
next to "total_stocks: 0". The Configuration tab read that file and rendered a
green "Engine Active (0 Stocks)" under a reassuring timestamp, while the
screener was ranking 750 stocks perfectly well from the previous day's lists.

The date recorded WHEN THE JOB RAN and was displayed as WHEN THE DATA WAS
REFRESHED. Those are different facts, and they diverge precisely when one of
them matters.
"""
import json
import os

import pandas as pd
import pytest

from src.loaders import indices_loader


@pytest.fixture
def meta_file(tmp_path, monkeypatch):
    path = tmp_path / "indices_sync_meta.json"
    monkeypatch.setattr(indices_loader, "SYNC_META_FILE", str(path))

    # Redirect the constituent CSVs too, not just the meta file.
    #
    # A sync writes every list it "downloads" to INDICES_LOCAL. With that left
    # pointing at the real paths, the faked-success tests below overwrote
    # data/indices/*.csv with 40 rows of "Co 0,Financial Services,SYM0" -- and
    # since those files are tracked, the next `git add -A` shipped the fixture
    # data as the live universe. That happened: NIFTY NEXT 50 reached main
    # holding 40 symbols that do not exist, so every screen and backtest built
    # on NIFTY TOTAL MARKET silently lost 50 real constituents.
    #
    # A test must not be able to write into the data the application ships.
    idx_dir = tmp_path / "indices"
    idx_dir.mkdir()
    monkeypatch.setattr(
        indices_loader,
        "INDICES_LOCAL",
        {
            name: str(idx_dir / os.path.basename(real))
            for name, real in indices_loader.INDICES_LOCAL.items()
        },
    )
    monkeypatch.setattr(  # the recorded-only lists too (Nifty 1000, S175)
        indices_loader,
        "RECORDED_INDICES_LOCAL",
        {
            name: str(idx_dir / os.path.basename(real))
            for name, real in indices_loader.RECORDED_INDICES_LOCAL.items()
        },
    )
    monkeypatch.setattr(indices_loader.time, "sleep", lambda *_: None)
    return path


def _previous_good_sync(meta_file):
    meta_file.write_text(json.dumps({
        "last_synced": "28 Aug 2026, 01:34",
        "timestamp": "2026-08-28T01:34:24",
        "total_stocks": 752,
        "indices": {f"IDX{i}": {"count": 100, "status": "Updated"} for i in range(5)},
    }))


def _all_downloads_fail(monkeypatch):
    def _boom(*a, **k):
        raise OSError("connection refused")
    monkeypatch.setattr(indices_loader.requests, "get", _boom)


class _Resp:
    status_code = 200

    def __init__(self, body):
        self.content = body.encode()


def _all_downloads_succeed(monkeypatch, rows=40):
    body = "Company Name,Industry,Symbol,Series,ISIN Code\n" + "".join(
        f"Co {i},Financial Services,SYM{i},EQ,INE{i:09d}\n" for i in range(rows)
    )
    monkeypatch.setattr(indices_loader.requests, "get", lambda *a, **k: _Resp(body))


# ── The failing run ──────────────────────────────────────────────────────────

def test_a_total_failure_keeps_the_previous_sync_date(meta_file, monkeypatch):
    _previous_good_sync(meta_file)
    _all_downloads_fail(monkeypatch)

    meta = indices_loader.sync_official_nse_indices()

    assert meta["last_synced"] == "28 Aug 2026, 01:34"
    assert meta["total_stocks"] == 752


def test_a_total_failure_does_not_zero_the_universe(meta_file, monkeypatch):
    """The exact number the Configuration tab printed in a green badge."""
    _previous_good_sync(meta_file)
    _all_downloads_fail(monkeypatch)

    assert indices_loader.sync_official_nse_indices()["total_stocks"] != 0


def test_the_failed_attempt_is_recorded_rather_than_hidden(meta_file, monkeypatch):
    """Preserving the old figures must not mean saying nothing went wrong."""
    _previous_good_sync(meta_file)
    _all_downloads_fail(monkeypatch)

    meta = indices_loader.sync_official_nse_indices()

    assert meta["last_attempt_ok"] is False
    assert meta["last_attempt_fetched"] == 0
    assert meta["last_attempt"]
    assert len(meta["last_attempt_errors"]) == 5


def test_the_record_survives_a_round_trip_to_disk(meta_file, monkeypatch):
    _previous_good_sync(meta_file)
    _all_downloads_fail(monkeypatch)
    indices_loader.sync_official_nse_indices()

    on_disk = json.loads(meta_file.read_text())
    assert on_disk["last_synced"] == "28 Aug 2026, 01:34"
    assert on_disk["last_attempt_ok"] is False


def test_a_first_ever_run_that_fails_claims_no_sync_at_all(meta_file, monkeypatch):
    """With no previous good run to fall back on, the honest answer is None."""
    _all_downloads_fail(monkeypatch)

    meta = indices_loader.sync_official_nse_indices()

    assert meta.get("last_synced") is None
    assert meta["last_attempt_ok"] is False


# ── The succeeding run ───────────────────────────────────────────────────────

def test_a_complete_sync_moves_the_date_forward(meta_file, monkeypatch):
    _previous_good_sync(meta_file)
    _all_downloads_succeed(monkeypatch)

    meta = indices_loader.sync_official_nse_indices()

    assert meta["last_synced"] != "28 Aug 2026, 01:34"
    assert meta["last_attempt_ok"] is True
    assert meta["total_stocks"] > 0


def test_a_recovered_sync_clears_the_failure_flag(meta_file, monkeypatch):
    """A good run after a bad one must not leave the warning on screen."""
    _previous_good_sync(meta_file)
    _all_downloads_fail(monkeypatch)
    assert indices_loader.sync_official_nse_indices()["last_attempt_ok"] is False

    _all_downloads_succeed(monkeypatch)
    assert indices_loader.sync_official_nse_indices()["last_attempt_ok"] is True


# ── What the Configuration tab makes of it ───────────────────────────────────

def test_the_tab_reports_the_engines_real_universe_not_the_recorded_zero(
    meta_file, monkeypatch
):
    """``.get(key, default)`` never fired: the key was present, holding zero.

    This is the whole reason the badge could read "Engine Active (0 Stocks)"
    while 750 stocks were ranked on the next tab along. Rendered through the
    real view's own figures, not re-derived here. The status bar's
    "Ranking N stocks" pill is gone (the market line's Universe says it);
    the counts now live in Data sync, whose arguments are checked.
    """
    from src.ui.views import config_view

    meta_file.write_text(json.dumps(
        {"last_synced": "29 Aug 2026, 01:04", "total_stocks": 0, "indices": {}}
    ))
    rank_df = pd.DataFrame({"Symbol": [f"SYM{i}" for i in range(750)]})

    class _Rendered(Exception):
        pass

    captured = {}

    def _section(sync_meta, tot_stk, engine_stocks):
        captured.update(tot_stk=tot_stk, engine_stocks=engine_stocks)
        raise _Rendered  # the rest of the view is not under test

    monkeypatch.setattr(config_view, "_section_data_sync", _section)
    with pytest.raises(_Rendered):
        config_view.render_config_view(rank_df)

    assert captured == {"tot_stk": 750, "engine_stocks": 750}


# ── A list not downloaded is named on the run (S197) ─────────────────────────


def test_every_list_not_downloaded_is_named_on_the_run(meta_file, monkeypatch):
    """S197: a missed list is reported, not bridged in silence. The five ranked lists the sync fetches and the
    recorded lists (the Nifty 1000, and the Nifty 500 since S290) each get one `::warning::`, which the green-run
    alert (S116) reads; a log line it does not."""
    monkeypatch.setattr(indices_loader, "FALLBACKS", {})
    _all_downloads_fail(monkeypatch)
    meta = indices_loader.sync_official_nse_indices()
    assert set(meta["last_attempt_recorded_errors"]) == {"NIFTY 1000", "NIFTY 500"}
    lines = indices_loader.list_failure_warnings(meta)
    named = {line.split("'s constituent list")[0].removeprefix("::warning::") for line in lines}
    expected = {n for n in indices_loader.INDICES_URLS if n != "NIFTY TOTAL MARKET"} | {"NIFTY 1000", "NIFTY 500"}
    assert named == expected
    assert all(line.startswith("::warning::") and "not downloaded tonight" in line for line in lines)


def test_a_night_that_downloads_every_list_names_none(meta_file, monkeypatch):
    monkeypatch.setattr(indices_loader, "FALLBACKS", {})
    monkeypatch.setattr(indices_loader, "_DOWNLOAD_MEMO", {})
    _all_downloads_succeed(monkeypatch, rows=1000)
    meta = indices_loader.sync_official_nse_indices()
    assert meta["last_attempt_recorded_errors"] == {}
    assert indices_loader.list_failure_warnings(meta) == []


def test_the_total_market_falling_back_to_its_committed_copy_is_named(meta_file, monkeypatch):
    """The Total Market is downloaded in the job's second step (fetch_indices_data); a failed download there read
    the committed copy with an info line only."""
    monkeypatch.setattr(indices_loader, "FALLBACKS", {})
    monkeypatch.setattr(indices_loader, "_DOWNLOAD_MEMO", {})
    tm = indices_loader.INDICES_LOCAL["NIFTY TOTAL MARKET"]
    with open(tm, "w", encoding="utf-8") as f:
        f.write("Company Name,Industry,Symbol,Series,ISIN Code\nCo,Financial Services,SYM0,EQ,INE000000000\n")
    monkeypatch.setattr(indices_loader, "_download_index_csv", lambda *a, **k: None)
    monkeypatch.setattr(indices_loader, "_pack", lambda p: p)
    indices_loader._fetch_indices_impl(["NIFTY TOTAL MARKET"], prefer_local=False)
    assert "NIFTY TOTAL MARKET" in indices_loader.list_failures({})
    assert any(line.startswith("::warning::NIFTY TOTAL MARKET's")
               for line in indices_loader.list_failure_warnings({}))
    # A later load in the same run that downloads it clears the name.
    body = open(tm, encoding="utf-8").read()
    monkeypatch.setattr(indices_loader, "_download_index_csv", lambda *a, **k: body)
    indices_loader._fetch_indices_impl(["NIFTY TOTAL MARKET"], prefer_local=False)
    assert "NIFTY TOTAL MARKET" not in indices_loader.list_failures({})
