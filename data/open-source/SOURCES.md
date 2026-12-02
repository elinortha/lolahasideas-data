# Open source: sources

Every series in this folder, where it comes from, and the terms it is published under.

## GitHub Innovation Graph

| | |
|---|---|
| Publisher | GitHub |
| Where | https://github.com/github/innovationgraph |
| Route | The CSV files in that repository's `data/` folder: `git_pushes.csv`, `developers.csv`, `repositories.csv`, `organizations.csv`, `licenses.csv` |
| Key needed | None |
| Updated | Quarterly, by the publisher |
| History | From 2020 Q1 |
| Terms | The repository's README says: "This project is released under CC0-1.0." Read 2 December 2026 |
| Definitions | The publisher's datasheet, `docs/datasheet.md` in that repository (version 1.0.10, last updated 2026-05-08) |
| Files here | `ig_global_quarterly.csv`, `ig_licences_quarterly.csv`, `panels.json` |
| Script | `pipelines/open-source/fetch.py` |

### What the files hold

`ig_global_quarterly.csv` has one row per quarter with worldwide totals.

| Column | What it counts |
|---|---|
| `pushes` | The number of times developers uploaded code to GitHub during the quarter. One push can hold several commits |
| `developers` | Developer accounts, counted on the last day of the quarter |
| `repositories` | Software projects, counted on the last day of the quarter, including ones no longer maintained |
| `organizations` | Developer groups (companies, academic groups, nonprofits, informal collectives), counted on the last day of the quarter, including ones no longer active |

`ig_licences_quarterly.csv` has one row per quarter per licence: the number of accounts that pushed to a public repository carrying that licence, and that licence's share of the quarter's total.

### How the totals are made

The source gives one row per economy. It also gives a row for the European Union beside the rows for its member states. Adding that row in would count those states twice, so the script drops it and sums the rest.

### What to keep in mind

- Public activity only, in the publisher's words "public activity on GitHub".
- The datasheet says GitHub "excluded developers whose activity volume exceeded a threshold that could be reasonably attributed to human activity and developers who were classified by our automated systems as inauthentic". It does not say how pushes made by a coding agent through a person's account are treated, so more pushes is not the same as more human effort.
- Developer counts include accounts that are no longer active.
- A measure is reported for an economy only when 100 or more developers there performed that activity in the period, so small economies are missing.
- Licence counts cover only repositories where a licence was detected. An account that pushes to repositories under two licences is counted under both. `NOASSERTION` means, in the datasheet's words, "a license file was found but could not be identified with high confidence, or multiple licenses were present in a repository".
- The publisher replaces its files each quarter ("previous files deleted but their contents carried over to the new files"), so earlier quarters can change. This repository's commit history shows what each number was on each refresh.

### How it was checked

The totals this script produces were compared on 2 December 2026 with figures recomputed separately from the same source files: 26 quarters from 2020 Q1 to 2026 Q2, pushes in 2026 Q2 up 94.8% on 2025 Q2, and `NOASSERTION` at 14.3% of the 2026 Q2 licence counts.
