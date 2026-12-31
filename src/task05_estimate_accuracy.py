
from pathlib import Path
import pandas as pd
import numpy as np

# --------------------------------------------------
# PATH SETUP
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

df = pd.read_csv(DATA_DIR / "cleaned_delivery_data.csv")

print("=" * 60)
print("ROUTESENSE - TASK 05: ETA ACCURACY ANALYSIS")
print("=" * 60)

# --------------------------------------------------
# PREPARE DATA
# --------------------------------------------------

df = df.copy()

# Preserve an ID for every original record
if "Original_Row_ID" not in df.columns:
    df.insert(
        0,
        "Original_Row_ID",
        ["OR" + str(i).zfill(4) for i in range(1, len(df) + 1)]
    )

df["Actual_Delivery_Time_Min"] = pd.to_numeric(
    df["Actual_Delivery_Time_Min"], errors="coerce"
)

df["Initial_Estimated_Time_Min"] = pd.to_numeric(
    df["Initial_Estimated_Time_Min"], errors="coerce"
)

# --------------------------------------------------
# IDENTIFY TRIPS USED IN ACCURACY ANALYSIS
# --------------------------------------------------

completed = df["Delivery_Status"].astype(str).str.strip().str.lower() == "completed"

valid_times = (
    df["Actual_Delivery_Time_Min"].notna()
    & df["Initial_Estimated_Time_Min"].notna()
    & (df["Actual_Delivery_Time_Min"] > 0)
    & (df["Initial_Estimated_Time_Min"] > 0)
)

included = completed & valid_times

# --------------------------------------------------
# ANNOTATE EVERY TRIP
# --------------------------------------------------

df["Analysis_Status"] = "Excluded"
df["Exclusion_Reason"] = ""

df.loc[~completed, "Exclusion_Reason"] = (
    "Not completed - reported separately"
)

df.loc[
    completed & ~valid_times,
    "Exclusion_Reason"
] = "Completed trip with missing or invalid time"

df.loc[included, "Analysis_Status"] = "Included"
df.loc[included, "Exclusion_Reason"] = ""

# Signed error = Actual - Estimated
df["Signed_Error_Min"] = np.nan
df["Absolute_Error_Min"] = np.nan
df["Estimate_Result"] = "Not analysed"

df.loc[included, "Signed_Error_Min"] = (
    df.loc[included, "Actual_Delivery_Time_Min"]
    - df.loc[included, "Initial_Estimated_Time_Min"]
)

df.loc[included, "Absolute_Error_Min"] = (
    df.loc[included, "Signed_Error_Min"].abs()
)

df.loc[
    included & (df["Signed_Error_Min"] > 0),
    "Estimate_Result"
] = "Underestimated - too little time"

df.loc[
    included & (df["Signed_Error_Min"] < 0),
    "Estimate_Result"
] = "Overestimated - too much time"

df.loc[
    included & (df["Signed_Error_Min"] == 0),
    "Estimate_Result"
] = "Accurate estimate"

# --------------------------------------------------
# FLAG UNUSUALLY LONG TRIPS
# Keep these trips in the analysis.
# --------------------------------------------------

actual_values = df.loc[
    included, "Actual_Delivery_Time_Min"
]

if len(actual_values) > 0:
    q1 = actual_values.quantile(0.25)
    q3 = actual_values.quantile(0.75)
    iqr = q3 - q1
    unusual_threshold = q3 + (1.5 * iqr)

    df["Long_Trip_Flag"] = (
        included
        & (df["Actual_Delivery_Time_Min"] > unusual_threshold)
    )
else:
    unusual_threshold = np.nan
    df["Long_Trip_Flag"] = False

# --------------------------------------------------
# FUNCTION TO CALCULATE ACCURACY
# --------------------------------------------------

