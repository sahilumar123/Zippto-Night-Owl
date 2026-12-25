
import streamlit as st
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_ROOT / "dashboard" / "data"

st.set_page_config(
    page_title="Zippto Night Owl",
    page_icon="🌙",
    layout="wide"
)

st.title("🌙 Zippto Night Owl")
st.subheader("Night Delivery Profitability Analysis")

st.markdown(
    "An analytical view of Zippto's midnight-to-4 AM "
    "delivery operations, unit economics and experiment results."
)

# --------------------------------------------------
# 2. LOAD AGGREGATED DATA
# --------------------------------------------------

@st.cache_data
def load_data():
    orders = pd.read_csv(DATA_PATH / "dashboard_orders.csv")
    store_nights = pd.read_csv(
        DATA_PATH / "dashboard_store_nights.csv"
    )
    repeat = pd.read_csv(
        DATA_PATH / "customer_repeat_weekly.csv"
    )

    for df in [orders, store_nights, repeat]:
     for col in ["order_date", "week_start"]:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")

        store_nights["order_date"] = pd.to_datetime(
    store_nights["order_date"],
    errors="coerce"
)

    store_nights["week_start"] = (
    store_nights["order_date"]
    - pd.to_timedelta(
        store_nights["order_date"].dt.weekday,
        unit="D"
    )

)

    # Allocate night fixed costs across experiment groups
    # according to each group's share of Night orders.
    night = orders[orders["hour_band"] == "Night"].copy()

    city_date_orders = (
        night.groupby(["city", "order_date"])["delivered_orders"]
        .sum()
        .reset_index(name="city_night_orders")
    )

    night = night.merge(
        city_date_orders,
        on=["city", "order_date"],
        how="left"
    )

    night = night.merge(
        store_nights,
        on=["city", "order_date"],
        how="left"
    )

    night["fixed_store_cost"] = (
        night["fixed_store_cost"].fillna(0)
    )

    night["fixed_store_cost"] = (
        night["fixed_store_cost"]
        * night["delivered_orders"]
        / night["city_night_orders"].replace(0, 1)
    )

    orders["fixed_store_cost"] = 0.0

    orders = orders.merge(
        night[
            ["city", "order_date", "experiment_group",
             "fixed_store_cost"]
        ],
        on=["city", "order_date", "experiment_group"],
        how="left",
        suffixes=("", "_night")
    )

    if "fixed_store_cost_night" in orders.columns:
        orders["fixed_store_cost"] = (
            orders["fixed_store_cost_night"].fillna(0)
        )
        orders.drop(columns=["fixed_store_cost_night"], inplace=True)

    return orders, store_nights, repeat


try:
    orders, store_nights, repeat = load_data()
    st.success(
        f"Successfully loaded {len(orders):,} aggregated records."
    )
except Exception as error:
    st.error(f"Unable to load dashboard data: {error}")
    st.stop()

# --------------------------------------------------
# 3. SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.title("Dashboard Filters")

cities = ["All Cities"] + sorted(orders["city"].dropna().unique())
selected_city = st.sidebar.selectbox("City", cities)

bands = [
    "All Hour Bands",
    "Night",
    "Early Morning",
    "Morning",
    "Afternoon",
    "Evening",
    "Late Night"
]
selected_band = st.sidebar.selectbox("Hour Band", bands)

weeks = sorted(orders["week_start"].dropna().unique())

week_labels = {
    pd.Timestamp(w).strftime("%d %b %Y"): w
    for w in weeks
}

week_options = ["All Weeks"] + list(week_labels.keys())
selected_week = st.sidebar.selectbox("Week", week_options)

groups = ["All Groups"] + sorted(
    orders["experiment_group"].dropna().unique()
)
selected_group = st.sidebar.selectbox("Experiment Group", groups)

# --------------------------------------------------
# 4. APPLY FILTERS
# --------------------------------------------------

filtered = orders.copy()

if selected_city != "All Cities":
    filtered = filtered[filtered["city"] == selected_city]

if selected_band != "All Hour Bands":
    filtered = filtered[filtered["hour_band"] == selected_band]

if selected_week != "All Weeks":
    filtered = filtered[
        filtered["week_start"] == week_labels[selected_week]
    ]

if selected_group != "All Groups":
    filtered = filtered[
        filtered["experiment_group"] == selected_group
    ]

# --------------------------------------------------
# 5. CALCULATE FILTERED METRICS
# --------------------------------------------------

total_orders = int(filtered["delivered_orders"].sum())

gross_gmv = filtered["gross_gmv"].sum()
discounts = filtered["discounts"].sum()
delivery_fees = filtered["delivery_fees"].sum()

