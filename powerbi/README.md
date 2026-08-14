# Power BI Dashboard Guide

This folder documents how to build the 3-page Power BI dashboard for the
Warehouse Layout Efficiency & Inventory Slotting Analyzer. Power BI files
(`.pbix`) are not included in this repository (they aren't practical to
diff/version in Git) — instead, this guide gives you everything needed to
rebuild the dashboard yourself and capture the required screenshots.

## 1. Connect Power BI to the data

1. Open Power BI Desktop.
2. **Get Data → Text/CSV**, and load each cleaned file from `data/processed/`
   (or connect directly to MySQL via **Get Data → MySQL database** after
   running `sql/schema.sql` and `sql/load_data.sql`).
3. Load all 9 tables: `dim_product`, `dim_warehouse`, `dim_location`,
   `dim_picker`, `dim_date`, `fact_inventory`, `fact_orders`,
   `fact_order_items`, `fact_picking_activity`.
4. Go to **Model view** and create these relationships (all 1-to-many,
   single direction, from dimension → fact):
   - `dim_product[product_id]` → `fact_inventory[product_id]`
   - `dim_product[product_id]` → `fact_order_items[product_id]`
   - `dim_product[product_id]` → `fact_picking_activity[product_id]`
   - `dim_warehouse[warehouse_id]` → `dim_location[warehouse_id]`
   - `dim_warehouse[warehouse_id]` → `fact_inventory[warehouse_id]`
   - `dim_warehouse[warehouse_id]` → `fact_orders[warehouse_id]`
   - `dim_location[location_id]` → `fact_inventory[location_id]`
   - `dim_location[location_id]` → `fact_order_items[location_id]`
   - `dim_location[location_id]` → `fact_picking_activity[location_id]`
   - `dim_picker[picker_id]` → `fact_orders[picker_id]`
   - `dim_picker[picker_id]` → `fact_picking_activity[picker_id]`
   - `fact_orders[order_id]` → `fact_order_items[order_id]`
   - `fact_orders[order_id]` → `fact_picking_activity[order_id]`
   - `dim_date[date]` → `fact_orders[order_date]`
   - `dim_date[date]` → `fact_inventory[inventory_date]`

## 2. DAX Measures

Create a new measure table (**Modeling → New Table**) named `_Measures` and
add these measures to it.

| # | Measure Name | DAX Formula | Explanation | Recommended Visual |
|---|---|---|---|---|
| 1 | Total Orders | `Total Orders = COUNTROWS(fact_orders)` | Counts all orders placed. | Card |
| 2 | Total Products | `Total Products = COUNTROWS(dim_product)` | Counts distinct SKUs in the catalog. | Card |
| 3 | Total Inventory Value | `Total Inventory Value = SUM(fact_inventory[inventory_value])` | Sums the dollar value of all stock on hand. | Card |
| 4 | Avg Picking Time | `Avg Picking Time = AVERAGE(fact_picking_activity[picking_time_minutes])` | Average minutes to complete a pick. | Card / KPI |
| 5 | Avg Travel Distance | `Avg Travel Distance = AVERAGE(fact_picking_activity[travel_distance_meters])` | Average meters traveled per pick. | Card / KPI |
| 6 | Avg Pick Accuracy | `Avg Pick Accuracy = AVERAGE(fact_picking_activity[pick_accuracy])` | Average pick accuracy percentage. | Card / Gauge |
| 7 | Avg Order Cycle Time | `Avg Order Cycle Time = AVERAGE(fact_orders[order_cycle_time])` | Average end-to-end minutes to fulfill an order. | Card |
| 8 | Space Utilization % | `Space Utilization % = DIVIDE(SUM(fact_inventory[stock_quantity]), SUM(dim_location[capacity]))` | Share of total storage capacity currently used. | Gauge / Card |
| 9 | Empty Slot Ratio | `Empty Slot Ratio = 1 - DIVIDE(DISTINCTCOUNT(fact_inventory[location_id]), COUNTROWS(dim_location))` | Share of storage locations with no stock. | Card |
| 10 | Fast-Moving Product % | `Fast-Moving Product % = DIVIDE(CALCULATE(COUNTROWS(dim_product), dim_product[velocity_class]="Fast"), COUNTROWS(dim_product))` | Share of catalog classified as fast-moving. | Card |
| 11 | Slow-Moving Product % | `Slow-Moving Product % = DIVIDE(CALCULATE(COUNTROWS(dim_product), dim_product[velocity_class]="Slow"), COUNTROWS(dim_product))` | Share of catalog classified as slow-moving. | Card |
| 12 | Lines Picked per Hour | `Lines Picked per Hour = DIVIDE(COUNTROWS(fact_picking_activity), SUM(fact_picking_activity[picking_time_minutes])/60)` | Picker productivity metric. | Card |
| 13 | Avg Picks per Order | `Avg Picks per Order = DIVIDE(COUNTROWS(fact_picking_activity), DISTINCTCOUNT(fact_picking_activity[order_id]))` | Average number of picks needed per order. | Card |
| 14 | High-Demand Poor-Location Count | `High-Demand Poor-Location Count = CALCULATE(DISTINCTCOUNT(fact_picking_activity[product_id]), FILTER(dim_product, dim_product[abc_class]="A" || dim_product[velocity_class]="Fast"), FILTER(dim_location, dim_location[zone] IN {"C","D"}))` | Counts high-demand SKUs stored in far zones. | Card |
| 15 | Avg Slotting Score | `Avg Slotting Score = AVERAGE(slotting_recommendations[slotting_score])` (load `output/slotting_recommendations.csv` as a table) | Average alignment between product placement and demand. | Gauge |

