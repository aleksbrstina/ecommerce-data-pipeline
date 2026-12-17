import logging

from src.logger_config import setup_logger
from src.s3_client import read_csv_from_s3, write_csv_to_s3
from src.pipeline_metrics import PipelineMetrics

from src.transform import (
    clean_string_columns,
    convert_order_dates,
    convert_customer_dates,
    validate_data,
    inspect_dataframe,
    create_sales_dataset,
    create_analytics_datasets
)


def run_pipeline():

    logger = logging.getLogger("ecommerce_pipeline")
    metrics = PipelineMetrics()

    try:
        logger.info("Starting ETL pipeline")

        # 1. EXTRACT
        logger.info("Starting data extraction")

        customers = read_csv_from_s3("raw/customers.csv")
        products = read_csv_from_s3("raw/products.csv")
        orders = read_csv_from_s3("raw/orders.csv")

        metrics.record_read("customers", len(customers))
        metrics.record_read("products", len(products))
        metrics.record_read("orders", len(orders))

        # 2. DATA QUALITY
        logger.info("Inspecting raw datasets")

        inspect_dataframe(customers, "CUSTOMERS")
        inspect_dataframe(products, "PRODUCTS")
        inspect_dataframe(orders, "ORDERS")

        # 3. TRANSFORM
        logger.info("Starting data transformation")

        customers = clean_string_columns(customers)
        products = clean_string_columns(products)
        orders = clean_string_columns(orders)

        customers = convert_customer_dates(customers)
        orders = convert_order_dates(orders)

        # 4. VALIDATE
        validate_data(customers, products, orders)

        logger.info("Data validation passed")

        # 5. LOAD PROCESSED DATA
        logger.info("Loading processed datasets to S3")

        write_csv_to_s3(customers, "processed/customers.csv")
        write_csv_to_s3(products, "processed/products.csv")
        write_csv_to_s3(orders, "processed/orders.csv")

        metrics.record_written("customers", len(customers))
        metrics.record_written("products", len(products))
        metrics.record_written("orders", len(orders))

        # 6. CREATE SALES DATASET
        logger.info("Creating sales dataset")

        sales = create_sales_dataset(
            orders,
            customers,
            products
        )

        inspect_dataframe(sales, "SALES")

        write_csv_to_s3(sales, "processed/sales.csv")

        metrics.record_written("sales", len(sales))

        # 7. CREATE ANALYTICS DATASETS
        logger.info("Creating analytics datasets")

        analytics_datasets = create_analytics_datasets(sales)

        # 8. LOAD CURATED DATA
        for dataset_name, dataframe in analytics_datasets.items():

            logger.info(f"Processing analytics dataset: {dataset_name}")

            print(f"\n--- {dataset_name.upper()} ---")
            print(dataframe.head())

            write_csv_to_s3(
                dataframe,
                f"curated/{dataset_name}.csv"
            )

            metrics.record_written(dataset_name, len(dataframe))

        # 9. PIPELINE SUCCESS
        metrics.set_status("SUCCESS")

        logger.info("ETL pipeline completed successfully")

    except Exception:

        metrics.set_status("FAILED")

        logger.exception("ETL pipeline failed")

        raise

    finally:

        # 10. PRINT PIPELINE SUMMARY
        metrics.print_summary()

        # 11. SAVE EXECUTION HISTORY TO S3
        try:
            logger.info("Saving ETL execution metrics to S3")

            metrics_df = metrics.to_dataframe()

            metrics_key = (
                f"monitoring/etl_execution_{metrics.execution_id}.csv"
            )

            write_csv_to_s3(
                metrics_df,
                metrics_key
            )

            logger.info(
                f"ETL execution metrics saved to {metrics_key}"
            )

        except Exception:

            logger.exception(
                "Failed to save ETL execution metrics"
            )


if __name__ == "__main__":
    setup_logger()
    run_pipeline()