from pathlib import Path
import json

import pandas as pd


DATA_DIR = Path(__file__).resolve().parent / "data" / "raw"
OUTPUT_FILE = Path(__file__).resolve().parent / "dashboard-data.json"


def read_csv(name):
    return pd.read_csv(DATA_DIR / name)


orders = read_csv("olist_orders_dataset.csv")
items = read_csv("olist_order_items_dataset.csv")
customers = read_csv("olist_customers_dataset.csv")
products = read_csv("olist_products_dataset.csv")
payments = read_csv("olist_order_payments_dataset.csv")
reviews = read_csv("olist_order_reviews_dataset.csv")
sellers = read_csv("olist_sellers_dataset.csv")
category_translation = read_csv("product_category_name_translation.csv")

orders["order_purchase_timestamp"] = pd.to_datetime(
    orders["order_purchase_timestamp"], errors="coerce"
)
for column in (
    "order_approved_at",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
):
    orders[column] = pd.to_datetime(orders[column], errors="coerce")

eligible_orders = orders[
    ~orders["order_status"].isin(["canceled", "unavailable"])
].copy()
eligible_ids = set(eligible_orders["order_id"])

eligible_items = items[items["order_id"].isin(eligible_ids)].copy()
eligible_items = eligible_items.merge(
    eligible_orders[["order_id", "customer_id", "order_purchase_timestamp"]],
    on="order_id",
    how="inner",
)
eligible_items = eligible_items.merge(
    customers[["customer_id", "customer_unique_id", "customer_city", "customer_state"]],
    on="customer_id",
    how="left",
)
eligible_items = eligible_items.merge(
    products[["product_id", "product_category_name"]],
    on="product_id",
    how="left",
)
eligible_items = eligible_items.merge(
    category_translation,
    on="product_category_name",
    how="left",
)
eligible_items["category"] = eligible_items["product_category_name_english"].fillna(
    eligible_items["product_category_name"].fillna("Unknown")
)
eligible_items = eligible_items.merge(
    sellers[["seller_id", "seller_city", "seller_state"]],
    on="seller_id",
    how="left",
)

merchandise_revenue = float(eligible_items["price"].sum())
freight_value = float(eligible_items["freight_value"].sum())
eligible_order_ids = eligible_items["order_id"].drop_duplicates()
total_orders = int(eligible_order_ids.nunique())
unique_customers = int(eligible_items["customer_unique_id"].nunique())
units_sold = int(len(eligible_items))
average_order_value = merchandise_revenue / total_orders if total_orders else 0

orders_per_customer = (
    eligible_items[["order_id", "customer_unique_id"]]
    .drop_duplicates()
    .groupby("customer_unique_id")
    .size()
)
repeat_customers = int((orders_per_customer > 1).sum())
repeat_purchase_rate = repeat_customers / unique_customers if unique_customers else 0

eligible_payments = payments[payments["order_id"].isin(eligible_ids)].copy()
payment_value = float(eligible_payments["payment_value"].sum())


def records(frame, columns):
    frame = frame.copy()
    frame = frame.where(pd.notna(frame), None)
    return frame[columns].to_dict(orient="records")


eligible_items["purchase_month"] = eligible_items["order_purchase_timestamp"].dt.to_period("M").astype(str)
monthly = (
    eligible_items.groupby("purchase_month", as_index=False)
    .agg(revenue=("price", "sum"), orders=("order_id", "nunique"), units=("order_item_id", "count"))
    .sort_values("purchase_month")
)
monthly_records = [
    {
        "month": row.purchase_month,
        "revenue": round(float(row.revenue), 2),
        "orders": int(row.orders),
        "units": int(row.units),
    }
    for row in monthly.itertuples()
]

category_records = (
    eligible_items.groupby("category", as_index=False)
    .agg(revenue=("price", "sum"), units=("order_item_id", "count"))
    .sort_values("revenue", ascending=False)
)
category_records = [
    {"category": row.category, "revenue": round(float(row.revenue), 2), "units": int(row.units)}
    for row in category_records.itertuples()
]

state_records = (
    eligible_items.groupby("customer_state", as_index=False)
    .agg(revenue=("price", "sum"), orders=("order_id", "nunique"), customers=("customer_unique_id", "nunique"))
    .sort_values("revenue", ascending=False)
)
state_records = [
    {"state": row.customer_state, "revenue": round(float(row.revenue), 2), "orders": int(row.orders), "customers": int(row.customers)}
    for row in state_records.itertuples()
]

city_records = (
    eligible_items.groupby("customer_city", as_index=False)
    .agg(revenue=("price", "sum"), orders=("order_id", "nunique"), customers=("customer_unique_id", "nunique"))
    .sort_values("revenue", ascending=False)
    .head(15)
)
city_records = [
    {"city": row.customer_city, "revenue": round(float(row.revenue), 2), "orders": int(row.orders), "customers": int(row.customers)}
    for row in city_records.itertuples()
]

