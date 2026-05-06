-- 03_volatility.sql
-- Demand volatility per SKU = stddev(units_sold) / mean(units_sold)
-- Uses a two-step approach to compute per-Product volatility

WITH mu AS (
  SELECT "Product ID", AVG("Units Sold") AS mu
  FROM retail_store_inventory
  GROUP BY "Product ID"
)

SELECT m."Product ID",
       m.mu,
       CASE WHEN m.mu > 0 THEN (
         (SELECT SQRT(AVG((t."Units Sold" - m.mu)*(t."Units Sold" - m.mu))) FROM retail_store_inventory t WHERE t."Product ID" = m."Product ID") / m.mu
       ) ELSE NULL END AS volatility
FROM mu m
ORDER BY volatility DESC;
