
from scripts import r2_inventory

def test_inventory_groups_current_pointers_and_revisions():
    class FakeArchive:
        def list_keys(self, prefix):
            return iter([
                "archive/manifests/prices/screener/2026-09-21/current.json",
                "archive/manifests/prices/screener/2026-09-21/revisions/aaa.json",
                "archive/manifests/prices/screener/2026-09-20/current.json",
                "archive/manifests/market_caps/nse_history/2026-09-18/current.json",
                "archive/manifests/market_caps/nse_history/2026-09-18/revisions/bbb.json",
            ])
    result = r2_inventory.inventory(FakeArchive())
    assert result["status"] == "PASS"
    assert result["current_pointers"] == 3
    assert result["immutable_revision_manifests"] == 2
    assert result["datasets"]["prices/screener"]["as_of_count"] == 2
    assert result["datasets"]["prices/screener"]["last_as_of"] == "2026-09-21"
    assert result["datasets"]["market_caps/nse_history"]["immutable_revisions"] == 1

def test_summary_is_machine_readable():
    result = {
        "status":"PASS","manifest_keys":1,"current_pointers":1,
        "immutable_revision_manifests":1,
        "datasets":{"prices/screener":{"first_as_of":"2026-09-21","last_as_of":"2026-09-21","current_pointers":1,"immutable_revisions":1}},
    }
    summary = r2_inventory._summary(result)
    assert "R2_ARCHIVE_INVENTORY=PASS" in summary
    assert "DATASET=prices/screener" in summary


def _result(**last_as_of):
    return {"datasets": {name.replace("__", "/"): {"last_as_of": d} for name, d in last_as_of.items()}}


def test_freshness_passes_when_every_daily_dataset_is_recent():
    from datetime import date
    result = _result(**{d.replace("/", "__"): "2026-09-24" for d in r2_inventory.DAILY_DATASETS})
    report = r2_inventory.freshness(result, date(2026, 9, 25))
    assert report["status"] == "PASS"
    assert report["stale"] == {}


def test_freshness_flags_a_stalled_and_a_missing_dataset():
    from datetime import date
    fresh = {d.replace("/", "__"): "2026-09-24" for d in r2_inventory.DAILY_DATASETS}
    fresh["indices__nse_close_all"] = "2026-09-15"
    del fresh["snapshots__rankings"]
    report = r2_inventory.freshness(_result(**fresh), date(2026, 9, 25), max_age_days=6)
    assert report["status"] == "FAIL"
    assert report["stale"]["indices/nse_close_all"] == {"last_as_of": "2026-09-15", "age_days": 10}
    assert report["stale"]["snapshots/rankings"] == {"last_as_of": None, "age_days": None}
    assert len(report["stale"]) == 2


def test_a_weekend_plus_holiday_is_not_stale():
    from datetime import date
    # Friday's session read on the next Thursday: six days, still healthy.
    result = _result(**{d.replace("/", "__"): "2026-09-18" for d in r2_inventory.DAILY_DATASETS})
    assert r2_inventory.freshness(result, date(2026, 9, 24))["status"] == "PASS"


def test_storage_report_splits_recent_from_old_per_dataset():
    from datetime import date

    from scripts.r2_inventory import storage_report

    class Archive:
        def list_objects(self, prefix):
            return iter([
                ("archive/prices/screener/2026-09-24/revisions/a/prices_full.parquet", 30),
                ("archive/prices/screener/2026-06-01/revisions/b/prices_full.parquet", 25),
                ("archive/manifests/prices/screener/2026-09-24/current.json", 1),
                ("README.txt", 2),
            ])

    report = storage_report(Archive(), date(2026, 9, 25))
    screener = report["by_dataset"]["archive/prices/screener"]
    assert (screener["objects"], screener["bytes"]) == (2, 55)
    assert (screener["recent_bytes"], screener["old_bytes"]) == (30, 25)
    assert report["by_dataset"]["archive/manifests/prices/screener"]["recent_bytes"] == 1
    assert report["total"]["undated_bytes"] == 2
    assert report["total"]["bytes"] == 58


def test_a_dataset_whose_date_is_its_evidence_is_not_held_to_a_daily_age():
    from datetime import date
    # S136: classifications/tv_history moves only when TradingView reclassifies a
    # stock (4 Nov 2026), so a daily freshness rule failed the inventory every day
    # from 11 Nov although the weekly refresh ran and found "0 changed".
    assert "classifications/tv_history" not in r2_inventory.DAILY_DATASETS
    result = _result(**{d.replace("/", "__"): "2026-11-13" for d in r2_inventory.DAILY_DATASETS})
    result["datasets"]["classifications/tv_history"] = {"last_as_of": "2026-11-04"}
    assert r2_inventory.freshness(result, date(2026, 11, 14))["status"] == "PASS"


