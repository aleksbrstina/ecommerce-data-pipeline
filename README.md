# E-commerce Data Pipeline

A cloud-based ETL pipeline built with Python, Pandas, and AWS S3 to process e-commerce data, perform data quality checks, and generate analytical datasets.

## Project Overview

This project implements an end-to-end ETL pipeline for processing synthetic e-commerce data.

The pipeline extracts raw CSV files from Amazon S3, cleans and transforms the data using Python and Pandas, validates data quality, and generates analytical datasets for reporting and business analysis.

The project follows a simplified Medallion Architecture, organizing data into Raw, Processed, and Curated layers.

## Architecture

```mermaid
flowchart TD
    A["Raw CSV Files<br/>Amazon S3"] --> B["Extract<br/>Python + Boto3"]
    B --> C["Transform & Clean<br/>Pandas"]
    C --> D["Data Validation"]
    D --> E["Processed Layer<br/>Amazon S3"]
    E --> F["Join Datasets<br/>Customers + Products + Orders"]
    F --> G["Sales Dataset"]
    G --> H["Analytics Aggregations"]
    H --> I["Curated Layer<br/>Amazon S3"]
    I --> J["SQL Analysis<br/>DuckDB"]

    B --> K["Logging & Monitoring"]
    C --> K
    D --> K
    H --> K
    K --> L["Execution Metrics<br/>Amazon S3"]
```

### Data Layers

| Layer | Description |
|---|---|
| Raw | Original CSV files uploaded to Amazon S3. |
| Processed | Cleaned and validated datasets, including the joined sales dataset. |
| Curated | Aggregated datasets prepared for analytical queries and reporting. |
| Monitoring | Pipeline execution metrics and processing history. |

## Technologies Used

- **Python** – Core programming language for implementing the ETL pipeline.
- **Pandas** – Data cleaning, transformation, validation, joins, and aggregations.
- **AWS S3** – Cloud object storage for raw, processed, curated, and monitoring data.
- **Boto3** – Python SDK used to interact with Amazon S3.
- **DuckDB** – SQL-based analysis of processed and analytical datasets.
- **Pytest** – Automated testing of data transformations, validation, and pipeline execution.
- **Logging** – Pipeline execution tracking and error reporting.

## Dataset

The project uses synthetic e-commerce data consisting of three CSV files:

| Dataset | Description | Records |
|---|---|---:|
| customers.csv | Customer information | 100 |
| products.csv | Product catalog | 20 |
| orders.csv | Order-line transaction data | 500 |

The orders dataset contains individual order lines. Each record includes customer and product references, order date, quantity, unit price, order status, and shipping city.

## ETL Pipeline

The pipeline consists of the following stages:

### 1. Extract

Raw CSV files are read from Amazon S3 using Boto3 and loaded into Pandas DataFrames.

### 2. Data Inspection

Initial data quality checks are performed to inspect:
- Dataset dimensions
- Column data types
- Missing values
- Duplicate records

### 3. Transform

The raw datasets are cleaned and transformed:
- Whitespace is removed from string columns.
- Date columns are converted to datetime format.
- Invalid dates are handled using Pandas coercion.

### 4. Data Validation

The pipeline performs multiple validation checks:
- Missing values
- Duplicate primary keys
- Negative prices
- Invalid quantities
- Unknown customer and product references
- Invalid dates
- Unsupported order statuses
- Duplicate records

If validation fails, the pipeline stops and records a failed execution status.

### 5. Load Processed Data

Cleaned and validated datasets are uploaded to the Processed layer in Amazon S3.

### 6. Create Sales Dataset

The customers, products, and orders datasets are joined using their respective keys.

A `total_amount` column is calculated:

`total_amount = quantity * unit_price`

### 7. Generate Analytics

The pipeline generates four analytical datasets using completed and shipped order lines:

- **Monthly Revenue** – Revenue, items sold, and order-line count by month.
- **Sales by Category** – Revenue and quantity sold by product category.
- **Top Products** – Products ranked by quantity sold.
- **Sales by City** – Revenue and quantity sold by shipping city.

### 8. Load Curated Data

The analytical datasets are uploaded to the Curated layer in Amazon S3.

### 9. Monitoring

Each pipeline execution records:
- Execution ID
- Execution date
- Pipeline status
- Execution time
- Number of rows read
- Number of rows written per dataset

Execution metrics are stored in Amazon S3 under the Monitoring layer.

## Project Structure

```text
ecommerce-data-pipeline/
│
├── data/
│
├── logs/
│   └── pipeline.log
│
├── src/
│   ├── __init__.py
│   ├── main.py
│   ├── s3_client.py
│   ├── transform.py
│   ├── sql_analysis.py
│   ├── logger_config.py
│   ├── pipeline_metrics.py
│   ├── monitoring_analysis.py
│   └── validation_manual.py
│
├── tests/
│   ├── test_transform.py
│   ├── test_analytics.py
│   ├── test_pipeline.py
│   └── test_main.py
│
├── requirements.txt
└── README.md