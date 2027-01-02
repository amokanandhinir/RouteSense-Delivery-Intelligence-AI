# ROUTESENSE – Delivery Intelligence AI

**AI Super 20 | AIMLverse Lab**

## Project Overview

RouteSense is a delivery intelligence and data analysis project developed to analyse delivery operations, evaluate estimated delivery time accuracy, identify data quality issues and generate meaningful business insights.

The project uses Python for data processing, statistical analysis, data cleaning, report generation and performance evaluation. Streamlit is used to develop an interactive dashboard for visualising delivery, sales, order and business performance.

**Note:** This project uses a simulated delivery dataset created for analytical and demonstration purposes.

## Objectives

- Create and maintain a simulated delivery service dataset.
- Track delivery journeys and estimated delivery time updates.
- Identify missing values, duplicate records and unusual entries.
- Clean inconsistent and invalid delivery records.
- Evaluate estimated delivery time accuracy using statistical measures.
- Test conclusions through experiments and hypothesis testing.
- Generate actionable recommendations to improve delivery operations.
- Analyse sales, orders, products and delivery performance.
- Develop an interactive dashboard to present business insights.

## Technologies Used

- **Programming Language:** Python
- **Data Analysis:** Pandas, NumPy
- **Data Visualisation:** Matplotlib
- **Statistical Analysis:** SciPy
- **Dashboard Development:** Streamlit
- **Dataset Format:** CSV
- **Development Environment:** Visual Studio Code

## Project Structure

```text
ROUTESENSE/
│
├── data/
│   ├── uncleaned_deliverydata.csv
│   ├── cleaned_delivery_data.csv
│   ├── sales.csv
│   └── generated analysis files
│
├── src/
│   ├── task01_build_service.py
│   ├── task2_journey.py
│   ├── task3_record_audit.py
│   ├── task04_clean_records.py
│   ├── task05_estimate_accuracy.py
│   ├── task06_test_conclusion.py
│   └── task07_recommendations.py
│
├── reports/
│   ├── sales_report.py
│   ├── order_report.py
│   ├── delivery_report.py
│   ├── delivery_performance_report.py
│   ├── productwisereport.py
│   └── generated reports and charts
│
├── dashboard.py
├── requirements.txt
└── README.md
```

## Dataset Description

The project uses a simulated delivery dataset containing information about delivery operations.

The dataset includes:

- Delivery ID
- City
- Product Type
- Pickup Date and Time
- Delivery Method
- Distance
- Traffic Level
- Initial Estimated Delivery Time
- Actual Delivery Time
- Delivery Status

**Dataset configuration:**

- Cities: Dindigul and Madurai
- Delivery Methods: Bicycle and Scooter
- Delivery Statuses: Completed, Unfinished and Cancelled
- Original Records: 600
- Cleaned Records: 570

## Project Implementation – Seven Tasks

### Task 01 – Build Your Delivery Service

Created the simulated delivery dataset containing 600 records.

The dataset represents delivery operations in Dindigul and Madurai using Bicycle and Scooter delivery methods.

**Initial delivery status distribution:**

| Delivery Status | Records |
|---|---:|
| Completed | 465 |
| Unfinished | 107 |
| Cancelled | 28 |
| **Total** | **600** |

### Task 02 – Track a Delivery Journey

Tracked an individual delivery journey and recorded changes in estimated delivery time.

The task maintains an estimate history and compares different estimates with the actual delivery duration.

**Example: Delivery RS001**

| Estimate | Estimated Time | Actual Time | Result |
|---|---:|---:|---|
| Original | 30 min | 34 min | Underestimated |
| Updated | 40 min | 34 min | Faster than estimated |

This demonstrates how delivery estimates can change during a delivery journey.

### Task 03 – Audit the Records

Performed a data quality audit to identify missing values, duplicate entries and unusual records.

**Audit Results:**

| Data Quality Issue | Count |
|---|---:|
| Original Records | 600 |
| Missing Actual Delivery Times | 137 |
| Exact Duplicate Rows | 0 |
| Similar-looking Entries | 0 |
| Delays Greater Than 10 Minutes | 61 |
| Unusually Long Delivery Times | 16 |
| Unusually Long Distances | 1 |
| Negative Actual Delivery Times | 1 |
| Negative Distances | 1 |
| Unique Records Requiring Investigation | 205 |

