use recallradar;

# Question 4. How late do complaints appear in the public file?
WITH delays AS (
    SELECT
        DATEDIFF(added_on, received_on) AS days_late,
        COUNT(*) AS n
    FROM complaints
    WHERE added_on IS NOT NULL
      AND received_on IS NOT NULL
      AND added_on > received_on
    GROUP BY days_late
),
running AS (
    SELECT
        days_late,
        SUM(n) OVER (ORDER BY days_late) /
        SUM(n) OVER () AS share_so_far
    FROM delays
)
SELECT
    MIN(CASE WHEN share_so_far >= 0.50
        THEN days_late END) AS median_days,
    MIN(CASE WHEN share_so_far >= 0.90
        THEN days_late END) AS p90_days,
    MIN(CASE WHEN share_so_far >= 0.99
        THEN days_late END) AS p99_days
FROM running;