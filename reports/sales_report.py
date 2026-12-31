
import pandas as pd
import matplotlib.pyplot as plt

# Load the sales dataset
df = pd.read_csv("data/sales.csv")

# Calculate overall sales information
total_orders = len(df)
completed_orders = (df["Delivery_Status"] == "Completed").sum()
total_sales = df["Product_Sales"].sum()
total_delivery_charges = df["Delivery_Charge"].sum()
total_revenue = df["Recognized_Revenue"].sum()

# Create sales summary
sales_summary = pd.DataFrame({
    "Metric": [
        "Total Orders",
        "Completed Orders",
        "Total Product Sales",
        "Total Delivery Charges",
        "Recognized Revenue"
    ],
    "Value": [
        total_orders,
        completed_orders,
        total_sales,
        total_delivery_charges,
        total_revenue
    ]
})

# Product-wise sales
product_report = df.groupby("Product_Type").agg(
    Total_Quantity=("Quantity", "sum"),
    Total_Sales=("Product_Sales", "sum")
).reset_index()

# City-wise sales
city_report = df.groupby("City").agg(
    Total_Orders=("Delivery_ID", "count"),
    Total_Sales=("Product_Sales", "sum"),
    Recognized_Revenue=("Recognized_Revenue", "sum")
).reset_index()

# Save CSV reports
sales_summary.to_csv("reports/sales_summary_report.csv", index=False)
product_report.to_csv("reports/product_wise_sales_report.csv", index=False)
city_report.to_csv("reports/city_wise_sales_report.csv", index=False)

# --------------------------------
# VISUALIZATION 1: Product-wise Sales
# --------------------------------

plt.figure(figsize=(10, 6))
plt.bar(product_report["Product_Type"], product_report["Total_Sales"])

plt.title("Product-wise Sales")
plt.xlabel("Product Type")
plt.ylabel("Total Sales (INR)")
plt.xticks(rotation=30, ha="right")
plt.tight_layout()

plt.savefig("reports/product_wise_sales_chart.png")
plt.show()

# --------------------------------
# VISUALIZATION 2: City-wise Sales
# --------------------------------

plt.figure(figsize=(8, 5))
plt.bar(city_report["City"], city_report["Total_Sales"])

plt.title("City-wise Sales")
plt.xlabel("City")
plt.ylabel("Total Sales (INR)")
plt.tight_layout()

plt.savefig("reports/city_wise_sales_chart.png")
plt.show()

# --------------------------------
# VISUALIZATION 3: Revenue Summary
# --------------------------------

revenue_data = pd.Series({
    "Product Sales": total_sales,
    "Delivery Charges": total_delivery_charges,
    "Recognized Revenue": total_revenue
})

plt.figure(figsize=(8, 5))
plt.bar(revenue_data.index, revenue_data.values)

plt.title("Sales and Revenue Summary")
plt.xlabel("Revenue Category")
plt.ylabel("Amount (INR)")
plt.tight_layout()

plt.savefig("reports/revenue_summary_chart.png")
plt.show()

# Final output
print("SALES REPORT GENERATED SUCCESSFULLY")
print("-----------------------------------")
print(sales_summary)

print("\nProduct-wise Sales:")
print(product_report)

print("\nCity-wise Sales:")
print(city_report)
