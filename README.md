# Access Review Engine

A Python + SQL tool that ingests identity and access data, detects risky
access, and produces an audit-ready findings report mapped to industry frameworks compliance
controls. Built as a access review tooling, the
kind of evidence collection that privacy, IAM governance, and compliance
teams manually run on a typical annual cycle.

## What it does

1. **Load** — reads identity data (users, groups, memberships, admin roles)
   into a SQLite database built from a defined schema.
2. **Detect** — runs four access governance detections, writing each risk
   to a `findings` table with a severity and the controls it violates.
3. **Report** — produces an audit-ready `findings.csv` (sorted by severity) and
   a `summary.md`.

The pipeline is source agnostic: data lands in normalized tables, so the
detections and report run identically whether the data came from a live
identity provider API or sample files.

## Detections and control mapping

| ID | Detection | Flags | Severity | GDPR | ISO/IEC 27701 | SOX ITGC / NIST 800-53 |
|----|-----------|-------|----------|------|---------------|------------------------|
| D1 | Dormant account | Active account, no login in 90+ days (or never) | HIGH | Art. 32 (ongoing confidentiality) | A.5.18 access rights review | User access review; AC-2(3) disable inactive accounts |
| D2 | Dormant privileged account | Admin account, no login in 30+ days (or never) | CRITICAL | Art. 32 | A.8.2 privileged access rights | AC-2(3) |
| D4 | Contractor/guest with admin | Non-employee holds privileged access | HIGH | Art. 32 | A.8.2 privileged access rights | AC-6 least privilege |
| D5 | Segregation-of-duties conflict | One person in two conflicting groups | HIGH | Art. 32 | A.5.3 segregation of duties | SOX ITGC SoD; AC-5 separation of duties |

SoD rules live in a `sod_rules` table as data, not code — a compliance owner
can add a new conflict by inserting a row, no programming required.

## How it works

```
data/     input identity data (JSON)
db/       schema.sql (table definitions) + load.py (builds and fills the DB)
detect/   run_detections.py (the four detections)
report/   build_report.py (CSV + summary output)
```

All stages share one SQLite database (`access_review.db`). Reviews run
"as of" a fixed date so results are reproducible rather than drifting with
the calendar.

## Running it

```
python3 db/load.py              # build the database and load identities + groups
python3 detect/run_detections.py # run detections, populate findings
python3 report/build_report.py   # generate findings.csv and summary.md
```

## Design notes

- **Parameterized queries** throughout — values are passed separately from
  SQL, never string-glued, to prevent injection.
- **Fresh build each run** — the database is rebuilt from the schema on every
  load, so results are reproducible.
- **Control mapping as a first-class output** — each finding records not just
  the risk but the specific GDPR / ISO 27701 / SOX control it evidences,
  turning a technical list into audit evidence.

## Status

MVP complete against sample data. Next: live identity-provider integration
(Okta API) to replace the sample source, and additional detections.
Live Okta API integration implemented (extract/okta_extract.py) token
auth and pagination against a real tenant. Detections run against a crafted
sample dataset that reproduces realistic account conditions.