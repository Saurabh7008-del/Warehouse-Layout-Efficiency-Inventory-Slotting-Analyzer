"""
generate_data.py
-----------------
Generates the complete synthetic dataset for the Warehouse Layout Efficiency
& Inventory Slotting Analyzer project.

Produces EXACTLY 200,000 records across 9 CSV files, with realistic
relational consistency and deliberately embedded warehouse inefficiencies
(e.g. high-demand products stored far from dispatch) so the downstream
analysis has real patterns to discover.

Run:
    python python/generate_data.py

Output:
    data/raw/*.csv
"""

import os
import numpy as np
import pandas as pd

np.random.seed(42)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(SCRIPT_DIR, "..", "data", "raw")
os.makedirs(OUT_DIR, exist_ok=True)

TARGET_COUNTS = {
    "dim_product": 2000,
    "dim_warehouse": 5,
    "dim_location": 5000,
    "dim_picker": 200,
    "dim_date": 730,
    "fact_inventory": 30000,
    "fact_orders": 40000,
    "fact_order_items": 60000,
    "fact_picking_activity": 62065,
}

print("=" * 60)
print("Warehouse Layout Efficiency Analyzer - Data Generation")
print("=" * 60)

# ---------------------------------------------------------------------------
# dim_date
# ---------------------------------------------------------------------------
n_days = TARGET_COUNTS["dim_date"]
end_date = pd.Timestamp("2026-08-14")
start_date = end_date - pd.Timedelta(days=n_days - 1)
dates = pd.date_range(start_date, end_date, freq="D")

dim_date = pd.DataFrame({
    "date_id": range(1, n_days + 1),
    "date": dates.strftime("%Y-%m-%d"),
    "year": dates.year,
    "month": dates.month,
    "month_name": dates.strftime("%B"),
    "quarter": dates.quarter,
    "week": dates.isocalendar().week.values,
    "day_name": dates.strftime("%A"),
})
print(f"dim_date: {len(dim_date)} rows")

# ---------------------------------------------------------------------------
# dim_warehouse
# ---------------------------------------------------------------------------
warehouses = [
    (1, "Central Distribution Hub", "Distribution Center", "Chicago", 500000),
    (2, "North Regional Warehouse", "Regional Warehouse", "Minneapolis", 250000),
    (3, "South Fulfillment Center", "Fulfillment Center", "Dallas", 300000),
    (4, "East Coast Depot", "Regional Warehouse", "Newark", 200000),
    (5, "West Coast Facility", "Fulfillment Center", "Sacramento", 280000),
]
dim_warehouse = pd.DataFrame(
    warehouses,
    columns=["warehouse_id", "warehouse_name", "warehouse_type", "city", "total_capacity"],
)
print(f"dim_warehouse: {len(dim_warehouse)} rows")

# ---------------------------------------------------------------------------
# dim_location
# ---------------------------------------------------------------------------
n_locations = TARGET_COUNTS["dim_location"]
zones = ["A", "B", "C", "D"]  # A = closest to dispatch, D = farthest
zone_distance_range = {"A": (10, 40), "B": (41, 80), "C": (81, 140), "D": (141, 220)}
zone_weights = [0.15, 0.25, 0.30, 0.30]  # prime (A) slots are scarce, realistic

wh_weights = [0.30, 0.18, 0.20, 0.14, 0.18]
loc_warehouse = np.random.choice(dim_warehouse.warehouse_id, size=n_locations, p=wh_weights)
loc_zone = np.random.choice(zones, size=n_locations, p=zone_weights)
aisle = np.random.randint(1, 41, size=n_locations)
rack = np.random.randint(1, 21, size=n_locations)
shelf = np.random.randint(1, 6, size=n_locations)
loc_type = np.random.choice(
    ["Rack", "Floor", "Bulk", "Mezzanine"], size=n_locations, p=[0.55, 0.20, 0.15, 0.10]
)
capacity = np.random.randint(50, 500, size=n_locations)
distance = np.array(
    [round(np.random.uniform(*zone_distance_range[z]), 1) for z in loc_zone]
)

