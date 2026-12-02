# lolahasideas-data

Public repo. Everything committed here is world-readable: no emails, local paths, keys or private notes.

The site that draws these files is a separate, private repo. It copies `data/` from this repo's `main` branch each time it builds, so a file's name and shape here is a contract with a page there.

| Path | What |
|---|---|
| `data/dashboards.json` | List of dashboards: `slug`, `title`, `status` ("live" or "in the works"), `about` |
| `data/_refresh.json` | Written by every refresh run: when, and each dashboard's result |
| `data/<slug>/` | That dashboard's data files, plus `SOURCES.md` naming each series, its origin and its terms |
| `pipelines/<slug>/fetch.py` | Exposes `run(out_dir: Path) -> dict`; writes into `data/<slug>/` |
| `pipelines/refresh.py` | Runs every fetch; a fetch that raises leaves that dashboard's files untouched |
| `.github/workflows/refresh.yml` | Weekly; commits changes to `data/`, then asks the site to rebuild through the `SITE_DEPLOY_HOOK` secret |

Rules:
- A series goes in only after it has been checked against its original source. Record the source, the date fetched and the republishing terms in `data/<slug>/SOURCES.md`.
- Standard library and keyless public endpoints only, so a stranger can rerun every fetch.
- A failed fetch never replaces last good data.
- Never rewrite history here: the commit log is the record of what each number was.
