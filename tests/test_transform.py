import pytest
import pandas as pd
from src.transform import (
    validate_data,
    convert_customer_dates
)

from src.transform import validate_data


@pytest.fixture
def valid_data():
    customers = pd.DataFrame({
        "customer_id": [1, 2],
        "first_name": ["Ana", "Marko"],
        "last_name": ["Jovic", "Petrovic"],
        "email": ["ana@gmail.com", "marko@gmail.com"],
        "city": ["Belgrade", "Novi Sad"],
        "signup_date": pd.to_datetime([
            "2025-01-01",
            "2025-02-01"
        ])
    })

    products = pd.DataFrame({
        "product_id": [101, 102],
        "product_name": ["Laptop", "Mouse"],
        "category": ["Electronics", "Electronics"],
        "list_price": [1000.0, 50.0]
    })

    orders = pd.DataFrame({
        "order_line_id": [1, 2],
        "order_id": [1001, 1002],
        "customer_id": [1, 2],
        "product_id": [101, 102],
        "order_date": pd.to_datetime([
            "2025-03-01",
            "2025-03-02"
        ]),
        "quantity": [1, 2],
        "unit_price": [1000.0, 50.0],
        "order_status": ["completed", "shipped"],
        "shipping_city": ["Belgrade", "Novi Sad"]
    })

    return customers, products, orders


def test_valid_data_passes(valid_data):
    customers, products, orders = valid_data

    validate_data(customers, products, orders)


def test_invalid_quantity(valid_data):
    customers, products, orders = valid_data

    orders.loc[0, "quantity"] = 0

    with pytest.raises(ValueError, match="Invalid order quantity"):
        validate_data(customers, products, orders)


def test_negative_price(valid_data):
    customers, products, orders = valid_data

    orders.loc[0, "unit_price"] = -100

    with pytest.raises(ValueError, match="Negative order unit price"):
        validate_data(customers, products, orders)


def test_duplicate_customer_id(valid_data):
    customers, products, orders = valid_data

    customers.loc[1, "customer_id"] = 1

    with pytest.raises(ValueError, match="Duplicate customer_id"):
        validate_data(customers, products, orders)


def test_unknown_customer_id(valid_data):
    customers, products, orders = valid_data

    orders.loc[0, "customer_id"] = 999

    with pytest.raises(ValueError, match="unknown customer_id"):
        validate_data(customers, products, orders)

def test_unknown_product_id(valid_data):
    customers, products, orders = valid_data

    orders.loc[0, "product_id"] = 999

    with pytest.raises(ValueError, match="unknown product_id"):
        validate_data(customers, products, orders)


def test_invalid_order_status(valid_data):
    customers, products, orders = valid_data

    orders.loc[0, "order_status"] = "unknown"

    with pytest.raises(ValueError, match="Invalid order statuses"):
        validate_data(customers, products, orders)


def test_missing_customer_id(valid_data):
    customers, products, orders = valid_data

    orders.loc[0, "customer_id"] = None

    with pytest.raises(ValueError, match="missing values"):
        validate_data(customers, products, orders)


def test_duplicate_order_line_id(valid_data):
    customers, products, orders = valid_data

    orders.loc[1, "order_line_id"] = orders.loc[0, "order_line_id"]

    with pytest.raises(ValueError, match="Duplicate order_line_id"):
        validate_data(customers, products, orders)


def test_invalid_signup_date(valid_data):
    customers, products, orders = valid_data

    customers.loc[0, "signup_date"] = pd.NaT

    with pytest.raises(ValueError, match="missing values"):
        validate_data(customers, products, orders)

def test_invalid_date_string_is_rejected(valid_data):

    customers, products, orders = valid_data

    # Convert date column to string before inserting invalid value
    customers["signup_date"] = customers["signup_date"].astype(str)

    # Simulate an invalid date received from the CSV file
    customers.loc[0, "signup_date"] = "not-a-valid-date"

    # Convert invalid date to NaT
    customers = convert_customer_dates(customers)

    # Verify that invalid date was converted to NaT
    assert pd.isna(customers.loc[0, "signup_date"])

    # Validation should reject the invalid date
    with pytest.raises(
        ValueError,
        match="missing values"
    ):
        validate_data(customers, products, orders)