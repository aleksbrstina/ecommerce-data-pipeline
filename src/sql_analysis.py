import duckdb
from s3_client import read_csv_from_s3


def run_sql_analysis():

    # Load processed sales data from S3
    sales = read_csv_from_s3("processed/sales.csv")

    # Create an in-memory DuckDB connection
    connection = duckdb.connect(database=":memory:")

    # Register Pandas DataFrame as a DuckDB table
    connection.register("sales_df", sales)

    # Create SQL view
    connection.execute("""
        CREATE VIEW sales AS
        SELECT * FROM sales_df
    """)

    # ==========================================
    # 1. TOTAL REVENUE
    # ==========================================

    print("\n--- TOTAL REVENUE ---")

    query = """
        SELECT
            SUM(total_amount) AS total_revenue
        FROM sales
        WHERE order_status IN ('completed', 'shipped')
    """

    result = connection.execute(query).df()
    print(result)

    # ==========================================
    # 2. SALES BY CATEGORY
    # ==========================================

    print("\n--- SALES BY CATEGORY ---")

    query = """
        SELECT
            category,
            SUM(total_amount) AS total_revenue,
            SUM(quantity) AS total_items_sold
        FROM sales
        WHERE order_status IN ('completed', 'shipped')
        GROUP BY category
        ORDER BY total_revenue DESC
    """

    result = connection.execute(query).df()
    print(result)

    # ==========================================
    # 3. TOP 5 PRODUCTS
    # ==========================================

    print("\n--- TOP 5 PRODUCTS ---")

    query = """
        SELECT
            product_name,
            category,
            SUM(quantity) AS total_quantity_sold,
            SUM(total_amount) AS total_revenue
        FROM sales
        WHERE order_status IN ('completed', 'shipped')
        GROUP BY product_name, category
        ORDER BY total_quantity_sold DESC
        LIMIT 5
    """

    result = connection.execute(query).df()
    print(result)

    # ==========================================
    # 4. SALES BY CITY
    # ==========================================

    print("\n--- SALES BY CITY ---")

    query = """
        SELECT
            shipping_city,
            SUM(total_amount) AS total_revenue
        FROM sales
        WHERE order_status IN ('completed', 'shipped')
        GROUP BY shipping_city
        ORDER BY total_revenue DESC
    """

    result = connection.execute(query).df()
    print(result)

    # ==========================================
    # 5. MONTHLY REVENUE
    # ==========================================

    print("\n--- MONTHLY REVENUE ---")

    query = """
        SELECT
            STRFTIME(CAST(order_date AS DATE), '%Y-%m') AS month,
            SUM(total_amount) AS total_revenue
        FROM sales
        WHERE order_status IN ('completed', 'shipped')
        GROUP BY month
        ORDER BY month
    """

    result = connection.execute(query).df()
    print(result)

    connection.close()


if __name__ == "__main__":
    run_sql_analysis()