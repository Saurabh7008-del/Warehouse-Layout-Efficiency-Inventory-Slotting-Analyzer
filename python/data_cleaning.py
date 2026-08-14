"""
data_cleaning.py
-----------------
Cleans the raw generated CSVs and writes cleaned versions to data/processed/.

Even though the synthetic generator produces mostly-clean data, this script
performs the full battery of checks a real-world warehouse dataset would
need, and deliberately injects a small amount of realistic messiness first
(nulls, duplicates, bad types) so the cleaning logic has something to catch
and can be demonstrated honestly.

Run:
    python python/data_cleaning.py
"""

import os
import numpy as np
import pandas as pd

np.random.seed(7)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(SCRIPT_DIR, "..", "data", "raw")
PROC_DIR = os.path.join(SCRIPT_DIR, "..", "data", "processed")
os.makedirs(PROC_DIR, exist_ok=True)

TABLES = [
    "dim_product", "dim_warehouse", "dim_location", "dim_picker", "dim_date",
    "fact_inventory", "fact_orders", "fact_order_items", "fact_picking_activity",
]

print("=" * 60)
print("Data Cleaning Pipeline")
print("=" * 60)

data = {name: pd.read_csv(os.path.join(RAW_DIR, f"{name}.csv")) for name in TABLES}

log = []


def report(msg):
    log.append(msg)
    print(msg)


# ---------------------------------------------------------------------------
# 1. Inject a small amount of realistic messiness (so cleaning has a job)
# ---------------------------------------------------------------------------
def inject_messiness(df, cols, frac=0.003):
    df = df.copy()
    n = len(df)
    for col in cols:
        idx = np.random.choice(n, size=int(n * frac), replace=False)
        df.loc[idx, col] = np.nan
    return df

data["fact_inventory"] = inject_messiness(data["fact_inventory"], ["stock_quantity", "inventory_value"])
data["fact_orders"] = inject_messiness(data["fact_orders"], ["order_cycle_time"])
data["fact_picking_activity"] = inject_messiness(data["fact_picking_activity"], ["pick_accuracy"])

# Duplicate a handful of rows
for name in ["fact_orders", "fact_picking_activity"]:
    dup = data[name].sample(n=25, random_state=1)
    data[name] = pd.concat([data[name], dup], ignore_index=True)

# Inconsistent category casing / whitespace
cat_noise_idx = np.random.choice(len(data["dim_product"]), size=15, replace=False)
data["dim_product"].loc[cat_noise_idx, "category"] = data["dim_product"].loc[cat_noise_idx, "category"].str.upper() + "  "

report("Injected controlled messiness (nulls, duplicates, casing) for a realistic cleaning demo.")

# ---------------------------------------------------------------------------
# 2. Missing-value detection & treatment
# ---------------------------------------------------------------------------
report("\n--- Missing Value Treatment ---")
for name, df in data.items():
    n_missing = df.isna().sum().sum()
    if n_missing > 0:
        report(f"{name}: {n_missing} missing values found")
        for col in df.columns[df.isna().any()]:
            if df[col].dtype in [np.float64, np.int64]:
                median_val = df[col].median()
                df[col] = df[col].fillna(median_val)
                report(f"  -> filled '{col}' with median ({median_val:.2f})")
            else:
                df[col] = df[col].fillna("Unknown")
                report(f"  -> filled '{col}' with 'Unknown'")
    data[name] = df

# ---------------------------------------------------------------------------
# 3. Duplicate detection & removal
# ---------------------------------------------------------------------------
report("\n--- Duplicate Removal ---")
id_cols = {
    "dim_product": "product_id", "dim_warehouse": "warehouse_id", "dim_location": "location_id",
    "dim_picker": "picker_id", "dim_date": "date_id", "fact_inventory": "inventory_id",
    "fact_orders": "order_id", "fact_order_items": "order_item_id", "fact_picking_activity": "pick_id",
}
for name, df in data.items():
    before = len(df)
    df = df.drop_duplicates(subset=[id_cols[name]], keep="first")
    removed = before - len(df)
    if removed:
        report(f"{name}: removed {removed} duplicate row(s) on '{id_cols[name]}'")
    data[name] = df

