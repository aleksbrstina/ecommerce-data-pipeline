import pandas as pd

from src.transform import (
    create_sales_dataset,
    create_analytics_datasets
)


def test_create_sales_dataset():

    # Arrange: prepare test data

    orders = pd.DataFrame({
        "order_line_id": [1, 2],
        "order_id": [101, 102],
        "customer_id": [1, 2],
        "product_id": [10, 20],
        "order_date": pd.to_datetime([
            "2026-01-10",
            "2026-01-15"
        ]),
        "quantity": [2, 1],
        "unit_price": [100.0, 50.0],
        "order_status": ["completed", "shipped"],
        "shipping_city": ["Belgrade", "Novi Sad"]
    })

    customers = pd.DataFrame({
        "customer_id": [1, 2],
        "first_name": ["Ana", "Marko"],
        "last_name": ["Jovanovic", "Petrovic"],
        "email": ["ana@test.com", "marko@test.com"],
        "city": ["Belgrade", "Novi Sad"],
        "signup_date": pd.to_datetime([
            "2025-01-01",
            "2025-02-01"
        ])
    })

    products = pd.DataFrame({
        "product_id": [10, 20],
        "product_name": ["Laptop", "Mouse"],
        "category": ["Electronics", "Accessories"],
        "list_price": [120.0, 60.0]
    })

    # Act: execute the function

    sales = create_sales_dataset(
        orders,
        customers,
        products
    )

    # Assert: verify the results

    assert len(sales) == 2

    assert "first_name" in sales.columns
    assert "product_name" in sales.columns
    assert "total_amount" in sales.columns

    assert sales.loc[0, "first_name"] == "Ana"
    assert sales.loc[0, "product_name"] == "Laptop"

    assert sales.loc[0, "total_amount"] == 200.0
    assert sales.loc[1, "total_amount"] == 50.0

def test_create_analytics_datasets():

    sales = pd.DataFrame({
        "order_line_id": [1, 2, 3, 4],
        "order_date": pd.to_datetime([
            "2026-01-10",
            "2026-01-15",
            "2026-02-05",
            "2026-02-10"
        ]),
        "quantity": [2, 1, 3, 1],
        "unit_price": [100.0, 50.0, 20.0, 500.0],
        "total_amount": [200.0, 50.0, 60.0, 500.0],
        "order_status": [
            "completed",
            "shipped",
            "cancelled",
            "returned"
        ],
        "category": [
            "Electronics",
            "Accessories",
            "Sports",
            "Electronics"
        ],
        "product_id": [10, 20, 30, 10],
        "product_name": [
            "Laptop",
            "Mouse",
            "Ball",
            "Laptop"
        ],
        "shipping_city": [
            "Belgrade",
            "Novi Sad",
            "Nis",
            "Belgrade"
        ]
    })

    analytics = create_analytics_datasets(sales)

    # Only completed and shipped sales should be included

    monthly_revenue = analytics["monthly_revenue"]

    assert len(monthly_revenue) == 1

    assert monthly_revenue.loc[0, "total_revenue"] == 250.0
    assert monthly_revenue.loc[0, "total_items_sold"] == 3

    # Check category aggregation

    sales_by_category = analytics["sales_by_category"]

    assert len(sales_by_category) == 2

    # Check top products

    top_products = analytics["top_products"]

    assert len(top_products) == 2

    # Check city aggregation

    sales_by_city = analytics["sales_by_city"]

    assert len(sales_by_city) == 2

def test_create_sales_dataset_with_unknown_customer():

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

    sales = create_sales_dataset(orders, customers, products)

    assert len(sales) == 1
    assert pd.isna(sales.loc[0, "first_name"])

def test_create_sales_dataset_with_unknown_product():

    orders = pd.DataFrame({
        "order_line_id": [1],
        "order_id": [101],
        "customer_id": [1],
        "product_id": [999],
        "order_date": pd.to_datetime(["2026-01-10"]),
        "quantity": [2],
        "unit_price": [100.0],
        "order_status": ["completed"],
        "shipping_city": ["Belgrade"]
    })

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

    sales = create_sales_dataset(orders, customers, products)

    assert len(sales) == 1
    assert pd.isna(sales.loc[0, "product_name"])

def test_create_analytics_datasets_with_empty_data():

    sales = pd.DataFrame({
        "order_line_id": pd.Series(dtype="int"),
        "order_date": pd.Series(dtype="datetime64[ns]"),
        "quantity": pd.Series(dtype="int"),
        "unit_price": pd.Series(dtype="float"),
        "total_amount": pd.Series(dtype="float"),
        "order_status": pd.Series(dtype="str"),
        "category": pd.Series(dtype="str"),
        "product_id": pd.Series(dtype="int"),
        "product_name": pd.Series(dtype="str"),
        "shipping_city": pd.Series(dtype="str")
    })

    analytics = create_analytics_datasets(sales)

    assert len(analytics) == 4

    for dataframe in analytics.values():
        assert dataframe.empty

def test_create_analytics_datasets_without_valid_sales():

    sales = pd.DataFrame({
        "order_line_id": [1, 2],
        "order_date": pd.to_datetime([
            "2026-01-10",
            "2026-01-15"
        ]),
        "quantity": [2, 1],
        "unit_price": [100.0, 50.0],
        "total_amount": [200.0, 50.0],
        "order_status": ["cancelled", "returned"],
        "category": ["Electronics", "Accessories"],
        "product_id": [10, 20],
        "product_name": ["Laptop", "Mouse"],
        "shipping_city": ["Belgrade", "Novi Sad"]
    })

    analytics = create_analytics_datasets(sales)

    for dataframe in analytics.values():
        assert dataframe.empty