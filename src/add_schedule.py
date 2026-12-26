"""Step 3: add work-shift flags to the daily table, plus steps taken in shift hours.

Usage: python src/add_schedule.py <step_samples.csv> <daily_steps.csv> <out.csv> <config.json>

The schedule comes from "work_schedule" in the config file. Each block has a
start date, an end date and the shift hours for each weekday worked.
"""
import sys

import pandas as pd

from settings import load_config


def shift_table(dates, blocks):
    """Return each date's job status and shift start/end hours (NaN on days off)."""
    t = pd.DataFrame({"date": dates, "work_period": False,
                      "shift_start": float("nan"), "shift_end": float("nan")})
    for block in blocks:
        in_block = t["date"].between(block["start"], block["end"])
        t.loc[in_block, "work_period"] = True
        for weekday, (start, end) in block["shifts"].items():
            m = in_block & (t["date"].dt.day_name() == weekday)
            t.loc[m, ["shift_start", "shift_end"]] = [float(start), float(end)]
    return t


def main(samples, daily, out, config):
    cfg = load_config(config)
    d = pd.read_csv(daily, parse_dates=["date"])
    shifts = shift_table(d["date"], cfg["work_schedule"])
    d["work_period"] = shifts["work_period"]
    d["work_day"] = shifts["shift_start"].notna()
    d["shift_hours"] = (shifts["shift_end"] - shifts["shift_start"]).fillna(0.0)

    # Steps that fall inside that day's shift (by sample start time).
    s = pd.read_csv(samples)
    start = pd.to_datetime(s["start"], format="%Y-%m-%d %H:%M:%S %z", utc=True)
    start = start.dt.tz_convert(cfg["timezone"])
    s["date"] = pd.to_datetime(start.dt.date)
    s["h"] = start.dt.hour + start.dt.minute / 60
    s = s.merge(shifts, on="date")
    in_shift = (s["h"] >= s["shift_start"]) & (s["h"] < s["shift_end"])
    total = s[in_shift].groupby("date")["steps"].sum()
    d["steps_shift_window"] = d["date"].map(total).fillna(0).round().astype(int)

    d.to_csv(out, index=False, date_format="%Y-%m-%d")
    print(f"wrote {out} ({d['work_day'].sum()} work days)")


if __name__ == "__main__":
    main(*sys.argv[1:])
