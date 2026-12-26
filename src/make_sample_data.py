"""Create a small, MADE-UP daily step dataset.

The numbers are random. They are not real health data and will not
reproduce the results in the README.
"""

from pathlib import Path

import numpy as np
import pandas as pd

OUTPUT = Path(__file__).resolve().parents[1] / "data" / "sample" / "daily_steps_sample.csv"


def make_sample(days: int = 60, seed: int = 42) -> pd.DataFrame:
    """Return one row of random data per day."""
    rng = np.random.default_rng(seed)
    is_work_day = rng.random(days) < 0.4
    steps = rng.normal(6000, 1500, days) + is_work_day * 2000

    return pd.DataFrame(
        {
            "date": pd.date_range("2025-01-01", periods=days, freq="D"),
            "steps": steps.clip(min=0).round().astype(int),
            "is_work_day": is_work_day,
            "temp_high_f": rng.normal(65, 18, days).round(1),
        }
    )


if __name__ == "__main__":
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    sample = make_sample()
    sample.to_csv(OUTPUT, index=False)
    print(f"Wrote {len(sample)} made-up days to {OUTPUT}")
