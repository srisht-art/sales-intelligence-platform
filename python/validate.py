import pandas as pd

from .config import REQUIRED_COLUMNS


def validate_frames(frames):
    errors = []

    for name, frame in frames.items():
        missing = [column for column in REQUIRED_COLUMNS[name] if column not in frame.columns]
        if missing:
            errors.append(f"{name}: missing required columns: {missing}")

        if frame.duplicated().sum() > 0:
            if name == "geolocation":
                continue
            errors.append(f"{name}: contains duplicate complete rows")

    if "orders" in frames:
        if frames["orders"]["order_id"].duplicated().any():
            errors.append("orders: order_id is not unique")

    if "items" in frames:
        item_keys = frames["items"][["order_id", "order_item_id"]]
        if item_keys.duplicated().any():
            errors.append("items: (order_id, order_item_id) is not unique")

    if "customers" in frames and "orders" in frames:
        unknown_customers = set(frames["orders"]["customer_id"]) - set(frames["customers"]["customer_id"])
        if unknown_customers:
            errors.append(f"orders: {len(unknown_customers)} customer_id values have no customer record")

    if "items" in frames and "orders" in frames:
        unknown_orders = set(frames["items"]["order_id"]) - set(frames["orders"]["order_id"])
        if unknown_orders:
            errors.append(f"items: {len(unknown_orders)} order_id values have no order record")

    if "payments" in frames and "orders" in frames:
        unknown_orders = set(frames["payments"]["order_id"]) - set(frames["orders"]["order_id"])
        if unknown_orders:
            errors.append(f"payments: {len(unknown_orders)} order_id values have no order record")

    if "reviews" in frames and "orders" in frames:
        unknown_orders = set(frames["reviews"]["order_id"]) - set(frames["orders"]["order_id"])
        if unknown_orders:
            errors.append(f"reviews: {len(unknown_orders)} order_id values have no order record")

    if "items" in frames and "products" in frames:
        unknown_products = set(frames["items"]["product_id"]) - set(frames["products"]["product_id"])
        if unknown_products:
            errors.append(f"items: {len(unknown_products)} product_id values have no product record")

    if "items" in frames and "sellers" in frames:
        unknown_sellers = set(frames["items"]["seller_id"]) - set(frames["sellers"]["seller_id"])
        if unknown_sellers:
            errors.append(f"items: {len(unknown_sellers)} seller_id values have no seller record")

    if errors:
        raise ValueError("Data validation failed:\n- " + "\n- ".join(errors))
    return True