product_records = (
    eligible_items.groupby(["product_id", "category"], as_index=False)
    .agg(revenue=("price", "sum"), units=("order_item_id", "count"))
    .sort_values(["revenue", "units"], ascending=False)
    .head(10)
)
product_records = [
    {"product_id": row.product_id, "category": row.category, "revenue": round(float(row.revenue), 2), "units": int(row.units)}
    for row in product_records.itertuples()
]

seller_records = (
    eligible_items.groupby(["seller_id", "seller_state"], as_index=False)
    .agg(revenue=("price", "sum"), freight=("freight_value", "sum"), units=("order_item_id", "count"), orders=("order_id", "nunique"))
    .sort_values("revenue", ascending=False)
    .head(15)
)
seller_records = [
    {"seller_id": row.seller_id, "state": row.seller_state, "revenue": round(float(row.revenue), 2), "freight": round(float(row.freight), 2), "units": int(row.units), "orders": int(row.orders)}
    for row in seller_records.itertuples()
]

payment_records = (
    eligible_payments.groupby("payment_type", as_index=False)
    .agg(value=("payment_value", "sum"), transactions=("payment_sequential", "count"))
    .sort_values("value", ascending=False)
)
payment_records = [
    {"method": row.payment_type, "value": round(float(row.value), 2), "transactions": int(row.transactions)}
    for row in payment_records.itertuples()
]

status_records = (
    orders.groupby("order_status", as_index=False)
    .size()
    .rename(columns={"size": "orders"})
    .sort_values("orders", ascending=False)
)
status_records = [
    {"status": row.order_status, "orders": int(row.orders)}
    for row in status_records.itertuples()
]

delivered = orders[
    orders["order_status"].eq("delivered")
    & orders["order_delivered_customer_date"].notna()
    & orders["order_purchase_timestamp"].notna()
].copy()
delivered["delivery_days"] = (
    delivered["order_delivered_customer_date"] - delivered["order_purchase_timestamp"]
).dt.total_seconds() / 86400
delivered["delivery_days"] = delivered["delivery_days"].round(1)
delivered["estimated_vs_actual_days"] = (
    delivered["order_delivered_customer_date"] - delivered["order_estimated_delivery_date"]
).dt.total_seconds() / 86400
delivered["estimated_vs_actual_days"] = delivered["estimated_vs_actual_days"].round(1)

average_delivery = float(delivered["delivery_days"].mean()) if len(delivered) else 0
on_time_count = int(delivered["estimated_vs_actual_days"].le(0).sum())
on_time_rate = on_time_count / len(delivered) if len(delivered) else 0

review_join = eligible_orders.merge(
    reviews[["order_id", "review_score"]],
    on="order_id",
    how="inner",
)
review_records = (
    review_join.groupby("review_score", as_index=False)
    .size()
    .rename(columns={"size": "reviews"})
    .sort_values("review_score")
)
review_records = [
    {"score": int(row.review_score), "reviews": int(row.reviews)}
    for row in review_records.itertuples()
]

payload = {
    "meta": {
        "source": "Brazilian E-Commerce Public Dataset by Olist",
        "source_file": "Kaggle: olistbr/brazilian-ecommerce",
        "date_start": orders["order_purchase_timestamp"].min().strftime("%Y-%m-%d") if orders["order_purchase_timestamp"].notna().any() else None,
        "date_end": orders["order_purchase_timestamp"].max().strftime("%Y-%m-%d") if orders["order_purchase_timestamp"].notna().any() else None,
        "eligibility": "Excludes canceled and unavailable orders",
        "currency": "BRL",
    },
    "kpis": {
        "merchandise_revenue": round(merchandise_revenue, 2),
        "freight_value": round(freight_value, 2),
        "total_orders": total_orders,
        "unique_customers": unique_customers,
        "average_order_value": round(average_order_value, 2),
        "units_sold": units_sold,
        "repeat_customers": repeat_customers,
        "repeat_purchase_rate": round(repeat_purchase_rate * 100, 2),
        "payment_value": round(payment_value, 2),
        "average_delivery_days": round(average_delivery, 1),
        "on_time_rate": round(on_time_rate * 100, 2),
    },
    "monthly_sales": monthly_records,
    "categories": category_records,
    "states": state_records,
    "cities": city_records,
    "products": product_records,
    "sellers": seller_records,
    "payments": payment_records,
    "order_statuses": status_records,
    "review_scores": review_records,
}

OUTPUT_FILE.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Built dashboard data: {OUTPUT_FILE}")
