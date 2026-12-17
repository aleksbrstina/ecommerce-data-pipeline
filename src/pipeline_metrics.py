import time
import pandas as pd

from datetime import datetime


class PipelineMetrics:

    def __init__(self):
        self.start_time = time.time()
        self.execution_date = datetime.now()
        self.execution_id = self.execution_date.strftime("%Y%m%d_%H%M%S")

        self.datasets = {}
        self.status = "RUNNING"

    def _initialize_dataset(self, dataset_name):
        if dataset_name not in self.datasets:
            self.datasets[dataset_name] = {
                "rows_read": 0,
                "rows_written": 0
            }

    def record_read(self, dataset_name, row_count):
        self._initialize_dataset(dataset_name)

        self.datasets[dataset_name]["rows_read"] = row_count

    def record_written(self, dataset_name, row_count):
        self._initialize_dataset(dataset_name)

        self.datasets[dataset_name]["rows_written"] = row_count

    def set_status(self, status):
        self.status = status

    def get_execution_time(self):
        return round(time.time() - self.start_time, 2)

    def to_dataframe(self):

        execution_time = self.get_execution_time()

        records = []

        for dataset_name, metrics in self.datasets.items():

            records.append({
                "execution_id": self.execution_id,
                "execution_date": self.execution_date,
                "pipeline_status": self.status,
                "execution_time_seconds": execution_time,
                "dataset": dataset_name,
                "rows_read": metrics["rows_read"],
                "rows_written": metrics["rows_written"]
            })

        return pd.DataFrame(records)

    def print_summary(self):

        print("\n========== ETL PIPELINE SUMMARY ==========")

        for dataset_name, metrics in self.datasets.items():

            print(f"\nDataset: {dataset_name}")
            print(f"Rows read: {metrics['rows_read']}")
            print(f"Rows written: {metrics['rows_written']}")

        print(f"\nExecution time: {self.get_execution_time()} seconds")
        print(f"Pipeline status: {self.status}")

        print("==========================================")