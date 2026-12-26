use recallradar;

select * from recalls limit 10;

# Question 1. How many recalls were there each year?
WITH per_campaign AS (
    SELECT campaign, MIN(reported_on) AS reported_on, MAX(vehicles) AS vehicles
    FROM recalls
    GROUP BY campaign
)
SELECT YEAR(reported_on) AS year, COUNT(*) AS campaigns, SUM(vehicles) AS vehicles_affected
FROM per_campaign
GROUP BY year
ORDER BY year;

# Question 2. How many rows does one campaign have?
SELECT CASE WHEN rows_in_campaign = 1 THEN '1'
            WHEN rows_in_campaign <= 5 THEN '2 to 5'
            WHEN rows_in_campaign <= 20 THEN '6 to 20'
            ELSE 'more than 20' END AS rows_per_campaign,
       COUNT(*) AS campaigns
FROM (SELECT campaign, COUNT(*) AS rows_in_campaign FROM recalls GROUP BY campaign) AS per_campaign
GROUP BY rows_per_campaign
ORDER BY MIN(rows_in_campaign);

SELECT campaign, COUNT(*) AS rows_in_campaign,
       COUNT(DISTINCT make, model) AS models,
       MIN(model_year) AS first_year, MAX(model_year) AS last_year
FROM recalls
GROUP BY campaign
ORDER BY rows_in_campaign DESC
LIMIT 10;


# Question 3. Who started each recall?
SELECT influenced_by, COUNT(DISTINCT campaign) AS campaigns
FROM recalls
GROUP BY influenced_by
ORDER BY campaigns DESC;


# Question 4. Do the dates make sense?
WITH per_campaign AS (
    SELECT campaign, MIN(reported_on) AS reported_on
    FROM recalls
    GROUP BY campaign
)
SELECT COUNT(*) AS campaigns,
       SUM(reported_on IS NULL) AS missing_date,
       SUM(LEFT(campaign, 2) <> RIGHT(YEAR(reported_on), 2)) AS year_differs
FROM per_campaign;

-- 
SELECT campaign, MIN(reported_on) AS reported_on
FROM recalls
GROUP BY campaign
HAVING LEFT(campaign, 2) <> RIGHT(YEAR(MIN(reported_on)), 2)
ORDER BY reported_on
LIMIT 20;


# Question 5. How many campaigns name more than one part?
SELECT parts_named, COUNT(*) AS campaigns
FROM (
    SELECT campaign, COUNT(DISTINCT SUBSTRING_INDEX(component_raw, ':', 1)) AS parts_named
    FROM recalls
    GROUP BY campaign
) AS per_campaign
GROUP BY parts_named
ORDER BY parts_named;

# Question 6. Do small recalls ever get complaints first?
DROP TABLE IF EXISTS component_map;

CREATE TABLE component_map (
  component_raw VARCHAR(256),
  n_complaints  INT,
  n_recalls     INT,
  component     VARCHAR(64)
);

LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/component_map.csv'
INTO TABLE component_map
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(@raw, n_complaints, n_recalls, @group)
SET component_raw = TRIM(@raw),
    component     = NULLIF(TRIM(TRAILING '\r' FROM TRIM(@group)), '');

SELECT * FROM component_map;

--
WITH pairs AS (
    SELECT r.make, r.model, r.model_year, m.component,
           MIN(r.reported_on) AS reported_on, MAX(r.vehicles) AS vehicles
    FROM recalls r
    JOIN component_map m ON m.component_raw = SUBSTRING_INDEX(r.component_raw, ':', 1)
    WHERE m.component IS NOT NULL
    GROUP BY r.make, r.model, r.model_year, m.component
    HAVING MIN(r.reported_on) >= '2016-01-01' AND MIN(r.reported_on) < '2024-01-01'
),
seen AS (
    SELECT p.vehicles,
           (SELECT COUNT(DISTINCT c.odino)
            FROM complaints c
            JOIN component_map m ON m.component_raw = SUBSTRING_INDEX(c.component_raw, ':', 1)
            WHERE c.make = p.make AND c.model = p.model AND c.model_year = p.model_year
              AND m.component = p.component
              AND c.known_on <  p.reported_on
              AND c.known_on >= p.reported_on - INTERVAL 180 DAY) AS complaints_before
    FROM pairs p
)
SELECT CASE WHEN vehicles < 1000 THEN 'under 1,000'
            WHEN vehicles < 10000 THEN '1,000 to 9,999'
            WHEN vehicles < 100000 THEN '10,000 to 99,999'
            ELSE '100,000 or more' END AS recall_size,
       COUNT(*) AS recalled_pairs,
       ROUND(100 * AVG(complaints_before >= 3), 1) AS pct_with_3_complaints_before
FROM seen
GROUP BY recall_size
ORDER BY MIN(vehicles);