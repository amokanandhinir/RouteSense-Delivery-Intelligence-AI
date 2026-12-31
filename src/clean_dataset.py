import pandas as pd

# 1. Load the raw dataset
df = pd.read_csv("data/uncleaned_deliverydata.csv")

print("Original dataset shape:", df.shape)

# 2. Remove unnecessary spaces from text columns
for col in df.select_dtypes(include="object").columns:
    df[col] = df[col].str.strip()

# 3. Standardize categorical values
for col in ["City", "Product_Type", "Delivery_Method",
            "Traffic_Level", "Delivery_Status"]:
    df[col] = df[col].str.title()

# 4. Convert date and time formats
df["Pickup_Date"] = pd.to_datetime(
    df["Pickup_Date"], dayfirst=True, errors="coerce"
)

df["Pickup_Time"] = pd.to_datetime(
    df["Pickup_Time"], format="%H:%M", errors="coerce"
).dt.strftime("%H:%M")

# 5. Convert numerical columns
numeric_cols = [
    "Distance_KM",
    "Initial_Estimated_Time_Min",
    "Actual_Delivery_Time_Min"
]

for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# 6. Remove duplicate records
df = df.drop_duplicates()

# 7. Remove duplicate delivery IDs
df = df.drop_duplicates(subset="Delivery_ID", keep="first")

# 8. Check invalid numerical values
df.loc[df["Distance_KM"] <= 0, "Distance_KM"] = pd.NA
df.loc[df["Initial_Estimated_Time_Min"] <= 0,
       "Initial_Estimated_Time_Min"] = pd.NA
df.loc[df["Actual_Delivery_Time_Min"] <= 0,
       "Actual_Delivery_Time_Min"] = pd.NA

# 9. Keep actual delivery time missing for
# unfinished and cancelled orders.
# Do not fill these values with artificial numbers.

# 10. Save cleaned dataset
df.to_csv("data/cleaned_delivery_data.csv", index=False)

# 11. Display cleaning results
print("\nCleaned dataset shape:", df.shape)
print("\nMissing values after cleaning:")
print(df.isnull().sum())

print("\nCleaning completed successfully!")