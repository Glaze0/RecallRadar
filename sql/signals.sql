-- One row per vehicle-component per month-end, using only facts known that day.
-- known_on = the later of LDATE and DATEA.
WITH counts AS (
  SELECT s.snap_date, c.make, c.model, c.model_year, c.component,
    count(DISTINCT c.odino) FILTER (WHERE c.known_on >  s.snap_date - INTERVAL 90 DAY) AS n_90d,
    count(DISTINCT c.odino) FILTER (WHERE c.known_on <= s.snap_date - INTERVAL 90 DAY) AS n_prev_90d,
    count(DISTINCT c.odino) AS n_180d,
    count(DISTINCT c.odino) FILTER (WHERE c.crash OR c.fire) AS n_severe
  FROM snapshots s
  JOIN complaints c
    ON c.known_on <= s.snap_date
   AND c.known_on >  s.snap_date - INTERVAL 180 DAY
  GROUP BY ALL
),
shares AS (
  SELECT *,
    n_180d / sum(n_180d) OVER (PARTITION BY snap_date, make, model, model_year) AS share_in_vehicle,
    sum(n_180d) OVER (PARTITION BY snap_date, component)
      / sum(n_180d) OVER (PARTITION BY snap_date) AS share_in_market
  FROM counts
)
SELECT h.*,
  share_in_vehicle / share_in_market AS reporting_ratio,
  EXISTS (SELECT 1 FROM recalls r
          WHERE (r.make, r.model, r.model_year, r.component) = (h.make, h.model, h.model_year, h.component)
            AND r.reported_on >  h.snap_date
            AND r.reported_on <= h.snap_date + INTERVAL 180 DAY) AS recalled_in_180d
FROM shares h
WHERE n_180d >= 3
  AND NOT EXISTS (SELECT 1 FROM recalls r   -- already recalled: nothing left to predict
          WHERE (r.make, r.model, r.model_year, r.component) = (h.make, h.model, h.model_year, h.component)
            AND r.reported_on <= h.snap_date);