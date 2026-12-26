# Data

| Folder | What goes here | On GitHub? |
|---|---|---|
| `raw/` | Apple Health export | No, private |
| `private/` | Work schedule and any joined table that includes it | No, private |
| `sample/` | Made-up daily data from `src/make_sample_data.py` | Yes |

An Apple Health export can include a birth date, other health records and workout locations, so it stays off GitHub.

`.gitignore` blocks the private folders when you use Git. It does **not** protect files dragged into GitHub's upload page.
