"""Create a MADE-UP Apple Health export so anyone can run the pipeline.

Usage: python src/make_sample_data.py

Writes data/sample/export.xml. The numbers are random: they are not real health
data and will not reproduce the results in the README.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from add_schedule import shift_table
from settings import load_config

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "sample" / "export.xml"
RECORD = (
    ' <Record type="HKQuantityTypeIdentifierStepCount" sourceName="Sample iPhone"'
    ' device="name:iPhone, hardware:iPhone0,0, software:1.0" unit="count"'
    ' creationDate="{end}" startDate="{start}" endDate="{end}" value="{steps}"/>'
)


def main(seed=42):
    cfg = load_config(ROOT / "config" / "example.json")
    rng = np.random.default_rng(seed)
    dates = pd.Series(pd.date_range(cfg["study_start"], cfg["study_end"], freq="D"))
    work_day = shift_table(dates, cfg["work_schedule"])["shift_start"].notna()

    records = []
    for date, works in zip(dates, work_day):
        total = max(300, rng.normal(7200 if works else 4400, 1700))
        shares = rng.dirichlet(np.ones(12))
        # One sample starts at 11:55 pm, so it crosses midnight.
        minutes = np.append(rng.integers(8 * 60, 22 * 60, 11), 23 * 60 + 55)
        for minute, share in zip(np.sort(minutes), shares):
            start = (date + pd.Timedelta(minutes=int(minute))).tz_localize(cfg["timezone"])
            end = start + pd.Timedelta(minutes=10)
            records.append(RECORD.format(start=f"{start:%Y-%m-%d %H:%M:%S %z}",
                                         end=f"{end:%Y-%m-%d %H:%M:%S %z}",
                                         steps=round(total * share)))

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<HealthData>\n'
                      + "\n".join(records) + "\n</HealthData>\n", encoding="utf-8")
    print(f"wrote {len(records):,} made-up step samples to {OUTPUT}")


if __name__ == "__main__":
    main()
