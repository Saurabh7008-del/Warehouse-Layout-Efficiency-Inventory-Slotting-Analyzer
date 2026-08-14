-- =============================================================
-- load_data.sql
-- Loads the generated CSVs into MySQL using LOAD DATA LOCAL INFILE.
-- Run schema.sql FIRST, then run generate_data.py to produce the CSVs,
-- then run this script.
--
-- NOTE: Update the file paths below to the absolute path of your local
-- data/raw/ folder before running. Load order respects foreign keys:
-- dimensions first, then facts.
--
-- If your MySQL client blocks LOCAL INFILE, either:
--   1) start the client with --local-infile=1, or
--   2) set GLOBAL local_infile = 1; (as a user with sufficient privileges)
-- =============================================================

USE warehouse_analytics;

SET GLOBAL local_infile = 1;

-- -------------------- Dimensions --------------------

LOAD DATA LOCAL INFILE 'data/raw/dim_warehouse.csv'
INTO TABLE dim_warehouse
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'data/raw/dim_product.csv'
INTO TABLE dim_product
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'data/raw/dim_location.csv'
INTO TABLE dim_location
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'data/raw/dim_picker.csv'
INTO TABLE dim_picker
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'data/raw/dim_date.csv'
INTO TABLE dim_date
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

-- -------------------- Facts --------------------

LOAD DATA LOCAL INFILE 'data/raw/fact_inventory.csv'
INTO TABLE fact_inventory
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'data/raw/fact_orders.csv'
INTO TABLE fact_orders
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'data/raw/fact_order_items.csv'
INTO TABLE fact_order_items
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'data/raw/fact_picking_activity.csv'
INTO TABLE fact_picking_activity
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

-- -------------------- Row count sanity check --------------------

SELECT 'dim_product' AS table_name, COUNT(*) AS row_count FROM dim_product
UNION ALL SELECT 'dim_warehouse', COUNT(*) FROM dim_warehouse
UNION ALL SELECT 'dim_location', COUNT(*) FROM dim_location
UNION ALL SELECT 'dim_picker', COUNT(*) FROM dim_picker
UNION ALL SELECT 'dim_date', COUNT(*) FROM dim_date
UNION ALL SELECT 'fact_inventory', COUNT(*) FROM fact_inventory
UNION ALL SELECT 'fact_orders', COUNT(*) FROM fact_orders
UNION ALL SELECT 'fact_order_items', COUNT(*) FROM fact_order_items
UNION ALL SELECT 'fact_picking_activity', COUNT(*) FROM fact_picking_activity;
