use recallradar;

# Question 2. Which component is growing fastest?
SET @today = (SELECT MAX(known_on) FROM complaints);

SELECT component_raw,
       COUNT(DISTINCT CASE WHEN known_on >  @today - INTERVAL 90 DAY THEN odino END) AS last_90_days,
       COUNT(DISTINCT CASE WHEN known_on <= @today - INTERVAL 90 DAY THEN odino END) AS previous_90_days,
       ROUND(COUNT(DISTINCT CASE WHEN known_on >  @today - INTERVAL 90 DAY THEN odino END)
           / COUNT(DISTINCT CASE WHEN known_on <= @today - INTERVAL 90 DAY THEN odino END), 2) AS growth
FROM complaints
WHERE known_on > @today - INTERVAL 180 DAY
GROUP BY component_raw
HAVING previous_90_days >= 50
ORDER BY growth DESC
LIMIT 10;