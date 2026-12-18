from pathlib import Path
import json
import pandas as pd


def transform_dashboard_payload(frames):
    orders = frames["orders"]
    items = frames["items"]
    customers = frames["customers"]
    products = frames["products"]
    payments = frames["payments"]
    reviews = frames["reviews"]
    sellers = frames["sellers"]
    translation = frames["category_translation"]

    eligible = orders[~orders["order_status"].isin(["canceled", "unavailable"])].copy()
    eligible_ids = set(eligible["order_id"])
    eligible_items = items[items["order_id"].isin(eligible_ids)].copy()
    eligible_items = eligible_items.merge(
        eligible[["order_id", "customer_id", "order_purchase_timestamp"]],
        on="order_id",
        how="inner",
    ).merge(
        customers[["customer_id", "customer_unique_id", "customer_city", "customer_state"]],
        on="customer_id",
        how="left",
    ).merge(
        products[["product_id", "product_category_name"]],
        on="product_id",
        how="left",
    ).merge(
        translation,
        on="product_category_name",
        how="left",
    ).merge(
        sellers[["seller_id", "seller_city", "seller_state"]],
        on="seller_id",
        how="left",
    )
    eligible_items["category"] = eligible_items["product_category_name_english"].fillna(
        eligible_items["product_category_name"].replace("", "Unknown").fillna("Unknown")
    )
    eligible_items["purchase_month"] = eligible_items["order_purchase_timestamp"].dt.to_period("M").astype(str)

    merchandise_revenue = float(eligible_items["price"].sum())
    freight_value = float(eligible_items["freight_value"].sum())
    total_orders = int(eligible_items["order_id"].nunique())
    unique_customers = int(eligible_items["customer_unique_id"].nunique())
    units_sold = int(len(eligible_items))

    orders_per_customer = (
        eligible_items[["order_id", "customer_unique_id"]]
        .drop_duplicates()
        .groupby("customer_unique_id")
        .size()
    )
    repeat_customers = int((orders_per_customer > 1).sum())

    eligible_payments = payments[payments["order_id"].isin(eligible_ids)].copy()

    monthly = eligible_items.groupby("purchase_month", as_index=False).agg(
        revenue=("price", "sum"),
        orders=("order_id", "nunique"),
        units=("order_item_id", "count"),
    ).sort_values("purchase_month")

    categories = eligible_items.groupby("category", as_index=False).agg(
        revenue=("price", "sum"),
        units=("order_item_id", "count"),
    ).sort_values("revenue", ascending=False)

    states = eligible_items.groupby("customer_state", as_index=False).agg(
        revenue=("price", "sum"),
        orders=("order_id", "nunique"),
        customers=("customer_unique_id", "nunique"),
    ).sort_values("revenue", ascending=False)

    cities = eligible_items.groupby("customer_city", as_index=False).agg(
        revenue=("price", "sum"),
        orders=("order_id", "nunique"),
        customers=("customer_unique_id", "nunique"),
    ).sort_values("revenue", ascending=False).head(15)

    products_result = eligible_items.groupby(["product_id", "category"], as_index=False).agg(
        revenue=("price", "sum"),
        units=("order_item_id", "count"),
    ).sort_values(["revenue", "units"], ascending=False).head(10)

    sellers_result = eligible_items.groupby(["seller_id", "seller_state"], as_index=False).agg(
        revenue=("price", "sum"),
        freight=("freight_value", "sum"),
        units=("order_item_id", "count"),
        orders=("order_id", "nunique"),
    ).sort_values("revenue", ascending=False).head(15)

    payment_result = eligible_payments.groupby("payment_type", as_index=False).agg(
        value=("payment_value", "sum"),
        transactions=("payment_sequential", "count"),
    ).sort_values("value", ascending=False)

    status_result = orders.groupby("order_status", as_index=False).size().rename(columns={"size": "orders"}).sort_values("orders", ascending=False)

    delivered = orders[
        orders["order_status"].eq("delivered")
        & orders["order_delivered_customer_date"].notna()
        & orders["order_purchase_timestamp"].notna()
    ].copy()
    delivered["delivery_days"] = (
        delivered["order_delivered_customer_date"] - delivered["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400
    delivered["estimated_variance"] = (
        delivered["order_delivered_customer_date"] - delivered["order_estimated_delivery_date"]
    ).dt.total_seconds() / 86400
    average_delivery = float(delivered["delivery_days"].mean()) if len(delivered) else 0
    on_time_rate = float(delivered["estimated_variance"].le(0).mean()) if len(delivered) else 0

    review_join = eligible.merge(reviews[["order_id", "review_score"]], on="order_id", how="inner")
    review_result = review_join.groupby("review_score", as_index=False).size().rename(columns={"size": "reviews"}).sort_values("review_score")

    def records(frame, rename_map):
        output = []
        for row in frame.itertuples(index=False):
            record = {}
            for column in rename_map:
                value = getattr(row, column)
                if isinstance(value, float):
                    value = round(float(value), 2)
                elif hasattr(value, "item"):
                    value = value.item()
                record[rename_map[column]] = value
            output.append(record)
        return output

    return {
        "meta": {
            "source": "Brazilian E-Commerce Public Dataset by Olist",
            "source_file": "Kaggle: olistbr/brazilian-ecommerce",
            "date_start": orders["order_purchase_timestamp"].min().strftime("%Y-%m-%d"),
            "date_end": orders["order_purchase_timestamp"].max().strftime("%Y-%m-%d"),
            "eligibility": "Excludes canceled and unavailable orders",
            "currency": "BRL",
        },
        "kpis": {
            "merchandise_revenue": round(merchandise_revenue, 2),
            "freight_value": round(freight_value, 2),
            "total_orders": total_orders,
            "unique_customers": unique_customers,
            "average_order_value": round(merchandise_revenue / total_orders, 2) if total_orders else 0,
            "units_sold": units_sold,
            "repeat_customers": repeat_customers,
            "repeat_purchase_rate": round(repeat_customers / unique_customers * 100, 2) if unique_customers else 0,
            "payment_value": round(float(eligible_payments["payment_value"].sum()), 2),
            "average_delivery_days": round(average_delivery, 1),
            "on_time_rate": round(on_time_rate * 100, 2),
        },
        "monthly_sales": records(monthly, {"purchase_month": "month", "revenue": "revenue", "orders": "orders", "units": "units"}),
        "categories": records(categories, {"category": "category", "revenue": "revenue", "units": "units"}),
        "states": records(states, {"customer_state": "state", "revenue": "revenue", "orders": "orders", "customers": "customers"}),
        "cities": records(cities, {"customer_city": "city", "revenue": "revenue", "orders": "orders", "customers": "customers"}),
        "products": records(products_result, {"product_id": "product_id", "category": "category", "revenue": "revenue", "units": "units"}),
        "sellers": records(sellers_result, {"seller_id": "seller_id", "seller_state": "state", "revenue": "revenue", "freight": "freight", "units": "units", "orders": "orders"}),
        "payments": records(payment_result, {"payment_type": "method", "value": "value", "transactions": "transactions"}),
        "order_statuses": records(status_result, {"order_status": "status", "orders": "orders"}),
        "review_scores": records(review_result, {"review_score": "score", "reviews": "reviews"}),
    }