> Tip for a fresher explaining this in an interview: keep every measure a
> single, readable `AVERAGE`, `SUM`, `DIVIDE`, or `CALCULATE`/`FILTER`
> combination — avoid nested `CALCULATE` chains you can't explain line by line.

## 3. Page 1 — Executive Overview

**KPI cards (top row):** Total Orders, Total Products, Total Inventory Value,
Avg Picking Time, Avg Travel Distance, Space Utilization %, Avg Pick Accuracy.

**Charts:**
- Line chart: Orders over time → Axis `dim_date[date]` (by month), Values `Total Orders`
- Stacked bar: Inventory by category → Axis `dim_product[category]`, Values `Total Inventory Value`
- Donut chart: Orders by priority → Legend `fact_orders[priority]`, Values `Total Orders`
- Bar chart: Zone performance → Axis `dim_location[zone]`, Values `Avg Picking Time`

## 4. Page 2 — Warehouse Efficiency

- Clustered bar: Picking time by zone → Axis `dim_location[zone]`, Values `Avg Picking Time`
- Clustered bar: Travel distance by zone → Axis `dim_location[zone]`, Values `Avg Travel Distance`
- Bar chart: Space utilization by zone → Axis `dim_location[zone]`, Values `Space Utilization %`
- Table: Picker performance → `dim_picker[picker_name]`, `dim_picker[experience_level]`, `Avg Picking Time`, `Avg Pick Accuracy`
- Line/Column: Order cycle time trend → Axis `dim_date[month_name]`, Values `Avg Order Cycle Time`
- Table: Inefficient zones → `dim_location[zone]`, `Avg Travel Distance`, `Avg Picking Time` sorted descending

## 5. Page 3 — Inventory Slotting

Load `output/slotting_recommendations.csv` as an additional table.

- Donut: ABC classification → Legend `dim_product[abc_class]`, Values Count of `product_id`
- Donut: Product velocity → Legend `dim_product[velocity_class]`, Values Count of `product_id`
- Table: High-demand products → filter `abc_class = "A"` or `velocity_class = "Fast"`
- Table: Poorly positioned products → filter `slotting_recommendations[recommendation]` contains "Relocate"
- Gauge: Avg Slotting Score
- Table: Current vs recommended location → `product_name`, `current_zone`, `recommended_zone`, `estimated_travel_reduction`
- Card / callout: Potential travel reduction (from `output/kpi_summary.csv`)

**Recommended Actions panel:** Add a text box summarizing the top 3 findings
from `output/business_insights.txt` (generated automatically by
`python/analysis.py` — do not hand-write numbers here; copy them from the
generated file so the dashboard always matches the data).

## 6. Screenshots

After building the dashboard, export each page as an image
(**File → Export → Export to PDF**, then screenshot each page, or use
**File → Save As** and take native screenshots) and save them here:

```text
powerbi/screenshots/executive_overview.png
powerbi/screenshots/warehouse_efficiency.png
powerbi/screenshots/inventory_slotting.png
```

These filenames are already referenced in the main `README.md`, so once
you add them, the README's images will render automatically on GitHub.
