import pandas as pd


def clean_frames(frames):
    cleaned = {name: frame.copy() for name, frame in frames.items()}

    order_columns = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]
    for column in order_columns:
        cleaned["orders"][column] = pd.to_datetime(cleaned["orders"][column], errors="coerce")

    cleaned["reviews"]["review_creation_date"] = pd.to_datetime(
        cleaned["reviews"]["review_creation_date"], errors="coerce"
    )
    cleaned["reviews"]["review_answer_timestamp"] = pd.to_datetime(
        cleaned["reviews"]["review_answer_timestamp"], errors="coerce"
    )

    cleaned["products"]["product_category_name"] = cleaned["products"]["product_category_name"].fillna("")
    cleaned["geolocation"] = (
        cleaned["geolocation"]
        .sort_values("geolocation_zip_code_prefix")
        .drop_duplicates(
            subset=["geolocation_zip_code_prefix"],
            keep="first",
        )
    )
    return cleaned
