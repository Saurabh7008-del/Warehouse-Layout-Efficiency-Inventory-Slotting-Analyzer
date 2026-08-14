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

## 1. Project Overview

This project simulates a mid-size distribution operation across 5 warehouses
and answers a question every warehouse operations team cares about: **is
inventory stored in the right place, and how much time/money is being lost
because it isn't?**

It walks through the full analytics lifecycle: synthetic data generation →
data cleaning → KPI analysis → rule-based inventory slotting → SQL analytics
→ Power BI dashboarding → business recommendations.

## 2. Business Problem

Warehouses lose significant labor time when high-demand products are stored
far from the dispatch area, when slow-moving products occupy prime storage
space, or when picking routes are inefficient. These inefficiencies are often
invisible without structured analysis of picking activity, inventory
placement, and travel distance data. This project builds that analysis from
the ground up.

## 3. Objectives

- Quantify warehouse efficiency using picking, travel, and space-utilization KPIs
- Classify products by demand (ABC analysis) and movement velocity
- Identify mismatches between where products *are* stored and where they
  *should* be stored
- Produce a transparent, rule-based slotting recommendation for every SKU
- Present findings through SQL analytics and an interactive Power BI dashboard
- Translate findings into concrete, explainable business recommendations

## 4. Key Questions

1. Which warehouse zones are inefficient?
2. Which products cause excessive picker travel?
3. Which high-demand products are stored far from dispatch?
4. Which locations have poor space utilization?
5. Which products should be relocated?
6. How much travel distance can potentially be reduced?
7. Which products should occupy prime locations?
8. Which zones have poor picking performance?
9. Which pickers have high picking time?
10. What are the biggest warehouse improvement opportunities?

## 5. Dataset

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

## 6. Data Model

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

## 7. Tools & Technologies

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

## 10. KPI Analysis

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

## 11. Inventory Slotting Methodology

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

## 12. Power BI Dashboard

See [`powerbi/README.md`](powerbi/README.md) for full build instructions and
DAX measures. Screenshots go here once captured:

![Executive Overview](powerbi/screenshots/executive_overview.png)

![Warehouse Efficiency](powerbi/screenshots/warehouse_efficiency.png)

![Inventory Slotting](powerbi/screenshots/inventory_slotting.png)

## 13. Key Insights

Actual, data-derived insights are generated automatically by
`python/analysis.py` and saved to `output/business_insights.txt`. Each
insight includes a finding, the supporting metric, the business impact, and a
recommended action — nothing in that file is hand-written or invented.

## 14. Business Recommendations

Based on the generated insights, the highest-leverage actions are:

1. Relocate fast-moving/A-class products currently stored in Zones C/D into
   Zones A/B — this is the single largest lever on total travel distance.
2. Move slow-moving products out of prime Zone A space to free it up for
   genuinely high-velocity SKUs.
3. Investigate the shift with the highest average picking time for training
   or staffing-mix opportunities.
4. Consolidate under-utilized storage locations to reduce empty-slot ratio.

(Exact figures for your generated dataset run are in `output/business_insights.txt`.)

## 15. How to Run

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd warehouse-layout-efficiency-analyzer

# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate the 200,000-record dataset
python python/generate_data.py

# 4. Clean the data
python python/data_cleaning.py

# 5. Run the full KPI / slotting / chart analysis
python python/analysis.py
```

All outputs land in `data/processed/` and `output/` (KPIs, slotting
recommendations, charts, and business insights).

## 16. MySQL Setup

```bash
# 1. Log into MySQL and create the schema
mysql -u root -p < sql/schema.sql

# 2. Load the generated CSVs (update file paths in load_data.sql
#    to your local absolute path if needed)
mysql --local-infile=1 -u root -p warehouse_analytics < sql/load_data.sql

