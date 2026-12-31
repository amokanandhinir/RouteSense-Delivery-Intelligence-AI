
import pandas as pd
import matplotlib.pyplot as plt
import os

# Create reports folder
os.makedirs("reports", exist_ok=True)

# --------------------------------
# LOAD SALES DATASET
# --------------------------------

df = pd.read_csv("data/sales.csv")

# --------------------------------
# PRODUCT-WISE ORDER ANALYSIS
# --------------------------------

product_report = df.groupby("Product_Type").agg(
    Total_Orders=("Delivery_ID", "count"),
    Total_Quantity=("Quantity", "sum"),
    Total_Order_Value=("Order_Value", "sum"),
    Total_Delivery_Charges=("Delivery_Charge", "sum"),
    Total_Recognized_Revenue=("Recognized_Revenue", "sum")
).reset_index()

# --------------------------------
# PRODUCT-WISE DELIVERY STATUS
# --------------------------------

product_status = pd.crosstab(
    df["Product_Type"],
    df["Delivery_Status"]
).reset_index()

# --------------------------------
# PRODUCT-WISE SALES PERCENTAGE
# --------------------------------

total_sales = df["Order_Value"].sum()

product_report["Sales_Percentage"] = (
    product_report["Total_Order_Value"] /
    total_sales * 100
)

# --------------------------------
# PRODUCT-WISE REVENUE PERCENTAGE
# --------------------------------

total_revenue = df["Recognized_Revenue"].sum()

product_report["Revenue_Percentage"] = (
    product_report["Total_Recognized_Revenue"] /
    total_revenue * 100
)

# --------------------------------
# SORT PRODUCTS BY ORDER VALUE
# --------------------------------

product_report = product_report.sort_values(
    by="Total_Order_Value",
    ascending=False
)

# --------------------------------
# SAVE CSV REPORTS
# --------------------------------

product_report.to_csv(
    "reports/product_wise_business_report.csv",
    index=False
)

product_status.to_csv(
    "reports/product_delivery_status_report.csv",
    index=False
)

# --------------------------------
# VISUALIZATION 1:
# PRODUCT-WISE ORDER VALUE
# --------------------------------

plt.figure(figsize=(10, 6))

plt.bar(
    product_report["Product_Type"],
    product_report["Total_Order_Value"]
)

plt.title("Product-wise Order Value")
plt.xlabel("Product Type")
plt.ylabel("Order Value (INR)")
plt.xticks(rotation=30, ha="right")
plt.tight_layout()

plt.savefig(
    "reports/product_order_value_chart.png"
)

plt.show()

# --------------------------------
# VISUALIZATION 2:
# PRODUCT-WISE QUANTITY
# --------------------------------

plt.figure(figsize=(10, 6))

plt.bar(
    product_report["Product_Type"],
    product_report["Total_Quantity"]
)

plt.title("Product-wise Quantity")
plt.xlabel("Product Type")
plt.ylabel("Total Quantity")
plt.xticks(rotation=30, ha="right")
plt.tight_layout()

plt.savefig(
    "reports/product_quantity_chart.png"
)

plt.show()

# --------------------------------
# VISUALIZATION 3:
# PRODUCT-WISE RECOGNIZED REVENUE
# --------------------------------

plt.figure(figsize=(10, 6))

plt.bar(
    product_report["Product_Type"],
    product_report["Total_Recognized_Revenue"]
)

plt.title("Product-wise Recognized Revenue")
plt.xlabel("Product Type")
plt.ylabel("Revenue (INR)")
plt.xticks(rotation=30, ha="right")
plt.tight_layout()

plt.savefig(
    "reports/product_revenue_chart.png"
)

plt.show()

# --------------------------------
# VISUALIZATION 4:
# PRODUCT-WISE DELIVERY STATUS
# --------------------------------

status_chart = pd.crosstab(
    df["Product_Type"],
    df["Delivery_Status"]
)

status_chart.plot(
    kind="bar",
    figsize=(11, 6)
)

plt.title("Product-wise Delivery Status")
plt.xlabel("Product Type")
plt.ylabel("Number of Orders")
plt.xticks(rotation=30, ha="right")
plt.legend(title="Delivery Status")
plt.tight_layout()

plt.savefig(
    "reports/product_delivery_status_chart.png"
)

plt.show()

# --------------------------------
# FINAL OUTPUT
# --------------------------------

print("PRODUCT-WISE REPORT GENERATED SUCCESSFULLY")
print("------------------------------------------")

print("\nProduct-wise Business Report:")
print(product_report)

print("\nProduct-wise Delivery Status:")
print(product_status)

print("\nTotal Order Value:", round(total_sales, 2))

print("Total Recognized Revenue:", round(total_revenue, 2))

print("\nAll product reports and charts saved successfully!")