dim_location = pd.DataFrame({
    "location_id": range(1, n_locations + 1),
    "warehouse_id": loc_warehouse,
    "zone": loc_zone,
    "aisle": aisle,
    "rack": rack,
    "shelf": shelf,
    "capacity": capacity,
    "distance_from_dispatch": distance,
    "location_type": loc_type,
})
print(f"dim_location: {len(dim_location)} rows")

loc_zone_map = dim_location.set_index("location_id")["zone"]
loc_wh_map = dim_location.set_index("location_id")["warehouse_id"]
loc_dist_map = dim_location.set_index("location_id")["distance_from_dispatch"]
location_by_zone = {z: dim_location.loc[dim_location.zone == z, "location_id"].values for z in zones}

# ---------------------------------------------------------------------------
# dim_product
# ---------------------------------------------------------------------------
n_products = TARGET_COUNTS["dim_product"]
categories = {
    "Electronics": ["Cables", "Chargers", "Headphones", "Accessories"],
    "Apparel": ["Shirts", "Pants", "Jackets", "Footwear"],
    "Home & Kitchen": ["Cookware", "Storage", "Small Appliances", "Decor"],
    "Office Supplies": ["Stationery", "Paper Products", "Organizers", "Printers"],
    "Sports & Outdoors": ["Fitness Gear", "Camping", "Cycling", "Team Sports"],
    "Health & Beauty": ["Skincare", "Personal Care", "Supplements", "Grooming"],
    "Toys & Games": ["Puzzles", "Action Figures", "Board Games", "Outdoor Toys"],
    "Automotive": ["Car Care", "Tools", "Accessories", "Electronics"],
}
cat_list = list(categories.keys())
product_category = np.random.choice(cat_list, size=n_products)
product_subcat = np.array([np.random.choice(categories[c]) for c in product_category])

unit_cost = np.clip(np.round(np.random.lognormal(2.3, 1.0, n_products), 2), 1.5, 800)
unit_weight = np.clip(np.round(np.random.lognormal(0.5, 0.9, n_products), 2), 0.05, 60)

# Demand frequency: Pareto-skewed so a minority of SKUs drive most demand
demand_frequency = np.clip(
    np.round(np.random.pareto(1.5, n_products) * 20 + 1, 0), 1, 2000
).astype(int)

# ABC classification from cumulative demand share (classic 70/20/10 split)
order_idx = np.argsort(-demand_frequency)
cum_share = np.cumsum(demand_frequency[order_idx]) / demand_frequency.sum()
abc_rank = np.where(cum_share <= 0.70, "A", np.where(cum_share <= 0.90, "B", "C"))
abc_class = np.empty(n_products, dtype=object)
abc_class[order_idx] = abc_rank

# Velocity class: correlated with demand, but with noise (so ABC and velocity
# don't perfectly agree - mirrors real-world classification mismatch)
p80 = np.percentile(demand_frequency, 80)
p40 = np.percentile(demand_frequency, 40)
velocity_noise = np.random.rand(n_products)
velocity_class = np.empty(n_products, dtype=object)
for i in range(n_products):
    d = demand_frequency[i]
    if d > p80:
        velocity_class[i] = "Fast" if velocity_noise[i] > 0.15 else "Medium"
    elif d > p40:
        if velocity_noise[i] > 0.55:
            velocity_class[i] = "Fast"
        elif velocity_noise[i] > 0.15:
            velocity_class[i] = "Medium"
        else:
            velocity_class[i] = "Slow"
    else:
        velocity_class[i] = "Slow" if velocity_noise[i] > 0.20 else "Medium"

product_names = [
    f"{sub.replace(' ', '')}-{cat[:3].upper()}-{i:04d}"
    for i, (cat, sub) in enumerate(zip(product_category, product_subcat), start=1)
]

