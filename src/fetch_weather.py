"""Step 5: pull daily weather from the Open-Meteo archive (free, no key) and join it.

Usage: python src/fetch_weather.py <daily_in.csv> <weather_out.csv> <daily_out.csv> <config.json>

Weather is looked up for whichever location in the config applies on each date.
Variables: daily high (deg F), total precipitation (in), daylight duration (h).
"""
import json
import sys
import urllib.parse
import urllib.request

import pandas as pd

from settings import load_config

API = "https://archive-api.open-meteo.com/v1/archive"
RAINY_INCHES = 0.04


def location_spans(cfg):
    """Return (location, start, end) for each location inside the study window."""
    lo, hi = pd.Timestamp(cfg["study_start"]), pd.Timestamp(cfg["study_end"])
    locs = cfg["locations"]
    spans = []
    for i, loc in enumerate(locs):
        start = max(lo, pd.Timestamp(loc["from"]))
        end = hi
        if i + 1 < len(locs):
            end = min(hi, pd.Timestamp(locs[i + 1]["from"]) - pd.Timedelta(days=1))
        if start <= end:
            spans.append((loc, f"{start:%Y-%m-%d}", f"{end:%Y-%m-%d}"))
    return spans


def fetch(loc, start, end, timezone):
    params = {
        "latitude": loc["lat"], "longitude": loc["lon"],
        "start_date": start, "end_date": end,
        "daily": "temperature_2m_max,precipitation_sum,daylight_duration",
        "temperature_unit": "fahrenheit", "precipitation_unit": "inch",
        "timezone": timezone,
    }
    url = API + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=60) as r:
        return to_frame(json.load(r), loc["city"])


def to_frame(js, city):
    d = js["daily"]
    return pd.DataFrame({
        "date": pd.to_datetime(d["time"]),
        "weather_city": city,
        "tmax_f": d["temperature_2m_max"],
        "precip_in": d["precipitation_sum"],
        "daylight_h": [None if s is None else round(s / 3600, 2) for s in d["daylight_duration"]],
    })


def main(daily_in, weather_out, daily_out, config):
    cfg = load_config(config)
    w = pd.concat([fetch(loc, a, b, cfg["timezone"]) for loc, a, b in location_spans(cfg)],
                  ignore_index=True)
    w["rainy"] = w["precip_in"] >= RAINY_INCHES
    w.to_csv(weather_out, index=False, date_format="%Y-%m-%d")

    d = pd.read_csv(daily_in, parse_dates=["date"])
    out = d.merge(w, on="date", how="left")
    out.to_csv(daily_out, index=False, date_format="%Y-%m-%d")
    print(f"weather rows: {len(w)}; joined rows: {len(out)}; "
          f"days missing weather: {out['tmax_f'].isna().sum()}")


if __name__ == "__main__":
    main(*sys.argv[1:])
