# Access Review Engine


A Python/SQL tool that pulls identity and entitlement data from identity provider APIs (Okta first), normalizes it into SQLite, and runs access-governance detections
- dormant accounts, dormant privileged account, contractor/guest with admin access, and segregation-of-duties conflcits - producing an audit-ready findings report
mapped to GDPR, ISO 27701, and SOX ITGC controls.


## Why
Access reviews are usually assembled by hand from screenshots. This automates the evidence collection and risk detetcion. 


## Design
- extract/ - pills users, groups, app, and roles from Okta API
- db/ - SQLite schema and loader; sources normalize into shared tables
- detect/ - SQL detections flagging access risk
- report/ - generates findings.csv and a summary 


## Status
In active development.

