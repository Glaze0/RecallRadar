use recallradar;

# Question 5. For each make, which model has the most complaints?
WITH per_model AS (
    SELECT make, model, COUNT(DISTINCT odino) AS complaints
    FROM complaints
    GROUP BY make, model
),
ranked AS (
    SELECT make, model, complaints,
           ROW_NUMBER() OVER (PARTITION BY make ORDER BY complaints DESC) AS place,
           SUM(complaints) OVER (PARTITION BY make) AS make_total
    FROM per_model
)
SELECT make, model, complaints, ROUND(100 * complaints / make_total, 1) AS pct_of_make
FROM ranked
WHERE place = 1 AND make_total >= 1000
ORDER BY complaints DESC;