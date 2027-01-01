"""S247 (a), (d): a break against a reference that takes dividends out is named by the dividend, not counted as an action we missed."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import audit_limits as al  # noqa: E402
import audit_long_prices as alp  # noqa: E402

DAYS = pd.bdate_range("2022-01-03", periods=120)
EX = DAYS[60]


def _prices(fall: float) -> tuple[pd.Series, pd.Series]:
    """Our close, which falls by `fall` on the ex-date, and a reference that took that fall out of its past."""
    ours = pd.Series(100.0 * np.exp(np.random.default_rng(1).normal(0, .002, len(DAYS)).cumsum()), index=DAYS)
    ref = ours * (1 - fall)
    ours = ours.where(DAYS < EX, ours * (1 - fall))
    return ours, ref


def _files(tmp_path, fall=.06, amount=6.0, listed=EX):
    ours, ref = _prices(fall)
    pd.DataFrame({"PAID": ours}).to_parquet(tmp_path / "ours.parquet")
    pd.DataFrame({"PAID": ref}).to_parquet(tmp_path / "ref.parquet")
    pd.DataFrame({"date": DAYS, "series": "EQ", "symbol": "PAID", "close": ours.to_numpy(), "prev_close": ours.shift().to_numpy(), "open": ours.to_numpy(),
                  "high": ours.to_numpy(), "low": ours.to_numpy(), "volume": 1.0, "value": ours.to_numpy()}).to_parquet(tmp_path / "pack.parquet")
    (tmp_path / "actions").mkdir()
    (tmp_path / "actions" / "y2022.json").write_text(json.dumps([{"symbol": "PAID", "exDate": listed.strftime("%d-%b-%Y"), "subject": f"Dividend - Rs {amount} Per Share"}]))
    return tmp_path


def _run(d: Path, *more: str) -> dict:
    assert alp.main(["--ours", str(d / "ours.parquet"), "--ref", f"tejhq={d / 'ref.parquet'}", "--raw-pack", str(d / "pack.parquet"), "--out", str(d / "out"), *more]) == 0
    return json.loads((d / "out" / "summary.json").read_text())


def test_a_dividend_on_nses_list_explains_the_break_by_name(tmp_path):
    d = _files(tmp_path)
    s = _run(d, "--actions", str(d / "actions"))
    assert s["breaks"] == [{"ref": "tejhq", "who": "ours", "n": 1}]                # counted as before
    assert s["breaks_unexplained"] == {"tejhq": 0}
    assert len(s["breaks_by_dividend"]) == 1 and s["breaks_by_dividend"][0].startswith(f"PAID {EX.date()} (tejhq): Rs 6, ")


def test_a_fall_twice_the_dividend_or_a_dividend_of_another_month_explains_nothing(tmp_path):
    for k, kw in enumerate(({"fall": .12}, {"listed": DAYS[30]})):
        (tmp_path / str(k)).mkdir()
        d = _files(tmp_path / str(k), **kw)
        s = _run(d, "--actions", str(d / "actions"))
        assert s["breaks_unexplained"] == {"tejhq": 1} and s["breaks_by_dividend"] == []


def test_without_nses_list_nothing_is_read_as_explained(tmp_path):
    s = _run(_files(tmp_path))
    assert s["breaks_unexplained"] is None
    assert "summary.json: breaks_unexplained / tejhq: not in the summary" in al.check({"summary.json": s}, al.LONG_LIMITS)


def test_the_build_gives_the_audit_nses_list():
    text = (Path(__file__).resolve().parents[1] / ".github" / "workflows" / "nse_long_prices.yml").read_text(encoding="utf-8")
    call = text[text.index("python scripts/audit_long_prices.py"):]
    assert "--actions refs/actions" in call[:call.index("python scripts/audit_against_screener.py")]
