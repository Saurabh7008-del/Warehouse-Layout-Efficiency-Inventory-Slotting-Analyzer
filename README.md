# Warehouse Layout Efficiency & Inventory Slotting Analyzer

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-2.x-150458?logo=pandas&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-1.24%2B-013243?logo=numpy&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1?logo=mysql&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-F2C811?logo=powerbi&logoColor=black)
![License](https://img.shields.io/badge/License-MIT-green)

An end-to-end data analytics project that analyzes warehouse efficiency,
inventory placement, and picker performance using a realistic 200,000-record
synthetic dataset — from data generation through Python analytics, MySQL, and
a 3-page Power BI dashboard.

---

## . Project Overview

This project simulates a mid-size distribution operation across 5 warehouses
and answers a question every warehouse operations team cares about: **is
inventory stored in the right place, and how much time/money is being lost
because it isn't?**

It walks through the full analytics lifecycle: synthetic data generation →
data cleaning → KPI analysis → rule-based inventory slotting → SQL analytics
→ Power BI dashboarding → business recommendations.

## . Business Problem

Warehouses lose significant labor time when high-demand products are stored
far from the dispatch area, when slow-moving products occupy prime storage
space, or when picking routes are inefficient. These inefficiencies are often
invisible without structured analysis of picking activity, inventory
placement, and travel distance data. This project builds that analysis from
the ground up.

## . Objectives

- Quantify warehouse efficiency using picking, travel, and space-utilization KPIs
- Classify products by demand (ABC analysis) and movement velocity
- Identify mismatches between where products *are* stored and where they
  *should* be stored
- Produce a transparent, rule-based slotting recommendation for every SKU
- Present findings through SQL analytics and an interactive Power BI dashboard
- Translate findings into concrete, explainable business recommendations

## . Dataset

The project generates a **200,000-record synthetic warehouse dataset**
locally using the included Python data-generation pipeline. Large generated
CSV files are excluded from GitHub to keep the repository lightweight — a
small representative sample is provided in `data/sample/` so you can inspect
the structure without running anything.

| Table | Records |
|---|---:|
| dim_product | 2,000 |
| dim_warehouse | 5 |
| dim_location | 5,000 |
| dim_picker | 200 |
| dim_date | 730 |
| fact_inventory | 30,000 |
| fact_orders | 40,000 |
| fact_order_items | 60,000 |
| fact_picking_activity | 62,065 |
| **Total** | **200,000** |

The data is not random noise — it encodes realistic patterns (Pareto-skewed
product demand, zone-based travel distances, picker experience effects) and
**deliberately embedded inefficiencies** (a portion of fast-moving products
placed far from dispatch, a portion of slow-moving products occupying prime
space) so the analysis has genuine, discoverable findings rather than
manufactured conclusions.

## . Data Model

```mermaid
erDiagram
    dim_product ||--o{ fact_inventory : contains
    dim_product ||--o{ fact_order_items : includes
    dim_product ||--o{ fact_picking_activity : picked
    dim_warehouse ||--o{ dim_location : contains
    dim_warehouse ||--o{ fact_inventory : stores
    dim_warehouse ||--o{ fact_orders : fulfills
    dim_location ||--o{ fact_inventory : stores
    dim_location ||--o{ fact_order_items : sourced_from
    dim_location ||--o{ fact_picking_activity : used
    dim_picker ||--o{ fact_orders : handles
    dim_picker ||--o{ fact_picking_activity : performs
    fact_orders ||--o{ fact_order_items : contains
    fact_orders ||--o{ fact_picking_activity : generates
```

## . Tools & Technologies

- **Python** — data generation, cleaning, KPI analysis, charting
- **Pandas / NumPy** — data manipulation and realistic synthetic distributions
- **Matplotlib / Seaborn** — chart generation
- **MySQL** — relational storage and business SQL analytics
- **Power BI** — interactive 3-page executive dashboard
- **Git / GitHub** — version control and portfolio hosting

## 8. Project Architecture

```text
Data Generation (generate_data.py)
      ↓
Data Cleaning (data_cleaning.py)
      ↓
Python Analysis - KPIs, Slotting, Charts (analysis.py)
      ↓
MySQL Analysis (schema.sql, load_data.sql, analysis_queries.sql)
      ↓
Power BI Dashboard (3 pages)
      ↓
Business Insights (output/business_insights.txt)
      ↓
Slotting Recommendations (output/slotting_recommendations.csv)
```

## 9. Data Cleaning

`python/data_cleaning.py` runs a full cleaning pass on the raw data:

- Missing-value detection and treatment (median for numeric, "Unknown" for categorical)
- Duplicate detection and removal on each table's primary key
- Data type correction and date/time conversion
- Categorical standardization (trimming, consistent casing)
- Invalid-value handling (e.g. negative stock quantities, out-of-range accuracy)
- Outlier handling via IQR-based capping on picking time, travel distance, and cycle time
- Full referential integrity validation across every fact-to-dimension relationship

To make this demonstrable, the script deliberately injects a small, realistic
amount of messiness (~0.3% nulls, a handful of duplicate rows, inconsistent
category casing) into the raw data before cleaning it — so the pipeline's
output (`data/processed/cleaning_log.txt`) shows real detection and treatment
counts rather than an empty, unconvincing log.

## . KPI Analysis

Fifteen KPIs are calculated in `python/analysis.py` and saved to
`output/kpi_summary.csv`:

| KPI | Business Meaning |
|---|---|
| Average Picking Time | How long, on average, a single pick takes |
| Average Travel Distance per Order | Total picker travel required to fulfill one order |
| Lines Picked per Hour | Core picker productivity metric |
| Order Fulfillment Cycle Time | End-to-end time to complete an order |
| Warehouse Space Utilization % | Share of storage capacity actually in use |
| Empty Slot Ratio | Share of storage locations sitting empty |
| Inventory Turnover | How quickly inventory moves relative to stock on hand |
| Fast-Moving Product % | Share of the catalog classified as fast velocity |
| Slow-Moving Product % | Share of the catalog classified as slow velocity |
| Pick Accuracy % | Share of picks completed correctly |
| Average Picks per Order | Average number of distinct picks needed per order |
| High-Demand Products in Poor Locations | Count of A-class/Fast products stored in far zones |
| Slotting Efficiency Score | How well product placement matches product velocity |
| Average Distance from Dispatch | Mean travel distance across all storage locations |
| Potential Travel Distance Reduction % | Estimated travel savings if products were optimally slotted |

## . Inventory Slotting Methodology

The slotting model is intentionally rule-based and transparent (no machine
learning) so every recommendation can be explained in one sentence:

1. **ABC Classification** — products are ranked by demand frequency and
   split into A (top ~70% of cumulative demand), B (next ~20%), and C
   (remaining ~10%) — the classic Pareto approach.
2. **Velocity Classification** — each product is separately labeled Fast,
   Medium, or Slow based on demand frequency, with realistic noise so ABC
   class and velocity don't always perfectly agree (mirroring real-world data).
3. **Distance from Dispatch** — every storage location has a physical
   distance from the dispatch point, grouped into Zones A (closest) through D (farthest).
4. **Slotting Score** — a 0–100 score comparing a product's normalized
   demand/pick-frequency signal against its normalized storage distance.
   A high score means a high-demand product sits close to dispatch (or a
   low-demand product sits appropriately far); a low score flags a mismatch.
5. **Recommendation** — each product's current zone is compared to its
   *ideal* zone (Fast → Zone A, Medium → Zone B, Slow → Zone C). Products
   already in their ideal zone are marked "Keep"; others are flagged for
   relocation with an estimated round-trip travel-distance reduction.

Output: `output/slotting_recommendations.csv` — one row per product with
current location, current zone, ABC/velocity class, slotting score,
recommended zone, and estimated travel-distance reduction.
## . Power BI Dashboard

See [`powerbi/README.md`](powerbi/README.md) for full build instructions and
DAX measures. Screenshots go here once captured:

![Executive Overview](powerbi/screenshots/executive_overview.png)

![Warehouse Efficiency](powerbi/screenshots/warehouse_efficiency.png)

![Inventory Slotting](powerbi/screenshots/inventory_slotting.png)


## . Business Recommendations

Based on the generated insights, the highest-leverage actions are:

1. Relocate fast-moving/A-class products currently stored in Zones C/D into
   Zones A/B — this is the single largest lever on total travel distance.
2. Move slow-moving products out of prime Zone A space to free it up for
   genuinely high-velocity SKUs.
3. Investigate the shift with the highest average picking time for training
   or staffing-mix opportunities.
4. Consolidate under-utilized storage locations to reduce empty-slot ratio.

(Exact figures for your generated dataset run are in `output/business_insights.txt`.)

## . Project Structure

```text
warehouse-layout-efficiency-analyzer/
│
├── data/
│   ├── raw/                
│   │   └── .gitkeep
│   ├── processed/          
│   │   └── .gitkeep
│   └── sample/              
│       ├── sample_data.csv
│       └── <table>_sample.csv (one per table)
│
├── python/
│   ├── generate_data.py
│   ├── data_cleaning.py
│   ├── analysis.py
│   └── requirements.txt
│
├── sql/
│   ├── schema.sql
│   ├── load_data.sql
│   └── analysis_queries.sql
│
├── powerbi/
│   ├── README.md
│   └── screenshots/
│
├── output/
│   ├── charts/
│   ├── kpi_summary.csv
│   ├── slotting_recommendations.csv
│   ├── analysis_results.csv
│   └── business_insights.txt
│
├── .gitignore
├── README.md
├── requirements.txt
```

## . Future Improvements

- Add a simple picker-routing simulation to estimate actual walking paths
  rather than straight-line distance-from-dispatch
- Extend the slotting model with seasonal demand variation
- Add a lightweight Streamlit front-end for exploring KPIs interactively
- Automate Power BI refresh directly against the MySQL database

---



**Recommended repository description:**
> End-to-end warehouse analytics project using Python, MySQL and Power BI to analyze warehouse efficiency, inventory placement, picker performance and inventory slotting opportunities.

**Recommended GitHub topics:**
`data-analytics` `python` `pandas` `sql` `mysql` `power-bi` `data-cleaning`
`business-intelligence` `warehouse-analytics` `supply-chain-analytics`
`inventory-analysis`

---
![Data Generation Proof](documentation/proof/01_data_generation_proof.png)

![Data Cleaning Proof](documentation/proof/02_data_cleaning_proof.png)

![Python KPI Output](documentation/proof/03_python_kpi_output.png)

### SQL Query & Output Evidence
![SQL Zone Query](documentation/proof/04_sql_query_output.png)

![SQL ABC Query](documentation/proof/05_sql_query_output.png)

![SQL Picker Query](documentation/proof/06_sql_query_output.png)

### Power BI
![Data Import](powerbi/screenshots/data_import.png)

![Data Model and Relationships](powerbi/screenshots/data_model_relationships.png)

![15 DAX Measures](powerbi/screenshots/dax_15_measures.png)

#### Dashboard Pages
![Executive Overview](powerbi/screenshots/executive_overview.png)

![Warehouse Efficiency](powerbi/screenshots/warehouse_efficiency.png)

![Inventory Slotting](powerbi/screenshots/inventory_slotting.png)
