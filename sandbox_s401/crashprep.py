"""prepare of rehearse_january.py with a fall as in February and March 2020: every made-up price sinks by 2.4% a session from 1 February 2027, but for a few."""
import sys; sys.path.insert(0, '.')
import numpy as np, pandas as pd
import scripts.rehearse_january as r
STAND, old = set(sys.argv.pop(1).split(',')), r.path
def path(name, days, sigma):
    p = np.asarray(old(name, days, sigma), dtype=float)
    if not len(days): return p
    step = np.array([(0.004 if name in STAND else -0.024) if pd.Timestamp('2027-02-01') <= pd.Timestamp(d) <= pd.Timestamp('2027-03-23') else 0.0 for d in days])
    return p * np.exp(np.cumsum(step))
r.path = path
sys.exit(r.main(sys.argv[1:]))
