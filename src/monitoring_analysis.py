import pandas as pd
import duckdb
import logging

from io import StringIO
from s3_client import get_s3_client, BUCKET_NAME


logger = logging.getLogger("ecommerce_pipeline")


def read_monitoring_data():

    s3 = get_s3_client()

    logger.info("Reading ETL execution history from S3")

    paginator = s3.get_paginator("list_objects_v2")

    pages = paginator.paginate(
        Bucket=BUCKET_NAME,
        Prefix="monitoring/"
    )

    monitoring_files = []

    for page in pages:
        for file in page.get("Contents", []):

            key = file["Key"]

            if key.endswith(".csv"):
                monitoring_files.append(key)

    if not monitoring_files:
        logger.warning("No monitoring files found in S3")
        return pd.DataFrame()

    dataframes = []

    for key in monitoring_files:

        logger.info(f"Reading monitoring file: {key}")

        response = s3.get_object(
            Bucket=BUCKET_NAME,
            Key=key
        )

        csv_content = response["Body"].read().decode("utf-8")

        df = pd.read_csv(StringIO(csv_content))

        dataframes.append(df)

    monitoring_df = pd.concat(
        dataframes,
        ignore_index=True
    )

    logger.info(
        f"Successfully loaded {len(monitoring_files)} monitoring files"
    )

    return monitoring_df


def analyze_monitoring_data(monitoring_df):

    if monitoring_df.empty:
        print("No monitoring data available.")
        return

    con = duckdb.connect(database=":memory:")

    con.register("monitoring_df", monitoring_df)

    con.execute("""
        CREATE VIEW execution_history AS
        SELECT *
        FROM monitoring_df
    """)

    # 1. Number of pipeline executions
    total_executions = con.execute("""
        SELECT COUNT(DISTINCT execution_id)
        FROM execution_history
    """).fetchone()[0]

    print("\n========== PIPELINE MONITORING ==========")

    print(f"\nTotal pipeline executions: {total_executions}")

    # 2. Execution status summary
    print("\n--- EXECUTION STATUS ---")

    status_summary = con.execute("""
        SELECT
            pipeline_status,
            COUNT(DISTINCT execution_id) AS total_executions
        FROM execution_history
        GROUP BY pipeline_status
    """).df()

    print(status_summary)

    # 3. Execution time statistics
    print("\n--- EXECUTION TIME STATISTICS ---")

    execution_times = con.execute("""
        SELECT
            execution_id,
            MAX(execution_time_seconds) AS execution_time_seconds
        FROM execution_history
        GROUP BY execution_id
    """)

    execution_time_summary = con.execute("""
        SELECT
            ROUND(AVG(execution_time_seconds), 2) AS average_time,
            ROUND(MIN(execution_time_seconds), 2) AS fastest_execution,
            ROUND(MAX(execution_time_seconds), 2) AS slowest_execution
        FROM (
            SELECT
                execution_id,
                MAX(execution_time_seconds) AS execution_time_seconds
            FROM execution_history
            GROUP BY execution_id
        )
    """).df()

    print(execution_time_summary)

    # 4. Rows written by dataset
    print("\n--- ROWS WRITTEN BY DATASET ---")

    rows_by_dataset = con.execute("""
        SELECT
            dataset,
            SUM(rows_written) AS total_rows_written
        FROM execution_history
        GROUP BY dataset
        ORDER BY total_rows_written DESC
    """).df()

    print(rows_by_dataset)

    # 5. Execution history
    print("\n--- EXECUTION HISTORY ---")

    execution_history = con.execute("""
        SELECT
            execution_id,
            MAX(execution_date) AS execution_date,
            MAX(pipeline_status) AS pipeline_status,
            MAX(execution_time_seconds) AS execution_time_seconds,
            SUM(rows_written) AS total_rows_written
        FROM execution_history
        GROUP BY execution_id
        ORDER BY execution_date DESC
    """).df()

    print(execution_history)

    print("\n=========================================")

    con.close()


def run_monitoring_analysis():

    monitoring_df = read_monitoring_data()

    analyze_monitoring_data(monitoring_df)


if __name__ == "__main__":

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )

    run_monitoring_analysis()