# ─────────────────────────────────────────────
# Zendesk Report Automation Script
# Author: Jay Magayanes
#
# What this does:
#   1. Fetches tickets from Zendesk API (or loads sample data)
#   2. Groups and counts by status and priority
#   3. Calculates average resolution time
#   4. Writes a CSV report
#   5. Generates an HTML summary digest
# ─────────────────────────────────────────────

import json
import csv
import os
from datetime import datetime, timezone

# ── CONFIG ────────────────────────────────────
# To use real Zendesk data, fill these in.
# Leave as empty strings to run on sample data.
ZENDESK_SUBDOMAIN = ""        # e.g. "mycompany"
ZENDESK_EMAIL     = ""        # e.g. "you@email.com"
ZENDESK_API_TOKEN = ""        # from Zendesk Admin > API
# ─────────────────────────────────────────────

SAMPLE_FILE = "sample_tickets.json"
OUTPUT_CSV  = "report.csv"
OUTPUT_HTML = "report.html"


def fetch_from_zendesk():
    """Call the real Zendesk API and return a list of tickets."""
    import requests
    url = f"https://{ZENDESK_SUBDOMAIN}.zendesk.com/api/v2/tickets.json"
    auth = (f"{ZENDESK_EMAIL}/token", ZENDESK_API_TOKEN)
    response = requests.get(url, auth=auth)
    response.raise_for_status()
    return response.json().get("tickets", [])


def load_sample_data():
    """Load mock tickets from local JSON file."""
    with open(SAMPLE_FILE, "r") as f:
        return json.load(f)


def get_tickets():
    """Use real API if credentials exist, otherwise fall back to sample data."""
    if ZENDESK_SUBDOMAIN and ZENDESK_EMAIL and ZENDESK_API_TOKEN:
        print("🔗 Connecting to Zendesk API...")
        tickets = fetch_from_zendesk()
        print(f"   Fetched {len(tickets)} tickets.\n")
    else:
        print("📂 No credentials set — loading sample data...\n")
        tickets = load_sample_data()
    return tickets


def process_tickets(tickets):
    """
    Analyse tickets and return a summary dict containing:
    - counts by status
    - counts by priority
    - average resolution time in hours (for solved tickets)
    """
    status_counts   = {}
    priority_counts = {}
    resolution_times = []

    for t in tickets:
        # Count by status
        status = t.get("status", "unknown")
        status_counts[status] = status_counts.get(status, 0) + 1

        # Count by priority
        priority = t.get("priority") or "none"
        priority_counts[priority] = priority_counts.get(priority, 0) + 1

        # Resolution time for solved tickets
        if status == "solved" and t.get("created_at") and t.get("updated_at"):
            created = datetime.fromisoformat(t["created_at"].replace("Z", "+00:00"))
            updated = datetime.fromisoformat(t["updated_at"].replace("Z", "+00:00"))
            hours = (updated - created).total_seconds() / 3600
            resolution_times.append(hours)

    avg_resolution = (
        round(sum(resolution_times) / len(resolution_times), 1)
        if resolution_times else None
    )

    return {
        "total":           len(tickets),
        "by_status":       status_counts,
        "by_priority":     priority_counts,
        "avg_resolution_hours": avg_resolution,
        "generated_at":    datetime.now().strftime("%Y-%m-%d %H:%M")
    }


def write_csv(summary):
    """Write a flat CSV of status and priority breakdowns."""
    rows = []
    for status, count in summary["by_status"].items():
        rows.append({"dimension": "Status", "value": status, "count": count})
    for priority, count in summary["by_priority"].items():
        rows.append({"dimension": "Priority", "value": priority, "count": count})

    with open(OUTPUT_CSV, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["dimension", "value", "count"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"📊 CSV written   → {OUTPUT_CSV}")


def write_html(summary):
    """Generate a clean HTML report digest."""

    def make_rows(data_dict):
        return "".join(
            f"<tr><td>{k.title()}</td><td><strong>{v}</strong></td></tr>"
            for k, v in sorted(data_dict.items(), key=lambda x: -x[1])
        )

    avg = (
        f"{summary['avg_resolution_hours']} hrs"
        if summary["avg_resolution_hours"] is not None
        else "N/A"
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Zendesk Report — {summary['generated_at']}</title>
  <style>
    body      {{ font-family: system-ui, sans-serif; max-width: 640px; margin: 40px auto; color: #1e293b; }}
    h1        {{ font-size: 1.4rem; color: #003e7e; margin-bottom: 4px; }}
    .meta     {{ font-size: 0.82rem; color: #64748b; margin-bottom: 28px; }}
    .kpi-row  {{ display: flex; gap: 16px; margin-bottom: 28px; }}
    .kpi      {{ flex: 1; background: #f1f5f9; border-radius: 8px; padding: 14px 18px; }}
    .kpi span {{ display: block; font-size: 0.7rem; text-transform: uppercase;
                 letter-spacing: .05em; color: #64748b; margin-bottom: 4px; }}
    .kpi strong {{ font-size: 1.6rem; color: #003e7e; }}
    h2        {{ font-size: 0.95rem; font-weight: 600; margin: 0 0 8px; }}
    table     {{ width: 100%; border-collapse: collapse; margin-bottom: 24px; }}
    td        {{ padding: 7px 10px; border-bottom: 1px solid #e2e8f0; font-size: 0.88rem; }}
    tr:last-child td {{ border-bottom: none; }}
    td:last-child    {{ text-align: right; }}
    footer    {{ font-size: 0.75rem; color: #94a3b8; margin-top: 32px; }}
  </style>
</head>
<body>
  <h1>Zendesk Support Report</h1>
  <p class="meta">Generated: {summary['generated_at']}</p>

  <div class="kpi-row">
    <div class="kpi"><span>Total Tickets</span><strong>{summary['total']}</strong></div>
    <div class="kpi"><span>Avg Resolution</span><strong>{avg}</strong></div>
    <div class="kpi"><span>Open</span><strong>{summary['by_status'].get('open', 0)}</strong></div>
    <div class="kpi"><span>Solved</span><strong>{summary['by_status'].get('solved', 0)}</strong></div>
  </div>

  <h2>By Status</h2>
  <table>{make_rows(summary['by_status'])}</table>

  <h2>By Priority</h2>
  <table>{make_rows(summary['by_priority'])}</table>

  <footer>Generated by report.py — Zendesk Report Automation</footer>
</body>
</html>"""

    with open(OUTPUT_HTML, "w") as f:
        f.write(html)

    print(f"📄 HTML written  → {OUTPUT_HTML}")


def main():
    print("=" * 44)
    print("  Zendesk Report Automation")
    print("=" * 44 + "\n")

    tickets = get_tickets()
    summary = process_tickets(tickets)

    print(f"   Total tickets  : {summary['total']}")
    print(f"   Status counts  : {summary['by_status']}")
    print(f"   Priority counts: {summary['by_priority']}")
    print(f"   Avg resolution : {summary['avg_resolution_hours']} hrs\n")

    write_csv(summary)
    write_html(summary)

    print("\n✅ Done. Open report.html in your browser to view the digest.")
    print("=" * 44)


if __name__ == "__main__":
    main()
