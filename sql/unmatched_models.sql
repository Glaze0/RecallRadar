-- Recalled vehicles whose make + model never appear in the complaints table.
SELECT r.make, r.model, count(DISTINCT r.campaign) AS recalls
FROM recalls r
WHERE NOT EXISTS (SELECT 1 FROM complaints c WHERE c.make = r.make AND c.model = r.model)
GROUP BY ALL
ORDER BY recalls DESC
LIMIT 20;