The audit helped identify records that required further investigation and cleaning.

### Task 04 – Clean the Records

Cleaned the original dataset by removing invalid records and checking duplicate entries.

**Cleaning Results:**

| Cleaning Metric | Count |
|---|---:|
| Original Records | 600 |
| Invalid Records Removed | 30 |
| Exact Duplicate Rows Removed | 0 |
| Final Cleaned Records | 570 |
| Missing Values Remaining | 128 |

The final cleaned dataset contains 570 records and is used for further analysis.

### Task 05 – Evaluate Estimated Delivery Time Accuracy

Evaluated the accuracy of initial estimated delivery times against actual delivery durations.

The analysis uses completed deliveries with valid time values.

**Overall Performance:**

| Metric | Result |
|---|---:|
| Completed Trips Analysed | 442 |
| Average Signed Error | 2.58 minutes |
| Mean Absolute Error (MAE) | 5.78 minutes |
| Mean Squared Error (MSE) | 70.00 |
| Root Mean Squared Error (RMSE) | 8.37 minutes |
| Underestimated Deliveries | 257 |
| Overestimated Deliveries | 147 |
| Accurately Estimated Deliveries | 38 |

A positive signed error indicates that actual delivery durations were higher than the estimated durations on average.

**City-wise Comparison:**

| City | Trips | MAE | RMSE |
|---|---:|---:|---:|
| Dindigul | 249 | 5.54 | 7.83 |
| Madurai | 193 | 6.10 | 9.02 |

**Delivery Method Comparison:**

| Delivery Method | Trips | MAE | RMSE |
|---|---:|---:|---:|
| Bicycle | 131 | 7.82 | 11.25 |
| Scooter | 311 | 4.93 | 6.79 |

In this simulated dataset, Scooter deliveries have lower average estimation error than Bicycle deliveries.

### Task 06 – Test the Conclusion

Conducted statistical hypothesis testing to determine whether actual delivery durations were significantly higher than estimated durations on average.

**Hypotheses:**

- H0 (Null Hypothesis): The mean signed error is zero.
- H1 (Alternative Hypothesis): The mean signed error is greater than zero.

**Test Configuration:**

| Parameter | Result |
|---|---:|
| Significance Level | 0.05 |
| Number of Trips | 442 |
| Mean Signed Error | 2.5792 |
| T-Statistic | 6.8049 |
| P-Value | 1.655698 × 10⁻¹¹ |

**Decision:** Reject the null hypothesis because the p-value is less than 0.05.

**Conclusion:** There is statistically significant evidence that actual delivery durations are higher than estimated durations on average in this dataset.

**Experiments Conducted:**

1. Changed an estimated delivery time to examine its effect on performance metrics.
2. Converted delivery time from minutes to seconds and back to verify unit consistency.
3. Introduced an exact duplicate record to test duplicate detection and its effect on statistical results.

The experiments demonstrated how changes in estimates, unit conversion and duplicate records affect delivery analysis.

### Task 07 – Recommendations to Asha

Generated recommendations using the completed delivery performance analysis.

**Final Dataset Summary:**

| Metric | Result |
|---|---:|
| Uncleaned Records | 600 |
| Cleaned Records | 570 |
| Completed Trips Used | 442 |
| Other Trips Excluded | 128 |

**Recommendations Generated:**

1. Use historical completed delivery records when preparing new estimates.
2. Consider traffic level, delivery distance and delivery method.
3. Review Bicycle delivery estimates because their MAE was higher than Scooter delivery MAE.
4. Monitor underestimation because actual delivery times exceeded estimates in more completed trips.
5. Investigate unusually long trips using rider records and GPS information.
6. Keep unfinished and cancelled deliveries separate from completed-trip ETA accuracy calculations.
7. Check duplicate records and missing values before future analysis.
8. Update the estimation process as more reliable delivery records become available.
9. Review how estimates allow for additional delivery time because the overall signed error is positive.

**Files Generated:**

- `asha_recommendation_report.csv`
- `task7_performance_summary.csv`
- `task7_delivery_trace.csv`
- `task7_audit_trail.csv`
- `task7_reproduction_guide.txt`

