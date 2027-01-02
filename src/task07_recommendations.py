
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

# --------------------------------------------------
# 1. LOAD PROJECT DATA
# --------------------------------------------------

original = pd.read_csv(DATA_DIR / "uncleaned_deliverydata.csv")
cleaned = pd.read_csv(DATA_DIR / "cleaned_delivery_data.csv")

# Use the latest cleaned dataset as the source of truth
completed = cleaned.copy()

# Standardize delivery status
completed["Delivery_Status"] = (
    completed["Delivery_Status"].astype(str).str.strip().str.title()
)

# Convert time columns to numeric values
completed["Actual_Delivery_Time_Min"] = pd.to_numeric(
    completed["Actual_Delivery_Time_Min"], errors="coerce"
)

completed["Initial_Estimated_Time_Min"] = pd.to_numeric(
    completed["Initial_Estimated_Time_Min"], errors="coerce"
)

# Select completed deliveries with valid positive times
completed = completed[
    (completed["Delivery_Status"] == "Completed")
    & (completed["Actual_Delivery_Time_Min"] > 0)
    & (completed["Initial_Estimated_Time_Min"] > 0)
].copy()

# --------------------------------------------------
# 2. CALCULATE OVERALL PERFORMANCE
# --------------------------------------------------

completed["Difference"] = (
    completed["Actual_Delivery_Time_Min"]
    - completed["Initial_Estimated_Time_Min"]
)

completed["Absolute_Error"] = completed["Difference"].abs()

diff = completed["Difference"]

total_original = len(original)
total_cleaned = len(cleaned)
total_completed = len(completed)

mae = float(diff.abs().mean())
mse = float((diff ** 2).mean())
rmse = float(np.sqrt(mse))
avg_diff = float(diff.mean())

under = int((diff > 0).sum())
over = int((diff < 0).sum())
exact = int((diff == 0).sum())

excluded = total_cleaned - total_completed

# --------------------------------------------------
# 3. LOAD COMPARISON REPORTS
# --------------------------------------------------

city_file = DATA_DIR / "task5_city_comparison.csv"
method_file = DATA_DIR / "task5_method_comparison.csv"
experiment_file = DATA_DIR / "task6_experiment_comparison.csv"

city_report = (
    pd.read_csv(city_file) if city_file.exists()
    else pd.DataFrame()
)

method_report = (
    pd.read_csv(method_file) if method_file.exists()
    else pd.DataFrame()
)

experiment_report = (
    pd.read_csv(experiment_file) if experiment_file.exists()
    else pd.DataFrame()
)

# Check whether comparison reports use the same number of trips
if not city_report.empty and "Trips_Used" in city_report.columns:
    city_total = int(city_report["Trips_Used"].sum())

    if city_total != total_completed:
        print(
            "WARNING: City comparison total does not match "
            "the overall completed trip count."
        )

if not method_report.empty and "Trips_Used" in method_report.columns:
    method_total = int(method_report["Trips_Used"].sum())

    if method_total != total_completed:
        print(
            "WARNING: Delivery method comparison total does not match "
            "the overall completed trip count."
        )

# --------------------------------------------------
# 4. FOLLOW ONE DELIVERY THROUGH THE PROJECT
# --------------------------------------------------

delivery_id = "RS001"

original_trip = original[
    original["Delivery_ID"].astype(str).str.strip() == delivery_id
].copy()

accuracy_trip = completed[
    completed["Delivery_ID"].astype(str).str.strip() == delivery_id
].copy()

if original_trip.empty:
    print("Warning: RS001 not found in original dataset.")

