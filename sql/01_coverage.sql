-- 01_coverage.sql
-- SKU-level coverage (days of demand inventory can support)
-- Assumes table name: retail_store_inventory

WITH latest AS (
  SELECT "Store ID", "Product ID", MAX(Date) AS latest_date
  FROM retail_store_inventory
  GROUP BY "Store ID", "Product ID"
),
latest_rows AS (
  SELECT r.*
  FROM retail_store_inventory r
  JOIN latest l ON r."Store ID" = l."Store ID" AND r."Product ID" = l."Product ID" AND r.Date = l.latest_date
),
avg_30 AS (
  SELECT l."Store ID", l."Product ID", AVG(r."Units Sold") AS avg_30d
  FROM retail_store_inventory r
  JOIN latest l ON r."Store ID" = l."Store ID" AND r."Product ID" = l."Product ID"
  WHERE r.Date BETWEEN date(l.latest_date, '-29 days') AND l.latest_date
  GROUP BY l."Store ID", l."Product ID"
)

SELECT lr."Store ID",
       lr."Product ID",
       lr.Date AS as_of_date,
       lr."Inventory Level" AS inventory_level,
       COALESCE(a.avg_30d, 0) AS avg_30d_units_sold,
       CASE WHEN a.avg_30d > 0 THEN lr."Inventory Level" / a.avg_30d ELSE NULL END AS coverage_days
FROM latest_rows lr
LEFT JOIN avg_30 a
  ON a."Store ID" = lr."Store ID" AND a."Product ID" = lr."Product ID"
ORDER BY coverage_days DESC;
