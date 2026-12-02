import numpy as np
import pandas as pd

from src.engine.momentum import clean_holidays

def test_exchange_wide_missing_date_is_removed():
    idx = pd.bdate_range("2026-01-05", periods=4)
    raw = pd.DataFrame(
        {f"S{i}": [100.0, np.nan, 102.0, 103.0] for i in range(10)},
        index=idx,
    )
    cleaned = clean_holidays(raw)
    assert idx[1] not in cleaned.index
