# Pyro SS7 / Telecom Signalling Internship Assignment

A small, GitHub-ready learning repository covering the visible requirements in the supplied
**Pyro: Internship Assignment — SS7 / Telecom Signalling** page.

> **Important source limitation:** the uploaded assignment image contains page 1 only. It shows
> Part A (5 questions), Part B (2 call-flow tasks), and the heading “Part C: SQL analysis (25 marks)”,
> but does not show the Part C questions or any later pages. The SQL schema, queries, and Python
> analytics here are therefore a clearly labelled demonstration based on the company description,
> not a claim to reproduce the missing Part C instructions. Add the remaining assignment pages
> before final submission and adapt the SQL section to the exact questions.

## Repository contents

- `docs/assignment_answers.md` — readable answers to visible Part A and Part B tasks.
- `docs/call_flows.md` — Mermaid sequence diagrams for the two requested flows.
- `sql/schema.sql` — SQLite schema for a synthetic SMS delivery analytics dataset.
- `sql/analysis_queries.sql` — example operational analysis queries.
- `python/analyze_sms.py` — standard-library Python KPI report from CSV.
- `data/sample_sms_events.csv` — synthetic, non-production sample events.
- `requirements.txt` — no third-party dependencies required.

## Run locally

Python 3.9+ recommended.

```bash
python python/analyze_sms.py --input data/sample_sms_events.csv
```

To create a SQLite database and load the schema:

```bash
sqlite3 pyro_demo.db < sql/schema.sql
```

Load the CSV using your preferred SQLite import method, then run queries from
`sql/analysis_queries.sql`.

## Safety and data notes

- All subscriber identifiers, phone numbers, IMSIs, and events in the sample data are fictional.
- Do not connect this demo to a live operator network or use real subscriber data.
- The diagrams explain standard, high-level signalling roles; they are not instructions for
  accessing or manipulating a telecom network.
- Never commit credentials, private keys, production traces, or personal subscriber data.

## Suggested GitHub description

Educational SS7/MAP signalling assignment with MT-SMS call-flow diagrams and a synthetic
SQL/Python SMS delivery analytics demo.
