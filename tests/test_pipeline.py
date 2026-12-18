import json
from pathlib import Path

import pytest

from python.clean import clean_frames
from python.config import PROJECT_ROOT, SOURCE_FILES
from python.extract import extract_source_frames
from python.pipeline import run_pipeline
from python.validate import validate_frames


def test_all_source_files_exist():
    for filename in SOURCE_FILES.values():
        assert (PROJECT_ROOT / "data" / "raw" / filename).is_file()


def test_clean_validate_and_pipeline():
    frames = extract_source_frames()
    cleaned = clean_frames(frames)
    assert validate_frames(cleaned) is True
    payload = run_pipeline()

    expected = {
        "merchandise_revenue": 13494400.74,
        "freight_value": 2241126.29,
        "total_orders": 98199,
        "unique_customers": 94983,
        "average_order_value": 137.42,
        "units_sold": 112101,
        "repeat_customers": 2887,
        "repeat_purchase_rate": 3.04,
        "payment_value": 15739137.01,
        "average_delivery_days": 12.6,
        "on_time_rate": 91.89,
    }
    assert payload["kpis"] == expected


def test_item_revenue_uses_source_grain():
    frames = extract_source_frames()
    cleaned = clean_frames(frames)
    eligible_ids = set(cleaned["orders"].loc[
        ~cleaned["orders"]["order_status"].isin(["canceled", "unavailable"]),
        "order_id",
    ])
    eligible_items = cleaned["items"][cleaned["items"]["order_id"].isin(eligible_ids)]
    assert len(eligible_items) == 112101
    assert round(float(eligible_items["price"].sum()), 2) == 13494400.74


def test_customer_repeat_ids_use_unique_customer():
    frames = extract_source_frames()
    cleaned = clean_frames(frames)
    eligible_ids = set(cleaned["orders"].loc[
        ~cleaned["orders"]["order_status"].isin(["canceled", "unavailable"]),
        "order_id",
    ])
    eligible_items = cleaned["items"][cleaned["items"]["order_id"].isin(eligible_ids)]
    joined = eligible_items.merge(
        cleaned["orders"][["order_id", "customer_id"]],
        on="order_id",
        how="left",
    ).merge(
        cleaned["customers"][["customer_id", "customer_unique_id"]],
        on="customer_id",
        how="left",
    )
    per_customer = joined[["order_id", "customer_unique_id"]].drop_duplicates().groupby("customer_unique_id").size()
    assert int((per_customer > 1).sum()) == 2887
