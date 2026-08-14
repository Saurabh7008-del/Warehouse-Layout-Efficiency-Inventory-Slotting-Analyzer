# Power BI Setup Evidence

## Data Import

Import these 9 cleaned tables from `data/processed/`:
- dim_product
- dim_warehouse
- dim_location
- dim_picker
- dim_date
- fact_inventory
- fact_orders
- fact_order_items
- fact_picking_activity

## Relationships

All dimension-to-fact relationships are one-to-many and single direction. See `powerbi/README.md` for the complete field-level mapping.

## Dashboard Pages

1. Executive Overview
2. Warehouse Efficiency
3. Inventory Slotting

The screenshots in `powerbi/screenshots/` are the completed visual design previews using the project data and KPI results.
