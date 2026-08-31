import os
import csv
# pyrefly: ignore [missing-import]
import pytest
from pathlib import Path

# Resolve data directory reliably regardless of working directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
RAW_DIR = str(PROJECT_ROOT / "data" / "raw")



def test_raw_csv_files_exist():
    expected_files = ["customers.csv", "subscriptions.csv", "payments.csv", "revenue_cases.csv"]
    for filename in expected_files:
        filepath = os.path.join(RAW_DIR, filename)
        assert os.path.exists(filepath), f"Missing CSV file: {filepath}"

def test_dataset_row_counts():
    # Read row counts excluding header
    def count_rows(filename):
        filepath = os.path.join(RAW_DIR, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            header = next(reader)
            return len(list(reader))

    num_customers = count_rows("customers.csv")
    num_subscriptions = count_rows("subscriptions.csv")
    num_payments = count_rows("payments.csv")
    num_cases = count_rows("revenue_cases.csv")

    assert num_customers >= 1000, f"Expected >= 1000 customers, got {num_customers}"
    assert num_payments >= 10000, f"Expected >= 10000 payments, got {num_payments}"
    assert num_subscriptions >= 1000, f"Expected >= 1000 subscriptions, got {num_subscriptions}"
    assert num_cases > 0, f"Expected > 0 revenue cases, got {num_cases}"

def test_foreign_key_integrity():
    # Validate customer_id FK in payments
    cust_path = os.path.join(RAW_DIR, "customers.csv")
    pay_path = os.path.join(RAW_DIR, "payments.csv")

    with open(cust_path, "r", encoding="utf-8") as f:
        cust_ids = {row["id"] for row in csv.DictReader(f)}

    with open(pay_path, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            assert row["customer_id"] in cust_ids, f"Orphan payment customer_id: {row['customer_id']}"
