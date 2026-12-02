# WARN layoff alerts in Python

Pull WARN Act layoff and plant-closure notices from 11 US states into a CSV, and optionally post new ones to Slack every morning. About 60 lines of Python.

```
$ python warn_alerts.py --states CA TX WA IL --days 30 --min-workers 100 --max 12
12 notices, 2,596 affected workers -> warn_notices.csv
  2026-12-02  WA    131  Milgard Windows and Doors
  2026-11-23  CA    326  CANUS Services LLC
  2026-11-23  CA    137  CALINC Services, Inc.
  2026-11-20  CA    329  Straub Distributing Company
  2026-11-19  CA    114  Gate Gourmet, Inc.
  2026-11-18  CA    116  Morgan Truck Body, LLC
  2026-11-17  CA    404  Dole Packaged Foods LLC
  2026-11-17  CA    181  One Source Housekeeping Solution
  2026-11-17  CA    121  Cisco Systems, Inc.
  2026-11-13  CA    442  Qualcomm Incorporated
```
(Real output from a run on 2 December 2026.)

> **Disclosure:** I build and maintain the Apify actor this script calls, [WARN Layoff Notices Scraper](https://apify.com/transparent_meteorite/warn-layoff-alerts?fpr=rnmakg). It is a paid, pay-per-result actor, and links to Apify in this README carry my referral code. The script itself is MIT licensed. The official state sources are listed below if you would rather parse them yourself.

## Why WARN notices are useful

The federal WARN Act requires employers with 100+ employees to give 60 days' notice before a plant closing or mass layoff. The notice goes to the state, and many states publish the notices they receive. That makes WARN data one of the earliest public signals of a layoff, often before the news covers it. People use it for:

- **Recruiting and staffing:** reach affected workers and hiring managers before the layoff date.
- **Sales:** outplacement, benefits, commercial real estate, equipment resale and B2B lenders all watch closures.
- **Journalism and research:** track layoffs by state, industry or employer over time.
- **Job seekers and investors:** spot trouble at a specific employer early.

The catch is that every state publishes differently: Texas has a Socrata open-data API, California posts an Excel report each quarter, Washington has a searchable database, Pennsylvania lists notices by month, and so on. Columns, date formats and company spellings all differ. The actor reads each source and returns one normalized row per notice.

## Quick start

1. Create a free Apify account ([apify.com](https://apify.com/?fpr=rnmakg)). The free plan includes monthly platform credit, which covers thousands of notices.
2. Copy your API token from **Console > Settings > API & Integrations**.
3. Run:

```bash
git clone https://github.com/Mamoo85/warn-layoff-alerts-python
cd warn-layoff-alerts-python
pip install -r requirements.txt
export APIFY_TOKEN=your_token          # PowerShell: $env:APIFY_TOKEN="your_token"
python warn_alerts.py --states CA TX WA --days 30
```

## Options

| Flag | Meaning | Default |
|---|---|---|
| `--states` | Two-letter codes: CA IL MD MI NC OR PA TX VA WA WI | `CA` |
| `--days` | Notices filed in the last N days (max 365) | `30` |
| `--min-workers` | Only notices affecting at least N workers | `0` |
| `--closures-only` | Only closures, shutdowns and relocations | off |
| `--max` | Hard cap on rows returned, and paid for | `200` |
| `--new-only` | Skip notices an earlier run already returned (for schedules) | off |
| `--csv` | Output path | `warn_notices.csv` |
| `--slack-webhook` | Post the new notices to a Slack incoming webhook (or set `SLACK_WEBHOOK_URL`) | none |

## Output columns

`company, city, county, state, layoff_count, notice_date, layoff_date, is_closure, layoff_type, size_bucket, source_url`

The actor returns a few more fields (cleaned employer name, days between notice and layoff, source state) that you can add to `CSV_FIELDS` in the script.

## Daily Slack alerts with GitHub Actions

[`examples/daily-warn-alerts.yml`](examples/daily-warn-alerts.yml) runs the script every weekday morning with `--new-only`, so each run posts only notices you have not seen yet. Copy it into `.github/workflows/` of your own copy of this repo and add the secrets `APIFY_TOKEN` and `SLACK_WEBHOOK_URL`.

## Cost

Pay per notice: $0.00093 per notice on the Apify free plan, so 1,000 notices is under $1. `--max` caps each run, and `--new-only` means a daily schedule never pays twice for the same notice. A weekday alert for four states typically returns a few dozen notices a week.

## Official sources

If you only need one state, the raw sources are public:

| State | Source |
|---|---|
| CA | EDD WARN report (Excel, updated during the quarter) |
| TX | Texas Workforce Commission data on data.texas.gov (Socrata API) |
| WA | Employment Security Department WARN database |
| OR | HECC WARN tracker |
| IL | DCEO / Illinois workNet WARN reports |
| PA | Department of Labor & Industry monthly WARN lists |
| MD, VA, NC, MI, WI | State labor department WARN pages |

New York and New Jersey are not covered because neither publishes a clean machine-readable list.

## Related

- [WARN Layoff Notices Scraper on Apify](https://apify.com/transparent_meteorite/warn-layoff-alerts?fpr=rnmakg): run it from the console, schedule it, or use the API directly.
- Tutorial with more detail: [Track WARN layoff notices in Python](https://mamoo85.github.io/open-data-actors/articles/track-warn-layoff-notices-python.html).

Questions or a state you need? Open an issue here.
