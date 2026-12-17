# E-commerce Data Pipeline

A cloud-based batch ETL pipeline built with Python, Pandas, and Amazon S3 to process e-commerce data, perform data quality checks, and generate analytical datasets.

## Project Overview

This project implements an end-to-end batch ETL pipeline for processing synthetic e-commerce data stored in Amazon S3.

The pipeline extracts raw CSV files, cleans and transforms the data using Python and Pandas, validates data quality, and generates analytical datasets for reporting and business analysis.

The project follows a simplified **Medallion Architecture**, organizing data into three main layers: Raw, Processed, and Curated.

Additionally, DuckDB is used for independent SQL-based analysis of processed data and pipeline monitoring metrics.

## Architecture

```mermaid
flowchart TD
    subgraph S3["Amazon S3"]
        RAW["Raw Layer<br/>Source CSV files"]
        PROCESSED["Processed Layer<br/>Cleaned datasets and sales.csv"]
        CURATED["Curated Layer<br/>Aggregated datasets"]
        MONITORING["Monitoring Layer<br/>Execution metrics"]
    end

    subgraph ETL["Python ETL Pipeline"]
        EXTRACT["Extract<br/>Boto3"]
        CLEAN["Clean and Transform<br/>Pandas"]
        VALIDATE["Data Validation"]
        JOIN["Join Datasets<br/>Customers, Products, Orders"]
        AGGREGATE["Generate Aggregations<br/>Pandas"]
    end

    RAW --> EXTRACT
    EXTRACT --> CLEAN
    CLEAN --> VALIDATE
    VALIDATE --> PROCESSED
    PROCESSED --> JOIN
    JOIN --> AGGREGATE
    AGGREGATE --> CURATED

    ETL -.-> MONITORING

    subgraph ANALYSIS["Independent SQL Analysis"]
        SQL["DuckDB SQL Analysis"]
        MON["DuckDB Monitoring Analysis"]
    end

    PROCESSED -.-> SQL
    MONITORING -.-> MON
```

### Data Layers

| Layer | Description |
|---|---|
| Raw | Original source CSV files stored in Amazon S3. |
| Processed | Cleaned and validated datasets, including the joined sales dataset. |
| Curated | Aggregated datasets prepared for analytical queries and reporting. |
| Monitoring | Pipeline execution metrics and processing history. |

## Technologies Used

- **Python** – Core programming language for implementing the ETL pipeline.
- **Pandas** – Data cleaning, transformation, validation, joins, and aggregations.
- **Amazon S3** – Cloud object storage for raw, processed, curated, and monitoring data.
- **Boto3** – Python SDK used to interact with Amazon S3.
- **DuckDB** – Local SQL-based analysis of processed data and monitoring metrics.
- **Pytest** – Automated testing of data transformations and pipeline execution.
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

The main ETL workflow consists of the following stages:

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

```python
total_amount = quantity * unit_price
```

The resulting dataset is stored as `processed/sales.csv`.

### 7. Generate Analytics

The pipeline generates four analytical datasets using completed and shipped order lines:

- **Monthly Revenue** – Revenue, items sold, and order-line count by month.
- **Sales by Category** – Revenue and quantity sold by product category.
- **Top Products** – Products ranked by quantity sold.
- **Sales by City** – Revenue and quantity sold by shipping city.

### 8. Load Curated Data

The analytical datasets are uploaded to the Curated layer in Amazon S3.

## SQL Analysis with DuckDB

DuckDB is used as a separate local SQL analysis engine. It is not part of the main ETL execution flow.

The `sql_analysis.py` module reads the processed sales dataset from Amazon S3 and performs analytical SQL queries, including:

- Total revenue
- Revenue by product category
- Top-selling products
- Sales by city
- Monthly revenue

DuckDB is used locally and does not serve as an AWS data warehouse.

## Pipeline Monitoring

Each pipeline execution records:

- Execution ID
- Execution date
- Pipeline status
- Execution duration
- Number of rows read
- Number of rows written per dataset

Execution metrics are stored as CSV files in Amazon S3 under the Monitoring layer.

The `monitoring_analysis.py` module retrieves historical monitoring files and uses DuckDB to analyze execution history, statuses, durations, and processed data volumes.

## Logging and Testing

### Logging

Python logging is used to track pipeline execution information and errors.

Log files are stored locally in:

`logs/pipeline.log`

### Testing

Pytest is used for automated testing of:

- Data transformations
- Analytical dataset generation
- Pipeline execution
- Main pipeline behavior

## Project Structure

```text
ecommerce-data-pipeline/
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
├── docs/
│   └── architecture.md
│
├── requirements.txt
├── .gitignore
└── README.md
```

**Note:** The `data/` and `logs/` directories are created or used locally during development and execution. They are not tracked in the Git repository.

## Running the Project

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Configure AWS credentials locally so that Boto3 can access the S3 bucket.

Run the main ETL pipeline from the project root:

```bash
python -m src.main
```

Run automated tests:

```bash
python -m pytest -v
```

## Architecture Summary

The project demonstrates a batch data engineering workflow using cloud object storage, Python-based ETL processing, data validation, analytical transformations, and monitoring.

The main data flow follows:

**Raw S3 → Python ETL → Processed S3 → Pandas Aggregations → Curated S3**

DuckDB provides an additional, independent layer for SQL analysis and monitoring.