-- Sentinia encrypted store schema (SQLite + SQLCipher).
-- Source of truth: docs/storage/03-schema.md. All of it is sensitive — there is no
-- "low sensitivity" table. Columns marked ENCRYPTED hold the user's real secrets.
-- Rows in `disclosures` are inserted ONLY after successful egress (invariant #2).

-- entity_map — the vault (P3)
CREATE TABLE IF NOT EXISTS entity_map (
  entity_id     TEXT PRIMARY KEY,       -- sha256(normalized_value || label)
  label         TEXT NOT NULL,          -- gliner label
  real_value    TEXT NOT NULL,          -- ENCRYPTED COLUMN
  decoy_value   TEXT NOT NULL,
  constraints   TEXT,                   -- JSON: {magnitude_bucket, jurisdiction_class, ...}
  created_at    INTEGER,
  last_used_at  INTEGER
);

-- surface_forms — morphological variants for re-hydration (P3/P6)
CREATE TABLE IF NOT EXISTS surface_forms (
  entity_id  TEXT NOT NULL,
  form       TEXT NOT NULL,             -- real surface form  ("Pune's")
  decoy_form TEXT NOT NULL,             -- decoy surface form ("Nagpur's")
  PRIMARY KEY (entity_id, form)
);

-- disclosures — the ledger (P5)
CREATE TABLE IF NOT EXISTS disclosures (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  provider    TEXT NOT NULL,
  session_id  TEXT NOT NULL,
  turn        INTEGER,
  ts          INTEGER,
  attribute   TEXT,                     -- 'location', 'employer_sector', ...
  granularity TEXT,                     -- node in the hierarchy, e.g. 'metro'
  bits        REAL,                     -- surprisal at that granularity
  source      TEXT                      -- 'raw-lane' | 'decoy-residual' | 'sweep-estimate'
);
CREATE INDEX IF NOT EXISTS idx_disclosures_provider ON disclosures (provider);

-- sessions — P1
CREATE TABLE IF NOT EXISTS sessions (
  session_id   TEXT PRIMARY KEY,
  provider     TEXT,
  history      TEXT,                    -- ENCRYPTED COLUMN (JSON)
  turn_count   INTEGER,
  created_at   INTEGER,
  last_seen_at INTEGER
);
