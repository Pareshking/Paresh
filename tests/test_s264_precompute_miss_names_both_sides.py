"""S264: a precompute miss names the published table's session and fingerprint beside the app's.

Production QA read `ranking_precompute = miss_price_fingerprint_differs` from 1 Dec 21:08 to 2 Dec 09:10
UTC and again from 18:40 on 2 Dec 2026, with hits between. "Fingerprint differs" could not say which side
was the older, so each miss had to be traced through the workflow runs by hand.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = (ROOT / "app.py").read_text(encoding="utf-8")
QA = (ROOT / "scripts" / "production_qa.py").read_text(encoding="utf-8")
KEYS = ("published_as_of", "expected_as_of", "published_fp", "expected_fp")


def test_the_rejection_path_notes_both_sides():
    body = APP[APP.index("def _precomputed_ranking("):]
    body = body[:body.index('metrics.note("ranking_precompute", "hit")')]
    miss = body[body.index("if not ok:"):]
    for key in KEYS:
        assert f'"ranking_precompute_{key}"' in miss, key


def test_production_qa_reports_them():
    for key in KEYS:
        assert "ranking_precompute_{_k}" in QA and key in QA, key
    assert "published table     :" in QA
