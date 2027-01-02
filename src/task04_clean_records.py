
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

# 1. Read original uncleaned dataset
uncleaned = pd.read_csv(
    DATA_DIR / "uncleaned_deliverydata.csv"
)

df = uncleaned.copy()

# Remove unnecessary unnamed columns
df = df.loc[
    :,
    ~df.columns.str.startswith("Unnamed:")
]

print("=" * 60)
print("ROUTESENSE - TASK 04: CLEAN THE RECORDS")
print("=" * 60)

print("Uncleaned records:", len(df))

# 2. Standardize text columns
text_columns = [
    "City",
    "Product_Type",
    "Delivery_Method",
    "Traffic_Level",
    "Delivery_Status"
]

for col in text_columns:
    if col in df.columns:
        df[col] = df[col].apply(
            lambda x: x.strip().title()
            if isinstance(x, str) else x
        )

# 3. Standardize and validate categorical values
valid_categories = {
    "City": ["Madurai", "Dindigul"],

    "Product_Type": [
        "Books & Stationery",
        "Food",
        "Grocery",
        "Clothing",
        "Electronics",
        "Medicine",
        "Personal Care"
    ],

    "Delivery_Method": ["Scooter", "Bicycle"],

    "Traffic_Level": ["Low", "Medium", "High"],

    "Delivery_Status": [
        "Completed",
        "Unfinished",
        "Cancelled"
    ]
}

invalid_category = pd.Series(
    False,
    index=df.index
)

for col, valid_values in valid_categories.items():
    invalid_category |= (
        df[col].isna() |
        ~df[col].isin(valid_values)
    )

# 4. Validate date and time values
df["Pickup_Date"] = pd.to_datetime(
    df["Pickup_Date"],
    errors="coerce"
)

def validate_time(value):
    try:
        if pd.isna(value):
            return False

        value = str(value).strip().replace(".", ":")

        parsed = pd.to_datetime(
            value,
            format="%I:%M %p",
            errors="coerce"
        )

        return not pd.isna(parsed)

    except (ValueError, TypeError):
        return False

invalid_date = df["Pickup_Date"].isna()

invalid_time = ~df["Pickup_Time"].apply(
    validate_time
)

# 5. Convert numeric columns
numeric_columns = [
    "Distance_KM",
    "Initial_Estimated_Time_Min",
    "Actual_Delivery_Time_Min"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )

# 6. Identify invalid numeric records
invalid_distance = (
    df["Distance_KM"].isna() |
    (df["Distance_KM"] <= 0) |
    (df["Distance_KM"] > 100)
)

invalid_estimate = (
    df["Initial_Estimated_Time_Min"].isna() |
    (df["Initial_Estimated_Time_Min"] <= 0) |
    (df["Initial_Estimated_Time_Min"] > 300)
)

invalid_actual = (
    df["Actual_Delivery_Time_Min"].notna() &
    (
        (df["Actual_Delivery_Time_Min"] <= 0) |
        (df["Actual_Delivery_Time_Min"] > 300)
    )
)

# 7. Validate delivery status and actual delivery time
invalid_status_time = (
    df["Delivery_Status"].eq("Completed") &
    df["Actual_Delivery_Time_Min"].isna()
)

# 8. Identify invalid records
invalid_mask = (
    invalid_category |
    invalid_date |
    invalid_time |
    invalid_distance |
    invalid_estimate |
    invalid_actual |
    invalid_status_time
)

invalid_records = df[invalid_mask].copy()

# 9. Remove invalid records
df = df[~invalid_mask].copy()

# 10. Identify exact duplicate rows
duplicate_rows = df[
    df.duplicated(keep="first")
].copy()

df = df.drop_duplicates().copy()

# 11. Create missing values report
missing_report = df.isnull().sum().reset_index()

missing_report.columns = [
    "Column",
    "Missing_Count"
]

# 12. Create cleaning summary
summary = pd.DataFrame({
    "Cleaning_Metric": [
        "Original uncleaned records",
        "Invalid records removed",
        "Exact duplicate rows removed",
        "Final cleaned records",
        "Missing values remaining"
    ],

    "Count": [
        len(uncleaned),
        len(invalid_records),
        len(duplicate_rows),
        len(df),
        int(df.isnull().sum().sum())
    ]
})

# 13. Save cleaning reports
invalid_records.to_csv(
    DATA_DIR / "task4_invalid_records.csv",
    index=False
)

duplicate_rows.to_csv(
    DATA_DIR / "task4_duplicate_records.csv",
    index=False
)

missing_report.to_csv(
    DATA_DIR / "task4_missing_values_report.csv",
    index=False
)

summary.to_csv(
    DATA_DIR / "task4_cleaning_report.csv",
    index=False
)

# 14. Save final cleaned dataset
df.to_csv(
    DATA_DIR / "cleaned_delivery_data.csv",
    index=False
)

# 15. Verify final dataset
final_data = pd.read_csv(
    DATA_DIR / "cleaned_delivery_data.csv"
)

assert not final_data.duplicated().any()
assert len(final_data) == len(df)

print("\nCLEANING SUMMARY")
print("-" * 45)
print(summary.to_string(index=False))

print("\nFINAL OUTPUT")
print("-" * 45)
print("File: cleaned_delivery_data.csv")
print("Final records:", len(final_data))
print("Invalid records removed:", len(invalid_records))
print("Exact duplicates removed:", len(duplicate_rows))

print("\nFILES GENERATED")
print("-" * 45)
print("1. cleaned_delivery_data.csv")
print("2. task4_cleaning_report.csv")
print("3. task4_duplicate_records.csv")
print("4. task4_invalid_records.csv")
print("5. task4_missing_values_report.csv")

print("\nTASK 04 COMPLETED SUCCESSFULLY")
