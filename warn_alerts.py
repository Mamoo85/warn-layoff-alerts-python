"""Pull recent WARN Act layoff notices for US states and save them to CSV.

Usage
-----
    export APIFY_TOKEN=...            # Windows PowerShell: $env:APIFY_TOKEN="..."
    python warn_alerts.py --states CA TX WA --days 30
    python warn_alerts.py --states IL PA --days 14 --min-workers 100 --csv big_layoffs.csv
    python warn_alerts.py --states CA --new-only --slack-webhook "$SLACK_WEBHOOK_URL"

The script calls the "WARN Layoff Notices Scraper" actor on Apify, which reads the
official state WARN sources and returns one normalized row per notice.
"""
import argparse
import csv
import json
import os
import sys
import urllib.request

from apify_client import ApifyClient

ACTOR_ID = "transparent_meteorite/warn-layoff-alerts"
SUPPORTED = ["CA", "IL", "MD", "MI", "NC", "OR", "PA", "TX", "VA", "WA", "WI"]
CSV_FIELDS = [
    "company", "city", "county", "state", "layoff_count", "notice_date",
    "layoff_date", "is_closure", "layoff_type", "size_bucket", "source_url",
]


def run_actor(token: str, run_input: dict) -> list[dict]:
    """Start the actor, wait for it to finish, return the dataset rows.

    Works with apify-client 1.x/2.x (call() returns a dict) and 3.x (returns a model).
    """
    client = ApifyClient(token)
    run = client.actor(ACTOR_ID).call(run_input=run_input)
    if run is None:
        sys.exit("The actor run did not start.")
    if isinstance(run, dict):
        status, dataset_id = run.get("status"), run.get("defaultDatasetId")
    else:
        status, dataset_id = run.status, run.default_dataset_id
    status = str(getattr(status, "value", status))
    if status != "SUCCEEDED":
        sys.exit(f"The actor run ended with status {status}.")
    return list(client.dataset(dataset_id).iterate_items())


def post_to_slack(webhook: str, rows: list[dict]) -> None:
    lines = [f"*{len(rows)} new WARN notice(s)*"]
    for r in rows[:30]:
        kind = "closure" if r.get("is_closure") else "layoff"
        lines.append(
            f"- {r.get('company')} ({r.get('city')}, {r.get('state')}): "
            f"{r.get('layoff_count')} workers, {kind}, noticed {r.get('notice_date')}"
        )
    body = json.dumps({"text": "\n".join(lines)}).encode()
    req = urllib.request.Request(webhook, body, {"Content-Type": "application/json"})
    urllib.request.urlopen(req, timeout=30)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--states", nargs="+", default=["CA"], help=f"2-letter codes: {' '.join(SUPPORTED)}")
    p.add_argument("--days", type=int, default=30, help="notices filed in the last N days (max 365)")
    p.add_argument("--min-workers", type=int, default=0, help="only notices affecting at least N workers")
    p.add_argument("--closures-only", action="store_true", help="only closures / shutdowns / relocations")
    p.add_argument("--max", type=int, default=200, help="hard cap on rows returned (and paid for)")
    p.add_argument("--new-only", action="store_true", help="skip notices an earlier run already returned")
    p.add_argument("--csv", default="warn_notices.csv", help="output CSV path")
    p.add_argument("--slack-webhook", default=os.getenv("SLACK_WEBHOOK_URL"), help="optional Slack incoming webhook")
    a = p.parse_args()

    token = os.getenv("APIFY_TOKEN")
    if not token:
        sys.exit("Set APIFY_TOKEN first (Apify console > Settings > API & Integrations).")
    states = [s.upper() for s in a.states]
    unknown = [s for s in states if s not in SUPPORTED]
    if unknown:
        print(f"Note: {', '.join(unknown)} not supported yet and will be skipped.", file=sys.stderr)

    rows = run_actor(token, {
        "states": states,
        "daysBack": a.days,
        "minAffectedWorkers": a.min_workers,
        "onlyClosures": a.closures_only,
        "maxResults": a.max,
        "onlyNewSinceLastRun": a.new_only,
    })
    rows.sort(key=lambda r: (r.get("notice_date") or ""), reverse=True)

    with open(a.csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    total = sum(int(r.get("layoff_count") or 0) for r in rows)
    print(f"{len(rows)} notices, {total:,} affected workers -> {a.csv}")
    for r in rows[:10]:
        print(f"  {r.get('notice_date')}  {r.get('state')}  {str(r.get('layoff_count')).rjust(5)}  {r.get('company')}")

    if a.slack_webhook and rows:
        post_to_slack(a.slack_webhook, rows)
        print("Posted to Slack.")


if __name__ == "__main__":
    main()
