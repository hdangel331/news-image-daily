# news-image-daily

One home for the daily "The World in One Day" entries for the make.fun
`news-image-YYYYMMDD` fields — one folder per day, each with the finished
poster (`entry.png`), the code that renders it (`main.ts` + `tools/`) and
that day's README.

## Why the per-day repos still exist

make.fun checks `repo_created_after_open`: the entry repository must have
been created **after** that day's field opened. One repository cannot be
reused for the next day's field, so every day needed its own repo. A
submitted entry is also bound to its repo URL + commit, so the three
submitted repos below must stay exactly as they are until their results
are out. After that they will be deleted too, and this repo becomes the only copy.

For future fields there is a second submission route that needs no new
repo at all: a **source bundle** (`repo_url` of the form
`bundle:<root sha>`, see the field's `requirements.json`). Worth verifying
before the next field opens.

## Days

| Day | Field | Status | Submitted repo | Result |
| --- | --- | --- | --- | --- |
| 2026-11-23 | news-image-20261123 | ✅ Submitted 2026-11-24 13:52 CST (`01a20c1c-7023-72fa-9e29-b725cfba897b`, commit `ee0fdfe4d5b23839eb0b716102b9605f89d9ec1d`) | [hdangel331/news-image-20261123](https://github.com/hdangel331/news-image-20261123) | Round 3: missed top 50 of 13,031. Final ranking 2026-12-09 |
| 2026-11-24 | news-image-20261124 | ❌ Not submitted — repo still empty at the 2026-11-26 08:00 deadline | Deleted 2026-12-01 (repo was empty; this folder is the only copy) | — |
| 2026-11-25 | news-image-20261125 | ✅ Submitted 2026-11-26 (`01a215bd-af6d-7423-98c3-493f41ab2979`) | [hdangel331/news-image-20261125](https://github.com/hdangel331/news-image-20261125) | Result due 2026-12-11 |
| 2026-11-26 | news-image-20261126 | ❌ Not submitted — final `main.ts` fix never pushed before the 2026-11-28 08:00 deadline | Deleted 2026-12-01 (never submitted; this folder holds the finished local version) | — |
| 2026-11-27 | news-image-20261127 | ✅ Submitted 2026-11-28 12:45 CST (`01a22078-d7b8-74de-a0fc-edec909c3242`, commit `72a21b57a5d07ded746451c8e065f2e47a964b0d`) | [hdangel331/news-image-20261127](https://github.com/hdangel331/news-image-20261127) | Result due 2026-12-13 |

Notes:

- The 2026-11-24 and 2026-11-26 folders here hold the **finished local
  versions** — the posters were built and passed all 14 checks; only the
  GitHub push / submission missed the deadline. They are newer than what
  is on GitHub (24's repo is empty, 26's is missing the last fix).
- Each day is 36 stories: 6 illustrated leads + 30 briefs, all from that
  day. Poster is 1024×1024.
- Do not delete or move the three submitted repos before their result
  dates (2026-12-09 / 11 / 13) — the submissions point at them.

## Adding a new day

Copy the new day's finished entry directory in as `YYYY-MM-DD/` and add
its row to the table above.
