
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import ttest_1samp

# --------------------------------------------------
# PROJECT PATH
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

INPUT_FILE = DATA_DIR / "cleaned_delivery_data.csv"

# --------------------------------------------------
# LOAD DATASET
# --------------------------------------------------

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Dataset not found: {INPUT_FILE}"
    )

df = pd.read_csv(INPUT_FILE)

# Convert time columns into numeric values
df["Actual_Delivery_Time_Min"] = pd.to_numeric(
    df["Actual_Delivery_Time_Min"],
    errors="coerce"
)

df["Initial_Estimated_Time_Min"] = pd.to_numeric(
    df["Initial_Estimated_Time_Min"],
    errors="coerce"
)

# --------------------------------------------------
# PREPARE VALID COMPLETED RECORDS
# --------------------------------------------------

completed = df[
    (df["Delivery_Status"] == "Completed")
    & df["Actual_Delivery_Time_Min"].notna()
    & df["Initial_Estimated_Time_Min"].notna()
    & (df["Actual_Delivery_Time_Min"] > 0)
    & (df["Initial_Estimated_Time_Min"] > 0)
].copy()

completed.reset_index(drop=True, inplace=True)

if len(completed) < 2:
    raise ValueError(
        "Not enough valid completed deliveries for testing."
    )

# --------------------------------------------------
# FUNCTION TO CALCULATE RESULTS
# --------------------------------------------------

def calculate_results(data, test_name):

    difference = (
        data["Actual_Delivery_Time_Min"]
        - data["Initial_Estimated_Time_Min"]
    )

    result = ttest_1samp(
        difference,
        popmean=0,
        alternative="greater"
    )

    return {
        "Test": test_name,
        "Trips": len(data),
        "Mean_Signed_Error": round(
            difference.mean(), 4
        ),
        "MAE": round(
            difference.abs().mean(), 4
        ),
        "MSE": round(
            (difference ** 2).mean(), 4
        ),
        "RMSE": round(
            np.sqrt((difference ** 2).mean()), 4
        ),
        "T_Statistic": round(
            float(result.statistic), 4
        ),
        "P_Value": float(result.pvalue)
    }


# --------------------------------------------------
# BASELINE TEST
# --------------------------------------------------

baseline = completed.copy()

baseline_result = calculate_results(
    baseline,
    "Original Dataset"
)

print("=" * 65)
print("ROUTESENSE - TASK 06: TEST THE CONCLUSION")
print("=" * 65)

print("\nBASELINE RESULTS")

print(
    pd.DataFrame([baseline_result]).to_string(
        index=False
    )
)

# Hypothesis test
alpha = 0.05

print("\nHYPOTHESIS")

print(
    "H0: Mean signed error is zero."
)

print(
    "H1: Mean signed error is greater than zero."
)

print("Significance level:", alpha)

if baseline_result["P_Value"] < alpha:

    print("Decision: Reject H0")

    print(
        "Conclusion: There is statistical evidence "
        "that actual delivery duration is higher "
        "than estimated duration on average."
    )

else:

    print("Decision: Fail to reject H0")

    print(
        "Conclusion: There is insufficient statistical "
        "evidence that actual delivery duration is "
        "higher than estimated duration on average."
    )


# --------------------------------------------------
# TEST 1: CHANGE ONE ESTIMATE TO 15 MINUTES
# Keep actual delivery time fixed.
# --------------------------------------------------

test1 = completed.copy()

first_index = test1.index[0]

old_estimate = test1.loc[
    first_index,
    "Initial_Estimated_Time_Min"
]

fixed_actual = test1.loc[
    first_index,
    "Actual_Delivery_Time_Min"
]

test1.loc[
    first_index,
    "Initial_Estimated_Time_Min"
] = 15

test1_result = calculate_results(
    test1,
    "One Estimate Changed to 15 Minutes"
)

test1.to_csv(
    DATA_DIR / "task6_test1_changed_estimate.csv",
    index=False
)

print("\n" + "=" * 65)
print("TEST 1: CHANGE ONE ESTIMATE")
print("=" * 65)

print("Delivery ID:",
      test1.loc[first_index, "Delivery_ID"])

print("Original estimate:", old_estimate, "minutes")
print("New estimate: 15 minutes")
print("Actual time kept fixed:", fixed_actual, "minutes")

print("\nBefore change:")
print(baseline_result)

print("\nAfter change:")
print(test1_result)


# --------------------------------------------------
# TEST 2: CONVERT ORIGINAL ESTIMATE TO SECONDS
# Keep the original estimate unchanged.
# --------------------------------------------------