## Business Reports and Analysis

In addition to the seven project tasks, separate Python scripts generate business reports using the cleaned delivery and sales datasets.

### 1. Sales Analysis

| Metric | Result |
|---|---:|
| Total Orders | 570 |
| Completed Orders | 442 |
| Total Product Sales | ₹2,44,845 |
| Total Delivery Charges | ₹30,952.50 |
| Recognized Revenue | ₹2,12,388 |

### 2. Order Analysis

| Order Status | Count |
|---|---:|
| Completed | 442 |
| Unfinished | 100 |
| Cancelled | 28 |
| **Total** | **570** |

### 3. Delivery Analysis

| Delivery Status | Percentage |
|---|---:|
| Completed | 77.54% |
| Unfinished | 17.54% |
| Cancelled | 4.91% |

The report also provides city-wise and delivery-method-wise delivery statistics.

### 4. Delivery Performance Analysis

The performance report evaluates estimated delivery times against actual delivery times.

Key results:

- Average Estimated Time: 37.36 minutes
- Average Actual Time: 39.93 minutes
- Average Time Difference: 2.58 minutes
- MAE: 5.78 minutes
- MSE: 70.00
- RMSE: 8.37 minutes

### 5. Product-wise Business Analysis

The product-wise report analyses orders, quantities, order values, delivery charges, recognized revenue and percentage contributions for each product category.

**Product Categories:**

- Books & Stationery
- Clothing
- Electronics
- Food
- Grocery
- Medicine
- Personal Care

## Interactive Streamlit Dashboard

Developed an interactive dashboard to display the generated business reports and delivery performance analysis.

The dashboard contains five sections:

1. **Sales Analysis** – Displays sales summaries, product-wise sales and city-wise sales.
2. **Order Analysis** – Displays order counts and order status distribution.
3. **Delivery Analysis** – Displays delivery status, city-wise and method-wise performance.
4. **Delivery Performance** – Displays estimated versus actual delivery times and accuracy metrics.
5. **Business Insights** – Presents important business findings from the generated reports.

## Installation and Execution

### Step 1 – Clone or Download the Project

Download the project and open its folder in Visual Studio Code.

### Step 2 – Install Required Libraries

Open the terminal in the project directory and run:

```bash
pip install -r requirements.txt
```

### Step 3 – Execute the Seven Tasks

Run the task scripts in the following order:

```bash
python -m src.task01_build_service
python -m src.task2_journey
python -m src.task3_record_audit
python -m src.task04_clean_records
python -m src.task05_estimate_accuracy
python src/task06_test_conclusion.py
python src/task07_recommendations.py
```

### Step 4 – Generate Business Reports

Run the following commands from the main project directory:

```bash
python reports/sales_report.py
python reports/order_report.py
python reports/delivery_report.py
python reports/delivery_performance_report.py
python reports/productwisereport.py
```

### Step 5 – Launch the Dashboard

Run:

```bash
python -m streamlit run dashboard.py
```

Open the local URL displayed in the terminal:

```text
http://localhost:8501
```

## Important Notes and Assumptions

- The delivery dataset is simulated and intended for educational and analytical purposes.
- The sales dataset is derived from the cleaned delivery dataset, preserving the delivery IDs and their order.
- Product unit prices are assumed values used to demonstrate sales calculations; they are not actual market prices.
- Recognized revenue is calculated only for completed deliveries.
- Unfinished and cancelled deliveries are excluded from completed-trip ETA accuracy calculations.
- The analysis results describe this simulated dataset and should not be treated as verified real-world delivery performance.

## Conclusion

RouteSense demonstrates how Python-based data analysis can be used to improve understanding of delivery operations and business performance.

The project successfully creates and audits delivery records, cleans inconsistent data, evaluates estimated delivery time accuracy, performs statistical hypothesis testing and generates practical recommendations.

The business reports and interactive Streamlit dashboard bring together sales, order, delivery and performance information in one place.

Through this project, data quality management, statistical analysis, report automation and dashboard development are combined to demonstrate a practical delivery intelligence system.

---

**Project:** ROUTESENSE – Delivery Intelligence AI  
**Program:** AI Super 20 | AIMLverse Lab  
**Status:** Completed