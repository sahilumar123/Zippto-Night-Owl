
import streamlit as st
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_ROOT / "data" / "processed"
RAW_PATH = PROJECT_ROOT / "data" / "raw"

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
# 2. LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_data():

    orders = pd.read_csv(DATA_PATH / "delivered_orders.csv")

    orders["created_at_ist"] = pd.to_datetime(
        orders["created_at_ist"]
    )

    orders["order_date"] = pd.to_datetime(
        orders["order_date"]
    )

    orders["week_start"] = (
        orders["order_date"]
        - pd.to_timedelta(
            orders["order_date"].dt.weekday,
            unit="D"
        )
    )

    assignments = pd.read_csv(
        RAW_PATH / "experiment_assignment.csv"
    )

    orders = orders.merge(
        assignments[["customer_id", "experiment_group"]],
        on="customer_id",
        how="left"
    )

    return orders


try:
    orders = load_data()
    st.success(f"Successfully loaded {len(orders):,} delivered orders.")

except Exception as error:
    st.error(f"Unable to load data: {error}")
    st.stop()

# --------------------------------------------------
# 3. SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.title("Dashboard Filters")

cities = ["All Cities"] + sorted(
    orders["city_clean"].dropna().unique().tolist()
)

selected_city = st.sidebar.selectbox(
    "City",
    cities
)

hour_range = st.sidebar.slider(
    "Hour Range",
    0,
    23,
    (0, 23)
)

weeks = sorted(orders["week_start"].dropna().unique())

week_options = ["All Weeks"] + [
    pd.Timestamp(week).strftime("%d %b %Y")
    for week in weeks
]

selected_week = st.sidebar.selectbox(
    "Week",
    week_options
)

groups = ["All Groups"] + sorted(
    orders["experiment_group"].dropna().unique().tolist()
)

selected_group = st.sidebar.selectbox(
    "Experiment Group",
    groups
)

# --------------------------------------------------
# 4. APPLY FILTERS
# --------------------------------------------------

filtered_orders = orders.copy()

if selected_city != "All Cities":
    filtered_orders = filtered_orders[
        filtered_orders["city_clean"] == selected_city
    ]

filtered_orders = filtered_orders[
    filtered_orders["order_hour"].between(
        hour_range[0],
        hour_range[1]
    )
]

if selected_week != "All Weeks":
    selected_date = pd.to_datetime(
        selected_week,
        format="%d %b %Y"
    )

    filtered_orders = filtered_orders[
        filtered_orders["week_start"] == selected_date
    ]

if selected_group != "All Groups":
    filtered_orders = filtered_orders[
        filtered_orders["experiment_group"] == selected_group
    ]

# --------------------------------------------------
# 5. KPI CARDS
# --------------------------------------------------

st.divider()
st.header("📊 Key Performance Indicators")

total_orders = len(filtered_orders)

night_orders = filtered_orders[
    filtered_orders["order_hour"].between(0, 3)
]

day_orders = filtered_orders[
    ~filtered_orders["order_hour"].between(0, 3)
]

night_share = (
    len(night_orders) / total_orders * 100
    if total_orders > 0 else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Delivered Orders", f"{total_orders:,}")
col2.metric("Night Orders", f"{len(night_orders):,}")
col3.metric("Day Orders", f"{len(day_orders):,}")
col4.metric("Night Share", f"{night_share:.2f}%")

# --------------------------------------------------
# 6. NIGHT VS DAY PROFITABILITY
# --------------------------------------------------

st.divider()
st.header("💰 Night vs Day Profitability")

col1, col2, col3 = st.columns(3)

col1.metric("Day CM / Order", "₹94.88")
col2.metric("Night CM / Order", "-₹24.36")
col3.metric("Difference", "-₹119.24")

profitability = pd.DataFrame({
    "Period": ["Day", "Night"],
    "CM per Order": [94.88, -24.36]
})

st.bar_chart(
    profitability,
    x="Period",
    y="CM per Order"
)

st.caption(
    "Contribution margin includes revenue, discounts, "
    "rider costs, packaging, refunds and applicable "
    "night store costs. These are overall verified results, "
    "not recalculated for the current sidebar filters."
)

# --------------------------------------------------
# 7. HOURLY ORDER TREND
# --------------------------------------------------

st.divider()
st.header("🕒 Hourly Order Distribution")

hourly_orders = (
    filtered_orders
    .groupby("order_hour")
    .size()
    .reset_index(name="Orders")
)

st.bar_chart(
    hourly_orders,
    x="order_hour",
    y="Orders"
)

# --------------------------------------------------
# 8. CITY-WISE NET GMV
# --------------------------------------------------

st.divider()
st.header("🏙️ City-wise Net GMV Since Launch")

city_gmv = pd.DataFrame({
    "City": [
        "Bengaluru",
        "Mumbai",
        "Gurugram",
        "Hyderabad"
    ],
    "Net GMV (₹)": [
        32123771.74,
        29164027.49,
        17017372.66,
        16815852.52
    ]
})

st.bar_chart(
    city_gmv,
    x="City",
    y="Net GMV (₹)"
)

st.dataframe(city_gmv, use_container_width=True)

# --------------------------------------------------
# 9. CITY-WISE NIGHT PROFITABILITY
# --------------------------------------------------

st.divider()
st.header("🌃 City-wise Night Contribution Margin")

city_profitability = pd.DataFrame({
    "City": [
        "Hyderabad",
        "Gurugram",
        "Mumbai",
        "Bengaluru"
    ],
    "Night CM / Order (₹)": [
        -54.67,
        -53.49,
        -12.34,
        -4.69
    ]
})

st.bar_chart(
    city_profitability,
    x="City",
    y="Night CM / Order (₹)"
)

st.dataframe(
    city_profitability,
    use_container_width=True
)

# --------------------------------------------------
# 10. FREE DELIVERY EXPERIMENT
# --------------------------------------------------

st.divider()
st.header("🧪 Free Delivery Experiment")

experiment = pd.DataFrame({
    "Group": ["Control", "Free Delivery"],
    "Assigned Users": [20902, 21098],
    "Night Orders": [13589, 15754],
    "Orders per User": [0.6501, 0.7467],
    "Final CM per Order (₹)": [-23.19, -46.37]
})

col1, col2, col3 = st.columns(3)

col1.metric("Control Orders / User", "0.6501")
col2.metric("Free Delivery Orders / User", "0.7467")
col3.metric("Order Lift", "+14.85%")

st.bar_chart(
    experiment,
    x="Group",
    y="Orders per User"
)

st.dataframe(experiment, use_container_width=True)

st.info(
    "Free delivery increased Night orders per assigned user "
    "by 14.85%, but the free-delivery group had lower final "
    "contribution margin per order."
)

# --------------------------------------------------
# 11. IMPORTANT BUSINESS FINDINGS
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
    "Result": [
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

st.dataframe(
    answers,
    use_container_width=True,
    hide_index=True
)

# --------------------------------------------------
# 12. FILTERED ORDER EXPLORER
# --------------------------------------------------

st.divider()
st.header("🔍 Filtered Order Explorer")

st.write(
    f"Orders matching selected filters: "
    f"**{len(filtered_orders):,}**"
)

st.dataframe(
    filtered_orders.head(100),
    use_container_width=True,
    hide_index=True
)

# --------------------------------------------------
# 13. FINAL CONCLUSION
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
2. Investigate night store fixed costs and rider economics.
3. Avoid expanding free delivery without measuring profitability.
4. Preserve profitable daytime and late-night operations.
5. Monitor Night repeat customers while improving unit economics.
""")


