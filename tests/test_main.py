import pandas as pd
import pytest

from unittest.mock import patch

from src import main


def test_pipeline_stops_when_validation_fails():

    customers = pd.DataFrame({
        "customer_id": [1],
        "first_name": ["Ana"],
        "last_name": ["Jovanovic"],
        "email": ["ana@test.com"],
        "city": ["Belgrade"],
        "signup_date": ["2025-01-01"]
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
        "customer_id": [1],
        "product_id": [10],
        "order_date": ["2026-01-10"],
        "quantity": [2],
        "unit_price": [100.0],
        "order_status": ["completed"],
        "shipping_city": ["Belgrade"]
    })

    with patch(
        "src.main.read_csv_from_s3",
        side_effect=[customers, products, orders]
    ) as mock_read:

        with patch(
            "src.main.validate_data",
            side_effect=ValueError("Invalid customer_id")
        ) as mock_validate:

            with patch(
                "src.main.write_csv_to_s3"
            ) as mock_write:

                with patch(
                    "src.main.PipelineMetrics"
                ) as mock_metrics_class:

                    mock_metrics = mock_metrics_class.return_value

                    with pytest.raises(
                        ValueError,
                        match="Invalid customer_id"
                    ):
                        main.run_pipeline()

    assert mock_read.call_count == 3

    mock_validate.assert_called_once()

    processed_uploads = [
        call for call in mock_write.call_args_list
        if call.args[1].startswith("processed/")
    ]

    assert len(processed_uploads) == 0

    monitoring_uploads = [
        call for call in mock_write.call_args_list
        if call.args[1].startswith("monitoring/")
    ]

    assert len(monitoring_uploads) == 1

    mock_metrics.set_status.assert_called_once_with("FAILED")


def test_pipeline_executes_successfully():

    customers = pd.DataFrame({
        "customer_id": [1],
        "first_name": ["Ana"],
        "last_name": ["Jovanovic"],
        "email": ["ana@test.com"],
        "city": ["Belgrade"],
        "signup_date": ["2025-01-01"]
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
        "customer_id": [1],
        "product_id": [10],
        "order_date": ["2026-01-10"],
        "quantity": [2],
        "unit_price": [100.0],
        "order_status": ["completed"],
        "shipping_city": ["Belgrade"]
    })

    with patch(
        "src.main.read_csv_from_s3",
        side_effect=[customers, products, orders]
    ) as mock_read:

        with patch(
            "src.main.write_csv_to_s3"
        ) as mock_write:

            with patch(
                "src.main.PipelineMetrics"
            ) as mock_metrics_class:

                mock_metrics = mock_metrics_class.return_value

                main.run_pipeline()

    assert mock_read.call_count == 3

    mock_metrics.set_status.assert_called_once_with("SUCCESS")

    uploaded_keys = [
        call.args[1]
        for call in mock_write.call_args_list
    ]

    expected_keys = [
        "processed/customers.csv",
        "processed/products.csv",
        "processed/orders.csv",
        "processed/sales.csv",
        "curated/monthly_revenue.csv",
        "curated/sales_by_category.csv",
        "curated/top_products.csv",
        "curated/sales_by_city.csv",
    ]

    for key in expected_keys:
        assert key in uploaded_keys

    monitoring_uploads = [
        key for key in uploaded_keys
        if key.startswith("monitoring/")
    ]

    assert len(monitoring_uploads) == 1

    assert mock_metrics.record_written.call_count == 8

    mock_metrics.print_summary.assert_called_once()


def test_pipeline_stops_when_s3_read_fails():

    s3_error_message = "Failed to read customers.csv from S3"

    with patch(
        "src.main.read_csv_from_s3",
        side_effect=Exception(s3_error_message)
    ) as mock_read:

        with patch(
            "src.main.write_csv_to_s3"
        ) as mock_write:

            with patch(
                "src.main.PipelineMetrics"
            ) as mock_metrics_class:

                mock_metrics = mock_metrics_class.return_value

                with pytest.raises(
                    Exception,
                    match=s3_error_message
                ):
                    main.run_pipeline()

    mock_read.assert_called_once_with("raw/customers.csv")

    mock_metrics.set_status.assert_called_once_with("FAILED")

    data_uploads = [
        call for call in mock_write.call_args_list
        if (
            call.args[1].startswith("processed/")
            or call.args[1].startswith("curated/")
        )
    ]

    assert len(data_uploads) == 0

    monitoring_uploads = [
        call for call in mock_write.call_args_list
        if call.args[1].startswith("monitoring/")
    ]

    assert len(monitoring_uploads) == 1


def test_pipeline_stops_when_s3_write_fails():

    customers = pd.DataFrame({
        "customer_id": [1],
        "first_name": ["Ana"],
        "last_name": ["Jovanovic"],
        "email": ["ana@test.com"],
        "city": ["Belgrade"],
        "signup_date": ["2025-01-01"]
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
        "customer_id": [1],
        "product_id": [10],
        "order_date": ["2026-01-10"],
        "quantity": [2],
        "unit_price": [100.0],
        "order_status": ["completed"],
        "shipping_city": ["Belgrade"]
    })

    error_message = "Failed to upload customers.csv to S3"

    # Simulate failure only when uploading processed/customers.csv

    def simulate_s3_write(df, key):

        if key == "processed/customers.csv":
            raise Exception(error_message)

    with patch(
        "src.main.read_csv_from_s3",
        side_effect=[customers, products, orders]
    ) as mock_read:

        with patch(
            "src.main.write_csv_to_s3",
            side_effect=simulate_s3_write
        ) as mock_write:

            with patch(
                "src.main.PipelineMetrics"
            ) as mock_metrics_class:

                mock_metrics = mock_metrics_class.return_value

                with pytest.raises(
                    Exception,
                    match=error_message
                ):
                    main.run_pipeline()

    # All three datasets should have been read

    assert mock_read.call_count == 3

    # Pipeline status should be FAILED

    mock_metrics.set_status.assert_called_once_with("FAILED")

    # Upload of customers should have been attempted

    mock_write.assert_any_call(
        customers,
        "processed/customers.csv"
    )

    # No analytics datasets should have been uploaded

    curated_uploads = [
        call for call in mock_write.call_args_list
        if call.args[1].startswith("curated/")
    ]

    assert len(curated_uploads) == 0

    # Monitoring metrics should still be saved

    monitoring_uploads = [
        call for call in mock_write.call_args_list
        if call.args[1].startswith("monitoring/")
    ]

    assert len(monitoring_uploads) == 1