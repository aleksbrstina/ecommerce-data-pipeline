import pandas as pd
import pytest

from src.transform import (
    clean_string_columns,
    convert_order_dates,
    convert_customer_dates,
    validate_data,
    create_sales_dataset,
    create_analytics_datasets
)


def test_etl_transformation_flow():

    # 1. ARRANGE - Prepare raw input data

    customers = pd.DataFrame({
        "customer_id": [1, 2],
        "first_name": [" Ana ", " Marko "],
        "last_name": [" Jovanovic ", " Petrovic "],
        "email": [" ana@test.com ", " marko@test.com "],
        "city": [" Belgrade ", " Novi Sad "],
        "signup_date": ["2025-01-01", "2025-02-01"]
    })

    products = pd.DataFrame({
        "product_id": [10, 20],
        "product_name": [" Laptop ", " Mouse "],
        "category": [" Electronics ", " Accessories "],
        "list_price": [120.0, 60.0]
    })

    orders = pd.DataFrame({
        "order_line_id": [1, 2, 3],
        "order_id": [101, 102, 103],
        "customer_id": [1, 2, 1],
        "product_id": [10, 20, 10],
        "order_date": [
            "2026-01-10",
            "2026-01-15",
            "2026-02-05"
        ],
        "quantity": [2, 1, 3],
        "unit_price": [100.0, 50.0, 100.0],
        "order_status": [
            "completed",
            "shipped",
            "cancelled"
        ],
        "shipping_city": [
            " Belgrade ",
            " Novi Sad ",
            " Belgrade "
        ]
    })

    # 2. TRANSFORM - Clean strings and convert dates

    customers = clean_string_columns(customers)
    products = clean_string_columns(products)
    orders = clean_string_columns(orders)

    customers = convert_customer_dates(customers)
    orders = convert_order_dates(orders)

    # 3. VALIDATE - Check data quality

    validate_data(customers, products, orders)

    # 4. CREATE SALES DATASET

    sales = create_sales_dataset(
        orders,
        customers,
        products
    )

    # 5. CREATE ANALYTICS DATASETS

    analytics = create_analytics_datasets(sales)

    # 6. ASSERT - Verify the final results

    assert len(sales) == 3

    assert sales.loc[0, "first_name"] == "Ana"
    assert sales.loc[0, "product_name"] == "Laptop"

    assert sales.loc[0, "total_amount"] == 200.0

    monthly_revenue = analytics["monthly_revenue"]

    assert len(monthly_revenue) == 1
    assert monthly_revenue.loc[0, "total_revenue"] == 250.0

    sales_by_category = analytics["sales_by_category"]

    assert len(sales_by_category) == 2

    sales_by_city = analytics["sales_by_city"]

    assert len(sales_by_city) == 2

def test_etl_pipeline_stops_when_validation_fails():

    customers = pd.DataFrame({
        "customer_id": [1],
        "first_name": ["Ana"],
        "last_name": ["Jovanovic"],
        "email": ["ana@test.com"],
        "city": ["Belgrade"],
        "signup_date": pd.to_datetime(["2025-01-01"])
    })

    products = pd.DataFrame({
        "product_id": [10],
        "product_name": ["Laptop"],
        "category": ["Electronics"],
        "list_price": [120.0]
    })

    orders = pd.DataFrame({
        "order_line_id": [1],
        "order_id": [101],
        "customer_id": [999],
        "product_id": [10],
        "order_date": pd.to_datetime(["2026-01-10"]),
        "quantity": [2],
        "unit_price": [100.0],
        "order_status": ["completed"],
        "shipping_city": ["Belgrade"]
    })

    with pytest.raises(ValueError, match="unknown customer_id"):
        validate_data(customers, products, orders)