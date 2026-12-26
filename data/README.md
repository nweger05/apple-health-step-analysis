# Data

No personal data is stored in this repo. An Apple Health export can include a birth date, other health records and workout locations, so Git ignores everything in this folder except this file.

| Folder | What goes here | How to get it |
|---|---|---|
| `sample/` | Made-up export and pipeline output | Run `python src/make_sample_data.py`, then the pipeline |
| `private/` | Your own pipeline output | Run the pipeline with your export and `config/personal.json` |

## Final table: `daily_steps_weather.csv`

One row per day, 27 columns.

| Columns | Meaning |
|---|---|
| `date`, `weekday`, `is_weekend` | Local calendar day |
| `steps`, `active_hours`, `n_samples`, `has_data` | Daily total, clock hours with steps, number of samples |
| `valid_day`, `goal_met` | At least 1,000 steps; at least 7,000 steps |
| `work_period`, `work_day`, `shift_hours`, `steps_shift_window` | Job period, scheduled shift, shift length, steps during the shift |
| `term`, `school`, `credits`, `period`, `break_name`, `holiday`, `class_day` | School calendar |
| `city`, `travel`, `weather_city` | Location used for the weather lookup |
| `tmax_f`, `precip_in`, `daylight_h`, `rainy` | Daily high (°F), precipitation (in), daylight (hours), at least 0.04 in |
