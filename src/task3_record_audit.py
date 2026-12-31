
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

# Read original dataset without modifying it
original_df = pd.read_csv(DATA_DIR / "uncleaned_deliverydata.csv")

# Create a working copy
df = original_df.copy()

df.insert(
    0,
    "Original_Row_ID",
    [f"OR{i:04d}" for i in range(1, len(df) + 1)]
)

# Convert numerical columns safely
numeric_columns = [
    "Distance_KM",
    "Initial_Estimated_Time_Min",
    "Actual_Delivery_Time_Min"
]

for col in numeric_columns:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

concerns = []


def add_concern(row, concern, evidence, impact, action):
    concerns.append({
        "Original_Row_ID": row["Original_Row_ID"],
        "Delivery_ID": row["Delivery_ID"],
        "Concern": concern,
        "Evidence": evidence,
        "Possible_Impact": impact,
        "Evidence_Needed": action
    })


print("=" * 60)
print("ROUTE SENSE - TASK 03: RECORDS NEEDING INVESTIGATION")
print("=" * 60)

# 1. Missing actual delivery times
missing_actual = df[df["Actual_Delivery_Time_Min"].isna()]

for _, row in missing_actual.iterrows():
    add_concern(
        row,
        "Missing actual delivery time",
        f"Status: {row['Delivery_Status']}",
        "The record cannot be used to calculate actual delivery accuracy.",
        "Check rider delivery confirmation or delivery logs."
    )

# 2. Exact duplicate records
exact_duplicates = original_df[
    original_df.duplicated(keep=False)
]

duplicate_ids = []

for index in exact_duplicates.index:
    row = df.loc[index]
    duplicate_ids.append(row["Original_Row_ID"])

    add_concern(
        row,
        "Possible exact duplicate",
        "All original column values match another row.",
        "May count one delivery more than once.",
        "Compare source order IDs and rider records."
    )

# Save exact duplicate candidates
exact_duplicate_report = df[
    df["Original_Row_ID"].isin(duplicate_ids)
].copy()

exact_duplicate_report.to_csv(
    DATA_DIR / "task3_duplicate_candidates.csv",
    index=False
)

# 3. Similar-looking entries
similar_columns = [
    "Pickup_Date",
    "Pickup_Time",
    "City",
    "Product_Type",
    "Delivery_Method",
    "Distance_KM"
]

similar_columns = [
    col for col in similar_columns if col in df.columns
]

similar_duplicates = pd.DataFrame()

if similar_columns:
    similar_mask = df.duplicated(
        subset=similar_columns,
        keep=False
    )

    similar_duplicates = df[similar_mask].copy()

    for _, row in similar_duplicates.iterrows():
        add_concern(
            row,
            "Similar-looking delivery entries",
            "Pickup details, city, product, method and distance match another row.",
            "Could be separate deliveries or duplicate event records.",
            "Check unique order IDs, customer records and rider logs."
        )

similar_duplicates.to_csv(
    DATA_DIR / "task3_similar_entries.csv",
    index=False
)

# 4. Deliveries delayed by more than 10 minutes
df["Time_Difference_Min"] = (
    df["Actual_Delivery_Time_Min"]
    - df["Initial_Estimated_Time_Min"]
)

delayed = df[
    df["Time_Difference_Min"] > 10
]

for _, row in delayed.iterrows():
    add_concern(
        row,
        "Delivery delayed by more than 10 minutes",
        f"Actual delay: {row['Time_Difference_Min']:.2f} minutes",
        "Large delays may affect customer satisfaction and ETA accuracy.",
        "Check traffic, distance, rider updates and delivery logs."
    )

# 5. Unusually long actual delivery times (IQR method)
valid_actual = df["Actual_Delivery_Time_Min"].dropna()

if len(valid_actual) > 0:
    q1 = valid_actual.quantile(0.25)
    q3 = valid_actual.quantile(0.75)
    iqr = q3 - q1
    unusual_limit = q3 + (1.5 * iqr)

    unusual = df[
        df["Actual_Delivery_Time_Min"] > unusual_limit
    ]
else:
    unusual_limit = None
    unusual = df.iloc[0:0]