def test_storage_warns_at_8_gb_and_fails_at_9_of_cloudflares_free_10():
    # Owner, 27 Dec 2026: "Increase it to 8gb" (was 4 and 5: 15 Nov 2026, "below 50% of Cloudflare limits").
    def at(gb):
        return r2_inventory.storage_limit({"total": {"bytes": int(gb * 10**9)}})
    assert at(2.1)["status"] == "PASS"               # after the 15 Nov clean-up
    assert at(4.15)["status"] == "PASS"              # 27 Dec, with the history before 2010
    assert at(7.99)["status"] == "PASS"
    assert at(8.0)["status"] == at(8.99)["status"] == "WARN"
    assert at(9.0)["status"] == "FAIL"
    assert r2_inventory.storage_limit({"error": "x"})["status"] == "UNKNOWN"   # a failed listing never fails the run


class _Client:
    def __init__(self, buckets=None, refuse=False, sizes=None):
        self.buckets, self.refuse, self.sizes = buckets or [], refuse, sizes or {}

    def list_buckets(self):
        if self.refuse:
            raise PermissionError("AccessDenied")
        return {"Buckets": [{"Name": b} for b in self.buckets]}

    def get_paginator(self, _op):
        sizes = self.sizes

        class P:
            def paginate(self, Bucket):
                if sizes.get(Bucket) is None:
                    raise PermissionError("AccessDenied")
                return [{"Contents": [{"Size": sizes[Bucket]}]}]
        return P()


def test_the_limit_is_judged_on_every_bucket_in_the_account():
    # Owner, 15 Nov 2026: the Cloudflare account may be shared with other sites;
    # the 10 GB is per account, so another bucket's bytes count too.
    acct = r2_inventory.account_storage(_Client(["ours", "theirs"], sizes={"theirs": 7 * 10**9}), "ours", 2 * 10**9)
    assert acct["complete"] and acct["total"] == 9 * 10**9
    limit = r2_inventory.storage_limit({"total": {"bytes": 2 * 10**9}}, acct)
    assert limit["status"] == "FAIL" and limit["account_complete"] and limit["note"] == ""


def test_a_bucket_scoped_key_says_the_account_total_is_unknown():
    acct = r2_inventory.account_storage(_Client(refuse=True), "ours", 2 * 10**9)
    assert not acct["complete"] and "only this bucket" in acct["reason"]
    limit = r2_inventory.storage_limit({"total": {"bytes": 2 * 10**9}}, acct)
    assert limit["status"] == "PASS" and not limit["account_complete"] and limit["note"]
    part = r2_inventory.account_storage(_Client(["ours", "hidden"], sizes={}), "ours", 1)
    assert not part["complete"] and "hidden" in part["reason"] and part["buckets"]["hidden"] is None


def test_every_systems_ranking_is_held_to_a_daily_age():
    # S194 L5: the Nifty 1000's ranking (and the other systems') was published nightly but never checked.
    for d in ("snapshots/rankings", "snapshots/rankings_1000", "snapshots/rankings_nano",
              "snapshots/rankings_combined", "snapshots/rankings_500"):
        assert d in r2_inventory.DAILY_DATASETS


def test_a_dataset_is_a_fault_only_from_its_first_day():
    # 2 January 2027 (run 53324628192): red for a ranking whose first file comes with Monday evening's sync.
    from datetime import date
    first = r2_inventory.FIRST_DUE["snapshots/rankings_500"]
    only = ("snapshots/rankings_500",)
    before = r2_inventory.freshness({"datasets": {}}, date(2027, 1, 3), required=only)
    assert before["status"] == "PASS" and before["not_begun"] == {only[0]: first.isoformat()}
    assert r2_inventory.freshness({"datasets": {}}, first, required=only)["status"] == "FAIL"
    # Once it has begun, its age counts like every other's, before that day too.
    old = {"datasets": {only[0]: {"last_as_of": "2026-12-20"}}}
    assert r2_inventory.freshness(old, date(2027, 1, 3), required=only)["status"] == "FAIL"
    # Nothing else is let off.
    assert r2_inventory.freshness({"datasets": {}}, date(2027, 1, 3), required=("snapshots/rankings",))["status"] == "FAIL"


def test_the_published_daily_history_is_held_to_a_daily_age():
    # S304 B: the nightly copy the Sectors and Market pages read; a stop would only show as slower pages.
    assert "snapshots/daily_history" in r2_inventory.DAILY_DATASETS


def test_no_retired_dataset_is_checked_for_freshness():
    # S224 (d), 24 Nov 2026: a retired dataset is deleted from R2, so a daily check on it
    # failed the inventory the next morning (run 45605511334, 25 Nov 2026).
    from scripts.r2_retention import RETIRED_BY_OWNER
    assert not set(r2_inventory.DAILY_DATASETS) & RETIRED_BY_OWNER
