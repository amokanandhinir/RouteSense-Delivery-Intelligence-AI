import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="RouteSense Dashboard",
    page_icon="🚚",
    layout="wide"
)

st.title("🚚 RouteSense")
st.subheader("Delivery Intelligence Business Dashboard")

st.write(
    "Analyse sales, orders, delivery operations "
    "and delivery-time performance."
)

# --------------------------------
# LOAD REPORT FILES
# --------------------------------

ROOT = Path(__file__).resolve().parent
REPORT_DIR = ROOT / "reports"


@st.cache_data
def load_report(filename):
    path = REPORT_DIR / filename

    if not path.exists():
        st.error(f"Missing report file: {path}")
        st.stop()

    return pd.read_csv(path)


sales_summary = load_report("sales_summary_report.csv")
product_sales = load_report("product_wise_sales_report.csv")
city_sales = load_report("city_wise_sales_report.csv")
order_summary = load_report("order_summary_report.csv")
product_orders = load_report("product_wise_order_report.csv")
delivery_summary = load_report("delivery_summary_report.csv")
city_delivery = load_report("city_wise_delivery_report.csv")
method_delivery = load_report("delivery_method_report.csv")
performance_summary = load_report("delivery_performance_summary.csv")
city_performance = load_report("city_wise_performance_report.csv")
individual_performance = load_report("individual_delivery_performance.csv")


# --------------------------------
# HELPER FUNCTIONS
# --------------------------------

def get_value(report, metric):
    result = report.loc[
        report["Metric"].astype(str).str.strip() == metric,
        "Value"
    ]

    if result.empty:
        return 0.0

    return pd.to_numeric(result.iloc[0], errors="coerce")


def get_metric(metric):
    return get_value(performance_summary, metric)


def download_report(data, filename):
    st.download_button(
        label=f"⬇ Download {filename}",
        data=data.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv"
    )


# --------------------------------
# MAIN BUSINESS METRICS
# --------------------------------

total_orders = get_value(order_summary, "Total Orders")
completed = get_value(delivery_summary, "Completed Deliveries")
revenue = get_value(sales_summary, "Recognized Revenue")

mae = get_metric("MAE")
rmse = get_metric("RMSE")

unfinished = get_value(order_summary, "Unfinished Orders")
cancelled = get_value(order_summary, "Cancelled Orders")

st.markdown("## 📊 Business Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Orders", f"{total_orders:,.0f}")
col2.metric("Recognized Revenue", f"₹{revenue:,.0f}")
col3.metric("Completed Deliveries", f"{completed:,.0f}")
col4.metric("Average Error (MAE)", f"{mae:.2f} min")

col5, col6, col7 = st.columns(3)

col5.metric("Unfinished Orders", f"{unfinished:,.0f}")
col6.metric("Cancelled Orders", f"{cancelled:,.0f}")
col7.metric("RMSE", f"{rmse:.2f} min")

st.divider()


# --------------------------------
# DASHBOARD TABS
# --------------------------------

sales_tab, order_tab, delivery_tab, performance_tab, insights_tab = st.tabs([
    "💰 Sales Analysis",
    "📦 Order Analysis",
    "🚚 Delivery Analysis",
    "⏱ Performance",
    "💡 Business Insights"
])


# --------------------------------
# TAB 1: SALES ANALYSIS
# --------------------------------

with sales_tab:

    st.header("Sales Analysis")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Product-wise Sales")

        chart = product_sales.set_index("Product_Type")[["Total_Sales"]]
        st.bar_chart(chart)

    with col2:
        st.subheader("City-wise Sales")

        chart = city_sales.set_index("City")[["Total_Sales"]]
        st.bar_chart(chart)

    st.subheader("Sales Summary")
    st.dataframe(sales_summary, width="stretch")

    st.subheader("Product-wise Sales Details")
    st.dataframe(product_sales, width="stretch")

    st.subheader("City-wise Sales Details")
    st.dataframe(city_sales, width="stretch")

    download_report(sales_summary, "sales_summary_report.csv")


# --------------------------------
# TAB 2: ORDER ANALYSIS
# --------------------------------

with order_tab:

    st.header("Order Analysis")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Order Status Distribution")

        status_data = order_summary[
            order_summary["Metric"].isin([
                "Completed Orders",
                "Unfinished Orders",
                "Cancelled Orders"
            ])
        ].copy()

        status_data["Metric"] = status_data["Metric"].str.replace(
            " Orders", "", regex=False
        )

        st.bar_chart(status_data.set_index("Metric")[["Value"]])

    with col2:
        st.subheader("Product-wise Orders")

        chart = product_orders.set_index("Product_Type")[["Total_Orders"]]
        st.bar_chart(chart)

    st.subheader("Order Summary")
    st.dataframe(order_summary, width="stretch")

    st.subheader("Product-wise Order Details")
    st.dataframe(product_orders, width="stretch")

    download_report(order_summary, "order_summary_report.csv")


