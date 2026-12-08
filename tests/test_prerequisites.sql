DROP TABLE IF EXISTS test_courses;
DROP TABLE IF EXISTS test_enrolments;

CREATE TEMP TABLE test_courses (
    course_id INTEGER PRIMARY KEY,
    prerequisites TEXT NOT NULL
);

CREATE TEMP TABLE test_enrolments (
    enrollment_id INTEGER PRIMARY KEY,
    participant_id TEXT NOT NULL,
    participant_name TEXT NOT NULL,
    course_id INTEGER NOT NULL,
    course_date TEXT NOT NULL
);

INSERT INTO test_courses (
    course_id,
    prerequisites
)
VALUES
    (1, '[]'),
    (2, '[1]');

INSERT INTO test_enrolments (
    enrollment_id,
    participant_id,
    participant_name,
    course_id,
    course_date
)
VALUES
    (1, 'P001', 'Alice Tan', 2, '2024-01-15'),
    (2, 'P002', 'Bob Lee', 1, '2024-01-01'),
    (3, 'P002', 'Bob Lee', 2, '2024-02-01');

WITH required_prerequisites AS (
    SELECT
        e.enrollment_id,
        e.participant_id,
        e.participant_name,
        e.course_id,
        e.course_date,
        CAST(json_each.value AS INTEGER)
            AS prerequisite_course_id
    FROM test_enrolments AS e
    INNER JOIN test_courses AS c
        ON c.course_id = e.course_id
    CROSS JOIN json_each(c.prerequisites)
),

missing_prerequisites AS (
    SELECT
        rp.enrollment_id,
        rp.participant_id,
        rp.prerequisite_course_id
    FROM required_prerequisites AS rp
    WHERE NOT EXISTS (
        SELECT 1
        FROM test_enrolments AS previous_enrolment
        WHERE previous_enrolment.participant_id =
              rp.participant_id
          AND previous_enrolment.course_id =
              rp.prerequisite_course_id
          AND previous_enrolment.course_date <
              rp.course_date
    )
)

SELECT
    CASE
        WHEN COUNT(*) = 1
         AND MAX(enrollment_id) = 1
         AND MAX(participant_id) = 'P001'
         AND MAX(prerequisite_course_id) = 1
        THEN 'PASS'
        ELSE 'FAIL'
    END AS test_result
FROM missing_prerequisites;