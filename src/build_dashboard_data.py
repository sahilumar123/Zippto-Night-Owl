from pathlib import Path
import pandas as pd
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED = PROJECT_ROOT / "data" / "processed"
RAW = PROJECT_ROOT / "data" / "raw"
OUTPUT = PROJECT_ROOT / "dashboard" / "data"

OUTPUT.mkdir(parents=True, exist_ok=True)

# Load the existing local datasets
orders = pd.read_csv(PROCESSED / "delivered_orders.csv")
refunds = pd.read_csv(PROCESSED / "refund_analysis.csv")
assignments = pd.read_csv(RAW / "experiment_assignment.csv")

# Standardise dates and numeric columns
orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], errors="coerce"
)
orders["order_date"] = pd.to_datetime(
    orders["order_date"], errors="coerce"
).dt.date

for col in ["gmv", "discount", "delivery_fee",
            "promised_minutes", "delivered_minutes"]:
    orders[col] = pd.to_numeric(orders[col], errors="coerce")

orders[["discount", "delivery_fee"]] = (
    orders[["discount", "delivery_fee"]].fillna(0)
)

# Add experiment group
orders = orders.merge(
    assignments[["customer_id", "experiment_group"]],
    on="customer_id",
    how="left"
)
orders["experiment_group"] = (
    orders["experiment_group"].fillna("Not assigned")
)

# City and hour-band labels
orders["city"] = (
    orders["city_clean"].fillna(orders["city_standardized"])
    .str.strip().str.title()
)

orders["order_hour"] = orders["created_at_ist"].dt.hour

def get_hour_band(hour):
    if 0 <= hour <= 3:
        return "Night"
    elif 4 <= hour <= 5:
        return "Early Morning"
    elif 6 <= hour <= 11:
        return "Morning"
    elif 12 <= hour <= 17:
        return "Afternoon"
    elif 18 <= hour <= 21:
        return "Evening"
    else:
        return "Late Night"

orders["hour_band"] = orders["order_hour"].apply(get_hour_band)

orders["week_start"] = (
    pd.to_datetime(orders["order_date"])
    - pd.to_timedelta(
        pd.to_datetime(orders["order_date"]).dt.weekday,
        unit="D"
    )
).dt.date

# Hourly rider cost from the verified cost schedule
rider_cost = {
    0: 58, 1: 58, 2: 58, 3: 58,
    4: 42, 5: 42,
    6: 34, 7: 34, 8: 34, 9: 34, 10: 34, 11: 34,
    12: 34, 13: 34, 14: 34, 15: 34, 16: 34, 17: 34,
    18: 34, 19: 34, 20: 34, 21: 34,
    22: 42, 23: 42
}

orders["rider_cost"] = orders["order_hour"].map(rider_cost)
orders["packaging_cost"] = 7.0

# Revenue and on-time delivery
orders["net_revenue"] = (
    0.22 * (orders["gmv"] - orders["discount"])
    + orders["delivery_fee"]
)

orders["on_time_orders"] = (
    orders["delivered_minutes"] <= orders["promised_minutes"]
).fillna(False).astype(int)

# Attach refunds to the original delivered order's date, city and hour band
order_lookup = orders[
    ["order_id", "city", "order_date", "week_start",
     "hour_band", "experiment_group"]
].drop_duplicates("order_id")

order_lookup = order_lookup.rename(columns={
    "city": "original_city",
    "order_date": "original_order_date",
    "week_start": "original_week_start",
    "hour_band": "original_hour_band",
    "experiment_group": "original_experiment_group"
})

refunds = refunds.merge(
    order_lookup,
    left_on="original_order_id",
    right_on="order_id",
    how="left"
)

# Use the original delivered order's dimensions
refunds["city"] = refunds["original_city"]
refunds["order_date"] = refunds["original_order_date"]
refunds["week_start"] = refunds["original_week_start"]
refunds["hour_band"] = refunds["original_hour_band"]
refunds["experiment_group"] = refunds["original_experiment_group"]

for col in ["gmv", "discount", "delivery_fee"]:
    refunds[col] = pd.to_numeric(
        refunds[col], errors="coerce"
    ).fillna(0)

refunds["refund_impact"] = (
    0.22 * (refunds["gmv"] - refunds["discount"])
    + refunds["delivery_fee"]
)

refunds = refunds.dropna(
    subset=["city", "order_date", "hour_band"]
)

refund_totals = (
    refunds.groupby(
        ["city", "order_date", "week_start",
         "hour_band", "experiment_group"],
        as_index=False
    )["refund_impact"].sum()
)

# Aggregate orders: no customer IDs or order IDs in the output
group_columns = [
    "city", "order_date", "week_start",
    "hour_band", "experiment_group"
]

dashboard = (
    orders.groupby(group_columns, as_index=False)
    .agg(
        delivered_orders=("order_id", "count"),
        gross_gmv=("gmv", "sum"),
        discounts=("discount", "sum"),
        delivery_fees=("delivery_fee", "sum"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        on_time_orders=("on_time_orders", "sum")
    )
)

dashboard = dashboard.merge(
    refund_totals,
    on=group_columns,
    how="left"
)

dashboard["refund_impact"] = dashboard["refund_impact"].fillna(0)

# Include fixed store costs for every city-night,
# including nights with zero orders.
dates = pd.date_range(
    pd.to_datetime(orders["order_date"]).min(),
    pd.to_datetime(orders["order_date"]).max(),
    freq="D"
)

cities = sorted(orders["city"].dropna().unique())

store_nights = pd.MultiIndex.from_product(
    [cities, dates.date],
    names=["city", "order_date"]
).to_frame(index=False)

store_nights["fixed_store_cost"] = 4 * 2300

# Weekly repeat-customer aggregates; no customer IDs are exported
customer_orders = (
    orders.groupby(
        ["city", "week_start", "hour_band",
         "experiment_group", "customer_id"]
    )
    .size()
    .reset_index(name="customer_orders")
)

repeat_weekly = (
    customer_orders.groupby(
        ["city", "week_start", "hour_band", "experiment_group"],
        as_index=False
    )
    .agg(
        customers=("customer_id", "count"),
        repeat_customers=(
            "customer_orders",
            lambda x: (x >= 2).sum()
        )
    )
)

# Save only aggregated files to the dashboard folder
dashboard.to_csv(OUTPUT / "dashboard_orders.csv", index=False)
store_nights.to_csv(OUTPUT / "dashboard_store_nights.csv", index=False)
repeat_weekly.to_csv(OUTPUT / "customer_repeat_weekly.csv", index=False)

print("Dashboard aggregate files created successfully.")
print("Order aggregate rows:", len(dashboard))
print("Store-night rows:", len(store_nights))
print("Weekly repeat aggregate rows:", len(repeat_weekly))
print("Output folder:", OUTPUT)