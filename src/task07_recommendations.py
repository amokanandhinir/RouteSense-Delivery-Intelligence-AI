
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
completed = pd.read_csv(DATA_DIR / "delivery_accuracy_report.csv")

# Recalculate using the completed delivery records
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
# 2. LOAD COMPARISON REPORTS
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

# --------------------------------------------------
# 3. FOLLOW ONE DELIVERY THROUGH THE PROJECT
# --------------------------------------------------

delivery_id = "RS001"

original_trip = original[
    original["Delivery_ID"] == delivery_id
].copy()

cleaned_trip = cleaned[
    cleaned["Delivery_ID"] == delivery_id
].copy()

accuracy_trip = completed[
    completed["Delivery_ID"] == delivery_id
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
    print("Warning: RS001 not found in completed accuracy report.")

# --------------------------------------------------
# 4. PREPARE RECOMMENDATIONS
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
# 5. CREATE PERFORMANCE SUMMARY
# --------------------------------------------------

summary = pd.DataFrame([
    ("Original_Deliveries", total_original),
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
# 6. CREATE AUDIT TRAIL
# --------------------------------------------------

audit = pd.DataFrame([
    ("Original dataset", "deliverydata.csv",
     total_original, "Original records preserved"),

    ("Cleaned dataset", "cleaned_delivery_data.csv",
     total_cleaned, "Cleaning decisions recorded"),

    ("Accuracy analysis", "delivery_accuracy_report.csv",
     total_completed, "Completed trips with valid times"),

    ("Excluded records", "Task 5 excluded cases",
     excluded, "Unfinished, cancelled or invalid-time records"),

    ("Task 5 city comparison", "task5_city_comparison.csv",
     len(city_report), "City-wise ETA comparison"),

    ("Task 5 method comparison", "task5_method_comparison.csv",
     len(method_report), "Delivery-method ETA comparison"),

    ("Task 6 experiments", "task6_experiment_comparison.csv",
     len(experiment_report), "Controlled changes tested")
], columns=[
    "Project_Stage", "Source_File",
    "Records_or_Rows", "Purpose"
])

audit.to_csv(
    DATA_DIR / "task7_audit_trail.csv",
    index=False
)

# --------------------------------------------------
# 7. CREATE REPRODUCTION GUIDE
# --------------------------------------------------

guide = f"""
ROUTESENSE - TASK 07
REPRODUCTION GUIDE

1. DATASETS
Original dataset: deliverydata.csv
Original records: {total_original}

Cleaned dataset: cleaned_delivery_data.csv
Cleaned records: {total_cleaned}

2. CLEANING DECISIONS
The original dataset was preserved.
Exact duplicate and invalid records were checked.
Unfinished and cancelled records were retained.
Missing actual delivery times were not invented.
Unusually long deliveries were retained for investigation.

3. ACCURACY ANALYSIS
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
Only completed deliveries with valid positive actual and estimated
times were included in ETA accuracy calculations.

Unfinished and cancelled deliveries were excluded because they
do not represent completed delivery durations.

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
# 8. CREATE VIDEO OUTLINE
# --------------------------------------------------

video_outline = """
ROUTESENSE - TASK 07 VIDEO PRESENTATION
Suggested duration: 12 minutes

0:00 - 1:00
Introduce RouteSense and Asha's delivery service.
Explain the objective of improving delivery-time estimates.

1:00 - 2:30
Show the original dataset.
Explain its columns, 500 records and the two service cities.

2:30 - 4:00
Show Task 3 and Task 4.
Explain missing values, duplicate checks, unusual trips
and why original records were preserved.

4:00 - 5:30
Show the cleaned dataset and cleaning decision files.
Explain unfinished, cancelled, unresolved and verified records.

5:30 - 7:30
Show Task 5.
Explain the 390 completed trips, MAE, signed error,
city comparison and delivery-method comparison.

7:30 - 9:00
Follow delivery RS001.
Show its original record, cleaned record and accuracy result.
Explain the estimate, actual duration and error.

9:00 - 10:30
Show Task 6 experiments.
Explain the changed estimate, seconds conversion
and duplicate-record experiment.

10:30 - 11:30
Present recommendations to Asha.
Explain what she should continue, change and investigate.

11:30 - 12:00
Explain project limitations and final conclusion.
"""

(DATA_DIR / "task7_video_outline.txt").write_text(
    video_outline, encoding="utf-8"
)

# --------------------------------------------------
# 9. DISPLAY FINAL RESULTS
# --------------------------------------------------

print("=" * 60)
print("ROUTE SENSE - TASK 07: RECOMMENDATIONS TO ASHA")
print("=" * 60)

print("\nDATASET SUMMARY")
print("Original records:", total_original)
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
print("6. task7_video_outline.txt")

print("\nTASK 07 COMPLETED")
