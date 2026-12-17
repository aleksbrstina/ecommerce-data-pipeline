# E-commerce Data Pipeline — Architecture

## Overview

This project implements a batch ETL pipeline that processes synthetic e-commerce data using Python, Pandas, Amazon S3, and DuckDB.

The pipeline follows a simplified Medallion Architecture, organizing data into three layers: Raw, Processed, and Curated.

## Architecture Diagram

```mermaid
flowchart TD
    A["Synthetic E-commerce Data<br/>customers.csv<br/>products.csv<br/>orders.csv"]

    B[("Amazon S3<br/>RAW Layer")]

    C["Python ETL Application<br/>Boto3"]

    D["Data Processing — Pandas<br/>Cleaning<br/>Date Conversion<br/>Joins<br/>Aggregations"]

    E["Data Validation<br/>Missing Values<br/>Duplicates<br/>Primary & Foreign Keys<br/>Business Rules"]

    F[("Amazon S3<br/>PROCESSED Layer")]

    G["Analytics Processing<br/>Pandas Aggregations"]

    H["SQL Analysis<br/>DuckDB"]

    I[("Amazon S3<br/>CURATED Layer")]

    J["Analytics Datasets<br/>Monthly Revenue<br/>Sales by Category<br/>Top Products<br/>Sales by City"]

    K["Monitoring & Logging<br/>Execution Status<br/>Duration<br/>Rows Read / Written"]

    L["Automated Tests<br/>Pytest"]

    A --> B
    B --> C
    C --> D
    D --> E
    E -->|Valid data| F
    F --> G
    G --> H
    H --> I
    I --> J

    C -.-> K
    D -.-> K
    E -.-> K
    G -.-> K
    C -.-> L
```

## Data Flow

### 1. Raw Layer — Amazon S3

The pipeline starts with three synthetic CSV datasets uploaded to Amazon S3:

- `customers.csv`
- `products.csv`
- `orders.csv`

These files represent the original source data.

### 2. Extraction

The Python application uses Boto3 to retrieve CSV files from the S3 Raw layer.

Pandas loads the files into DataFrames for further processing.

### 3. Transformation and Validation

Pandas is used to:
- Clean string columns.
- Convert date columns.
- Join customers, products, and orders.
- Calculate order-line revenue.
- Generate analytical aggregations.

Data validation checks data quality, including missing values, duplicate records, key constraints, valid dates, and business rules.

### 4. Processed Layer — Amazon S3

Cleaned and validated datasets are stored in the Processed layer:

- `customers.csv`
- `products.csv`
- `orders.csv`
- `sales.csv`

The sales dataset combines order, customer, and product information.

### 5. Analytics

The pipeline generates analytical datasets using Pandas.

DuckDB is used for local SQL-based analysis of the processed data.

### 6. Curated Layer — Amazon S3

The final analytical datasets are stored in the Curated layer:

- `monthly_revenue.csv`
- `sales_by_category.csv`
- `top_products.csv`
- `sales_by_city.csv`

These datasets are structured for reporting and further analysis.

### 7. Monitoring and Testing

The pipeline includes:
- Logging of pipeline execution and errors.
- Execution metrics, including duration, status, and row counts.
- Storage of execution metrics in the S3 Monitoring prefix.
- Automated tests using Pytest.

## Technologies

| Technology | Purpose |
|---|---|
| Python | ETL pipeline implementation |
| Pandas | Data cleaning and transformation |
| Boto3 | AWS S3 integration |
| Amazon S3 | Cloud data storage |
| DuckDB | Local SQL-based data analysis |
| Pytest | Automated testing |
| Logging | Execution monitoring and error tracking |

## Architecture Notes

This is a simplified Medallion Architecture implemented as a batch ETL pipeline.

Amazon S3 is used as cloud object storage. DuckDB runs locally and is not an AWS-hosted data warehouse.