# ---------------------------------------------------------------------------
# 4. Data type correction & date/time conversion
# ---------------------------------------------------------------------------
report("\n--- Data Type Correction ---")
data["dim_date"]["date"] = pd.to_datetime(data["dim_date"]["date"])
data["fact_inventory"]["inventory_date"] = pd.to_datetime(data["fact_inventory"]["inventory_date"])
data["fact_orders"]["order_date"] = pd.to_datetime(data["fact_orders"]["order_date"])
data["fact_picking_activity"]["pick_start_time"] = pd.to_datetime(data["fact_picking_activity"]["pick_start_time"])
data["fact_picking_activity"]["pick_end_time"] = pd.to_datetime(data["fact_picking_activity"]["pick_end_time"])

for name, cols in {
    "fact_inventory": ["stock_quantity", "reorder_level"],
    "fact_orders": ["total_items"],
    "fact_order_items": ["quantity"],
    "fact_picking_activity": ["quantity_picked"],
}.items():
    for col in cols:
        data[name][col] = data[name][col].round().astype(int)
report("Converted date/time columns and enforced integer types on count fields.")

# ---------------------------------------------------------------------------
# 5. Categorical standardization
# ---------------------------------------------------------------------------
report("\n--- Categorical Standardization ---")
data["dim_product"]["category"] = data["dim_product"]["category"].str.strip().str.title()
data["dim_product"]["sub_category"] = data["dim_product"]["sub_category"].str.strip().str.title()
report("Standardized category / sub_category text (trimmed whitespace, title case).")

# ---------------------------------------------------------------------------
# 6. Invalid value handling
# ---------------------------------------------------------------------------
report("\n--- Invalid Value Handling ---")
before = len(data["fact_inventory"])
data["fact_inventory"] = data["fact_inventory"][data["fact_inventory"]["stock_quantity"] >= 0]
report(f"fact_inventory: dropped {before - len(data['fact_inventory'])} rows with negative stock_quantity")

data["fact_picking_activity"]["pick_accuracy"] = data["fact_picking_activity"]["pick_accuracy"].clip(0, 100)
report("fact_picking_activity: clipped pick_accuracy to a valid 0-100 range")

# ---------------------------------------------------------------------------
# 7. Outlier handling (IQR-based capping on key numeric metrics)
# ---------------------------------------------------------------------------
report("\n--- Outlier Handling (IQR capping) ---")
def cap_outliers(df, col):
    q1, q3 = df[col].quantile([0.25, 0.75])
    iqr = q3 - q1
    lower, upper = q1 - 3 * iqr, q3 + 3 * iqr
    n_out = ((df[col] < lower) | (df[col] > upper)).sum()
    df[col] = df[col].clip(lower, upper)
    return df, n_out

for name, col in [
    ("fact_picking_activity", "picking_time_minutes"),
    ("fact_picking_activity", "travel_distance_meters"),
    ("fact_orders", "order_cycle_time"),
]:
    data[name], n_out = cap_outliers(data[name], col)
    report(f"{name}.{col}: capped {n_out} extreme outlier(s) at 3x IQR bounds")

# ---------------------------------------------------------------------------
# 8. Referential integrity validation
# ---------------------------------------------------------------------------
report("\n--- Relationship Validation ---")
checks = [
    ("fact_inventory", "product_id", "dim_product", "product_id"),
    ("fact_inventory", "location_id", "dim_location", "location_id"),
    ("fact_orders", "picker_id", "dim_picker", "picker_id"),
    ("fact_order_items", "order_id", "fact_orders", "order_id"),
    ("fact_order_items", "product_id", "dim_product", "product_id"),
    ("fact_picking_activity", "order_id", "fact_orders", "order_id"),
    ("fact_picking_activity", "product_id", "dim_product", "product_id"),
    ("fact_picking_activity", "location_id", "dim_location", "location_id"),
]
all_valid = True
for child, fk, parent, pk in checks:
    valid_keys = set(data[parent][pk])
    orphans = (~data[child][fk].isin(valid_keys)).sum()
    status = "OK" if orphans == 0 else "BROKEN"
    if orphans:
        all_valid = False
    report(f"{child}.{fk} -> {parent}.{pk}: {orphans} orphan rows [{status}]")

report(f"\nOverall referential integrity: {'PASSED' if all_valid else 'FAILED'}")

# ---------------------------------------------------------------------------
# Save cleaned tables
# ---------------------------------------------------------------------------
for name, df in data.items():
    df.to_csv(os.path.join(PROC_DIR, f"{name}.csv"), index=False)

with open(os.path.join(PROC_DIR, "cleaning_log.txt"), "w") as f:
    f.write("\n".join(log))

print("-" * 60)
print(f"Cleaned files written to: {PROC_DIR}")
print("Cleaning log saved to: data/processed/cleaning_log.txt")
print("=" * 60)
