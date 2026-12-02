"""S264 C02-016: one reader for a dividend's amount, used by classify_purpose, the long file and the raw-bar audit.

The Bc file writes NSE's dividend texts in short forms that the old word list and amount pattern missed:
"INTDVSPDVRS 7.50 & 86.50" (FMGOETZE, Bc of 2 Sep 2026) read as "other", and "INTDV/SPDV - RS 170 & 25"
read as 170. All texts below are NSE's own, from the Bc files or the yearly list.
"""
import pandas as pd
import pytest

from src.loaders import nse_adjusted as na
from src.loaders import nse_bundle as nb


@pytest.mark.parametrize("text, amount", [
    ("INTDVSPDVRS 7.50 & 86.50", 94.0),                          # FMGOETZE, Bc 2 Sep 2026
    ("INTDV/SPDV - RS 7 & RS 3", 10.0),                          # JAGRAN, Bc 2 Jun 2026
    ("INTDV/SPDV - RS 170 & 25", 195.0),
    ("DVSPDV - RS 35/RS 130", 165.0),
    ("AGM/DIVRS-23/SPLDIV-RS35", 58.0),                          # BPCL, Bc 16 Aug 2021
    ("AGM/DIV RS-106SPL RS-243", 349.0),                         # SANOFI 2020
    ("DIV-INT RE .50+SPL RE .50PURPOSE REVISED", 1.0),           # RENUKA 2009: ".50" is half a rupee
    ("DIV-RS.2.50 PER SH(FV RS 2)", 2.5),                        # the face value is not a payout
    ("DIVIDEND-RE.1/- PER SHARE", 1.0),
    ("ANNUAL GENERAL MEETING/DIVIDEND RS- 70/- PER SHARE", 70.0),
    ("Interim Dividend - Rs 7.50 Per Share & Special Dividend Rs 86.50 Per Share", 94.0),
    ("Annual General Meeting", 0.0),
])
def test_every_amount_a_dividend_text_names_is_added_once(text, amount):
    assert nb.dividend_amount(text) == pytest.approx(amount)


@pytest.mark.parametrize("text, kind", [
    ("INTDVSPDVRS 7.50 & 86.50", "dividend"),
    ("AGM/DV/SPDV RS10 & 37.50", "dividend"),
    ("AGM/DIVD RS 1 PER SHARE", "dividend"),
    ("TATAMTRDVR", "other"),                                     # a DVR share is not a dividend
    ("DVR SHARES ISSUE", "other"),
])
def test_the_bc_files_short_dividend_words_are_read(text, kind):
    info = nb.classify_purpose(text)
    assert info["kind"] == kind
    if kind == "dividend":
        assert info["amount"] == pytest.approx(nb.dividend_amount(text))


def test_a_swapped_bc_twin_of_a_listed_dividend_is_not_a_second_payout():
    """FMGOETZE: the Bc file stores 4 Sep 2026 as 2026-04-09; the yearly list spells 04-Sep-2026.

    Once the Bc text reads as a dividend, drop_swapped_twins must drop it, or the long file would
    test a 94-rupee payout against April's close as well.
    """
    acts = pd.DataFrame([
        {"date": pd.Timestamp("2026-09-02"), "symbol": "FMGOETZE", "ex_date": pd.Timestamp("2026-04-09"),
         "record_date": pd.Timestamp("2026-04-09"), "purpose": "INTDVSPDVRS 7.50 & 86.50", "source": "bc"},
        {"date": pd.Timestamp("2026-09-04"), "symbol": "FMGOETZE", "ex_date": pd.Timestamp("2026-09-04"),
         "record_date": pd.Timestamp("2026-09-04"), "source": "list",
         "purpose": "Interim Dividend - Rs 7.50 Per Share & Special Dividend Rs 86.50 Per Share"},
    ])
    parsed = pd.DataFrame([nb.classify_purpose(p) for p in acts["purpose"]], index=acts.index)
    acts[["kind", "price_factor"]] = parsed[["kind", "price_factor"]]
    assert list(acts["kind"]) == ["dividend", "dividend"]
    divs = na._dividends(nb.drop_swapped_twins(acts))
    assert divs[["symbol", "date", "amount"]].values.tolist() == [["FMGOETZE", pd.Timestamp("2026-09-04"), 94.0]]


def test_the_raw_bar_audit_reads_the_same_amount():
    import inspect

    from scripts import audit_raw_bars
    src = inspect.getsource(audit_raw_bars.large_dividends)
    assert "_AMOUNT" not in src and not hasattr(nb, "_AMOUNT")
