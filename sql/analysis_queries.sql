-- =============================================================
-- analysis_queries.sql
-- Warehouse Layout Efficiency & Inventory Slotting Analyzer
-- 20 business-focused SQL queries: joins, aggregations, subqueries,
-- CTEs, window functions, and date analysis.
-- No stored procedures / triggers / transactions / indexes / views.
-- =============================================================

USE warehouse_analytics;

-- 1. Basic filtering: all high-priority orders that are still pending
SELECT order_id, order_date, warehouse_id, priority, order_status
FROM fact_orders
WHERE priority = 'High' AND order_status = 'Pending'
ORDER BY order_date DESC;

-- 2. Average picking time and travel distance by zone (JOIN + GROUP BY)
SELECT l.zone,
       ROUND(AVG(p.picking_time_minutes), 2) AS avg_picking_time,
       ROUND(AVG(p.travel_distance_meters), 2) AS avg_travel_distance,
       COUNT(*) AS total_picks
FROM fact_picking_activity p
JOIN dim_location l ON p.location_id = l.location_id
GROUP BY l.zone
ORDER BY avg_travel_distance DESC;

-- 3. Zones with above-average travel distance (GROUP BY + HAVING)
SELECT l.zone, ROUND(AVG(p.travel_distance_meters), 2) AS avg_travel_distance
FROM fact_picking_activity p
JOIN dim_location l ON p.location_id = l.location_id
GROUP BY l.zone
HAVING AVG(p.travel_distance_meters) > (
    SELECT AVG(travel_distance_meters) FROM fact_picking_activity
)
ORDER BY avg_travel_distance DESC;

-- 4. Product ABC classification distribution (GROUP BY + CASE)
SELECT abc_class,
       COUNT(*) AS product_count,
       CASE
           WHEN abc_class = 'A' THEN 'High priority - keep close to dispatch'
           WHEN abc_class = 'B' THEN 'Medium priority - moderate zones'
           ELSE 'Low priority - can be stored farther away'
       END AS handling_guidance
FROM dim_product
GROUP BY abc_class
ORDER BY abc_class;

-- 5. Top 10 products by demand frequency (simple ORDER BY + LIMIT)
SELECT product_id, product_name, category, demand_frequency, abc_class, velocity_class
FROM dim_product
ORDER BY demand_frequency DESC
LIMIT 10;

-- 6. High-demand (A-class / Fast) products stored in distant zones (multi-table JOIN)
SELECT DISTINCT p.product_id, p.product_name, p.abc_class, p.velocity_class,
       l.zone, l.distance_from_dispatch
FROM fact_picking_activity pa
JOIN dim_product p ON pa.product_id = p.product_id
JOIN dim_location l ON pa.location_id = l.location_id
WHERE (p.abc_class = 'A' OR p.velocity_class = 'Fast')
  AND l.zone IN ('C', 'D')
ORDER BY l.distance_from_dispatch DESC;

-- 7. Average order cycle time by warehouse and priority (multi-table JOIN + GROUP BY)
SELECT w.warehouse_name, o.priority,
       ROUND(AVG(o.order_cycle_time), 2) AS avg_cycle_time,
       COUNT(*) AS total_orders
FROM fact_orders o
JOIN dim_warehouse w ON o.warehouse_id = w.warehouse_id
GROUP BY w.warehouse_name, o.priority
ORDER BY w.warehouse_name, avg_cycle_time DESC;

-- 8. Picker performance ranked by average picking time (window function)
SELECT picker_id, picker_name, experience_level, avg_picking_time,
       RANK() OVER (ORDER BY avg_picking_time ASC) AS performance_rank
FROM (
    SELECT dp.picker_id, dp.picker_name, dp.experience_level,
           ROUND(AVG(pa.picking_time_minutes), 2) AS avg_picking_time
    FROM fact_picking_activity pa
    JOIN dim_picker dp ON pa.picker_id = dp.picker_id
    GROUP BY dp.picker_id, dp.picker_name, dp.experience_level
) picker_avg
ORDER BY performance_rank
LIMIT 20;

-- 9. Monthly order volume trend (date analysis)
SELECT d.year, d.month, d.month_name,
       COUNT(o.order_id) AS total_orders,
       ROUND(AVG(o.order_cycle_time), 2) AS avg_cycle_time
FROM fact_orders o
JOIN dim_date d ON o.order_date = d.date
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;

-- 10. Inventory value by category (JOIN + aggregation)
SELECT p.category, ROUND(SUM(i.inventory_value), 2) AS total_inventory_value,
       ROUND(AVG(i.stock_quantity), 1) AS avg_stock_quantity
FROM fact_inventory i
JOIN dim_product p ON i.product_id = p.product_id
GROUP BY p.category
ORDER BY total_inventory_value DESC;

-- 11. Space utilization by location (subquery + JOIN)
SELECT l.location_id, l.zone, l.capacity,
       COALESCE(inv.total_stock, 0) AS total_stock,
       ROUND(COALESCE(inv.total_stock, 0) / l.capacity * 100, 1) AS utilization_pct