dim_product = pd.DataFrame({
    "product_id": range(1, n_products + 1),
    "product_name": product_names,
    "category": product_category,
    "sub_category": product_subcat,
    "unit_cost": unit_cost,
    "unit_weight": unit_weight,
    "demand_frequency": demand_frequency,
    "abc_class": abc_class,
    "velocity_class": velocity_class,
})
print(f"dim_product: {len(dim_product)} rows")

# --- assign a "home" storage location per product (used for other tables) ---
# Deliberately mis-slot a portion of products to create real inefficiencies:
#   - 25% of A-class / Fast movers get placed far from dispatch (zones C/D)
#   - 15% of C-class / Slow movers occupy prime zone A space
misplace_roll = np.random.rand(n_products)
home_location = np.empty(n_products, dtype=int)
for i in range(n_products):
    ab, vel = abc_class[i], velocity_class[i]
    if ab == "A" or vel == "Fast":
        z = np.random.choice(["C", "D"]) if misplace_roll[i] < 0.25 else np.random.choice(["A", "B"], p=[0.6, 0.4])
    elif ab == "C" or vel == "Slow":
        z = "A" if misplace_roll[i] < 0.15 else np.random.choice(["C", "D"], p=[0.5, 0.5])
    else:
        z = np.random.choice(zones, p=[0.15, 0.30, 0.30, 0.25])
    home_location[i] = np.random.choice(location_by_zone[z])

home_loc_map = dict(zip(dim_product.product_id, home_location))

# ---------------------------------------------------------------------------
# dim_picker
# ---------------------------------------------------------------------------
n_pickers = TARGET_COUNTS["dim_picker"]
shifts = np.random.choice(["Morning", "Afternoon", "Night"], size=n_pickers, p=[0.4, 0.4, 0.2])
experience = np.random.choice(["Junior", "Mid", "Senior"], size=n_pickers, p=[0.35, 0.40, 0.25])
picker_names = [f"Picker_{i:03d}" for i in range(1, n_pickers + 1)]

dim_picker = pd.DataFrame({
    "picker_id": range(1, n_pickers + 1),
    "picker_name": picker_names,
    "shift": shifts,
    "experience_level": experience,
})
print(f"dim_picker: {len(dim_picker)} rows")

exp_speed_factor = dim_picker.set_index("picker_id")["experience_level"].map(
    {"Senior": 0.80, "Mid": 1.00, "Junior": 1.25}
)

# ---------------------------------------------------------------------------
# fact_inventory
# ---------------------------------------------------------------------------
n_inv = TARGET_COUNTS["fact_inventory"]
demand_p = demand_frequency / demand_frequency.sum()
inv_product = np.random.choice(dim_product.product_id, size=n_inv, p=demand_p)
inv_location = np.array([home_loc_map[p] for p in inv_product])

# 20% of inventory sits in a non-home location within the same warehouse
rand_mask = np.random.rand(n_inv) < 0.20
for idx in np.where(rand_mask)[0]:
    wh = loc_wh_map[inv_location[idx]]
    candidates = dim_location.loc[dim_location.warehouse_id == wh, "location_id"].values
    inv_location[idx] = np.random.choice(candidates)

inv_warehouse = np.array([loc_wh_map[l] for l in inv_location])
inv_dates = np.random.choice(dim_date["date"], size=n_inv)
stock_qty = np.random.randint(0, 500, size=n_inv)
reorder_level = np.round(stock_qty * np.random.uniform(0.1, 0.3, size=n_inv)).astype(int)
unit_cost_map = dim_product.set_index("product_id")["unit_cost"]
inventory_value = np.round(stock_qty * unit_cost_map.loc[inv_product].values, 2)