for _, row in unusual.iterrows():
    add_concern(
        row,
        "Unusually long delivery time",
        f"Actual time: {row['Actual_Delivery_Time_Min']} minutes; "
        f"investigation threshold: {unusual_limit:.2f} minutes",
        "May increase the average delivery time and distort performance reports.",
        "Verify pickup and delivery records and check for unusual delays."
    )

# 6. Long-distance deliveries (IQR method)
valid_distance = df["Distance_KM"].dropna()

if len(valid_distance) > 0:
    d_q1 = valid_distance.quantile(0.25)
    d_q3 = valid_distance.quantile(0.75)
    d_iqr = d_q3 - d_q1
    distance_limit = d_q3 + (1.5 * d_iqr)

    long_distance = df[
        df["Distance_KM"] > distance_limit
    ]
else:
    distance_limit = None
    long_distance = df.iloc[0:0]

for _, row in long_distance.iterrows():
    add_concern(
        row,
        "Unusually long delivery distance",
        f"Distance: {row['Distance_KM']} KM; "
        f"investigation threshold: {distance_limit:.2f} KM",
        "May affect delivery time comparisons and rider performance analysis.",
        "Check route distance and GPS or mapping records."
    )

# 7. Invalid negative values
invalid_time = df[
    df["Actual_Delivery_Time_Min"] < 0
]

for _, row in invalid_time.iterrows():
    add_concern(
        row,
        "Negative actual delivery duration",
        f"Actual time: {row['Actual_Delivery_Time_Min']} minutes",
        "Could make delivery performance calculations incorrect.",
        "Check pickup and delivery timestamps, especially across midnight."
    )

invalid_distance = df[
    df["Distance_KM"] < 0
]

for _, row in invalid_distance.iterrows():
    add_concern(
        row,
        "Negative delivery distance",
        f"Distance: {row['Distance_KM']} KM",
        "Could distort distance and delivery performance reports.",
        "Verify the route distance."
    )

# 8. Repeated Delivery IDs
repeated_ids = df[
    df.duplicated(subset=["Delivery_ID"], keep=False)
]

for _, row in repeated_ids.iterrows():
    add_concern(
        row,
        "Repeated Delivery ID",
        f"Delivery ID: {row['Delivery_ID']}",
        "Could indicate duplicate records or multiple events for one delivery.",
        "Check whether these rows belong to one journey or separate events."
    )

# Save all concerns
concern_report = pd.DataFrame(concerns)

if not concern_report.empty:
    concern_report = concern_report.drop_duplicates()

concern_report.to_csv(
    DATA_DIR / "task3_concerns.csv",
    index=False
)

# 9. Count unique records requiring investigation
unique_records = (
    concern_report["Original_Row_ID"].nunique()
    if not concern_report.empty
    else 0
)

# 10. Summary report
summary = pd.DataFrame({
    "Check": [
        "Total original records",
        "Missing actual delivery times",
        "Exact duplicate rows",
        "Similar-looking entries",
        "Delayed by more than 10 minutes",
        "Unusually long delivery times",
        "Unusually long distances",
        "Negative actual delivery times",
        "Negative distances",
        "Repeated Delivery IDs",
        "Unique records requiring investigation",
        "Total concern entries"
    ],
    "Count": [
        len(df),
        len(missing_actual),
        len(exact_duplicates),
        len(similar_duplicates),
        len(delayed),
        len(unusual),
        len(long_distance),
        len(invalid_time),
        len(invalid_distance),
        len(repeated_ids),
        unique_records,
        len(concern_report)
    ]
})

summary.to_csv(
    DATA_DIR / "task3_summary.csv",
    index=False
)

# 11. Display results
print("\nINVESTIGATION SUMMARY")
print("-" * 45)
print(summary.to_string(index=False))

print("\nINVESTIGATION THRESHOLDS")
print("-" * 45)

print("Delay threshold: More than 10 minutes")

if unusual_limit is not None:
    print(
        f"Unusual delivery time threshold: "
        f"{unusual_limit:.2f} minutes"
    )

if distance_limit is not None:
    print(
        f"Long-distance threshold: "
        f"{distance_limit:.2f} KM"
    )

print("\nFILES GENERATED")
print("-" * 45)
print("1. task3_concerns.csv")
print("2. task3_duplicate_candidates.csv")
print("3. task3_similar_entries.csv")
print("4. task3_summary.csv")

print("\nTASK 03 COMPLETED")
