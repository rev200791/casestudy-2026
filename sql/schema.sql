PRAGMA foreign_keys = ON;

-- ============================================================================
-- Bronze layer
-- ============================================================================
CREATE TABLE IF NOT EXISTS bronze_enrolments (
    ingestion_id INTEGER PRIMARY KEY AUTOINCREMENT,
    raw_row TEXT NOT NULL,
    source_file TEXT NOT NULL,
    loaded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- Silver layer
-- ============================================================================
CREATE TABLE IF NOT EXISTS courses (
    course_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    prerequisites TEXT NOT NULL DEFAULT '[]',
    CHECK (json_valid(prerequisites)),
    CHECK (json_type(prerequisites) = 'array')
);

CREATE TABLE IF NOT EXISTS enrolments (
    enrollment_id INTEGER PRIMARY KEY,
    participant_id TEXT NOT NULL,
    participant_name TEXT NOT NULL,
    course_id INTEGER NOT NULL,
    course_date TEXT NOT NULL,
    amount REAL NOT NULL,
    subsidy REAL NOT NULL,
    credits_used REAL NOT NULL,
    source_file TEXT,
    loaded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (course_id)
        REFERENCES courses(course_id),

    CHECK (amount >= 0),
    CHECK (subsidy >= 0),
    CHECK (credits_used >= 0),
    CHECK (subsidy <= amount),
    CHECK (ROUND(credits_used, 2) = ROUND(amount - subsidy, 2))
);

CREATE TABLE IF NOT EXISTS rejected_enrolments (
    rejection_id INTEGER PRIMARY KEY AUTOINCREMENT,
    raw_row TEXT NOT NULL,
    rejection_reason TEXT NOT NULL,
    source_file TEXT NOT NULL,
    rejected_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- Normalised prerequisite relationship
-- ============================================================================
CREATE TABLE IF NOT EXISTS course_prerequisites (
    course_id INTEGER NOT NULL,
    prerequisite_course_id INTEGER NOT NULL,

    PRIMARY KEY (
        course_id,
        prerequisite_course_id
    ),

    FOREIGN KEY (course_id)
        REFERENCES courses(course_id),

    FOREIGN KEY (prerequisite_course_id)
        REFERENCES courses(course_id),

    CHECK (course_id <> prerequisite_course_id)
);

-- ============================================================================
-- Gold layer
-- ============================================================================
CREATE TABLE IF NOT EXISTS gold_participant_course_summary (
    participant_id TEXT PRIMARY KEY,
    participant_name TEXT NOT NULL,
    enrolment_count INTEGER NOT NULL,
    total_course_amount REAL NOT NULL,
    total_subsidy REAL NOT NULL,
    total_credits_used REAL NOT NULL,
    first_course_date TEXT NOT NULL,
    latest_course_date TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS gold_course_summary (
    course_id INTEGER PRIMARY KEY,
    enrolment_count INTEGER NOT NULL,
    unique_participant_count INTEGER NOT NULL,
    total_amount REAL NOT NULL,
    total_subsidy REAL NOT NULL,
    total_credits_used REAL NOT NULL,
    first_enrolment_date TEXT NOT NULL,
    latest_enrolment_date TEXT NOT NULL
);

-- ============================================================================
-- Indexes
-- ============================================================================
CREATE INDEX IF NOT EXISTS idx_bronze_source_file
    ON bronze_enrolments(source_file);

CREATE INDEX IF NOT EXISTS idx_enrolments_participant
    ON enrolments(participant_id);

CREATE INDEX IF NOT EXISTS idx_enrolments_participant_date
    ON enrolments(participant_id, course_date);

CREATE INDEX IF NOT EXISTS idx_enrolments_course
    ON enrolments(course_id);

CREATE INDEX IF NOT EXISTS idx_enrolments_course_date
    ON enrolments(course_id, course_date);

CREATE INDEX IF NOT EXISTS idx_course_prerequisites_prerequisite
    ON course_prerequisites(prerequisite_course_id);