fact_inventory = pd.DataFrame({
    "inventory_id": range(1, n_inv + 1),
    "product_id": inv_product,
    "warehouse_id": inv_warehouse,
    "location_id": inv_location,
    "inventory_date": inv_dates,
    "stock_quantity": stock_qty,
    "reorder_level": reorder_level,
    "inventory_value": inventory_value,
})
print(f"fact_inventory: {len(fact_inventory)} rows")

# ---------------------------------------------------------------------------
# fact_orders  (total_items is filled in AFTER order items are generated)
# ---------------------------------------------------------------------------
n_orders = TARGET_COUNTS["fact_orders"]
order_dates = np.random.choice(dim_date["date"], size=n_orders)
order_warehouse = np.random.choice(dim_warehouse.warehouse_id, size=n_orders, p=wh_weights)
order_picker = np.random.choice(dim_picker.picker_id, size=n_orders)
priority = np.random.choice(["High", "Medium", "Low"], size=n_orders, p=[0.2, 0.5, 0.3])
order_status = np.random.choice(
    ["Completed", "Cancelled", "Pending"], size=n_orders, p=[0.90, 0.05, 0.05]
)

order_id_arr = np.arange(1, n_orders + 1)

# ---------------------------------------------------------------------------
# fact_order_items (60,000 rows, tied back to orders)
# ---------------------------------------------------------------------------
n_items = TARGET_COUNTS["fact_order_items"]
items_per_order = np.random.choice([1, 2, 3, 4, 5], size=n_orders, p=[0.68, 0.20, 0.08, 0.03, 0.01])

# adjust so the sum exactly matches n_items
diff = n_items - items_per_order.sum()
adjust_idx = np.random.choice(n_orders, size=abs(diff), replace=True)
if diff > 0:
    for idx in adjust_idx:
        items_per_order[idx] += 1
elif diff < 0:
    for idx in adjust_idx:
        if items_per_order[idx] > 1:
            items_per_order[idx] -= 1
        else:
            # find another order to decrement instead
            alt = np.random.choice(np.where(items_per_order > 1)[0])
            items_per_order[alt] -= 1

assert items_per_order.sum() == n_items

oi_order_id = np.repeat(order_id_arr, items_per_order)
oi_product_id = np.random.choice(dim_product.product_id, size=n_items, p=demand_p)
oi_location_id = np.array([home_loc_map[p] for p in oi_product_id])
oi_quantity = np.random.randint(1, 11, size=n_items)
markup = np.random.uniform(1.15, 1.60, size=n_items)
oi_unit_price = np.round(unit_cost_map.loc[oi_product_id].values * markup, 2)

fact_order_items = pd.DataFrame({
    "order_item_id": range(1, n_items + 1),
    "order_id": oi_order_id,
    "product_id": oi_product_id,
    "location_id": oi_location_id,
    "quantity": oi_quantity,
    "unit_price": oi_unit_price,
})
print(f"fact_order_items: {len(fact_order_items)} rows")

# fill total_items in fact_orders from the actual generated order items
total_items = pd.Series(items_per_order, index=order_id_arr)

# order_cycle_time depends on total_items, priority, and a little noise
base_cycle = 12 + total_items.values * 4
priority_adj = np.where(priority == "High", -3, np.where(priority == "Low", 4, 0))
noise = np.random.normal(0, 4, size=n_orders)
order_cycle_time = np.clip(base_cycle + priority_adj + noise, 5, 180).round(1)

fact_orders = pd.DataFrame({
    "order_id": order_id_arr,
    "order_date": order_dates,
    "warehouse_id": order_warehouse,
    "picker_id": order_picker,
    "priority": priority,
    "order_status": order_status,
    "total_items": total_items.values,
    "order_cycle_time": order_cycle_time,
})
print(f"fact_orders: {len(fact_orders)} rows")

# ---------------------------------------------------------------------------
# fact_picking_activity (62,065 rows)
# ---------------------------------------------------------------------------
n_picks = TARGET_COUNTS["fact_picking_activity"]

