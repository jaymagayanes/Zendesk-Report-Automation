# Zendesk Report Automation

A Python script that pulls ticket data from the Zendesk API, processes it,
and automatically generates a CSV report and HTML summary digest.

🎥 [Watch Demo Video](https://drive.google.com/file/d/1Zh8saF6_mLPYIuh7r8SaAE1vyEYfAZKY/view?usp=sharing)  

---

## The Problem

Support leads need regular ticket snapshots to track volume, priorities, and
resolution times — but pulling this manually from Zendesk is slow and
inconsistent. Different people export at different times, in different formats,
and the data is never quite in sync.

This script automates that entire process. Run it once and it produces a
ready-to-share report in under a second. Point it at a scheduler and it never
needs to be touched again.

---

## How It Works

1. Connects to the Zendesk REST API using your credentials
2. Fetches all tickets from your account
3. Groups them by **status** (open, solved, pending) and **priority** (urgent, high, normal, low)
4. Calculates average resolution time for solved tickets
5. Writes a clean `report.csv` and a visual `report.html` digest

No credentials? It falls back to sample data automatically so you can run and
test it immediately without any Zendesk account.

---

## Output

**`report.csv`** — flat structured data, ready to drop into Excel or Power BI

**`report.html`** — a visual digest with KPI summary cards and breakdown tables,
openable in any browser or attachable to an email

---

## Run It

```bash
# Install the one dependency
pip install requests

# Run the script
python report.py
```

Two files appear in your folder: `report.csv` and `report.html`.
Open the HTML file in your browser to see the digest.

---

## Connecting to Real Zendesk Data

Open `report.py` and fill in the three lines at the top:

```python
ZENDESK_SUBDOMAIN = "yourcompany"      # e.g. "acme" from acme.zendesk.com
ZENDESK_EMAIL     = "you@email.com"
ZENDESK_API_TOKEN = "your_token_here"
```

Get your API token from:
**Zendesk Admin → Apps & Integrations → APIs → Zendesk API → Add API token**

Once credentials are present, the script automatically switches from sample
data to your live Zendesk account.

---

## Project Structure

```
zendesk-report/
├── report.py               ← main script (fetch, process, output)
├── sample_tickets.json     ← mock data for demo and testing
├── report.csv              ← generated on run
├── report.html             ← generated on run
└── README.md
```

---

## What This Demonstrates

- Calling a REST API with token authentication in Python
- Processing and grouping JSON response data
- Writing structured output in two formats (CSV and HTML)
- Graceful fallback logic — live API when credentials exist, sample data when they don't
- The **fetch → process → output** pipeline pattern that underlies most CX automation workflows

This is a lightweight but realistic example of the kind of utility script that
sits behind scheduled reporting in support operations — the kind of thing that
runs quietly every morning and keeps teams informed without anyone having to
manually touch Zendesk.

---

## Author

**Jay Magayanes** · [github.com/jaymagayanes](https://github.com/jaymagayanes) · magayanesjesh@gmail.com
