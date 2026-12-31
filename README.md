# RouteSense – Delivery Intelligence AI

**AI Super 20 | AIMLverse Lab**

## Project Overview

RouteSense is a delivery intelligence and data analysis project developed to analyse delivery operations, evaluate estimated delivery time accuracy, identify data quality issues and generate meaningful business insights.

The project uses Python for data processing, statistical analysis, report generation and Streamlit for interactive dashboard development.

**Note:** This project uses a simulated delivery dataset created for analytical and demonstration purposes.

## Objectives

- Create and maintain a structured delivery dataset.
- Track individual delivery journeys and estimate updates.
- Identify missing values, unusual records and data quality issues.
- Clean and validate delivery records.
- Evaluate estimated delivery time accuracy.
- Perform statistical hypothesis testing and experiments.
- Generate business recommendations.
- Develop business reports and an interactive dashboard.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.12 | Programming language |
| Pandas | Data manipulation and analysis |
| NumPy | Numerical calculations |
| SciPy | Statistical analysis |
| Matplotlib | Data visualization |
| Streamlit | Interactive dashboard |
| Visual Studio Code | Development environment |

## Dataset Description

The project uses a simulated dataset containing 500 delivery records.

**Cities covered:**
- Madurai
- Dindigul

**Dataset attributes:**
- Delivery ID
- City
- Product Type
- Pickup Date
- Pickup Time
- Delivery Method
- Distance (KM)
- Traffic Level
- Initial Estimated Time (Minutes)
- Actual Delivery Time (Minutes)
- Delivery Status

## Project Structure

```text
RouteSense/
│
├── data/
│   ├── Original and uncleaned datasets
│   ├── Cleaned dataset
│   └── Task-wise analysis outputs
│
├── reports/
│   ├── Business report scripts
│   ├── Generated CSV reports
│   └── Visualization charts
│
├── src/
│   ├── task01_build_service.py
│   ├── task2_journey.py
│   ├── task3_record_audit.py
│   ├── task04_clean_records.py
│   ├── task05_estimate_accuracy.py
│   ├── task06_test_conclusion.py
│   ├── task07_recommendations.py
│   └── clean_dataset.py
│
├── dashboard.py
├── check_dataset.py
├── README.md
├── requirements.txt
├── RUN_LOG.txt
└── .gitignore
```

## Project Tasks

### Task 01 – Build Your Own Delivery Service
Created a simulated delivery dataset containing 500 records with delivery details, estimated times, actual times and delivery status.

### Task 02 – Follow a Parcel Through Its Journey
Tracked an individual delivery journey and maintained its original and updated estimated delivery times. Compared the estimates with the actual delivery duration.

### Task 03 – Find Records That Deserve a Closer Look
Performed data quality checks to identify missing values, delayed deliveries, unusual delivery durations, duplicate records and other potential concerns.

### Task 04 – Clean the Records and Explain Your Decisions
Created a cleaned master dataset and documented data cleaning decisions. Unfinished and cancelled deliveries were handled separately, while unusual records were retained for investigation.

### Task 05 – Evaluate Delivery Estimate Accuracy
Evaluated delivery time accuracy using Mean Absolute Error (MAE), Mean Squared Error (MSE), Root Mean Squared Error (RMSE) and Mean Signed Error. Also compared performance across cities and delivery methods.

### Task 06 – Test the Conclusion
Performed statistical hypothesis testing to determine whether actual delivery times were significantly higher than estimated times on average.

Conducted three experiments:
1. Changed an individual delivery estimate.
2. Tested seconds-to-minutes conversion.
3. Evaluated the effect of a duplicate record.

### Task 07 – Give Business Recommendations
Generated recommendations based on delivery performance, ETA accuracy, traffic, distance, delivery methods and data quality findings.

## Key Results

The following results were obtained from the simulated dataset:

