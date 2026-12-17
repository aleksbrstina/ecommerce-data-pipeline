from s3_client import read_csv_from_s3
from transform import (
    clean_string_columns,
    convert_order_dates,
    convert_customer_dates,
    validate_data
)


def load_data():
    customers = read_csv_from_s3("raw/customers.csv")
    products = read_csv_from_s3("raw/products.csv")
    orders = read_csv_from_s3("raw/orders.csv")

    customers = clean_string_columns(customers)
    products = clean_string_columns(products)
    orders = clean_string_columns(orders)

    customers = convert_customer_dates(customers)
    orders = convert_order_dates(orders)

    return customers, products, orders


def run_test(test_name, modification, expected_error):
    customers, products, orders = load_data()

    modification(customers, products, orders)

    try:
        validate_data(customers, products, orders)

    except ValueError as error:
        if expected_error in str(error):
            print(f"\nPASSED: {test_name}")
            print(f"Detected error: {error}")
        else:
            print(f"\nFAILED: {test_name}")
            print(f"Unexpected error: {error}")

    else:
        print(f"\nFAILED: {test_name}")
        print("No error was detected.")


# TEST 1: Invalid quantity
def invalid_quantity(customers, products, orders):
    orders.loc[0, "quantity"] = 0


# TEST 2: Negative price
def negative_price(customers, products, orders):
    orders.loc[0, "unit_price"] = -100


# TEST 3: Duplicate customer ID
def duplicate_customer_id(customers, products, orders):
    customers.loc[1, "customer_id"] = customers.loc[0, "customer_id"]


# TEST 4: Unknown customer ID
def unknown_customer_id(customers, products, orders):
    orders.loc[0, "customer_id"] = 999999


# TEST 5: Invalid order status
def invalid_order_status(customers, products, orders):
    orders.loc[0, "order_status"] = "pending_unknown"


# TEST 6: Invalid order date
def invalid_order_date(customers, products, orders):
    orders.loc[0, "order_date"] = None


if __name__ == "__main__":

    run_test(
        "Invalid quantity",
        invalid_quantity,
        "Invalid order quantity"
    )

    run_test(
        "Negative price",
        negative_price,
        "Negative order unit price"
    )

    run_test(
        "Duplicate customer ID",
        duplicate_customer_id,
        "Duplicate customer_id"
    )

    run_test(
        "Unknown customer ID",
        unknown_customer_id,
        "unknown customer_id"
    )

    run_test(
        "Invalid order status",
        invalid_order_status,
        "Invalid order statuses"
    )

    run_test(
        "Invalid order date",
        invalid_order_date,
        "missing values"
    )