FROM dim_location l
LEFT JOIN (
    SELECT location_id, SUM(stock_quantity) AS total_stock
    FROM fact_inventory
    GROUP BY location_id
) inv ON l.location_id = inv.location_id
ORDER BY utilization_pct DESC
LIMIT 20;

-- 12. Locations with zero inventory (empty slots) using NOT IN subquery
SELECT location_id, warehouse_id, zone, capacity
FROM dim_location
WHERE location_id NOT IN (
    SELECT DISTINCT location_id FROM fact_inventory WHERE stock_quantity > 0
);

-- 13. Slow-moving products occupying prime (Zone A) locations (CTE)
WITH prime_locations AS (
    SELECT location_id FROM dim_location WHERE zone = 'A'
)
SELECT DISTINCT p.product_id, p.product_name, p.velocity_class, p.abc_class
FROM fact_order_items oi
JOIN dim_product p ON oi.product_id = p.product_id
JOIN prime_locations pl ON oi.location_id = pl.location_id
WHERE p.velocity_class = 'Slow'
ORDER BY p.product_id;

-- 14. Pick accuracy by picker experience level (JOIN + GROUP BY)
SELECT dp.experience_level,
       ROUND(AVG(pa.pick_accuracy), 2) AS avg_accuracy,
       ROUND(AVG(pa.picking_time_minutes), 2) AS avg_picking_time,
       COUNT(*) AS total_picks
FROM fact_picking_activity pa
JOIN dim_picker dp ON pa.picker_id = dp.picker_id
GROUP BY dp.experience_level
ORDER BY avg_accuracy DESC;

-- 15. Running total of orders per month (window function)
SELECT year, month, monthly_orders,
       SUM(monthly_orders) OVER (ORDER BY year, month) AS running_total_orders
FROM (
    SELECT d.year, d.month, COUNT(o.order_id) AS monthly_orders
    FROM fact_orders o
    JOIN dim_date d ON o.order_date = d.date
    GROUP BY d.year, d.month
) monthly
ORDER BY year, month;

-- 16. Products with the highest estimated picking inefficiency (CTE + aggregation)
WITH product_travel AS (
    SELECT pa.product_id, AVG(pa.travel_distance_meters) AS avg_travel
    FROM fact_picking_activity pa
    GROUP BY pa.product_id
)
SELECT p.product_id, p.product_name, p.abc_class, p.velocity_class,
       ROUND(pt.avg_travel, 1) AS avg_travel_distance
FROM product_travel pt
JOIN dim_product p ON pt.product_id = p.product_id
ORDER BY pt.avg_travel DESC
LIMIT 15;

-- 17. Warehouse-level KPI summary (multi-table JOIN + multiple aggregations)
SELECT w.warehouse_name, w.city,
       COUNT(DISTINCT o.order_id) AS total_orders,
       ROUND(AVG(o.order_cycle_time), 2) AS avg_cycle_time,
       ROUND(AVG(pa.picking_time_minutes), 2) AS avg_picking_time,
       ROUND(AVG(pa.pick_accuracy), 2) AS avg_pick_accuracy
FROM dim_warehouse w
LEFT JOIN fact_orders o ON w.warehouse_id = o.warehouse_id
LEFT JOIN fact_picking_activity pa ON o.order_id = pa.order_id
GROUP BY w.warehouse_name, w.city
ORDER BY total_orders DESC;

-- 18. Day-of-week picking performance (date analysis)
SELECT d.day_name,
       ROUND(AVG(pa.picking_time_minutes), 2) AS avg_picking_time,
       COUNT(*) AS total_picks
FROM fact_picking_activity pa
JOIN fact_orders o ON pa.order_id = o.order_id
JOIN dim_date d ON o.order_date = d.date
GROUP BY d.day_name
ORDER BY FIELD(d.day_name, 'Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday');

-- 19. Top 3 highest-demand products within each category (window function - PARTITION BY)
SELECT product_id, product_name, category, demand_frequency, rank_in_category
FROM (
    SELECT product_id, product_name, category, demand_frequency,
           RANK() OVER (PARTITION BY category ORDER BY demand_frequency DESC) AS rank_in_category
    FROM dim_product
) ranked
WHERE rank_in_category <= 3
ORDER BY category, rank_in_category;

-- 20. Overall business summary: single-row KPI snapshot (multiple subqueries)
SELECT
    (SELECT COUNT(*) FROM fact_orders) AS total_orders,
    (SELECT COUNT(*) FROM dim_product) AS total_products,
    (SELECT ROUND(SUM(inventory_value), 2) FROM fact_inventory) AS total_inventory_value,
    (SELECT ROUND(AVG(picking_time_minutes), 2) FROM fact_picking_activity) AS avg_picking_time,
    (SELECT ROUND(AVG(travel_distance_meters), 2) FROM fact_picking_activity) AS avg_travel_distance,
    (SELECT ROUND(AVG(pick_accuracy), 2) FROM fact_picking_activity) AS avg_pick_accuracy;
