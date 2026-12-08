WITH required_prerequisites AS (
    SELECT
        e.enrollment_id,
        e.participant_id,
        e.participant_name,
        e.course_id,
        e.course_date,
        CAST(json_each.value AS INTEGER)
            AS prerequisite_course_id
    FROM enrolments AS e
    INNER JOIN courses AS c
        ON c.course_id = e.course_id
    CROSS JOIN json_each(c.prerequisites)
),

missing_prerequisites AS (
    SELECT
        rp.enrollment_id,
        rp.participant_id,
        rp.participant_name,
        rp.course_id,
        rp.course_date,
        rp.prerequisite_course_id
    FROM required_prerequisites AS rp
    WHERE NOT EXISTS (
        SELECT 1
        FROM enrolments AS previous_enrolment
        WHERE previous_enrolment.participant_id =
              rp.participant_id
          AND previous_enrolment.course_id =
              rp.prerequisite_course_id
          AND previous_enrolment.course_date <
              rp.course_date
    )
)

SELECT
    enrollment_id,
    participant_id,
    participant_name,
    course_id,
    course_date,
    COUNT(*) AS missing_prerequisite_count,
    json_group_array(prerequisite_course_id)
        AS missing_prerequisite_course_ids
FROM missing_prerequisites
GROUP BY
    enrollment_id,
    participant_id,
    participant_name,
    course_id,
    course_date
ORDER BY
    course_date,
    participant_id,
    course_id;