# --------------------------------
# TAB 3: DELIVERY ANALYSIS
# --------------------------------

with delivery_tab:

    st.header("Delivery Analysis")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("City-wise Delivery Status")

        city_chart = city_delivery.set_index("City")
        st.bar_chart(city_chart)

    with col2:
        st.subheader("Delivery Method Comparison")

        method_chart = method_delivery.set_index("Delivery_Method")
        st.bar_chart(method_chart)

    st.subheader("Delivery Summary")
    st.dataframe(delivery_summary, width="stretch")

    st.subheader("City-wise Delivery Report")
    st.dataframe(city_delivery, width="stretch")

    st.subheader("Delivery Method Report")
    st.dataframe(method_delivery,width="stretch")

    download_report(delivery_summary, "delivery_summary_report.csv")


# --------------------------------
# TAB 4: DELIVERY PERFORMANCE
# --------------------------------

with performance_tab:

    st.header("Delivery Performance Analysis")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Estimated vs Actual Time")

        time_chart = city_performance.set_index("City")[[
            "Average_Estimated_Time",
            "Average_Actual_Time"
        ]]

        st.bar_chart(time_chart)

    with col2:
        st.subheader("Delivery Error Distribution")

        fig, ax = plt.subplots(figsize=(8, 4))

        ax.hist(
            individual_performance["Difference"].dropna(),
            bins=15,
            edgecolor="black"
        )

        ax.axvline(
            0,
            linestyle="--",
            label="No Difference"
        )

        ax.set_xlabel("Actual - Estimated Time (Minutes)")
        ax.set_ylabel("Number of Deliveries")
        ax.legend()

        st.pyplot(fig)
        plt.close(fig)

    st.subheader("Performance Metrics")

    m1, m2, m3 = st.columns(3)

    m1.metric("MAE", f"{mae:.2f} min")
    m2.metric("RMSE", f"{rmse:.2f} min")
    m3.metric(
        "Average Time Difference",
        f"{get_metric('Average Time Difference'):.2f} min"
    )

    st.subheader("City-wise Performance")
    st.dataframe(city_performance, width="stretch")

    st.subheader("Individual Delivery Performance")

    # Filters
    if "City" in individual_performance.columns:

        cities = ["All"] + sorted(
            individual_performance["City"].dropna().unique().tolist()
        )

        selected_city = st.selectbox(
            "Filter by City",
            cities
        )

        filtered_data = individual_performance.copy()

        if selected_city != "All":
            filtered_data = filtered_data[
                filtered_data["City"] == selected_city
            ]

    else:
        filtered_data = individual_performance.copy()

    st.dataframe(filtered_data, width="stretch")

    download_report(
        filtered_data,
        "individual_delivery_performance.csv"
    )


# --------------------------------
# TAB 5: BUSINESS INSIGHTS
# --------------------------------

with insights_tab:

    st.header("💡 Business Insights")

    signed_error = get_metric("Average Time Difference")

    st.subheader("Delivery Performance Findings")

    if signed_error > 0:
        st.warning(
            f"Actual delivery duration exceeds the estimate by "
            f"{signed_error:.2f} minutes on average."
        )

    elif signed_error < 0:
        st.info(
            f"Estimates exceed actual delivery duration by "
            f"{abs(signed_error):.2f} minutes on average."
        )

    else:
        st.success("Average time difference is zero.")

    st.write(
        "The current MAE is "
        f"**{mae:.2f} minutes**. This represents the average "
        "absolute difference between estimated and actual "
        "delivery duration."
    )

    st.subheader("Recommendations")

    st.markdown("""
    1. Use historical completed delivery records for future estimates.
    2. Consider distance and traffic when estimating delivery time.
    3. Review delivery-method performance regularly.
    4. Investigate unusually long delivery records.
    5. Monitor underestimation to improve customer communication.
    6. Keep unfinished and cancelled orders separate from ETA accuracy calculations.
    7. Update estimates as more reliable delivery data becomes available.
    """)

    st.subheader("City-wise Performance Findings")
    st.dataframe(city_performance, width="stretch")

    st.subheader("Delivery Method Findings")
    st.dataframe(method_delivery, width="stretch")


# --------------------------------
# FOOTER
# --------------------------------

st.divider()

st.caption(
    "RouteSense | Delivery Intelligence AI | "
    "Developed using Python, Pandas, Matplotlib and Streamlit."
)

st.caption(
    "Note: This dashboard uses synthetic delivery data "
    "and simulated sales data for analysis."
)