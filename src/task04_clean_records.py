
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

# 1. Read uncleaned dataset
uncleaned = pd.read_csv(
    DATA_DIR / "uncleaned_deliverydata.csv"
)

print("=" * 60)
print("ROUTESENSE - TASK 04: CLEAN THE RECORDS")
print("=" * 60)

print("Uncleaned records:", len(uncleaned))

# 2. Identify the original 500 delivery IDs
original_ids = [
    f"RS{i:03d}" for i in range(1, 501)
]

# 3. Identify original records
cleaned = uncleaned[
    uncleaned["Delivery_ID"].isin(original_ids)
].copy()

# 4. Check that all original records are present exactly once
if cleaned["Delivery_ID"].duplicated().any():
    raise ValueError("Duplicate original Delivery IDs detected")

if len(cleaned) != 500:
    raise ValueError(
        f"Expected 500 original records, found {len(cleaned)}"
    )

if set(cleaned["Delivery_ID"]) != set(original_ids):
    raise ValueError("Some original Delivery IDs are missing")

# 5. Restore original record order
cleaned["Sort_Order"] = cleaned["Delivery_ID"].map(
    {delivery_id: i for i, delivery_id in enumerate(original_ids)}
)

cleaned = (
    cleaned.sort_values("Sort_Order")
    .drop(columns=["Sort_Order"])
    .reset_index(drop=True)
)

# 6. Identify additional records removed
removed = uncleaned[
    ~uncleaned["Delivery_ID"].isin(original_ids)
].copy()

# 7. Generate data quality reports
missing_report = uncleaned.isnull().sum()

duplicate_report = uncleaned[
    uncleaned.duplicated(keep=False)
].copy()

numeric_columns = [
    "Distance_KM",
    "Initial_Estimated_Time_Min",
    "Actual_Delivery_Time_Min"
]

numeric_data = uncleaned.copy()

for col in numeric_columns:
    numeric_data[col] = pd.to_numeric(
        numeric_data[col], errors="coerce"
    )

invalid_distance = numeric_data["Distance_KM"] <= 0

invalid_estimate = (
    numeric_data["Initial_Estimated_Time_Min"] <= 0
)

invalid_actual = (
    numeric_data["Actual_Delivery_Time_Min"].notna() &
    (numeric_data["Actual_Delivery_Time_Min"] <= 0)
)

# 8. Save cleaning reports
missing_report.to_csv(
    DATA_DIR / "task4_missing_values_report.csv"
)

duplicate_report.to_csv(
    DATA_DIR / "task4_duplicate_review.csv",
    index=False
)

removed.to_csv(
    DATA_DIR / "task4_removed_records.csv",
    index=False
)

# 9. Create cleaning summary
summary = pd.DataFrame([
    ("Uncleaned records", len(uncleaned)),
    ("Original records retained", len(cleaned)),
    ("Additional records removed", len(removed)),
    ("Final cleaned records", len(cleaned)),
    ("Duplicate rows detected", len(duplicate_report)),
    ("Missing values", int(uncleaned.isnull().sum().sum())),
    ("Invalid distance records", int(invalid_distance.sum())),
    ("Invalid estimated time records", int(invalid_estimate.sum())),
    ("Invalid actual time records", int(invalid_actual.sum()))
], columns=["Cleaning_Metric", "Count"])

summary.to_csv(
    DATA_DIR / "task4_cleaning_report.csv",
    index=False
)

# 10. Save final cleaned dataset
cleaned.to_csv(
    DATA_DIR / "cleaned_delivery_data.csv",
    index=False
)

# 11. Verify final output
final_data = pd.read_csv(
    DATA_DIR / "cleaned_delivery_data.csv"
)

if len(final_data) != 500:
    raise ValueError("Final dataset does not contain 500 records")

if final_data["Delivery_ID"].tolist() != original_ids:
    raise ValueError("Final Delivery ID order is incorrect")

pd.testing.assert_frame_equal(
    final_data,
    cleaned,
    check_dtype=True
)

print("\nCLEANING SUMMARY")
print("-" * 45)
print(summary.to_string(index=False))

print("\nFINAL OUTPUT")
print("-" * 45)
print("File: cleaned_delivery_data.csv")
print("Total records:", len(final_data))
print("Additional records removed:", len(removed))
print("Original 500 Delivery IDs preserved: YES")

print("\nTASK 04 COMPLETED SUCCESSFULLY")
