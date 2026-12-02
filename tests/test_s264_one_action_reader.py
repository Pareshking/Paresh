"""S264 C02-020: one merge of NSE's corporate actions for every reader on R2.

read_r2 (the NSE two-year closes, the former members' NSE tail, the three-source vote) had no source tag
and no drop_swapped_twins, so a Bc row stored with day and month exchanged was a second action. On the
Bc files of Dec 2024 to Nov 2026 it priced ALLCARGO's demerger twice (12 Nov and 11 Dec 2025) and the
rights of SILGO, EFCIL and RELTD twice; EFCIL's and RELTD's twins are in data/nse_prices/actions.parquet.
"""
import datetime as dt
import inspect

import pandas as pd

from scripts import nse_history_audit, sync_nse_prices
from src.loaders import nse_history as nh

EFCIL_BC = {"date": pd.Timestamp("2026-05-04"), "symbol": "EFCIL", "series": "EQ",
            "ex_date": pd.Timestamp("2026-07-05"), "record_date": pd.Timestamp("2026-07-05"),
            "purpose": "RIGHTS 8:103@PRM RS148/-"}                     # the Bc file of 4 May: 7 May, month first
EFCIL_LIST = {"date": pd.Timestamp("2026-05-07"), "symbol": "EFCIL", "series": "EQ",
              "ex_date": pd.Timestamp("2026-05-07"), "record_date": pd.Timestamp("2026-05-07"),
              "purpose": "Rights 8:103 @ Premium Rs 148/-", "face_value": 10.0}


class _R2:
    """Enough of R2Archive and R2DatasetReader for read_r2: one price day, one Bc day, one yearly list."""

    def __init__(self, bc_day="2026-05-04", list_day="2026-01-01"):
        self.archive = self
        self.keys = {nh.R2_PRICES: [bc_day], nh.R2_ACTIONS: [bc_day], nh.R2_ACTIONS_HISTORY: [list_day]}

    def list_keys(self, prefix):
        ds = prefix.removeprefix("archive/manifests/").rstrip("/")
        return [f"{prefix}{d}/current.json" for d in self.keys.get(ds, [])]

    def resolve_current(self, dataset, *, as_of):
        return (dataset, as_of)

    def read_parquet(self, ref):
        dataset, d = ref
        if dataset == nh.R2_PRICES:
            return pd.DataFrame([[pd.Timestamp(d), "CM", "EQ", "EFCIL", 10.0, 9.0, 11.0, 9.0, 1, 1.0]],
                                columns=nh.KEEP)
        return pd.DataFrame([EFCIL_BC] if dataset == nh.R2_ACTIONS else [EFCIL_LIST])


def test_read_r2_drops_the_bc_files_swapped_twin_of_a_listed_action():
    _p, acts, bad = nh.read_r2(dt.date(2026, 4, 1), dt.date(2026, 8, 31), reader=_R2())
    assert bad == []
    rights = acts[acts["kind"] == "rights"]
    assert rights["ex_date"].tolist() == [pd.Timestamp("2026-05-07")]
    assert rights["source"].tolist() == ["list"]


def test_the_twin_is_dropped_even_when_the_lists_date_is_outside_the_window():
    """A window from 1 Jun: the list's 7 May is cut, but it still shows the Bc file's 5 Jul is its twin."""
    _p, acts, _bad = nh.read_r2(dt.date(2026, 6, 1), dt.date(2026, 8, 31), reader=_R2())
    assert acts[acts["kind"] == "rights"].empty


def test_the_long_file_and_read_r2_use_one_merge():
    assert "merge_actions(" in inspect.getsource(nse_history_audit.read_actions)
    assert "merge_actions(" in inspect.getsource(nh.read_r2)
    merged = nh.merge_actions(pd.DataFrame([EFCIL_BC]).assign(r2_day=pd.Timestamp("2026-05-04")),
                              [pd.DataFrame([EFCIL_LIST])])
    assert merged[["symbol", "ex_date", "source"]].values.tolist() == [["EFCIL", pd.Timestamp("2026-05-07"), "list"]]


def _stored(ex, purpose):
    return {"symbol": "EFCIL", "series": "EQ", "kind": "rights", "ex_date": pd.Timestamp(ex),
            "purpose": purpose, "price_factor": float("nan"), "face_value": 10.0}


def test_a_refresh_lets_go_of_a_stored_swapped_twin_and_keeps_any_other_lost_row():
    old = pd.DataFrame([_stored("2026-05-07", "Rights 8:103 @ Premium Rs 148/-"),
                        _stored("2026-07-05", "RIGHTS 8:103@PRM RS148/-"),          # the twin read_r2 stored
                        _stored("2025-03-20", "Rights 1:4 @ Premium Rs 50/-")])     # lacking from the re-read
    new = pd.DataFrame([_stored("2026-05-07", "Rights 8:103 @ Premium Rs 148/-")])
    out = sync_nse_prices.refreshed(old, new)
    assert sorted(out["ex_date"]) == [pd.Timestamp("2025-03-20"), pd.Timestamp("2026-05-07")]
