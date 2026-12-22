-- Of all recalled vehicle-component pairs, how many had 3+ complaints in the 180 days before?
WITH pairs AS (
  SELECT make, model, model_year, component, min(reported_on) AS reported_on
  FROM recalls WHERE reported_on >= DATE '2016-01-01' GROUP BY ALL
),
prior AS (
  SELECT p.*, count(DISTINCT c.odino) AS n
  FROM pairs p LEFT JOIN complaints c
    ON (c.make, c.model, c.model_year, c.component) = (p.make, p.model, p.model_year, p.component)
   AND c.known_on < p.reported_on
   AND c.known_on >= p.reported_on - INTERVAL 180 DAY
  GROUP BY ALL
)
SELECT count(*) AS recalled_pairs,
       count(*) FILTER (WHERE n >= 3) AS visible_pairs,
       round(100.0 * visible_pairs / recalled_pairs, 1) AS ceiling_pct
FROM prior;
