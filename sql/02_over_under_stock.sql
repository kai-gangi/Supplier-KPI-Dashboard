-- 02_over_under_stock.sql
-- Classify latest SKU status: OVERSTOCK / UNDERSTOCK / BALANCED

WITH latest AS (
  SELECT "Store ID", "Product ID", MAX(Date) AS latest_date
  FROM retail_store_inventory
  GROUP BY "Store ID", "Product ID"
),
latest_rows AS (
  SELECT r.*
  FROM retail_store_inventory r
  JOIN latest l ON r."Store ID" = l."Store ID" AND r."Product ID" = l."Product ID" AND r.Date = l.latest_date
)

SELECT lr."Store ID",
       lr."Product ID",
       lr.Date AS as_of_date,
       lr."Inventory Level" AS inventory_level,
       lr."Demand Forecast" AS demand_forecast,
       CASE
         WHEN lr."Inventory Level" > lr."Demand Forecast" * 1.5 THEN 'OVERSTOCK'
         WHEN lr."Inventory Level" < lr."Demand Forecast" * 0.5 THEN 'UNDERSTOCK'
         ELSE 'BALANCED'
       END AS status
FROM latest_rows lr
ORDER BY status, inventory_level DESC;