net_revenue = filtered["net_revenue"].sum()
rider_cost = filtered["rider_cost"].sum()
packaging_cost = filtered["packaging_cost"].sum()
refund_impact = filtered["refund_impact"].sum()
# Include every city-night fixed cost, including zero-order nights.
if selected_band in ["All Hour Bands", "Night"]:
    selected_store_nights = store_nights.copy()

    if selected_city != "All Cities":
        selected_store_nights = selected_store_nights[
            selected_store_nights["city"] == selected_city
        ]

    if selected_week != "All Weeks":
        selected_store_nights = selected_store_nights[
            selected_store_nights["week_start"]
            == week_labels[selected_week]
        ]

    if selected_group == "All Groups":
        fixed_cost = selected_store_nights[
            "fixed_store_cost"
        ].sum()
    else:
        # Group-specific allocation is based on observed Night orders.
        fixed_cost = filtered["fixed_store_cost"].sum()
else:
    fixed_cost = 0

on_time_orders = filtered["on_time_orders"].sum()

contribution = (
    net_revenue
    + refund_impact
    - rider_cost
    - packaging_cost
    - fixed_cost
)

cm_per_order = contribution / total_orders if total_orders else 0
aov = gross_gmv / total_orders if total_orders else 0
on_time_rate = (
    on_time_orders / total_orders * 100 if total_orders else 0
)

# --------------------------------------------------
# 6. KEY PERFORMANCE INDICATORS
# --------------------------------------------------

st.divider()
st.header("📊 Key Performance Indicators")

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Delivered Orders", f"{total_orders:,}")
c2.metric("Gross GMV", f"₹{gross_gmv:,.0f}")
c3.metric("AOV", f"₹{aov:,.2f}")
c4.metric("On-Time Rate", f"{on_time_rate:.2f}%")
c5.metric("CM / Order", f"₹{cm_per_order:,.2f}")

st.caption(
    "Metrics above respond to the selected filters. "
    "Contribution margin includes revenue, refunds, rider costs, "
    "packaging and allocated Night store costs."
)

# --------------------------------------------------
# 7. PROFITABILITY BY HOUR BAND
# --------------------------------------------------

st.divider()
st.header("💰 Contribution Margin by Hour Band")

band_summary = (
    filtered.groupby("hour_band", as_index=False)
    .agg(
        Orders=("delivered_orders", "sum"),
        Revenue=("net_revenue", "sum"),
        Refund_Impact=("refund_impact", "sum"),
        Rider_Cost=("rider_cost", "sum"),
        Packaging_Cost=("packaging_cost", "sum"),
        Fixed_Cost=("fixed_store_cost", "sum")
    )
)

band_summary["Contribution"] = (
    band_summary["Revenue"]
    + band_summary["Refund_Impact"]
    - band_summary["Rider_Cost"]
    - band_summary["Packaging_Cost"]
    - band_summary["Fixed_Cost"]
)

band_summary["CM per Order"] = (
    band_summary["Contribution"]
    / band_summary["Orders"].replace(0, pd.NA)
)

st.bar_chart(
    band_summary,
    x="hour_band",
    y="CM per Order"
)

st.dataframe(band_summary, use_container_width=True, hide_index=True)

# --------------------------------------------------
# 8. CITY-WISE PERFORMANCE
# --------------------------------------------------

st.divider()
st.header("🏙️ City-wise Performance")

city_summary = (
    filtered.groupby("city", as_index=False)
    .agg(
        Orders=("delivered_orders", "sum"),
        GMV=("gross_gmv", "sum"),
        Revenue=("net_revenue", "sum"),
        Refund_Impact=("refund_impact", "sum"),
        Rider_Cost=("rider_cost", "sum"),
        Packaging_Cost=("packaging_cost", "sum"),
        Fixed_Cost=("fixed_store_cost", "sum"),
        On_Time=("on_time_orders", "sum")
    )
)

city_summary["Contribution"] = (
    city_summary["Revenue"]
    + city_summary["Refund_Impact"]
    - city_summary["Rider_Cost"]
    - city_summary["Packaging_Cost"]
    - city_summary["Fixed_Cost"]
)

city_summary["CM per Order"] = (
    city_summary["Contribution"]
    / city_summary["Orders"].replace(0, pd.NA)
)

st.bar_chart(city_summary, x="city", y="GMV")
st.dataframe(city_summary, use_container_width=True, hide_index=True)

# --------------------------------------------------
# 9. WEEKLY ORDER TREND
# --------------------------------------------------

st.divider()
st.header("📅 Weekly Order Trend")

weekly = (
    filtered.groupby("week_start", as_index=False)
    ["delivered_orders"].sum()
)

st.line_chart(
    weekly.set_index("week_start")["delivered_orders"]
)

# --------------------------------------------------
# 10. CUSTOMER REPEAT RATE
# --------------------------------------------------

