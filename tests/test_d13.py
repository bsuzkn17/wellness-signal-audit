import numpy as np, pandas as pd
from wsa.audit import _longest_run

def test_longest_run_resets_at_missing_day():
    assert _longest_run(pd.Series([3, np.nan, np.nan, np.nan, np.nan, 3, 3])) == 2

def test_longest_run_counts_consecutive_days():
    assert _longest_run(pd.Series([2, 2, 2, np.nan, 2])) == 3

def test_longest_run_edge_cases():
    assert _longest_run(pd.Series([np.nan, np.nan])) == 0
    assert _longest_run(pd.Series([np.nan, 4, np.nan])) == 1
    assert _longest_run(pd.Series([1, 2, 1])) == 1
