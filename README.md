# lolahasideas-data

The numbers behind the living charts at [lolahasideas.com](https://www.lolahasideas.com), and the scripts that fetch them.

## What is here

| Path | What |
|---|---|
| `data/dashboards.json` | The list of dashboards |
| `data/<dashboard>/` | That dashboard's data, as plain CSV and JSON |
| `pipelines/<dashboard>/fetch.py` | The script that fetches it |
| `pipelines/refresh.py` | Runs every fetch script |
| `.github/workflows/refresh.yml` | Runs the refresh every Monday and commits what changed |

Every refresh is a commit, so earlier values stay in the history. A fetch that fails leaves the existing files alone.

## Run it yourself

```
python pipelines/refresh.py
```

Standard library only. The fetch scripts use public endpoints that need no key, so anyone can rerun them and compare.

## Sources and terms

Each dashboard's folder lists where every series comes from and that source's terms. Figures taken from public sources stay under those sources' own terms.

## Licence

Not chosen yet. Until a licence file is added, the scripts and the compiled files here are all rights reserved.