st.divider()
st.header("🔁 Weekly Customer Repeat Rate")

repeat_filtered = repeat.copy()

if selected_city != "All Cities":
    repeat_filtered = repeat_filtered[
        repeat_filtered["city"] == selected_city
    ]

if selected_band != "All Hour Bands":
    repeat_filtered = repeat_filtered[
        repeat_filtered["hour_band"] == selected_band
    ]

if selected_week != "All Weeks":
    repeat_filtered = repeat_filtered[
        repeat_filtered["week_start"] == week_labels[selected_week]
    ]

if selected_group != "All Groups":
    repeat_filtered = repeat_filtered[
        repeat_filtered["experiment_group"] == selected_group
    ]

customer_count = repeat_filtered["customers"].sum()
repeat_count = repeat_filtered["repeat_customers"].sum()

repeat_rate = (
    repeat_count / customer_count * 100
    if customer_count else 0
)

r1, r2, r3 = st.columns(3)
r1.metric("Weekly Customer Count", f"{customer_count:,.0f}")
r2.metric("Repeat Customers", f"{repeat_count:,.0f}")
r3.metric("Weekly Repeat Rate", f"{repeat_rate:.2f}%")

st.caption(
    "Repeat rate is calculated within each city, week, hour band "
    "and experiment-group segment. It is not the overall 85.72% "
    "Night repeat rate from the full analysis."
)

# --------------------------------------------------
# 11. FILTERED AGGREGATED DRILL-DOWN
# --------------------------------------------------

st.divider()
st.header("🔍 Aggregated Performance Drill-Down")

st.write(
    f"Grouped records matching filters: **{len(filtered):,}**"
)

st.dataframe(
    filtered.sort_values(
        ["order_date", "city", "hour_band"]
    ),
    use_container_width=True,
    hide_index=True
)

# --------------------------------------------------
# 12. VERIFIED EXPERIMENT FINDINGS
# --------------------------------------------------

st.divider()
st.header("🧪 Free Delivery Experiment — Overall Findings")

experiment = pd.DataFrame({
    "Group": ["Control", "Free Delivery"],
    "Assigned Users": [20902, 21098],
    "Night Orders": [13589, 15754],
    "Orders per User": [0.6501, 0.7467],
    "Final CM per Order (₹)": [-23.19, -46.37]
})

e1, e2, e3 = st.columns(3)
e1.metric("Control Orders / User", "0.6501")
e2.metric("Free Delivery Orders / User", "0.7467")
e3.metric("Order Lift", "+14.85%")

st.bar_chart(experiment, x="Group", y="Orders per User")
st.dataframe(experiment, use_container_width=True, hide_index=True)

st.info(
    "Free delivery increased Night orders per assigned user by "
    "14.85%, but final contribution margin per order was lower "
    "in the free-delivery group. These are overall experiment "
    "results, not recalculated by the dashboard filters."
)

# --------------------------------------------------
# 13. BUSINESS FINDINGS
# --------------------------------------------------

st.divider()
st.header("📋 Answers to the 12 Business Questions")

answers = pd.DataFrame({
    "Question": [
        "Q1. Total delivered orders",
        "Q2. Highest city net GMV",
        "Q3. Night order share since launch",
        "Q4. Day AOV",
        "Q4. Night AOV",
        "Q5. Day on-time rate",
        "Q5. Night on-time rate",
        "Q6. Day CM per order",
        "Q6. Night CM per order",
        "Q7. Worst Night CM city",
        "Q8. Night repeat rate",
        "Q9. Day refund rate",
        "Q9. Night refund rate",
        "Q10. Extra duplicate rows removed",
        "Q11. Raw UTC timestamp rows",
        "Q12. Free-delivery order lift"
    ],
    "Verified Result": [
        "316,981",
        "Bengaluru",
        "16.89%",
        "₹575.30",
        "₹475.08",
        "66.58%",
        "80.31%",
        "₹94.88",
        "-₹24.36",
        "Hyderabad (-₹54.67)",
        "85.72%",
        "1.81%",
        "2.72%",
        "3,702",
        "102,224",
        "14.85%"
    ]
})

st.dataframe(answers, use_container_width=True, hide_index=True)

# --------------------------------------------------
# 14. BUSINESS RECOMMENDATION
# --------------------------------------------------

st.divider()
st.header("🎯 Business Recommendation")

st.warning(
    "Night delivery operations are currently loss-making "
    "at an average contribution margin of ₹24.36 per order."
)

st.markdown("""
**Key recommendations:**

1. Review Night operations in Hyderabad and Gurugram first.
2. Investigate Night store fixed costs and rider economics.
3. Avoid expanding free delivery without measuring profitability.
4. Preserve profitable daytime and late-night operations.
5. Monitor Night repeat customers while improving unit economics.
""")
