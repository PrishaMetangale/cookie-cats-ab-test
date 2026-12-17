import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from analysis import boot_diff, pval  # noqa: E402

DATA = Path(__file__).parents[1] / "data" / "cookie_cats.csv"


@pytest.fixture(scope="module")
def d():
    if not DATA.exists():
        pytest.skip("run src/get_data.py first")
    return pd.read_csv(DATA)


def test_known_retention(d):
    r = d.groupby("version").retention_7.mean().round(3)
    assert r["gate_30"] == 0.190 and r["gate_40"] == 0.182


def test_day7_significant_day1_not(d):
    assert pval(d, "retention_7") < 0.01
    assert pval(d, "retention_1") > 0.05


def test_bootstrap_interval_above_zero(d):
    diffs = boot_diff(d, "retention_7", n=500)
    assert pd.Series(diffs).quantile(0.025) > 0
