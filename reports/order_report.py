
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# --------------------------------
# 1. DEFINE PROJECT DIRECTORIES
# --------------------------------

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
REPORT_DIR = ROOT / "reports"

# Create reports folder if it does not exist
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------
# 2. LOAD SALES DATASET
# --------------------------------

df = pd.read_csv(DATA_DIR / "sales.csv")

# --------------------------------
# 3. ORDER SUMMARY
# --------------------------------

total_orders = len(df)

completed_orders = (
    df["Delivery_Status"] == "Completed"
).sum()

unfinished_orders = (
    df["Delivery_Status"] == "Unfinished"
).sum()

cancelled_orders = (
    df["Delivery_Status"] == "Cancelled"
).sum()

order_summary = pd.DataFrame({
    "Metric": [
        "Total Orders",
        "Completed Orders",
        "Unfinished Orders",
        "Cancelled Orders"
    ],
    "Value": [
        total_orders,
        completed_orders,
        unfinished_orders,
        cancelled_orders
    ]
})

# --------------------------------
# 4. DETAILED ORDER REPORT
# --------------------------------

order_details = df[[
    "Delivery_ID",
    "City",
    "Product_Type",
    "Quantity",
    "Product_Sales",
    "Delivery_Charge",
    "Order_Value",
    "Delivery_Status"
]]

# --------------------------------
# 5. PRODUCT-WISE ORDER REPORT
# --------------------------------

product_order_report = df.groupby("Product_Type").agg(
    Total_Orders=("Delivery_ID", "count"),
    Total_Quantity=("Quantity", "sum"),
    Total_Order_Value=("Order_Value", "sum")
).reset_index()

# --------------------------------
# 6. SAVE CSV REPORTS
# --------------------------------

order_summary.to_csv(
    REPORT_DIR / "order_summary_report.csv",
    index=False
)

order_details.to_csv(
    REPORT_DIR / "order_details_report.csv",
    index=False
)

product_order_report.to_csv(
    REPORT_DIR / "product_wise_order_report.csv",
    index=False
)

# --------------------------------
# VISUALIZATION 1: ORDER STATUS
# --------------------------------

status_counts = df["Delivery_Status"].value_counts()

plt.figure(figsize=(7, 7))

plt.pie(
    status_counts.values,
    labels=status_counts.index,
    autopct="%1.1f%%",
    startangle=90
)

plt.title("Order Status Distribution")
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "order_status_chart.png"
)

plt.show()

# --------------------------------
# VISUALIZATION 2: PRODUCT-WISE ORDERS
# --------------------------------

plt.figure(figsize=(10, 6))

plt.bar(
    product_order_report["Product_Type"],
    product_order_report["Total_Orders"]
)

plt.title("Product-wise Order Count")
plt.xlabel("Product Type")
plt.ylabel("Number of Orders")
plt.xticks(rotation=30, ha="right")
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "product_wise_order_chart.png"
)

plt.show()

# --------------------------------
# VISUALIZATION 3: CITY-WISE ORDERS
# --------------------------------

city_orders = df.groupby("City")["Delivery_ID"].count()

plt.figure(figsize=(7, 5))

plt.bar(
    city_orders.index,
    city_orders.values
)

plt.title("City-wise Order Count")
plt.xlabel("City")
plt.ylabel("Number of Orders")
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "city_wise_order_chart.png"
)

plt.show()

# --------------------------------
# 7. FINAL OUTPUT
# --------------------------------

print("\nORDER REPORT GENERATED SUCCESSFULLY")
print("-----------------------------------")

print("\nOrder Summary:")
print(order_summary)

print("\nProduct-wise Order Report:")
print(product_order_report)

print("\nTotal Orders:", total_orders)
print("Completed Orders:", completed_orders)
print("Unfinished Orders:", unfinished_orders)
print("Cancelled Orders:", cancelled_orders)

print("\nAll order reports saved successfully.")
