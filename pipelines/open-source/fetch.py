"""Open source dashboard: public activity on GitHub, from the GitHub Innovation Graph.

Source: https://github.com/github/innovationgraph (released under CC0-1.0).
Route: the CSV files in the repository's data/ folder, read over raw.githubusercontent.com.
No key is needed. Standard library only.

What this writes into data/open-source/:

  ig_global_quarterly.csv    one row per quarter: worldwide totals
  ig_licences_quarterly.csv  one row per quarter per licence: accounts that pushed to it
  panels.json                the same numbers, shaped for the page

Rules this script keeps:

  * The source carries a row for the European Union beside rows for its member states.
    Adding it in would count those states twice, so every "EU" row is dropped.
  * Everything is fetched and checked in memory first. Files are written only if every
    check passes, so a broken download never replaces the last good files.
"""
from __future__ import annotations

import csv
import io
import json
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

BASE = "https://raw.githubusercontent.com/github/innovationgraph/main/data/"
AGGREGATE_ROWS = {"EU"}  # a sum of other rows in the same file
MEASURES = {
    # column name in our file: (source file, source column)
    "pushes": ("git_pushes.csv", "git_pushes"),
    "developers": ("developers.csv", "developers"),
    "repositories": ("repositories.csv", "repositories"),
    "organizations": ("organizations.csv", "organizations"),
}
LICENCE_FILE = ("licenses.csv", "num_pushers", "spdx_license")
KEYS = ["iso2_code", "year", "quarter"]
LICENCES_NAMED = 7  # the page names this many; the rest are summed as "Other"


def read_csv(name: str) -> list[dict]:
    request = urllib.request.Request(BASE + name, headers={"User-Agent": "lolahasideas-data refresh"})
    with urllib.request.urlopen(request, timeout=120) as response:
        text = response.read().decode("utf-8")
    return list(csv.DictReader(io.StringIO(text)))


def need_columns(rows: list[dict], name: str, columns: list[str]) -> None:
    if not rows:
        raise ValueError(f"{name}: no rows")
    missing = [c for c in columns if c not in rows[0]]
    if missing:
        raise ValueError(f"{name}: columns changed, missing {missing}; header is {list(rows[0])}")


def label(key: tuple[int, int]) -> str:
    return f"{key[0]} Q{key[1]}"


def global_totals() -> tuple[list[dict], int]:
    totals: dict[tuple[int, int], dict] = defaultdict(dict)
    economies_latest = 0
    for column, (name, source_column) in MEASURES.items():
        rows = read_csv(name)
        need_columns(rows, name, [source_column, *KEYS])
        seen: dict[tuple[int, int], set] = defaultdict(set)
        for row in rows:
            if row["iso2_code"] in AGGREGATE_ROWS:
                continue
            key = (int(row["year"]), int(row["quarter"]))
            totals[key][column] = totals[key].get(column, 0) + int(row[source_column])
            seen[key].add(row["iso2_code"])
        if column == "developers":
            economies_latest = len(seen[max(seen)])
    quarters = sorted(totals)
    out = []
    for key in quarters:
        values = totals[key]
        if set(values) != set(MEASURES) or any(v <= 0 for v in values.values()):
            raise ValueError(f"{label(key)}: a measure is missing or zero: {values}")
        out.append({"quarter": label(key), **{c: values[c] for c in MEASURES}})
    # the source publishes whole quarters with none skipped
    for before, after in zip(quarters, quarters[1:]):
        step = (after[0] - before[0]) * 4 + (after[1] - before[1])
        if step != 1:
            raise ValueError(f"quarters are not consecutive: {label(before)} then {label(after)}")
    return out, economies_latest


def licence_counts() -> list[dict]:
    name, count_column, licence_column = LICENCE_FILE
    rows = read_csv(name)
    need_columns(rows, name, [count_column, licence_column, *KEYS])
    counts: dict[tuple[int, int], Counter] = defaultdict(Counter)
    for row in rows:
        if row["iso2_code"] in AGGREGATE_ROWS:
            continue
        counts[(int(row["year"]), int(row["quarter"]))][row[licence_column]] += int(row[count_column])
    out = []
    for key in sorted(counts):
        total = sum(counts[key].values())
        if total <= 0:
            raise ValueError(f"licences {label(key)}: nothing counted")
        for licence, pushers in sorted(counts[key].items(), key=lambda item: (-item[1], item[0])):
            out.append(
                {
                    "quarter": label(key),
                    "licence": licence,
                    "pushers": pushers,
                    "share_percent": round(100 * pushers / total, 2),
                }
            )
    return out


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def quarters_in(path: Path) -> int:
    if not path.exists():
        return 0
    with path.open(encoding="utf-8", newline="") as handle:
        return len({row["quarter"] for row in csv.DictReader(handle)})


def run(out_dir: Path) -> dict:
    activity, economies = global_totals()
    licences = licence_counts()

    # history only grows; fewer quarters than last time means the download is wrong
    had = quarters_in(out_dir / "ig_global_quarterly.csv")
    if len(activity) < had:
        raise ValueError(f"source has {len(activity)} quarters, the last good file has {had}")

    first, latest = activity[0]["quarter"], activity[-1]["quarter"]
    if {row["quarter"] for row in licences} != {row["quarter"] for row in activity}:
        raise ValueError("the licence file and the activity files cover different quarters")

    share = {(row["quarter"], row["licence"]): row["share_percent"] for row in licences}
    ranked = [row["licence"] for row in licences if row["quarter"] == latest]
    named = ranked[:LICENCES_NAMED]
    mix = [{"licence": l, "first": share.get((first, l), 0.0), "latest": share[(latest, l)]} for l in named]
    mix.append(
        {
            "licence": "Other",
            "first": round(100 - sum(share.get((first, l), 0.0) for l in named), 2),
            "latest": round(100 - sum(share[(latest, l)] for l in named), 2),
        }
    )

    panels = {
        "source": {
            "name": "GitHub Innovation Graph",
            "url": "https://github.com/github/innovationgraph",
            "terms": "CC0-1.0",
        },
        "first_quarter": first,
        "latest_quarter": latest,
        "economies_latest": economies,
        "activity": activity,
        "licence_mix": mix,
    }

    write_csv(out_dir / "ig_global_quarterly.csv", activity)
    write_csv(out_dir / "ig_licences_quarterly.csv", licences)
    (out_dir / "panels.json").write_text(json.dumps(panels, indent=2) + "\n", encoding="utf-8")
    return {"latest_quarter": latest, "quarters": len(activity), "economies_latest": economies}


if __name__ == "__main__":
    here = Path(__file__).resolve().parents[2] / "data" / "open-source"
    here.mkdir(parents=True, exist_ok=True)
    print(json.dumps(run(here), indent=2))
