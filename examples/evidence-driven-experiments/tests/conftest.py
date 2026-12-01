import numpy as np
import pandas as pd
import pytest
from edma.contracts import Task


@pytest.fixture
def task(tmp_path):
    rng = np.random.default_rng(42)
    x = rng.normal(size=120)
    frame = pd.DataFrame(
        {
            "x": x,
            "category": np.where(x > 0, "a", "b"),
            "missing": np.where(x > 1, np.nan, x),
            "label": (x > 0).astype(int),
        }
    )
    csv = tmp_path / "data.csv"
    frame.to_csv(csv, index=False)
    return Task(str(csv), "label", "Predict the binary label")
