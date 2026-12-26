# It Wasn't the Summer, It Was the Job

**What 14 months of my iPhone step data say about where my steps come from.**

My most active months were also the warmest ones, so I expected the weather to explain them. It mostly didn't. The pattern came from a restaurant job that happened to fall in the summer.

![Scatterplot of daily steps against daily high temperature. Work days sit well above non-work days at the same temperatures, and the trend for each group is much flatter than it first appears.](figures/temperature_vs_steps.png)

## Main findings

- **Work days added about 2,966 steps** compared with days off in the same job period (95% bootstrap CI: 2,284 to 3,634).
- **I reached 7,000 steps on 60% of work days**, compared with 17% of days off while employed.
- **The temperature link mostly disappeared once I separated out work days.** The Spearman correlation fell from 0.29 across all days to 0.10 on non-work days (95% CI: −0.01 to 0.22).
- **Very cold days were the exception.** On days with a high of 40°F or below, my median was 2,619 steps (19 days).

## Why it matters

This is a confounding problem: a third factor, my work schedule, was tied to both the season and my steps. An app or wellness program looking only at the overall trend would credit the weather. The same mistake can happen in any analysis that compares averages without asking what else changed.

## More evidence

**Weather made little difference within each group.** Medians stay fairly flat across temperature, daylight and rain, apart from the coldest days.

![Median daily steps by temperature, daylight and precipitation, split by work day. Work-day medians are higher in every bin.](figures/weather_within_groups.png)

**The result doesn't depend on the 7,000-step goal.** The summer job period leads at almost every daily target.

![Share of days reaching each daily step target, by period. The job and summer period is highest at almost every target.](figures/step_target_curves.png)

## Data

| Source | What it adds |
|---|---|
| Apple Health export (one iPhone) | 90,114 step samples from my full phone history. The 19,468 in the 14-month study window became 426 daily totals |
| Open-Meteo Historical Weather API | Daily high, daylight and precipitation |
| Work schedule and academic calendars | Work days, school terms and breaks |

My real data and schedule are private, so they aren't in this repo. See [data/README.md](data/README.md).

## Method

1. **Parse:** read step samples from the Apple Health XML file, handling time zones and daylight saving time, and splitting samples that cross midnight.
2. **Combine:** join daily steps with weather, work days and school terms into a table of 426 days and 27 columns.
3. **Clean:** exclude 8 days with fewer than 1,000 steps, when the phone probably wasn't carried. That leaves 418 days.
4. **Compare:** measure work days (117) against days off in the same job period (47), using bootstrap confidence intervals.
5. **Test the weather explanation:** compare correlations for all days with those for non-work days only.

**Tools:** Python (pandas, NumPy, lxml, SciPy, statsmodels, matplotlib)

## How to run

You can run everything on made-up sample data. Step 5 needs an internet connection.

```bash
pip install -r requirements.txt
python src/make_sample_data.py
python src/run_pipeline.py data/sample/export.xml data/sample config/example.json
jupyter notebook notebooks/analysis.ipynb
```

To use your own data, copy `config/example.json` to `config/personal.json`, enter your own dates and pass your export and that file instead. Git ignores `personal.json` and everything in `data/`.

Run the tests with `python -m pytest`.

## What's in this repo

| File | What it does |
|---|---|
| [`src/parse_steps.py`](src/parse_steps.py) | 1. Reads step samples from the Apple Health export |
| [`src/build_daily.py`](src/build_daily.py) | 2. Builds daily totals in local time |
| [`src/add_schedule.py`](src/add_schedule.py) | 3. Marks work days and counts steps during shifts |
| [`src/build_calendar.py`](src/build_calendar.py) | 4. Adds school terms, breaks and finals |
| [`src/fetch_weather.py`](src/fetch_weather.py) | 5. Adds daily weather |
| [`notebooks/analysis.ipynb`](notebooks/analysis.ipynb) | Calculates the results and draws the charts |
| [`tests/test_pipeline.py`](tests/test_pipeline.py) | Checks midnight splits, time zones and work days |

## Limits

- **Overlapping changes:** the job, a move and summer break all began around the same time. Comparing days within the job period reduces this problem but can't remove it.
- **Self-reported work days:** some fall days were uncertain and are counted as days off. If they were work days, the estimate rises to about 3,324 steps.
- **One person, one phone:** these are associations, not proof of cause, and they don't generalize to other people.
- **Next step:** a regression model that estimates work, weather and school effects together.

## About this project

Created by Nick Weger for CMP SCI 3411, Introduction to Data Visualization, at the University of Missouri–St. Louis (Fall 2026).

**AI assistance:** Claude (Anthropic) helped with the pipeline code, chart drafts, tests and written text, including this README. I checked the results against my data.
