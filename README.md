# Belgian Energy Weekly Monitor

How much electricity did Belgium generate last week, and how did the mix change? This static report follows observed output by source, daily variation and twelve weeks of history. It shows missing readings alongside results so readers can judge comparisons.

[Report destination](https://thanquet-data.github.io/belgian-energy-monitor/) · [Portfolio](https://thanquet-data.github.io/) · [Source and validation rules](DATA_SOURCES.md)

## From meter intervals to charts

1. **Acquire.** scripts/fetch_data.py queries Elia’s REST API with requests. Weekly CSV partitions are checked against record counts and processed in memory.
2. **Measure.** scripts/analyze.py validates the two fuel classifications and the Brussels calendar with pandas. Each reported 15-minute average contributes MW × 0.25 hours in MWh. Divide by 1,000 for GWh.
3. **Publish.** scripts/build_report.py checks energy balances and assets, writes derived data and bundles Plotly locally. The HTML, CSS and JavaScript in docs work directly from disk and under the Pages project path.

Data from [Elia Transmission Belgium SA, ODS201](https://opendata.elia.be/explore/dataset/ods201/), converted and aggregated under the [Elia Open Data Licence](https://opendata.elia.be/pages/licence/) ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). No forecasts are used. Missing offshore and pumped hydro measurements can make observed sums incomplete even with all timestamps present. A full total is unknown whenever readings are missing.

## Run locally

Use Python 3.15 and an internet connection for acquisition. From the repository root in PowerShell run

```powershell
py -3.15 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m unittest discover -s tests -v
.\.venv\Scripts\python -m scripts.build_report
Start-Process .\docs\index.html
```

On Linux or macOS use python3.15 to create the environment and .venv/bin/python for the other commands. The single build command regenerates both ignored files, docs/data.js and docs/plotly.min.js. Open docs/index.html after a successful build. No server or API key is required.

## GitHub Pages

After review, publish the source on the default branch. Enable Actions and select **Settings → Pages → Build and deployment → GitHub Actions**. Under **Actions → Weekly monitor → Run workflow**, select the default branch. Check the build log, github-pages deployment, public URL, coverage and tooltips. Verify the first scheduled run separately.

The [workflow](.github/workflows/weekly-update.yml) uses checkout v6 and setup-python v6, runs tests and builds before configure-pages v5 and upload-pages-artifact v4. Only the dependent deploy-pages v4 job receives Pages write and OIDC permissions. It publishes the docs artifact directly. No generated commit or personal token is needed. Runs share a concurrency group.

The [schedule](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule) targets Monday 09:17 Europe/Brussels, following daylight saving time. GitHub may delay or drop runs and disable public schedules after 60 days of repository inactivity. Check Actions and re-enable the schedule if needed.

## Operations

Network errors, HTTP 408, 429 and server failures receive up to three attempts with backoff. Set ELIA_TIMEOUT to adjust the 90-second read timeout. A failed build blocks deployment and leaves the previous report with its original timestamp. Review logs, check source availability and rerun manually after recovery. Recheck the licence, fuel mapping, sparse series and dependencies periodically. Review upstream revisions before interpreting week-to-week changes. The monitor provides descriptive comparisons only.
