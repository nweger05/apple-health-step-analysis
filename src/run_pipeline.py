"""Run all five pipeline steps in order.

Usage: python src/run_pipeline.py <export.xml> <output_folder> <config.json>
"""
import sys
from pathlib import Path

import add_schedule
import build_calendar
import build_daily
import fetch_weather
import parse_steps


def main(export, out_dir, config):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    samples = out / "step_samples.csv"
    daily = out / "daily_steps.csv"
    schedule = out / "daily_steps_schedule.csv"
    full = out / "daily_steps_full.csv"

    parse_steps.main(export, samples)
    build_daily.main(samples, daily, config)
    add_schedule.main(samples, daily, schedule, config)
    build_calendar.main(schedule, out / "academic_calendar.csv", full, config)
    fetch_weather.main(full, out / "weather_daily.csv", out / "daily_steps_weather.csv", config)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("Usage: python src/run_pipeline.py <export.xml> <output_folder> <config.json>")
    main(*sys.argv[1:])
