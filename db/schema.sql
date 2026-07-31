CREATE TABLE identities (
    id            INTEGER PRIMARY KEY,
    source        TEXT NOT NULL,            -- 'okta' | 'entra'
    external_id   TEXT NOT NULL,
    display_name  TEXT,
    email         TEXT,                     -- lowercase; join key across sources
    user_type     TEXT,                     -- 'employee' | 'contractor' | 'guest' | etc.
    status        TEXT,                     -- 'ACTIVE','SUSPENDED','DEPROVISIONED' / 'enabled','disabled'
    is_privileged INTEGER DEFAULT 0,
    created_at    TEXT,
    last_login    TEXT,                     -- ISO8601; NULL = never logged in
    UNIQUE (source, external_id)
);

CREATE TABLE groups_ (
    id           INTEGER PRIMARY KEY,
    source       TEXT NOT NULL,
    external_id  TEXT NOT NULL,
    name         TEXT,
    description  TEXT,
    UNIQUE (source, external_id)
);

CREATE TABLE group_memberships (
    identity_id INTEGER REFERENCES identities(id),
    group_id    INTEGER REFERENCES groups_(id),
    PRIMARY KEY (identity_id, group_id)
);

CREATE TABLE apps (
    id           INTEGER PRIMARY KEY,
    source       TEXT NOT NULL,
    external_id  TEXT NOT NULL,
    name         TEXT,
    UNIQUE (source, external_id)
);

CREATE TABLE app_assignments (
    identity_id  INTEGER REFERENCES identities(id),
    app_id       INTEGER REFERENCES apps(id),
    assigned_at  TEXT,
    PRIMARY KEY (identity_id, app_id)
);

-- SoD rules are DATA, not code: auditors change rules without touching Python.
CREATE TABLE sod_rules (
    rule_id     TEXT PRIMARY KEY,           -- e.g. 'SOD-001'
    group_a     TEXT NOT NULL,              -- group NAME (matched case-insensitively)
    group_b     TEXT NOT NULL,
    rationale   TEXT,
    control_ref TEXT                        -- e.g. 'SOX ITGC / ISO 27001 A.5.3'
);

CREATE TABLE findings (
    id           INTEGER PRIMARY KEY,
    detection    TEXT NOT NULL,             -- 'DORMANT_ACCOUNT', 'SOD_CONFLICT', ...
    severity     TEXT NOT NULL,             -- 'HIGH' | 'MEDIUM' | 'LOW'
    identity_id  INTEGER REFERENCES identities(id),
    detail       TEXT,
    control_refs TEXT,
    detected_at  TEXT DEFAULT (datetime('now'))
);