if not accuracy_trip.empty:
    trip = accuracy_trip.iloc[0]

    trip_actual = trip["Actual_Delivery_Time_Min"]
    trip_estimate = trip["Initial_Estimated_Time_Min"]
    trip_error = trip_actual - trip_estimate

    trip_result = {
        "Delivery_ID": delivery_id,
        "Estimated_Time_Min": trip_estimate,
        "Actual_Time_Min": trip_actual,
        "Signed_Error_Min": trip_error,
        "Absolute_Error_Min": abs(trip_error),
        "Result": (
            "Underestimated" if trip_error > 0
            else "Overestimated" if trip_error < 0
            else "Exactly estimated"
        )
    }

    pd.DataFrame([trip_result]).to_csv(
        DATA_DIR / "task7_delivery_trace.csv",
        index=False
    )

else:
    trip_result = None
    print("Warning: RS001 not found in completed delivery records.")

# --------------------------------------------------
# 5. PREPARE RECOMMENDATIONS
# --------------------------------------------------

recommendations = [
    "Use historical completed delivery records when preparing new estimates.",
    "Consider traffic level, delivery distance and delivery method.",
    "Review bicycle delivery estimates because their MAE was higher than scooter delivery MAE in this dataset.",
    "Monitor underestimation because actual delivery times exceeded estimates in more completed trips.",
    "Investigate unusually long trips using rider records and GPS information.",
    "Keep unfinished and cancelled deliveries separate from completed-trip ETA accuracy calculations.",
    "Check duplicate records and missing values before future analysis.",
    "Update the estimation process as more reliable delivery records become available."
]

if avg_diff > 0:
    recommendations.append(
        f"The overall signed error is positive ({avg_diff:.2f} minutes). "
        "Review how estimates allow for additional delivery time."
    )

elif avg_diff < 0:
    recommendations.append(
        "The overall signed error is negative. Review whether estimates allow too much time."
    )

recommendation_df = pd.DataFrame({
    "Recommendation": recommendations
})

recommendation_df.to_csv(
    DATA_DIR / "asha_recommendation_report.csv",
    index=False
)

# --------------------------------------------------
# 6. CREATE PERFORMANCE SUMMARY
# --------------------------------------------------

summary = pd.DataFrame([
    ("Uncleaned_Deliveries", total_original),
    ("Cleaned_Deliveries", total_cleaned),
    ("Completed_Deliveries_Used", total_completed),
    ("Excluded_Deliveries", excluded),
    ("MAE_Minutes", round(mae, 4)),
    ("MSE", round(mse, 4)),
    ("RMSE_Minutes", round(rmse, 4)),
    ("Average_Signed_Error_Minutes", round(avg_diff, 4)),
    ("Underestimated_Deliveries", under),
    ("Overestimated_Deliveries", over),
    ("Exactly_Estimated_Deliveries", exact)
], columns=["Metric", "Result"])

summary.to_csv(
    DATA_DIR / "task7_performance_summary.csv",
    index=False
)

# --------------------------------------------------
# 7. CREATE AUDIT TRAIL
# --------------------------------------------------

audit = pd.DataFrame([
    (
        "Uncleaned dataset",
        "uncleaned_deliverydata.csv",
        total_original,
        "Original simulated delivery records"
    ),
    (
        "Cleaned dataset",
        "cleaned_delivery_data.csv",
        total_cleaned,
        "Cleaned delivery records used as the source"
    ),
    (
        "Accuracy analysis",
        "cleaned_delivery_data.csv",
        total_completed,
        "Completed trips with valid positive actual and estimated times"
    ),
    (
        "Excluded records",
        "Cleaned dataset",
        excluded,
        "Records excluded from completed-trip ETA analysis"
    ),
    (
        "Task 5 city comparison",
        "task5_city_comparison.csv",
        len(city_report),
        "City-wise ETA comparison"
    ),
    (
        "Task 5 method comparison",
        "task5_method_comparison.csv",
        len(method_report),
        "Delivery-method ETA comparison"
    ),
    (
        "Task 6 experiments",
        "task6_experiment_comparison.csv",
        len(experiment_report),
        "Controlled changes tested"
    )
], columns=[
    "Project_Stage",
    "Source_File",
    "Records_or_Rows",
    "Purpose"
])