| Metric | Result |
|---|---:|
| Total Delivery Records | 500 |
| Completed Deliveries | 390 |
| Unfinished Deliveries | 82 |
| Cancelled Deliveries | 28 |
| Mean Signed Error | 1.7821 minutes |
| Mean Absolute Error (MAE) | 4.7513 minutes |
| Mean Squared Error (MSE) | 44.9256 |
| Root Mean Squared Error (RMSE) | 6.7027 minutes |
| T-statistic | 5.4396 |
| P-value | 4.729897 × 10⁻⁸ |

The positive mean signed error indicates that actual delivery times were higher than estimated times on average.

The hypothesis test rejected the null hypothesis at a 0.05 significance level.

## Business Reports

The project generates business reports covering:

- Sales Summary
- Product-wise Sales
- City-wise Sales
- Order Summary
- Product-wise Orders
- Delivery Summary
- City-wise Delivery
- Delivery Method Analysis
- Delivery Performance Summary
- City-wise Performance
- Individual Delivery Performance

Multiple CSV reports and visualization charts are generated and stored in the `reports` folder.

## Interactive Dashboard

An interactive dashboard was developed using Streamlit.

The dashboard contains five analytical sections:

1. Sales Analysis
2. Order Analysis
3. Delivery Analysis
4. Performance
5. Business Insights

It provides important metrics, charts, comparisons and business insights in a single interface.
## Dashboard Preview

The RouteSense dashboard provides a consolidated view of delivery operations through interactive charts, performance metrics and business insights.

**Dashboard Sections:**
- Sales Analysis
- Order Analysis
- Delivery Analysis
- Performance
- Business Insights

*Dashboard screenshots can be added here.*

## Detailed Performance Analysis

### City-wise Performance

| City | Completed Trips | MAE |
|---|---:|---:|
| Dindigul | 225 | 4.78 minutes |
| Madurai | 165 | 4.72 minutes |

### Delivery Method Performance

| Delivery Method | Completed Trips | MAE |
|---|---:|---:|
| Bicycle | 109 | 6.32 minutes |
| Scooter | 281 | 4.14 minutes |

The results indicate that bicycle deliveries had a higher average absolute estimation error than scooter deliveries in this simulated dataset.

## Installation and Execution

### Prerequisites
- Python 3.12
- Visual Studio Code

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/RouteSense-Delivery-Intelligence-AI.git
```

### 2. Open the Project Directory

```bash
cd RouteSense-Delivery-Intelligence-AI
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Execute Project Tasks

Run the following scripts from the project root directory:

```bash
python src/task01_build_service.py
python src/task2_journey.py
python src/task3_record_audit.py
python src/task04_clean_records.py
python src/task05_estimate_accuracy.py
python src/task06_test_conclusion.py
python src/task07_recommendations.py
```

### 5. Run the Dashboard

```bash
streamlit run dashboard.py
```

The dashboard will open in the web browser.

**Note:** Execute the task scripts in sequence because later tasks may depend on outputs generated by earlier tasks.

## Limitations

- The project uses simulated delivery data rather than live business records.
- The analysis depends on the available dataset and its attributes.
- Results may differ when applied to real-world delivery operations.
- Real-time tracking and predictive ETA modelling are not currently implemented.

## Future Enhancements

- Integrate real-time GPS tracking.
- Develop predictive delivery time models.
- Include live traffic information.
- Expand delivery coverage to additional cities.
- Improve business analytics with additional operational data.

## Conclusion

RouteSense demonstrates a structured approach to delivery data analysis, data quality auditing, data cleaning, ETA accuracy evaluation, statistical testing and business reporting.

The project transforms delivery records into meaningful analytical results and business insights using Python-based analysis and interactive visualization.

It provides a foundation for understanding delivery operations and identifying opportunities to improve delivery-time estimation and operational performance.

---

**Project Name:** RouteSense – Delivery Intelligence AI  
**Program:** AI Super 20  
**Platform:** AIMLverse Lab  
**Domain:** Artificial Intelligence and Data Analytics