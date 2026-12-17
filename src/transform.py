import pandas as pd
import logging

logger = logging.getLogger("ecommerce_pipeline")


def inspect_dataframe(df, name):
    logger.info(f"Inspecting dataset: {name}")

    print(f"\n--- {name} DATA QUALITY REPORT ---")
    print("\nShape:")
    print(df.shape)

    print("\nData types:")
    print(df.dtypes)

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nDuplicate rows:")
    print(df.duplicated().sum())


def clean_string_columns(df):
    string_columns = df.select_dtypes(include=["str", "object"]).columns

    for column in string_columns:
        df[column] = df[column].str.strip()

    return df


def convert_order_dates(orders):
    orders["order_date"] = pd.to_datetime(
        orders["order_date"],
        errors="coerce"
    )

    return orders


def convert_customer_dates(customers):
    customers["signup_date"] = pd.to_datetime(
        customers["signup_date"],
        errors="coerce"
    )

    return customers


def validate_data(customers, products, orders):
    logger.info("Starting data validation")

    # 1. Check for missing values
    for name, df in [
        ("customers", customers),
        ("products", products),
        ("orders", orders)
    ]:
        if df.isnull().any().any():
            raise ValueError(
                f"Dataset '{name}' contains missing values."
            )

    # 2. Check primary keys
    if not customers["customer_id"].is_unique:
        raise ValueError("Duplicate customer_id found.")

    if not products["product_id"].is_unique:
        raise ValueError("Duplicate product_id found.")

    if not orders["order_line_id"].is_unique:
        raise ValueError("Duplicate order_line_id found.")

    # 3. Check prices
    if (products["list_price"] < 0).any():
        raise ValueError("Negative product list price found.")

    if (orders["unit_price"] < 0).any():
        raise ValueError("Negative order unit price found.")

    # 4. Check quantities
    if (orders["quantity"] <= 0).any():
        raise ValueError("Invalid order quantity found.")

    # 5. Check foreign keys
    if not orders["customer_id"].isin(
        customers["customer_id"]
    ).all():
        raise ValueError("Orders contain unknown customer_id values.")

    if not orders["product_id"].isin(
        products["product_id"]
    ).all():
        raise ValueError("Orders contain unknown product_id values.")

    # 6. Check dates
    if customers["signup_date"].isna().any():
        raise ValueError("Invalid customer signup_date found.")

    if orders["order_date"].isna().any():
        raise ValueError("Invalid order_date found.")

    # 7. Check order statuses
    valid_statuses = {
        "completed",
        "shipped",
        "cancelled",
        "returned"
    }

    invalid_statuses = set(orders["order_status"].unique()) - valid_statuses

    if invalid_statuses:
        raise ValueError(
            f"Invalid order statuses found: {invalid_statuses}"
        )

    # 8. Check duplicate rows
    for name, df in [
        ("customers", customers),
        ("products", products),
        ("orders", orders)
    ]:
        if df.duplicated().any():
            raise ValueError(
                f"Dataset '{name}' contains duplicate rows."
            )

    logger.info("All data validation checks passed!")


def create_sales_dataset(orders, customers, products):
    sales = orders.merge(
        customers,
        on="customer_id",
        how="left"
    )

    sales = sales.merge(
        products,
        on="product_id",
        how="left"
    )

    sales["total_amount"] = (
        sales["quantity"] * sales["unit_price"]
    )

    return sales


def create_analytics_datasets(sales):
    valid_sales = sales[
        sales["order_status"].isin(["completed", "shipped"])
    ].copy()

    # Monthly revenue
    monthly_revenue = (
        valid_sales
        .groupby(valid_sales["order_date"].dt.to_period("M"))
        .agg(
            total_revenue=("total_amount", "sum"),
            total_items_sold=("quantity", "sum"),
            total_order_lines=("order_line_id", "count")
        )
        .reset_index()
    )

    monthly_revenue = monthly_revenue.rename(
        columns={"order_date": "month"}
    )

    monthly_revenue["month"] = (
        monthly_revenue["month"].astype(str)
    )

    # Sales by category
    sales_by_category = (
        valid_sales
        .groupby("category")
        .agg(
            total_revenue=("total_amount", "sum"),
            total_items_sold=("quantity", "sum"),
            total_order_lines=("order_line_id", "count")
        )
        .reset_index()
        .sort_values("total_revenue", ascending=False)
    )

    # Top products
    top_products = (
        valid_sales
        .groupby(["product_id", "product_name", "category"])
        .agg(
            total_quantity_sold=("quantity", "sum"),
            total_revenue=("total_amount", "sum")
        )
        .reset_index()
        .sort_values("total_quantity_sold", ascending=False)
    )

    # Sales by city
    sales_by_city = (
        valid_sales
        .groupby("shipping_city")
        .agg(
            total_revenue=("total_amount", "sum"),
            total_items_sold=("quantity", "sum"),
            total_order_lines=("order_line_id", "count")
        )
        .reset_index()
        .sort_values("total_revenue", ascending=False)
    )

    return {
        "monthly_revenue": monthly_revenue,
        "sales_by_category": sales_by_category,
        "top_products": top_products,
        "sales_by_city": sales_by_city
    }