"""Checks for the parts of the pipeline that are easiest to get wrong.

Run with: python -m pytest
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import add_schedule  # noqa: E402
import build_daily  # noqa: E402

CONFIG = ROOT / "config" / "example.json"


def daily_totals(tmp_path, samples):
    """Run step 2 on (start, end, steps) samples and return the daily table."""
    src, out = tmp_path / "samples.csv", tmp_path / "daily.csv"
    pd.DataFrame(samples, columns=["start", "end", "steps"]).to_csv(src, index=False)
    build_daily.main(src, out, CONFIG)
    return pd.read_csv(out, index_col="date")


def test_sample_crossing_midnight_is_split_by_time(tmp_path):
    # 5 minutes before midnight and 15 after, so the split is 25% / 75%.
    d = daily_totals(tmp_path, [("2025-02-01 23:55:00 -0600", "2025-02-02 00:15:00 -0600", 400)])
    assert d.loc["2025-02-01", "steps"] == 100
    assert d.loc["2025-02-02", "steps"] == 300


def test_utc_timestamp_lands_on_the_local_day(tmp_path):
    # 3 am UTC is still the previous evening in Chicago, before and after the clocks change.
    d = daily_totals(tmp_path, [
        ("2025-03-08 03:00:00 +0000", "2025-03-08 03:05:00 +0000", 100),
        ("2025-03-11 03:00:00 +0000", "2025-03-11 03:05:00 +0000", 200),
    ])
    assert d.loc["2025-03-07", "steps"] == 100
    assert d.loc["2025-03-10", "steps"] == 200


def test_every_day_is_listed_and_low_days_are_invalid(tmp_path):
    d = daily_totals(tmp_path, [("2025-02-01 12:00:00 -0600", "2025-02-01 12:10:00 -0600", 999)])
    assert len(d) == 365
    assert not d["valid_day"].any()


def test_shifts_follow_the_schedule():
    dates = pd.Series(pd.to_datetime(["2025-06-02", "2025-06-07"]))  # Monday, Saturday
    blocks = [{"start": "2025-06-01", "end": "2025-06-30", "shifts": {"Monday": [9, 17]}}]
    t = add_schedule.shift_table(dates, blocks)
    assert t["work_period"].tolist() == [True, True]
    assert t["shift_start"].notna().tolist() == [True, False]
