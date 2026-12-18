from pathlib import Path
import json
import pandas as pd


DATA_DIR = Path(__file__).resolve().parent / "data" / "raw"
FILES = [
    "olist_orders_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_customers_dataset.csv",
    "olist_products_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_sellers_dataset.csv",
    "product_category_name_translation.csv",
    "olist_geolocation_dataset.csv",
]


def duplicate_count(frame):
    return int(frame.duplicated().sum())


profiles = {}
for filename in FILES:
    path = DATA_DIR / filename
    if not path.exists():
        profiles[filename] = {"exists": False}
        continue
    frame = pd.read_csv(path)
    profiles[filename] = {
        "exists": True,
        "row_count": int(len(frame)),
        "column_count": int(len(frame.columns)),
        "columns": list(frame.columns),
        "dtypes": {column: str(dtype) for column, dtype in frame.dtypes.items()},
        "missing_values": {
            column: int(count)
            for column, count in frame.isna().sum().items()
            if int(count) > 0
        },
        "duplicate_rows": duplicate_count(frame),
    }

output = Path(__file__).resolve().parent / "source_profile.json"
output.write_text(json.dumps(profiles, indent=2), encoding="utf-8")
print(json.dumps(profiles, indent=2))
