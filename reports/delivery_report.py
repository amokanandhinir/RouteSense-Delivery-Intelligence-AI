
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# --------------------------------
# 1. DEFINE PROJECT DIRECTORIES
# --------------------------------

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
REPORT_DIR = ROOT / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------
# 2. LOAD BOTH DATASETS
# --------------------------------

sales_df = pd.read_csv(DATA_DIR / "sales.csv")
delivery_df = pd.read_csv(DATA_DIR / "cleaned_delivery_data.csv")

# --------------------------------
# 3. DELIVERY SUMMARY FROM SALES DATA
# --------------------------------

total_deliveries = len(sales_df)

completed = (
    sales_df["Delivery_Status"] == "Completed"
).sum()

unfinished = (
    sales_df["Delivery_Status"] == "Unfinished"
).sum()

cancelled = (
    sales_df["Delivery_Status"] == "Cancelled"
).sum()

delivery_summary = pd.DataFrame({
    "Metric": [
        "Total Deliveries",
        "Completed Deliveries",
        "Unfinished Deliveries",
        "Cancelled Deliveries"
    ],
    "Value": [
        total_deliveries,
        completed,
        unfinished,
        cancelled
    ]
})

# --------------------------------
# 4. CITY-WISE DELIVERY REPORT
# --------------------------------

city_report = pd.crosstab(
    sales_df["City"],
    sales_df["Delivery_Status"]
).reset_index()

# --------------------------------
# 5. DELIVERY METHOD REPORT
# --------------------------------

method_report = pd.crosstab(
    sales_df["Delivery_Method"],
    sales_df["Delivery_Status"]
).reset_index()

# --------------------------------
# 6. DELIVERY STATUS PERCENTAGE
# --------------------------------

status_percentage = pd.DataFrame({
    "Delivery_Status": [
        "Completed",
        "Unfinished",
        "Cancelled"
    ],
    "Percentage": [
        completed / total_deliveries * 100,
        unfinished / total_deliveries * 100,
        cancelled / total_deliveries * 100
    ]
})

# --------------------------------
# 7. DELIVERY TIME ANALYSIS
# --------------------------------

delivery_df["Delivery_Difference"] = (
    delivery_df["Actual_Delivery_Time_Min"] -
    delivery_df["Initial_Estimated_Time_Min"]
)

valid_delivery = delivery_df[
    delivery_df["Actual_Delivery_Time_Min"].notna()
].copy()

average_estimated_time = valid_delivery[
    "Initial_Estimated_Time_Min"
].mean()

average_actual_time = valid_delivery[
    "Actual_Delivery_Time_Min"
].mean()

average_delay = valid_delivery[
    "Delivery_Difference"
].mean()

delayed = (
    valid_delivery["Delivery_Difference"] > 0
).sum()

on_time = (
    valid_delivery["Delivery_Difference"] <= 0
).sum()

eta_report = pd.DataFrame({
    "Metric": [
        "Total Original Delivery Records",
        "Records with Actual Time",
        "Average Estimated Time",
        "Average Actual Time",
        "Average Delivery Difference",
        "Delayed Deliveries",
        "On-Time or Early Deliveries"
    ],
    "Value": [
        len(delivery_df),
        len(valid_delivery),
        round(average_estimated_time, 2),
        round(average_actual_time, 2),
        round(average_delay, 2),
        delayed,
        on_time
    ]
})

# --------------------------------
# 8. CITY-WISE BUSINESS REPORT
# --------------------------------

city_business_report = sales_df.groupby("City").agg(
    Total_Deliveries=("Delivery_ID", "count"),
    Total_Delivery_Charges=("Delivery_Charge", "sum"),
    Total_Order_Value=("Order_Value", "sum"),
    Total_Recognized_Revenue=("Recognized_Revenue", "sum")
).reset_index()

# --------------------------------
# 9. DELIVERY METHOD BUSINESS REPORT
# --------------------------------

method_business_report = sales_df.groupby(
    "Delivery_Method"
).agg(
    Total_Deliveries=("Delivery_ID", "count"),
    Average_Distance=("Distance_KM", "mean"),
    Total_Delivery_Charges=("Delivery_Charge", "sum")
).reset_index()

# --------------------------------
# 10. SAVE CSV REPORTS
# --------------------------------

reports = {
    "delivery_summary_report.csv": delivery_summary,
    "city_wise_delivery_report.csv": city_report,
    "delivery_method_report.csv": method_report,
    "delivery_status_percentage.csv": status_percentage,
    "eta_accuracy_report.csv": eta_report,
    "city_delivery_business_report.csv": city_business_report,
    "delivery_method_business_report.csv": method_business_report
}

for filename, report in reports.items():
    report.to_csv(
        REPORT_DIR / filename,
        index=False
    )

# --------------------------------
# VISUALIZATION 1: DELIVERY STATUS
# --------------------------------

plt.figure(figsize=(7, 7))

plt.pie(
    [completed, unfinished, cancelled],
    labels=["Completed", "Unfinished", "Cancelled"],
    autopct="%1.1f%%",
    startangle=90
)

plt.title("Delivery Status Distribution")
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "delivery_status_chart.png"
)

plt.show()

# --------------------------------
# VISUALIZATION 2: CITY-WISE DELIVERY
# --------------------------------

pd.crosstab(
    sales_df["City"],
    sales_df["Delivery_Status"]
).plot(
    kind="bar",
    figsize=(9, 6)
)

plt.title("City-wise Delivery Status")
plt.xlabel("City")
plt.ylabel("Number of Deliveries")
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "city_wise_delivery_chart.png"
)

plt.show()

# --------------------------------
# VISUALIZATION 3: DELIVERY METHOD
# --------------------------------

pd.crosstab(
    sales_df["Delivery_Method"],
    sales_df["Delivery_Status"]
).plot(
    kind="bar",
    figsize=(9, 6)
)

plt.title("Delivery Method Comparison")
plt.xlabel("Delivery Method")
plt.ylabel("Number of Deliveries")
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "delivery_method_chart.png"
)

plt.show()

# --------------------------------
# VISUALIZATION 4: ETA COMPARISON
# --------------------------------

plt.figure(figsize=(8, 5))

plt.bar(
    ["Estimated Time", "Actual Time"],
    [average_estimated_time, average_actual_time]
)

plt.title("Estimated vs Actual Delivery Time")
plt.ylabel("Time (Minutes)")
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "eta_comparison_chart.png"
)

plt.show()

# --------------------------------
# 11. FINAL OUTPUT
# --------------------------------

print("\nDELIVERY REPORT GENERATED SUCCESSFULLY")
print("--------------------------------------")

print("\nDelivery Summary:")
print(delivery_summary)

print("\nCity-wise Delivery Report:")
print(city_report)

print("\nDelivery Method Report:")
print(method_report)

print("\nDelivery Status Percentage:")
print(status_percentage)

print("\nETA Accuracy Report:")
print(eta_report)

print("\nCity-wise Business Report:")
print(city_business_report)

print("\nDelivery Method Business Report:")
print(method_business_report)

print("\nAll reports and charts saved successfully!")
