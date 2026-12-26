"""Step 4: build the academic calendar (one row per day) and join it to the daily table.

Usage: python src/build_calendar.py <daily_in.csv> <calendar_out.csv> <daily_out.csv> <config.json>

period: in_session | finals | break   (finals includes the reading day before them)
holiday: single no-class days that fall inside a session
class_day: only known for the term named in the config; blank for other terms
"""
import sys

import pandas as pd

from settings import load_config


def build(cfg):
    c = cfg["calendar"]
    cal = pd.DataFrame({"date": pd.date_range(c["start"], c["end"], freq="D")})
    cal["term"] = "Summer/winter break"
    cal["school"] = None
    cal["credits"] = 0.0
    cal["period"] = "break"
    cal["break_name"] = None
    for t in c["terms"]:
        m = cal["date"].between(t["start"], t["end"])
        cal.loc[m, ["term", "school", "credits", "period"]] = [
            t["name"], t["school"], t["credits"], "in_session"]
    between_terms = cal["term"] == "Summer/winter break"
    for b in c["between_terms"]:
        cal.loc[between_terms & cal["date"].between(b["start"], b["end"]), "break_name"] = b["name"]
    for f in c["finals"]:
        cal.loc[cal["date"].between(f["start"], f["end"]), "period"] = "finals"
    for b in c["breaks"]:
        cal.loc[cal["date"].between(b["start"], b["end"]), ["period", "break_name"]] = ["break", b["name"]]
    cal["holiday"] = cal["date"].isin(pd.to_datetime(c["holidays"]))

    # Each location applies from its start date until the next one begins.
    cal["city"] = cfg["locations"][0]["city"]
    for loc in cfg["locations"][1:]:
        cal.loc[cal["date"] >= loc["from"], "city"] = loc["city"]
    cal["travel"] = False  # no trips in the study window

    known = cal["term"] == c["class_days"]["term"]
    meets = cal["date"].dt.day_name().isin(c["class_days"]["weekdays"])
    cal["class_day"] = pd.NA
    cal.loc[known, "class_day"] = False
    cal.loc[known & (cal["period"] == "in_session") & ~cal["holiday"] & meets, "class_day"] = True
    return cal


def main(daily_in, cal_out, daily_out, config):
    cal = build(load_config(config))
    cal.to_csv(cal_out, index=False, date_format="%Y-%m-%d")
    d = pd.read_csv(daily_in, parse_dates=["date"])
    d = d.merge(cal, on="date", how="left")
    d.to_csv(daily_out, index=False, date_format="%Y-%m-%d")
    print(f"wrote {cal_out} ({len(cal)} days) and {daily_out} ({len(d)} days)")


if __name__ == "__main__":
    main(*sys.argv[1:])
