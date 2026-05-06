-- 05_weather_sensitivity.sql
-- Average units sold by weather condition per SKU and a simple sensitivity ranking

-- Per-SKU per-weather averages
SELECT "Product ID",
       "Weather Condition",
       AVG("Units Sold") AS avg_units_sold
FROM retail_store_inventory
GROUP BY "Product ID", "Weather Condition"
ORDER BY "Product ID", avg_units_sold DESC;

-- Weather sensitivity summary: max vs min avg by weather per SKU
WITH weather_avg AS (
  SELECT "Product ID", "Weather Condition", AVG("Units Sold") AS avg_units_sold
  FROM retail_store_inventory
  GROUP BY "Product ID", "Weather Condition"
),
stats AS (
  SELECT "Product ID",
         MAX(avg_units_sold) AS max_avg,
         MIN(avg_units_sold) AS min_avg
  FROM weather_avg
  GROUP BY "Product ID"
)
SELECT s."Product ID", s.max_avg, s.min_avg,
       CASE WHEN s.min_avg IS NOT NULL AND s.min_avg > 0 THEN (s.max_avg / s.min_avg - 1) ELSE NULL END AS max_vs_min_pct
FROM stats s
ORDER BY max_vs_min_pct DESC;