def calculate_accuracy(data, group_name):

    if len(data) == 0:
        return {
            "Group": group_name,
            "Trips_Used": 0,
            "Average_Signed_Error_Min": np.nan,
            "Average_Absolute_Error_Min": np.nan,
            "MAE_Min": np.nan,
            "MSE": np.nan,
            "RMSE_Min": np.nan,
            "Underestimated": 0,
            "Overestimated": 0,
            "Accurate": 0
        }

    errors = data["Signed_Error_Min"]

    return {
        "Group": group_name,
        "Trips_Used": len(data),
        "Average_Signed_Error_Min": round(errors.mean(), 2),
        "Average_Absolute_Error_Min": round(errors.abs().mean(), 2),
        "MAE_Min": round(errors.abs().mean(), 2),
        "MSE": round((errors ** 2).mean(), 2),
        "RMSE_Min": round(np.sqrt((errors ** 2).mean()), 2),
        "Underestimated": int((errors > 0).sum()),
        "Overestimated": int((errors < 0).sum()),
        "Accurate": int((errors == 0).sum())
    }


# --------------------------------------------------
# OVERALL ACCURACY
# --------------------------------------------------

valid_trips = df.loc[included].copy()

overall = pd.DataFrame([
    calculate_accuracy(valid_trips, "All completed trips")
])

overall.to_csv(
    DATA_DIR / "task5_overall_accuracy.csv",
    index=False
)

# --------------------------------------------------
# COMPARE CITIES
# --------------------------------------------------

city_results = []

for city in sorted(valid_trips["City"].dropna().unique()):
    group = valid_trips[valid_trips["City"] == city]
    city_results.append(calculate_accuracy(group, city))

city_report = pd.DataFrame(city_results)

city_report.to_csv(
    DATA_DIR / "task5_city_comparison.csv",
    index=False
)

# --------------------------------------------------
# COMPARE DELIVERY METHODS
# --------------------------------------------------

method_results = []

for method in sorted(valid_trips["Delivery_Method"].dropna().unique()):
    group = valid_trips[
        valid_trips["Delivery_Method"] == method
    ]
    method_results.append(
        calculate_accuracy(group, method)
    )

method_report = pd.DataFrame(method_results)

method_report.to_csv(
    DATA_DIR / "task5_method_comparison.csv",
    index=False
)

# --------------------------------------------------
# SEPARATE EXCLUDED / OTHER CASES
# --------------------------------------------------

excluded = df.loc[~included].copy()

excluded_report = (
    excluded.groupby(
        ["Delivery_Status", "Analysis_Status", "Exclusion_Reason"],
        dropna=False
    )
    .size()
    .reset_index(name="Number_of_Trips")
)

excluded.to_csv(
    DATA_DIR / "task5_excluded_cases.csv",
    index=False
)

excluded_report.to_csv(
    DATA_DIR / "task5_other_cases_summary.csv",
    index=False
)

# --------------------------------------------------
# SAVE ANNOTATED TRIP-LEVEL DATA
# --------------------------------------------------

df.to_csv(
    DATA_DIR / "task5_annotated_trips.csv",
    index=False
)

# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

print("\nOVERALL ETA ACCURACY")
print(overall.to_string(index=False))

print("\nCITY-WISE COMPARISON")
print(city_report.to_string(index=False))

print("\nDELIVERY-METHOD COMPARISON")
print(method_report.to_string(index=False))

print("\nOTHER CASES")
print(excluded_report.to_string(index=False))

print("\nTRIP DETAILS")
print("Total original records:", len(df))
print("Trips used in accuracy analysis:", len(valid_trips))
print("Trips excluded and reported separately:", len(excluded))
print("Unusually long trips flagged but retained:",
      int(df["Long_Trip_Flag"].sum()))

print("Unusual trip threshold:",
      round(unusual_threshold, 2)
      if pd.notna(unusual_threshold) else "Not available",
      "minutes")

print("\nFILES GENERATED:")
print("1. task5_annotated_trips.csv")
print("2. task5_overall_accuracy.csv")
print("3. task5_city_comparison.csv")
print("4. task5_method_comparison.csv")
print("5. task5_excluded_cases.csv")
print("6. task5_other_cases_summary.csv")

print("\nTASK 05 COMPLETED")
