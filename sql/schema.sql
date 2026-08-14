-- =============================================================
-- schema.sql
-- Warehouse Layout Efficiency & Inventory Slotting Analyzer
-- MySQL schema: dimension tables + fact tables with PK/FK constraints
-- =============================================================

CREATE DATABASE IF NOT EXISTS warehouse_analytics;
USE warehouse_analytics;

-- Drop in dependency-safe order (facts before dims) for clean re-runs
DROP TABLE IF EXISTS fact_picking_activity;
DROP TABLE IF EXISTS fact_order_items;
DROP TABLE IF EXISTS fact_orders;
DROP TABLE IF EXISTS fact_inventory;
DROP TABLE IF EXISTS dim_location;
DROP TABLE IF EXISTS dim_product;
DROP TABLE IF EXISTS dim_warehouse;
DROP TABLE IF EXISTS dim_picker;
DROP TABLE IF EXISTS dim_date;

-- -------------------------------------------------------------
-- DIMENSION TABLES
-- -------------------------------------------------------------

CREATE TABLE dim_product (
    product_id       INT PRIMARY KEY,
    product_name      VARCHAR(100) NOT NULL,
    category          VARCHAR(50)  NOT NULL,
    sub_category      VARCHAR(50)  NOT NULL,
    unit_cost         DECIMAL(10,2) NOT NULL,
    unit_weight       DECIMAL(10,2) NOT NULL,
    demand_frequency  INT NOT NULL,
    abc_class         CHAR(1) NOT NULL,
    velocity_class    VARCHAR(10) NOT NULL
);

CREATE TABLE dim_warehouse (
    warehouse_id     INT PRIMARY KEY,
    warehouse_name   VARCHAR(100) NOT NULL,
    warehouse_type   VARCHAR(50) NOT NULL,
    city             VARCHAR(50) NOT NULL,
    total_capacity   INT NOT NULL
);

CREATE TABLE dim_location (
    location_id             INT PRIMARY KEY,
    warehouse_id            INT NOT NULL,
    zone                    CHAR(1) NOT NULL,
    aisle                   INT NOT NULL,
    rack                    INT NOT NULL,
    shelf                   INT NOT NULL,
    capacity                INT NOT NULL,
    distance_from_dispatch  DECIMAL(6,1) NOT NULL,
    location_type           VARCHAR(20) NOT NULL,
    FOREIGN KEY (warehouse_id) REFERENCES dim_warehouse(warehouse_id)
);

CREATE TABLE dim_picker (
    picker_id         INT PRIMARY KEY,
    picker_name       VARCHAR(50) NOT NULL,
    shift             VARCHAR(20) NOT NULL,
    experience_level  VARCHAR(20) NOT NULL
);

CREATE TABLE dim_date (
    date_id     INT PRIMARY KEY,
    date        DATE NOT NULL,
    year        INT NOT NULL,
    month       INT NOT NULL,
    month_name  VARCHAR(20) NOT NULL,
    quarter     INT NOT NULL,
    week        INT NOT NULL,
    day_name    VARCHAR(20) NOT NULL
);

-- -------------------------------------------------------------
-- FACT TABLES
-- -------------------------------------------------------------

CREATE TABLE fact_inventory (
    inventory_id     INT PRIMARY KEY,
    product_id       INT NOT NULL,
    warehouse_id     INT NOT NULL,
    location_id      INT NOT NULL,
    inventory_date   DATE NOT NULL,
    stock_quantity   INT NOT NULL,
    reorder_level    INT NOT NULL,
    inventory_value  DECIMAL(12,2) NOT NULL,
    FOREIGN KEY (product_id) REFERENCES dim_product(product_id),
    FOREIGN KEY (warehouse_id) REFERENCES dim_warehouse(warehouse_id),
    FOREIGN KEY (location_id) REFERENCES dim_location(location_id)
);

CREATE TABLE fact_orders (
    order_id          INT PRIMARY KEY,
    order_date        DATE NOT NULL,
    warehouse_id      INT NOT NULL,
    picker_id         INT NOT NULL,
    priority          VARCHAR(10) NOT NULL,
    order_status      VARCHAR(20) NOT NULL,
    total_items       INT NOT NULL,
    order_cycle_time  DECIMAL(6,1) NOT NULL,
    FOREIGN KEY (warehouse_id) REFERENCES dim_warehouse(warehouse_id),
    FOREIGN KEY (picker_id) REFERENCES dim_picker(picker_id)
);

CREATE TABLE fact_order_items (
    order_item_id  INT PRIMARY KEY,
    order_id       INT NOT NULL,
    product_id     INT NOT NULL,
    location_id    INT NOT NULL,
    quantity       INT NOT NULL,
    unit_price     DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES fact_orders(order_id),
    FOREIGN KEY (product_id) REFERENCES dim_product(product_id),
    FOREIGN KEY (location_id) REFERENCES dim_location(location_id)
);

CREATE TABLE fact_picking_activity (
    pick_id                  INT PRIMARY KEY,
    order_id                 INT NOT NULL,
    product_id               INT NOT NULL,
    picker_id                INT NOT NULL,
    location_id              INT NOT NULL,
    pick_start_time          DATETIME NOT NULL,
    pick_end_time            DATETIME NOT NULL,
    picking_time_minutes     DECIMAL(6,2) NOT NULL,
    travel_distance_meters   DECIMAL(8,1) NOT NULL,
    quantity_picked          INT NOT NULL,
    pick_accuracy            DECIMAL(5,1) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES fact_orders(order_id),
    FOREIGN KEY (product_id) REFERENCES dim_product(product_id),
    FOREIGN KEY (picker_id) REFERENCES dim_picker(picker_id),
    FOREIGN KEY (location_id) REFERENCES dim_location(location_id)
);
