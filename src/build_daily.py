"""Step 2: turn step samples into one row per local calendar day.

Usage: python src/build_daily.py <step_samples.csv> <daily_steps.csv> <config.json>

Rules:
- Timestamps are converted to the local time zone, so daylight saving is handled.
- A sample that crosses midnight is split between the two days in proportion
  to the time it spent in each.
- Only one device recorded steps in the study window, so no cross-device
  de-duplication is needed. All samples are summed.
- valid_day = steps >= 1,000 (phone likely carried); goal_met = steps >= 7,000.
- Days with no samples get steps = 0 and are flagged invalid.
"""
import sys

import pandas as pd

from settings import load_config


def split_at_midnight(d):
    """Return one row per (date, steps, hour), splitting samples that cross midnight."""
    rows = []
    for s, e, v in zip(d.start, d.end, d.steps):
        if s.date() == e.date() or e == e.normalize():
            rows.append((s.date(), v, s.hour))
            continue
        midnight = e.normalize()
        total = (e - s).total_seconds() or 1
        frac = (midnight - s).total_seconds() / total
        rows.append((s.date(), v * frac, s.hour))
        rows.append((e.date(), v * (1 - frac), 0))
    x = pd.DataFrame(rows, columns=["date", "steps", "hour"])
    x["date"] = pd.to_datetime(x["date"])
    return x


def main(src, out, config):
    cfg = load_config(config)
    tz, start, end = cfg["timezone"], cfg["study_start"], cfg["study_end"]

    d = pd.read_csv(src)
    for c in ("start", "end"):
        d[c] = pd.to_datetime(d[c], format="%Y-%m-%d %H:%M:%S %z", utc=True).dt.tz_convert(tz)

    lo = pd.Timestamp(start, tz=tz)
    hi = pd.Timestamp(end, tz=tz) + pd.Timedelta(days=1)
    d = d[(d.end > lo) & (d.start < hi)].copy()

    daily = split_at_midnight(d).groupby("date").agg(
        steps=("steps", "sum"),
        active_hours=("hour", "nunique"),
        n_samples=("steps", "size"),
    )
    daily = daily.reindex(pd.date_range(start, end, freq="D", name="date"))
    daily["has_data"] = daily["steps"].notna()
    daily = daily.fillna({"steps": 0, "active_hours": 0, "n_samples": 0})
    daily["steps"] = daily["steps"].round().astype(int)
    daily[["active_hours", "n_samples"]] = daily[["active_hours", "n_samples"]].astype(int)

    daily["weekday"] = daily.index.day_name()
    daily["is_weekend"] = daily.index.dayofweek >= 5
    daily["valid_day"] = daily["steps"] >= 1000
    daily["goal_met"] = daily["steps"] >= 7000
    daily.reset_index().to_csv(out, index=False, date_format="%Y-%m-%d")
    print(f"wrote {len(daily)} days to {out}")


if __name__ == "__main__":
    main(*sys.argv[1:])