# sample from the generated order items (with replacement) as the basis for picks
sample_idx = np.random.choice(fact_order_items.index, size=n_picks, replace=True)
pick_order_id = fact_order_items.loc[sample_idx, "order_id"].values
pick_product_id = fact_order_items.loc[sample_idx, "product_id"].values
pick_location_id = fact_order_items.loc[sample_idx, "location_id"].values
pick_qty = np.random.randint(1, 11, size=n_picks)

order_picker_map = fact_orders.set_index("order_id")["picker_id"]
order_date_map = fact_orders.set_index("order_id")["order_date"]
pick_picker_id = order_picker_map.loc[pick_order_id].values
pick_date = order_date_map.loc[pick_order_id].values

dist = loc_dist_map.loc[pick_location_id].values
speed_factor = exp_speed_factor.loc[pick_picker_id].values

# round-trip travel distance with noise (congestion, detours)
travel_distance = np.round(dist * 2 * np.random.uniform(0.85, 1.35, size=n_picks), 1)

# picking time: base handling + travel time + quantity handling, scaled by picker skill
base_handling = np.random.uniform(0.5, 1.5, size=n_picks)
travel_minutes = travel_distance / np.random.uniform(60, 90, size=n_picks)  # meters/min walking+searching
qty_time = pick_qty * np.random.uniform(0.15, 0.35, size=n_picks)
picking_time_minutes = np.round((base_handling + travel_minutes + qty_time) * speed_factor, 2)

# random start times through an 8-hour shift window
shift_start_minutes = np.random.randint(0, 480, size=n_picks)
pick_start_time = pd.to_datetime(pick_date) + pd.to_timedelta(shift_start_minutes, unit="m")
pick_end_time = pick_start_time + pd.to_timedelta(picking_time_minutes, unit="m")

# accuracy: high baseline, dips slightly with rushed/high travel picks
accuracy_base = 99.5 - (travel_distance / 400) - (picking_time_minutes > 8) * 1.5
pick_accuracy = np.clip(accuracy_base + np.random.normal(0, 0.6, size=n_picks), 85, 100).round(1)

fact_picking_activity = pd.DataFrame({
    "pick_id": range(1, n_picks + 1),
    "order_id": pick_order_id,
    "product_id": pick_product_id,
    "picker_id": pick_picker_id,
    "location_id": pick_location_id,
    "pick_start_time": pick_start_time.strftime("%Y-%m-%d %H:%M:%S"),
    "pick_end_time": pick_end_time.strftime("%Y-%m-%d %H:%M:%S"),
    "picking_time_minutes": picking_time_minutes,
    "travel_distance_meters": travel_distance,
    "quantity_picked": pick_qty,
    "pick_accuracy": pick_accuracy,
})
print(f"fact_picking_activity: {len(fact_picking_activity)} rows")

# ---------------------------------------------------------------------------
# Save all CSVs
# ---------------------------------------------------------------------------
tables = {
    "dim_product": dim_product,
    "dim_warehouse": dim_warehouse,
    "dim_location": dim_location,
    "dim_picker": dim_picker,
    "dim_date": dim_date,
    "fact_inventory": fact_inventory,
    "fact_orders": fact_orders,
    "fact_order_items": fact_order_items,
    "fact_picking_activity": fact_picking_activity,
}

for name, df in tables.items():
    df.to_csv(os.path.join(OUT_DIR, f"{name}.csv"), index=False)

# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------
total_records = sum(len(df) for df in tables.values())
expected_total = sum(TARGET_COUNTS.values())

print("-" * 60)
for name, df in tables.items():
    status = "OK" if len(df) == TARGET_COUNTS[name] else "MISMATCH"
    print(f"  {name:<24} {len(df):>8,}   [{status}]")
print("-" * 60)
print(f"Total records generated: {total_records:,}")
print(f"Validation: {'PASSED' if total_records == expected_total == 200000 else 'FAILED'}")
print("=" * 60)
