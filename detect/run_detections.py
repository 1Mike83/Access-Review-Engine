import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "access_review.db"
AS_OF = "2026-08-15"

def run_detections():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DELETE FROM findings")

    # D1 — Dormant accounts: active, never logged in or no login in 90+ days
    conn.execute(
        """
        INSERT INTO findings (detection, severity, identity_id, detail, control_refs)
        SELECT 'DORMANT_ACCOUNT', 'HIGH', id,
               'Active account, no login in 90+ days (or never)',
               'GDPR Art.32; ISO 27701 A.5.18; SOX ITGC user access review'
        FROM identities
        WHERE status = 'ACTIVE'
          AND (last_login IS NULL OR julianday(?) - julianday(last_login) > 90)
        """,
        (AS_OF,),
    )

    # D2 — Dormant PRIVILEGED accounts: admin access + dormant (tighter 30-day window)
    conn.execute(
        """
        INSERT INTO findings (detection, severity, identity_id, detail, control_refs)
        SELECT 'DORMANT_PRIVILEGED', 'CRITICAL', id,
               'Privileged account, no login in 30+ days (or never)',
               'GDPR Art.32; ISO 27701 A.8.2 privileged access; NIST AC-2(3)'
        FROM identities
        WHERE status = 'ACTIVE'
          AND is_privileged = 1
          AND (last_login IS NULL OR julianday(?) - julianday(last_login) > 30)
        """,
        (AS_OF,),
    )

    # D4 — Contractor/guest holding admin access
    conn.execute(
        """
        INSERT INTO findings (detection, severity, identity_id, detail, control_refs)
        SELECT 'CONTRACTOR_ADMIN', 'HIGH', id,
               'Non-employee holds privileged/admin access',
               'ISO 27701 A.8.2; NIST AC-6 least privilege'
        FROM identities
        WHERE is_privileged = 1
          AND lower(user_type) IN ('contractor', 'guest')
        """
    )

    # D5 — Segregation-of-duties conflict: one person in BOTH groups named by a rule
    conn.execute(
        """
        INSERT INTO findings (detection, severity, identity_id, detail, control_refs)
        SELECT 'SOD_CONFLICT', 'HIGH', i.id,
               'Conflicting access: ' || r.group_a || ' + ' || r.group_b,
               r.control_ref
        FROM sod_rules r
        JOIN groups_ ga ON ga.name = r.group_a
        JOIN groups_ gb ON gb.name = r.group_b
        JOIN group_memberships ma ON ma.group_id = ga.id
        JOIN group_memberships mb ON mb.group_id = gb.id
                                 AND mb.identity_id = ma.identity_id
        JOIN identities i ON i.id = ma.identity_id
        """
    )

    conn.commit()
    for d in ('DORMANT_ACCOUNT', 'DORMANT_PRIVILEGED', 'CONTRACTOR_ADMIN', 'SOD_CONFLICT'):
        n = conn.execute("SELECT COUNT(*) FROM findings WHERE detection=?", (d,)).fetchone()[0]
        print(f"{d}: {n}")
    total = conn.execute("SELECT COUNT(*) FROM findings").fetchone()[0]
    print(f"TOTAL findings: {total}")
    conn.close()

if __name__ == "__main__":
    run_detections()