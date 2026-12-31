from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "uncleaned_deliverydata.csv"

print("=" * 55)
print("ROUTE SENSE - TASK 01: BUILD YOUR DELIVERY SERVICE")
print("=" * 55)

df = pd.read_csv(DATA)
print("Dataset:", DATA.name)
print("Total delivery records:", len(df))
print("Cities:", ", ".join(sorted(df["City"].dropna().unique())))
print("Delivery methods:", ", ".join(sorted(df["Delivery_Method"].dropna().unique())))
print("Delivery statuses:")
print(df["Delivery_Status"].value_counts().to_string())
print("\nTask 01 completed. The supplied synthetic dataset is ready for analysis.")
