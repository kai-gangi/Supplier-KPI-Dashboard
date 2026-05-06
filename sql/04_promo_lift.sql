-- 04_promo_lift.sql
-- Promotion lift per SKU: avg units sold on promo vs non-promo

SELECT "Product ID",
       AVG(CASE WHEN "Holiday/Promotion" = 1 THEN "Units Sold" END) AS promo_sales,
       AVG(CASE WHEN "Holiday/Promotion" = 0 THEN "Units Sold" END) AS normal_sales,
       CASE WHEN AVG(CASE WHEN "Holiday/Promotion" = 0 THEN "Units Sold" END) > 0
            THEN (AVG(CASE WHEN "Holiday/Promotion" = 1 THEN "Units Sold" END) / AVG(CASE WHEN "Holiday/Promotion" = 0 THEN "Units Sold" END) - 1)
            ELSE NULL END AS lift_pct
FROM retail_store_inventory
GROUP BY "Product ID"
ORDER BY lift_pct DESC;
