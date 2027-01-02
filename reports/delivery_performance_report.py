
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# --------------------------------
# FILE PATHS
# --------------------------------

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
REPORT_DIR = ROOT / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------
# LOAD DELIVERY DATASET
# --------------------------------

df = pd.read_csv(DATA_DIR / "cleaned_delivery_data.csv")

# Keep only completed deliveries
completed_df = df[
    df["Delivery_Status"] == "Completed"
].copy()

# Remove records with missing time values for accurate performance calculations
missing_time_count = completed_df[
    ["Actual_Delivery_Time_Min", "Initial_Estimated_Time_Min"]
].isna().any(axis=1).sum()

completed_df = completed_df.dropna(
    subset=[
        "Actual_Delivery_Time_Min",
        "Initial_Estimated_Time_Min"
    ]
).copy()

# --------------------------------
# CALCULATE DELIVERY TIME DIFFERENCE
# --------------------------------

completed_df["Difference"] = (
    completed_df["Actual_Delivery_Time_Min"]
    - completed_df["Initial_Estimated_Time_Min"]
)

completed_df["Absolute_Error"] = completed_df["Difference"].abs()

# --------------------------------
# PERFORMANCE SUMMARY
# --------------------------------

mae = completed_df["Absolute_Error"].mean()

mse = (completed_df["Difference"] ** 2).mean()

rmse = mse ** 0.5

avg_estimated = completed_df[
    "Initial_Estimated_Time_Min"
].mean()

avg_actual = completed_df[
    "Actual_Delivery_Time_Min"
].mean()

avg_difference = completed_df["Difference"].mean()

underestimated = (completed_df["Difference"] > 0).sum()
overestimated = (completed_df["Difference"] < 0).sum()
accurate = (completed_df["Difference"] == 0).sum()

performance_summary = pd.DataFrame({
    "Metric": [
        "Completed Deliveries with Valid Times",
        "Completed Deliveries with Missing Times",
        "Average Estimated Time",
        "Average Actual Time",
        "Average Time Difference",
        "MAE",
        "MSE",
        "RMSE",
        "Underestimated Deliveries",
        "Overestimated Deliveries",
        "Accurate Deliveries"
    ],
    "Value": [
        len(completed_df),
        missing_time_count,
        avg_estimated,
        avg_actual,
        avg_difference,
        mae,
        mse,
        rmse,
        underestimated,
        overestimated,
        accurate
    ]
})

# --------------------------------
# CITY-WISE PERFORMANCE
# --------------------------------

city_report = completed_df.groupby("City").agg(
    Total_Deliveries=("Delivery_ID", "count"),
    Average_Estimated_Time=(
        "Initial_Estimated_Time_Min", "mean"
    ),
    Average_Actual_Time=(
        "Actual_Delivery_Time_Min", "mean"
    ),
    Average_Difference=("Difference", "mean")
).reset_index()

# --------------------------------
# SAVE CSV REPORTS
# --------------------------------

performance_summary.to_csv(
    REPORT_DIR / "delivery_performance_summary.csv",
    index=False
)

completed_df.to_csv(
    REPORT_DIR / "individual_delivery_performance.csv",
    index=False
)

city_report.to_csv(
    REPORT_DIR / "city_wise_performance_report.csv",
    index=False
)

# --------------------------------
# VISUALIZATION 1:
# Estimated vs Actual Delivery Time
# --------------------------------

plt.figure(figsize=(8, 5))

plt.bar(
    ["Estimated Time", "Actual Time"],
    [avg_estimated, avg_actual]
)

plt.title("Average Estimated vs Actual Delivery Time")
plt.xlabel("Time Category")
plt.ylabel("Time (Minutes)")
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "estimated_vs_actual_chart.png"
)

plt.show()

# --------------------------------
# VISUALIZATION 2:
# Delivery Error Distribution
# --------------------------------

plt.figure(figsize=(9, 5))

plt.hist(
    completed_df["Difference"],
    bins=15,
    edgecolor="black"
)

plt.axvline(
    0,
    linestyle="--",
    label="No Difference"
)

plt.title("Delivery Time Error Distribution")
plt.xlabel("Actual Time - Estimated Time (Minutes)")
plt.ylabel("Number of Deliveries")
plt.legend()
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "delivery_error_distribution.png"
)

plt.show()

# --------------------------------
# VISUALIZATION 3:
# City-wise Estimated vs Actual Time
# --------------------------------

plt.figure(figsize=(8, 5))

x = range(len(city_report))
width = 0.35

plt.bar(
    [i - width / 2 for i in x],
    city_report["Average_Estimated_Time"],
    width,
    label="Estimated Time"
)

plt.bar(
    [i + width / 2 for i in x],
    city_report["Average_Actual_Time"],
    width,
    label="Actual Time"
)

plt.xticks(list(x), city_report["City"])

plt.title("City-wise Estimated vs Actual Delivery Time")
plt.xlabel("City")
plt.ylabel("Time (Minutes)")
plt.legend()
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "city_wise_performance_chart.png"
)

plt.show()

# --------------------------------
# FINAL OUTPUT
# --------------------------------

print("DELIVERY PERFORMANCE REPORT GENERATED SUCCESSFULLY")
print("--------------------------------------------------")

print("\nPerformance Summary:")
print(performance_summary)

print("\nCity-wise Performance:")
print(city_report)

print("\nAll performance reports and charts saved successfully!")
