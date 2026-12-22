use recallradar;

# Question 1. How many complaints arrive each month?
SELECT DATE_FORMAT(received_on, '%Y-%m') AS month,
       COUNT(DISTINCT odino) AS complaints
FROM complaints
GROUP BY month
ORDER BY month;