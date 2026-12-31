
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

# 1. Read original dataset
original_df = pd.read_csv(DATA_DIR / "deliverydata.csv")
cleaned = original_df.copy()

print("=" * 60)
print("ROUTE SENSE - TASK 04: CLEAN THE RECORDS")
print("=" * 60)

original_count = len(cleaned)

# 2. Add original row IDs
if "Original_Row_ID" not in cleaned.columns:
    cleaned.insert(
        0,
        "Original_Row_ID",
        [f"OR{i:04d}" for i in range(1, len(cleaned) + 1)]
    )

# 3. Check numeric values
numeric_columns = [
    "Distance_KM",
    "Initial_Estimated_Time_Min",
    "Actual_Delivery_Time_Min"
]

for col in numeric_columns:
    cleaned[col] = pd.to_numeric(cleaned[col], errors="coerce")

# 4. Detect duplicate candidates using original columns
duplicate_mask = original_df.duplicated(keep=False)

# 5. Identify unusual delivery times using IQR
completed = cleaned[
    (cleaned["Delivery_Status"] == "Completed") &
    (cleaned["Actual_Delivery_Time_Min"].notna())
]

if len(completed) > 0:
    q1 = completed["Actual_Delivery_Time_Min"].quantile(0.25)
    q3 = completed["Actual_Delivery_Time_Min"].quantile(0.75)
    iqr = q3 - q1
    unusual_limit = q3 + (1.5 * iqr)

    unusual_mask = (
        cleaned["Actual_Delivery_Time_Min"] > unusual_limit
    )
else:
    unusual_limit = None
    unusual_mask = pd.Series(False, index=cleaned.index)

# 6. Check invalid values
invalid_distance = cleaned["Distance_KM"] <= 0
invalid_estimate = cleaned["Initial_Estimated_Time_Min"] <= 0

invalid_actual = (
    cleaned["Actual_Delivery_Time_Min"].notna() &
    (cleaned["Actual_Delivery_Time_Min"] <= 0)
)

# 7. Create record-level cleaning decisions
decisions = []
evidence_needed = []

for index, row in cleaned.iterrows():

    status = str(row["Delivery_Status"]).strip()
    reasons = []
    evidence = []

    if duplicate_mask.iloc[index]:
        reasons.append("Possible duplicate")
        evidence.append("Compare original order ID and rider confirmation")

    if invalid_distance.iloc[index]:
        reasons.append("Invalid distance")
        evidence.append("Verify GPS or route distance")

    if invalid_estimate.iloc[index]:
        reasons.append("Invalid estimated time")
        evidence.append("Check original customer estimate")

    if invalid_actual.iloc[index]:
        reasons.append("Invalid actual delivery time")
        evidence.append("Check rider delivery timestamp")

    if unusual_mask.iloc[index]:
        reasons.append("Unusually long delivery")
        evidence.append("Check traffic, route and rider logs")

    if status == "Completed" and pd.isna(row["Actual_Delivery_Time_Min"]):
        reasons.append("Completed delivery missing actual time")
        evidence.append("Obtain proof of delivery")

    if status not in ["Completed", "Unfinished", "Cancelled"]:
        reasons.append("Unknown delivery status")
        evidence.append("Verify delivery status")

    # Assign category
    if status == "Unfinished":
        category = "Unfinished"
        decision = "Retain - parcel may still be on the road"

    elif status == "Cancelled":
        category = "Cancelled"
        decision = "Retain - exclude from delivery accuracy calculations"

    elif reasons:
        category = "Unresolved"
        decision = "Retain and investigate before making corrections"

    else:
        category = "Verified"
        decision = "Retain - no issue detected in current checks"

    decisions.append({
        "Cleaning_Category": category,
        "Cleaning_Decision": decision,
        "Concern": "; ".join(reasons) if reasons else "No issue detected"
    })

    evidence_needed.append(
        "; ".join(evidence) if evidence else "No additional evidence currently required"
    )

