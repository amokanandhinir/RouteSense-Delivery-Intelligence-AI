
from pathlib import Path
import pandas as pd
import math

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

# Read original dataset - never modify it
df = pd.read_csv(DATA_DIR / "uncleaned_deliverydata.csv")

print("=" * 60)
print("ROUTE SENSE - TASK 02: FOLLOW A PARCEL")
print("=" * 60)

# 1. Create a working copy and assign original row IDs
working_df = df.copy()

working_df.insert(
    0,
    "Original_Row_ID",
    [f"OR{i:04d}" for i in range(1, len(working_df) + 1)]
)

# Keep existing Delivery_ID values
if "Delivery_ID" not in working_df.columns:
    working_df["Delivery_ID"] = [
        f"D{i:04d}" for i in range(1, len(working_df) + 1)
    ]

working_df.to_csv(DATA_DIR / "task2_working_copy.csv", index=False)

# 2. Select one completed parcel
completed = working_df[
    (working_df["Delivery_Status"] == "Completed") &
    (working_df["Actual_Delivery_Time_Min"].notna())
]

if completed.empty:
    raise ValueError("No completed delivery with actual time found.")

parcel = completed.iloc[0]

parcel_id = parcel["Delivery_ID"]
original_row_id = parcel["Original_Row_ID"]

estimated = float(parcel["Initial_Estimated_Time_Min"])
actual = float(parcel["Actual_Delivery_Time_Min"])

# 3. Create the delivery journey record
journey = pd.DataFrame([{
    "Original_Row_ID": original_row_id,
    "Delivery_ID": parcel_id,
    "City": parcel["City"],
    "Product_Type": parcel["Product_Type"],
    "Pickup_Date": parcel["Pickup_Date"],
    "Pickup_Time": parcel["Pickup_Time"],
    "Delivery_Method": parcel["Delivery_Method"],
    "Distance_KM": parcel["Distance_KM"],
    "Traffic_Level": parcel["Traffic_Level"],
    "Delivery_Status": parcel["Delivery_Status"],
    "Initial_Estimated_Time_Min": estimated,
    "Actual_Delivery_Time_Min": actual
}])

journey.to_csv(DATA_DIR / "task2.csv", index=False)

# 4. Create the timeline
pickup_datetime = pd.to_datetime(
    str(parcel["Pickup_Date"]) + " " + str(parcel["Pickup_Time"]),
    errors="coerce"
)

if pd.isna(pickup_datetime):
    raise ValueError("Could not read pickup date and time.")

# First estimate: sent 5 minutes before pickup
first_sent = pickup_datetime - pd.Timedelta(minutes=5)

# Simulated rider update: received while parcel is travelling
update_offset = max(1, int(actual / 2))
update_received = pickup_datetime + pd.Timedelta(minutes=update_offset)

# Asha forwards the updated estimate to the customer one minute later
second_sent = update_received + pd.Timedelta(minutes=1)

# Illustrative revised estimate, not an original historical message
updated_estimate = estimated + 10

estimates = pd.DataFrame([
    {
        "Estimate_ID": "E001",
        "Original_Row_ID": original_row_id,
        "Delivery_ID": parcel_id,
        "Estimate_Type": "Original Estimate",
        "Estimated_Time": estimated,
        "Unit": "Minutes from pickup",
        "Message_Sent_At": first_sent,
        "Information_Received_At": first_sent,
        "Message_Source": "Asha",
        "Customer_Message": (
            f"Your estimated delivery time is {estimated} minutes "
            "from pickup."
        ),
        "Record_Type": "Original estimate"
    },
    {
        "Estimate_ID": "E002",
        "Original_Row_ID": original_row_id,
        "Delivery_ID": parcel_id,
        "Estimate_Type": "Updated Estimate",
        "Estimated_Time": updated_estimate,
        "Unit": "Minutes from pickup",
        "Message_Sent_At": second_sent,
        "Information_Received_At": update_received,
        "Message_Source": "Rider update",
        "Customer_Message": (
            f"Updated delivery estimate: {updated_estimate} minutes "
            "from pickup."
        ),
        "Record_Type": "Simulated rider update"
    }
])

estimates.to_csv(DATA_DIR / "task2_estimates.csv", index=False)

# 5. Compare both estimates with what actually happened
comparison = estimates[[
    "Estimate_ID",
    "Delivery_ID",
    "Estimate_Type",
    "Estimated_Time",
    "Unit"
]].copy()

comparison["Actual_Time_Min"] = actual
comparison["Difference_Min"] = (
    actual - comparison["Estimated_Time"]
)

comparison["Result"] = comparison["Difference_Min"].apply(
    lambda x: (
        "Delayed" if x > 0
        else "Faster than estimated" if x < 0
        else "On time"
    )
)

comparison.to_csv(
    DATA_DIR / "task2_estimate_comparison.csv",
    index=False
)

# 6. Print journey summary
print("\nDELIVERY JOURNEY")
print("-" * 40)
print("Original Row ID:", original_row_id)
print("Delivery ID:", parcel_id)
print("City:", parcel["City"])
print("Product:", parcel["Product_Type"])
print("Pickup:", pickup_datetime)
print("Actual delivery time:", actual, "minutes")

print("\nESTIMATE HISTORY")
print("-" * 40)

for _, row in estimates.iterrows():
    print("\nEstimate ID:", row["Estimate_ID"])
    print("Type:", row["Estimate_Type"])
    print("Estimate:", row["Estimated_Time"], row["Unit"])
    print("Information received:", row["Information_Received_At"])
    print("Message sent:", row["Message_Sent_At"])
    print("Message:", row["Customer_Message"])

print("\nACTUAL DELIVERY COMPARISON")
print("-" * 40)
print(comparison.to_string(index=False))

print("\nTASK 02 COMPLETED")
print("Saved:")
print("1. task2_working_copy.csv")
print("2. task2.csv")
print("3. task2_estimates.csv")
print("4. task2_estimate_comparison.csv")
