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