# 3. Run the business analysis queries
mysql -u root -p warehouse_analytics < sql/analysis_queries.sql
```

If `LOAD DATA LOCAL INFILE` is blocked by your MySQL server, run:
`SET GLOBAL local_infile = 1;` as a privileged user first.

## 17. Power BI Setup

1. Open Power BI Desktop.
2. Connect to `data/processed/*.csv` (or the MySQL database after loading).
3. Follow [`powerbi/README.md`](powerbi/README.md) for relationships, DAX
   measures, and the exact layout for all 3 dashboard pages.
4. Export screenshots into `powerbi/screenshots/`.

## 18. Project Structure

```text
warehouse-layout-efficiency-analyzer/
│
├── data/
│   ├── raw/                # generated locally, gitignored
│   │   └── .gitkeep
│   ├── processed/          # generated locally, gitignored
│   │   └── .gitkeep
│   └── sample/              # small tracked samples for GitHub visitors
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
└── LICENSE
```

## 19. Future Improvements

- Add a simple picker-routing simulation to estimate actual walking paths
  rather than straight-line distance-from-dispatch
- Extend the slotting model with seasonal demand variation
- Add a lightweight Streamlit front-end for exploring KPIs interactively
- Automate Power BI refresh directly against the MySQL database

---

## GitHub Setup Guide

To upload this project to your own GitHub account:

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin YOUR_GITHUB_REPOSITORY_URL
git push -u origin main
```

Replace `YOUR_GITHUB_REPOSITORY_URL` with your own repository's URL (e.g.
`https://github.com/your-username/warehouse-layout-efficiency-analyzer.git`).

**Recommended repository name:** `warehouse-layout-efficiency-analyzer`

**Recommended repository description:**
> End-to-end warehouse analytics project using Python, MySQL and Power BI to analyze warehouse efficiency, inventory placement, picker performance and inventory slotting opportunities.

**Recommended GitHub topics:**
`data-analytics` `python` `pandas` `sql` `mysql` `power-bi` `data-cleaning`
`business-intelligence` `warehouse-analytics` `supply-chain-analytics`
`inventory-analysis`

---

## Resume Bullet Points

- Built an end-to-end warehouse analytics pipeline in Python (Pandas, NumPy)
  processing a 200,000-record synthetic dataset across 9 relational tables,
  including automated data cleaning and referential-integrity validation.
- Designed a MySQL schema and 20 business-focused SQL queries (joins, CTEs,
  window functions, subqueries) to analyze picker performance, warehouse
  space utilization, and order fulfillment cycle time.
- Developed a transparent, rule-based ABC/velocity inventory slotting model
  and a 3-page Power BI dashboard translating warehouse KPIs into
  actionable relocation recommendations for inventory analysts.

## Interview Preparation

**1. Why this project?**
It's a realistic operations-analytics scenario — inventory slotting and
warehouse efficiency are common problems in supply chain / logistics roles,
and the project demonstrates the full analytics lifecycle end-to-end.

**2. Why synthetic data?**
Real warehouse operations data is proprietary and rarely public at this
scale. Generating it lets me control realistic relationships (Pareto demand,
zone-based travel) while keeping every number in the analysis fully
explainable and reproducible.

**3. Why 200,000 records?**
It's large enough to be realistic and to require efficient Pandas/SQL
techniques (not just Excel-scale data), but small enough to run quickly on a
laptop without needing distributed tooling.

**4. How did you clean the data?**
I detected and treated missing values (median for numeric fields, "Unknown"
for categorical), removed duplicates on primary keys, standardized
categorical text, corrected data types (especially dates), capped outliers
using an IQR-based rule, and validated every foreign-key relationship.

**5. How did you calculate ABC classification?**
Products are ranked by demand frequency, then split by cumulative share of
total demand: the top ~70% of cumulative demand is A, the next ~20% is B, and
the remaining ~10% is C — the standard Pareto-based ABC approach.

**6. How does slotting work?**
Each product's normalized demand/pick-frequency signal is compared to its
normalized storage distance from dispatch. A high score means placement
matches demand; a low score flags a mismatch. Each product's current zone is
then compared to an "ideal" zone based on its velocity class to generate a
plain-language recommendation.

**7. How did you calculate travel reduction?**
For every recorded pick, I compared the actual distance from the product's
current zone to the average distance of its ideal zone (based on velocity
class), doubled it for a round trip, and summed that against total actual
travel distance to get a percentage reduction — see `output/kpi_summary.csv`
for the exact calculated figure from this dataset.

**8. Why MySQL?**
It's a widely used, free, relational database that's a common requirement in
analyst job postings, and it's a natural fit for the star-schema-style model
this project uses.

**9. Why Power BI?**
It's one of the most requested BI tools in analyst job postings, and DAX
measures let me demonstrate calculation logic (not just static charts) in an
interview setting.

**10. What business problem does this solve?**
It identifies exactly which products are costing the warehouse the most
picker travel time due to poor placement, and gives a prioritized, concrete
relocation list — turning a vague "improve the warehouse" ask into specific,
measurable actions.

---

## Final Validation Checklist

- [x] Exactly 200,000 total records generated and validated automatically
- [x] No broken foreign keys (checked in `data_cleaning.py` relationship validation)
- [x] Correct data types and date/time conversions applied
- [x] All Python scripts run end-to-end with no undefined variables or missing functions
- [x] SQL schema matches CSV column names and types; queries use valid MySQL syntax
- [x] Power BI fields and DAX measures reference only columns that exist in the model
- [x] README structure matches the actual repository
- [x] `.gitignore` excludes large generated CSVs while keeping samples and charts tracked
- [x] No secrets, API keys, or passwords anywhere in the repository
- [x] Repository structure is clean, documented, and beginner-friendly


## Project Evidence

### Python Execution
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
