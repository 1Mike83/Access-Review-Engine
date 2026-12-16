import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DB_PATH = ROOT / "access_review.db"
SCHEMA = ROOT / "db" / "schema.sql"

def load(source_name):
    # 1. Read all the JSON files
    users = json.loads((DATA / "users.json").read_text())
    admin_roles = json.loads((DATA / "admin_roles.json").read_text())
    groups = json.loads((DATA / "groups.json").read_text())
    group_members = json.loads((DATA / "group_members.json").read_text())

    # 2. Fresh database built from the schema
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA.read_text())

    # 3. Load identities (people)
    for user in users:
        ext_id = user["id"]
        profile = user["profile"]
        display_name = profile["firstName"] + " " + profile["lastName"]
        is_privileged = 1 if ext_id in admin_roles else 0
        conn.execute(
            """
            INSERT INTO identities
                (source, external_id, display_name, email, user_type,
                 status, is_privileged, created_at, last_login)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (source_name, ext_id, display_name, profile["email"].lower(),
             profile["userType"], user["status"], is_privileged,
             user["created"], user["lastLogin"]),
        )

    # 4. Load groups
    for g in groups:
        conn.execute(
            "INSERT INTO groups_ (source, external_id, name, description) VALUES (?, ?, ?, ?)",
            (source_name, g["id"], g["profile"]["name"], g["profile"]["description"]),
        )

    # 5. Link people to groups (memberships)
    # Build lookups translating each source's external IDs to the database's own row IDs
    id_by_ext  = {ext: rid for rid, ext in conn.execute("SELECT id, external_id FROM identities")}
    grp_by_ext = {ext: rid for rid, ext in conn.execute("SELECT id, external_id FROM groups_")}
    for group_ext_id, member_ext_ids in group_members.items():
        for user_ext_id in member_ext_ids:
            conn.execute(
                "INSERT INTO group_memberships (identity_id, group_id) VALUES (?, ?)",
                (id_by_ext[user_ext_id], grp_by_ext[group_ext_id]),
            )

    # 6. Seed the segregation-of-duties rules (these live as DATA, not code)
    conn.execute(
        """
        INSERT INTO sod_rules (rule_id, group_a, group_b, rationale, control_ref)
        VALUES (?, ?, ?, ?, ?)
        """,
        ("SOD-001", "Finance-AP", "Finance-Approvers",
         "Cannot both create and approve payments",
         "ISO 27701 A.5.3 segregation of duties; SOX ITGC; NIST AC-5"),
    )

    conn.commit()
    counts = {
        "identities": conn.execute("SELECT COUNT(*) FROM identities").fetchone()[0],
        "groups": conn.execute("SELECT COUNT(*) FROM groups_").fetchone()[0],
        "memberships": conn.execute("SELECT COUNT(*) FROM group_memberships").fetchone()[0],
        "sod_rules": conn.execute("SELECT COUNT(*) FROM sod_rules").fetchone()[0],
    }
    conn.close()
    print(f"Loaded from source '{source_name}':", counts)

if __name__ == "__main__":
    load("mock")