test2_minutes = completed.copy()
test2_seconds = completed.copy()

# Select the same existing delivery
second_index = test2_minutes.index[1]

# Preserve the original estimate
original_estimate = float(
    test2_minutes.loc[
        second_index,
        "Initial_Estimated_Time_Min"
    ]
)

# Version 1: Original estimates in minutes
minutes_result = calculate_results(
    test2_minutes,
    "Original Estimates in Minutes"
)

# Version 2: Convert original estimates into seconds
test2_seconds["Estimated_Time_Seconds"] = (
    test2_seconds["Initial_Estimated_Time_Min"] * 60
)

# Convert seconds back into minutes
test2_seconds["Initial_Estimated_Time_Min"] = (
    test2_seconds["Estimated_Time_Seconds"] / 60
)

# Check that conversion preserves original values
estimates_match = np.allclose(
    test2_minutes["Initial_Estimated_Time_Min"].to_numpy(),
    test2_seconds["Initial_Estimated_Time_Min"].to_numpy(),
    rtol=1e-12,
    atol=1e-12
)

# Calculate results after conversion
seconds_result = calculate_results(
    test2_seconds,
    "Original Estimates Converted to Seconds and Back"
)

# Save converted experiment
test2_seconds.to_csv(
    DATA_DIR / "task6_test2_seconds_conversion.csv",
    index=False
)

print("\n" + "=" * 65)
print("TEST 2: UNIT CONVERSION")
print("=" * 65)

print("Delivery ID:",
      test2_minutes.loc[second_index, "Delivery_ID"])

print("Original estimate:", original_estimate, "minutes")

print(
    "Equivalent seconds:",
    original_estimate * 60
)

print(
    "Estimates match after conversion:",
    estimates_match
)

print("\nBefore conversion:")
print(minutes_result)

print("\nAfter conversion:")
print(seconds_result)

if estimates_match:
    print(
        "\nResult: Unit conversion preserved "
        "the original estimates."
    )
else:
    print(
        "\nWARNING: Check the converted estimate values."
    )


# --------------------------------------------------
# TEST 3: ADD AN EXACT DUPLICATE RECORD
# --------------------------------------------------

test3 = completed.copy()

# Add an exact copy of one existing record
duplicate_record = test3.iloc[[0]].copy()

test3_with_duplicate = pd.concat(
    [test3, duplicate_record],
    ignore_index=True
)

# Count exact duplicate records
duplicate_count = int(
    test3_with_duplicate.duplicated().sum()
)

# Calculate results when duplicate is counted
duplicate_result = calculate_results(
    test3_with_duplicate,
    "Duplicate Counted"
)

# Remove exact duplicates
test3_deduplicated = (
    test3_with_duplicate.drop_duplicates()
)

# Calculate results after removing duplicate
deduplicated_result = calculate_results(
    test3_deduplicated,
    "Duplicate Removed"
)

test3_with_duplicate.to_csv(
    DATA_DIR / "task6_test3_duplicate_message.csv",
    index=False
)

print("\n" + "=" * 65)
print("TEST 3: EXACT DUPLICATE RECORD")
print("=" * 65)

print("Original trips:", len(test3))

print(
    "Trips after adding duplicate:",
    len(test3_with_duplicate)
)

print(
    "Exact duplicate records detected:",
    duplicate_count
)

print("\nWhen duplicate is counted:")
print(duplicate_result)

print("\nAfter removing duplicate:")
print(deduplicated_result)


# --------------------------------------------------
# COMPARE ALL EXPERIMENTS
# --------------------------------------------------

comparison = pd.DataFrame([
    baseline_result,
    test1_result,
    minutes_result,
    seconds_result,
    duplicate_result,
    deduplicated_result
])

comparison.to_csv(
    DATA_DIR / "task6_experiment_comparison.csv",
    index=False
)

# --------------------------------------------------
# FINAL SUMMARY
# --------------------------------------------------

print("\n" + "=" * 65)
print("FINAL EXPERIMENT COMPARISON")
print("=" * 65)

print(
    comparison.to_string(index=False)
)

print("\n" + "=" * 65)
print("FILES GENERATED")
print("=" * 65)

print("1. task6_test1_changed_estimate.csv")
print("2. task6_test2_seconds_conversion.csv")
print("3. task6_test3_duplicate_message.csv")
print("4. task6_experiment_comparison.csv")

print("\nTASK 06 COMPLETED")
