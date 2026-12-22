use recallradar;

# Question 3. How many incidents appear under more than one component?
SELECT parts_named, COUNT(*) AS incidents
FROM (
    SELECT odino, COUNT(DISTINCT component_raw) AS parts_named
    FROM complaints
    GROUP BY odino
) AS per_incident
GROUP BY parts_named
ORDER BY parts_named;

SELECT COUNT(*) AS total_rows,
       COUNT(DISTINCT odino) AS real_incidents,
       ROUND(100 * (COUNT(*) / COUNT(DISTINCT odino) - 1), 1) AS overcount_pct
FROM complaints;