audit.to_csv(
    DATA_DIR / "task7_audit_trail.csv",
    index=False
)

# --------------------------------------------------
# 8. CREATE REPRODUCTION GUIDE
# --------------------------------------------------

guide = f"""
ROUTESENSE - TASK 07
REPRODUCTION GUIDE

1. DATASETS

Uncleaned dataset: uncleaned_deliverydata.csv
Uncleaned records: {total_original}

Cleaned dataset: cleaned_delivery_data.csv
Cleaned records: {total_cleaned}

2. CLEANING DECISIONS

The original {total_original} records were preserved in the
uncleaned dataset.

Invalid records were checked and removed during cleaning.
Unfinished and cancelled records were retained.
Missing actual delivery times were not invented.
Unusually long deliveries were retained for investigation.

3. ACCURACY ANALYSIS

The cleaned dataset was used as the source of truth.

Only completed deliveries with valid positive actual
and estimated times were included.

Completed trips used: {total_completed}
Other trips excluded: {excluded}

MAE: {mae:.4f} minutes
MSE: {mse:.4f}
RMSE: {rmse:.4f} minutes
Average signed error: {avg_diff:.4f} minutes

Underestimated: {under}
Overestimated: {over}
Exactly estimated: {exact}

4. EXCLUSION ASSUMPTIONS

Unfinished and cancelled deliveries were excluded because
they do not represent completed delivery durations.

Records with missing or non-positive actual or estimated
times were also excluded from ETA accuracy calculations.

5. TASK 6 EXPERIMENTS

One estimate was changed while keeping actual time fixed.
A time estimate was converted from minutes to seconds.
An exact duplicate record was added and then removed.

The original dataset was not changed by these experiments.

6. LIMITATIONS

The dataset is synthetic and represents a sample delivery service.
Actual delivery timestamps and GPS histories are not available.
The analysis identifies associations, not causes.
The average error should not be applied as an identical correction
to every future delivery.

7. REPRODUCTION

Run the scripts in task order:
Task 1, Task 2, Task 3, Task 4, Task 5, Task 6, Task 7.

Compare the generated CSV reports with the summary values above.
"""

(DATA_DIR / "task7_reproduction_guide.txt").write_text(
    guide, encoding="utf-8"
)

# --------------------------------------------------
# 9. DISPLAY FINAL RESULTS
# --------------------------------------------------

print("=" * 60)
print("ROUTE SENSE - TASK 07: RECOMMENDATIONS TO ASHA")
print("=" * 60)

print("\nDATASET SUMMARY")
print("Uncleaned records:", total_original)
print("Cleaned records:", total_cleaned)
print("Completed trips used:", total_completed)
print("Other trips excluded:", excluded)

print("\nOVERALL PERFORMANCE")
print("MAE:", round(mae, 2), "minutes")
print("MSE:", round(mse, 2))
print("RMSE:", round(rmse, 2), "minutes")
print("Average signed error:", round(avg_diff, 2), "minutes")
print("Underestimated:", under)
print("Overestimated:", over)
print("Exactly estimated:", exact)

print("\nDELIVERY TRACE:", delivery_id)

if trip_result:
    print(pd.DataFrame([trip_result]).to_string(index=False))

print("\nCITY COMPARISON")

if not city_report.empty:
    print(city_report.to_string(index=False))

print("\nDELIVERY METHOD COMPARISON")

if not method_report.empty:
    print(method_report.to_string(index=False))

print("\nRECOMMENDATIONS")

for i, item in enumerate(recommendations, 1):
    print(f"{i}. {item}")

print("\nFILES GENERATED:")
print("1. asha_recommendation_report.csv")
print("2. task7_performance_summary.csv")
print("3. task7_delivery_trace.csv")
print("4. task7_audit_trail.csv")
print("5. task7_reproduction_guide.txt")

print("\nTASK 07 COMPLETED")
