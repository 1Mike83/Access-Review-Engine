import csv
import sqlite3
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "access_review.db"
CSV_PATH = ROOT / "findings.csv"
SUMMARY_PATH = ROOT / "summary.md"

def build_report():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row   # read columns by name, e.g. r["severity"]

    rows = conn.execute(
        """
        SELECT f.detection, f.severity, i.display_name, i.email,
               i.user_type, f.detail, f.control_refs
        FROM findings f
        JOIN identities i ON i.id = f.identity_id
        ORDER BY
            CASE f.severity WHEN 'CRITICAL' THEN 1 WHEN 'HIGH' THEN 2 ELSE 3 END,
            f.detection
        """
    ).fetchall()

    # 1. Write the audit-ready findings CSV
    with open(CSV_PATH, "w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["Detection", "Severity", "Name", "Email",
                         "User Type", "Detail", "Control References"])
        for r in rows:
            writer.writerow([r["detection"], r["severity"], r["display_name"],
                             r["email"], r["user_type"], r["detail"], r["control_refs"]])

    # 2. Write a human summary
    total = len(rows)
    by_severity = conn.execute(
        "SELECT severity, COUNT(*) FROM findings GROUP BY severity"
    ).fetchall()
    by_detection = conn.execute(
        "SELECT detection, COUNT(*) FROM findings GROUP BY detection ORDER BY detection"
    ).fetchall()

    lines = [
        "# Access Review — Findings Summary",
        "",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "Review date (as of): 2026-08-15",
        f"Total findings: {total}",
        "",
        "## By severity",
    ]
    lines += [f"- {sev}: {n}" for sev, n in by_severity]
    lines += ["", "## By detection"]
    lines += [f"- {det}: {n}" for det, n in by_detection]
    lines += ["", "See findings.csv for the complete audit-ready list."]
    SUMMARY_PATH.write_text("\n".join(lines))

    conn.close()
    print(f"Wrote {CSV_PATH.name} ({total} findings) and {SUMMARY_PATH.name}")

if __name__ == "__main__":
    build_report()
