"""Refresh every dashboard's data files. Run by .github/workflows/refresh.yml, or by hand:

    python pipelines/refresh.py

Each dashboard may have pipelines/<slug>/fetch.py exposing  run(out_dir: Path) -> dict .
It writes its files into data/<slug>/ and returns a short summary. A fetch that raises leaves
that dashboard's existing files untouched: last good data is never replaced by an error.
Standard library only, so the scheduled job needs no install step.
"""
from __future__ import annotations

import importlib.util
import json
import traceback
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def run_dashboard(slug: str) -> dict:
    fetch = ROOT / "pipelines" / slug / "fetch.py"
    if not fetch.exists():
        return {"status": "no pipeline yet"}
    spec = importlib.util.spec_from_file_location(f"pipelines.{slug}.fetch", fetch)
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
        out_dir = DATA / slug
        out_dir.mkdir(parents=True, exist_ok=True)
        return {"status": "ok", **(module.run(out_dir) or {})}
    except Exception as exc:  # keep going; the other dashboards still refresh
        traceback.print_exc()
        return {"status": "failed", "error": repr(exc)}


def main() -> int:
    now = datetime.now(timezone.utc)
    dashboards = json.loads((DATA / "dashboards.json").read_text(encoding="utf-8"))
    results = {d["slug"]: run_dashboard(d["slug"]) for d in dashboards}
    refresh = {
        "last_run": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "last_run_display": f"{now.day} {MONTHS[now.month - 1]} {now.year}",
        "dashboards": results,
    }
    (DATA / "_refresh.json").write_text(json.dumps(refresh, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(refresh, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
