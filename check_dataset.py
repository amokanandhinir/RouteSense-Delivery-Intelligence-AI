
from pathlib import Path
import pandas as pd

# Project root directory
ROOT = Path(__file__).resolve().parent

# Correct dataset path
DATASET_PATH = ROOT / "data" / "uncleaned_deliverydata.csv"

# Required columns
required_columns = [
    "Delivery_ID",
    "City",
    "Product_Type",
    "Pickup_Date",
    "Pickup_Time",
    "Delivery_Method",
    "Distance_KM",
    "Traffic_Level",
    "Initial_Estimated_Time_Min",
    "Actual_Delivery_Time_Min",
    "Delivery_Status"
]

print("=" * 55)
print("ROUTESENSE - DATASET VALIDATION")
print("=" * 55)

# Check whether dataset exists
if not DATASET_PATH.exists():
    print("ERROR: Dataset file not found!")
    print("Expected location:", DATASET_PATH)
    raise SystemExit(1)

# Load dataset
df = pd.read_csv(DATASET_PATH)

print("\nDataset:", DATASET_PATH.name)
print("Total records:", len(df))
print("Total columns:", len(df.columns))

# Check required columns
missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    print("\nMissing columns:", missing_columns)
    raise SystemExit(1)

print("\nAll required columns are present.")

# Check duplicate records
print("Exact duplicate rows:", df.duplicated().sum())

# Check missing values
print("\nMissing values:")
print(df.isnull().sum().to_string())

# Check delivery status
print("\nDelivery status distribution:")
print(df["Delivery_Status"].value_counts().to_string())

print("\nDATASET VALIDATION: PASSED")
