
import pandas as pd
import matplotlib.pyplot as plt

# Load sales dataset
df = pd.read_csv("data/sales.csv")

# Order summary
total_orders = len(df)
completed_orders = (df["Delivery_Status"] == "Completed").sum()
unfinished_orders = (df["Delivery_Status"] == "Unfinished").sum()
cancelled_orders = (df["Delivery_Status"] == "Cancelled").sum()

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

# Detailed order report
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

# Product-wise order report
product_order_report = df.groupby("Product_Type").agg(
    Total_Orders=("Delivery_ID", "count"),
    Total_Quantity=("Quantity", "sum"),
    Total_Order_Value=("Order_Value", "sum")
).reset_index()

# Save CSV reports
order_summary.to_csv("reports/order_summary_report.csv", index=False)
order_details.to_csv("reports/order_details_report.csv", index=False)
product_order_report.to_csv(
    "reports/product_wise_order_report.csv", index=False
)

# --------------------------------
# VISUALIZATION 1: Order Status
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
plt.savefig("reports/order_status_chart.png")
plt.show()

# --------------------------------
# VISUALIZATION 2: Product-wise Orders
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

plt.savefig("reports/product_wise_order_chart.png")
plt.show()

# --------------------------------
# VISUALIZATION 3: City-wise Orders
# --------------------------------

city_orders = df.groupby("City")["Delivery_ID"].count()

plt.figure(figsize=(7, 5))
plt.bar(city_orders.index, city_orders.values)

plt.title("City-wise Order Count")
plt.xlabel("City")
plt.ylabel("Number of Orders")
plt.tight_layout()

plt.savefig("reports/city_wise_order_chart.png")
plt.show()

# Final output
print("ORDER REPORT GENERATED SUCCESSFULLY")
print("-----------------------------------")
print(order_summary)

print("\nProduct-wise Order Report:")
print(product_order_report)
