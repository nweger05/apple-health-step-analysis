# Apple Health Step Analysis

**What drives how much I walk each day: the weather, the season, or my job?**

## Main finding

Work days added about **2,966 steps** (95% bootstrap CI: 2,284–3,634).

Warmer weather looked like it mattered too, but most of that link came from my work schedule. Across all days, temperature and steps had a Spearman correlation of 0.29. On non-work days alone, it fell to 0.10.

TODO: add your best chart as `figures/main_finding.png`, then replace this line with `![Daily steps on work and non-work days](figures/main_finding.png)`

## Why it matters

TODO: 1–2 sentences on the decision this could inform. Example angle: a wellness program that compares people's steps without accounting for their jobs could draw the wrong conclusion.

## Data

- **Steps:** my own Apple Health export, 90,114 step samples covering 426 days
- **Weather:** Open-Meteo Historical Weather API
- **Calendars:** my work schedule and academic calendar

The raw export and work schedule are private and are not in this repo. See [data/README.md](data/README.md).

## Method

1. Parsed the Apple Health XML, handling time zones, daylight saving and samples that cross midnight.
2. Joined steps with weather, work and school calendars into a 27-variable daily table.
3. Flagged and excluded 8 invalid days.
4. Compared work and non-work days using bootstrap confidence intervals and rank correlations.

## How to run

```bash
pip install -r requirements.txt
python src/make_sample_data.py
```

This creates `data/sample/daily_steps_sample.csv`, a **made-up** file for trying the code without private data. It will not reproduce the results above.

TODO: add the commands that run your pipeline, in order.

## Limits

- One person's data, so the results don't generalize.
- Observational: work days differ from non-work days in more ways than the job itself.
- TODO: add any gaps in the step data, such as time when the phone wasn't carried.

## About this project

Built for CMP SCI 3411, Introduction to Data Visualization, at UMSL (Fall 2026). AI tools helped write the pipeline code. TODO: say in one sentence what you designed, decided and checked yourself.