decision_df = pd.DataFrame(decisions, index=cleaned.index)

cleaned["Cleaning_Category"] = decision_df["Cleaning_Category"]
cleaned["Cleaning_Decision"] = decision_df["Cleaning_Decision"]
cleaned["Concern"] = decision_df["Concern"]
cleaned["Evidence_Needed"] = evidence_needed

# 8. Create separate record groups
unfinished = cleaned[
    cleaned["Cleaning_Category"] == "Unfinished"
].copy()

cancelled = cleaned[
    cleaned["Cleaning_Category"] == "Cancelled"
].copy()

unresolved = cleaned[
    cleaned["Cleaning_Category"] == "Unresolved"
].copy()

verified = cleaned[
    cleaned["Cleaning_Category"] == "Verified"
].copy()

duplicate_candidates = cleaned[
    duplicate_mask
].copy()

# 9. Save cleaned master and separate files
cleaned.to_csv(
    DATA_DIR / "cleaned_delivery_data.csv",
    index=False
)

unfinished.to_csv(
    DATA_DIR / "task4_unfinished.csv",
    index=False
)

cancelled.to_csv(
    DATA_DIR / "task4_cancelled.csv",
    index=False
)

unresolved.to_csv(
    DATA_DIR / "task4_unresolved.csv",
    index=False
)

verified.to_csv(
    DATA_DIR / "task4_verified.csv",
    index=False
)

duplicate_candidates.to_csv(
    DATA_DIR / "task4_duplicate_review.csv",
    index=False
)

# 10. Create decision log
decision_log = cleaned[[
    "Original_Row_ID",
    "Delivery_ID",
    "Delivery_Status",
    "Cleaning_Category",
    "Cleaning_Decision",
    "Concern",
    "Evidence_Needed"
]].copy()

decision_log.to_csv(
    DATA_DIR / "task4_decision_log.csv",
    index=False
)

# 11. Create cleaning summary
summary = pd.DataFrame([
    ("Original records", original_count),
    ("Cleaned master records", len(cleaned)),
    ("Verified records", len(verified)),
    ("Unfinished deliveries", len(unfinished)),
    ("Cancelled deliveries", len(cancelled)),
    ("Unresolved records", len(unresolved)),
    ("Possible duplicate rows", len(duplicate_candidates)),
    ("Invalid distance records", int(invalid_distance.sum())),
    ("Invalid estimated time records", int(invalid_estimate.sum())),
    ("Invalid actual time records", int(invalid_actual.sum())),
    ("Unusually long deliveries", int(unusual_mask.sum())),
    ("Missing actual delivery times", int(cleaned["Actual_Delivery_Time_Min"].isna().sum()))
], columns=["Cleaning_Metric", "Count"])

summary.to_csv(
    DATA_DIR / "task4_cleaning_report.csv",
    index=False
)

# 12. Display results
print("\nCLEANING SUMMARY")
print("-" * 45)
print(summary.to_string(index=False))

print("\nDIFFICULT CASE DECISION")
print("-" * 45)

if unusual_limit is not None:
    print("Unusual delivery time threshold:", round(unusual_limit, 2), "minutes")

print("Decision: Long trips are retained and flagged.")
print("Reason: They may represent genuine delivery delays.")
print("Evidence required: Rider logs, traffic and route records.")

print("\nORIGINAL RECORD ACCOUNTING")
print("-" * 45)
print("Original records:", original_count)
print("Cleaned master records:", len(cleaned))
print("All original entries accounted for:", len(cleaned) == original_count)

print("\nFILES GENERATED")
print("-" * 45)
print("1. cleaned_delivery_data.csv")
print("2. task4_cleaning_report.csv")
print("3. task4_decision_log.csv")
print("4. task4_unfinished.csv")
print("5. task4_cancelled.csv")
print("6. task4_unresolved.csv")
print("7. task4_verified.csv")
print("8. task4_duplicate_review.csv")

print("\nTASK 04 COMPLETED")
