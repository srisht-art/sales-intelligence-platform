"""Central KPI definitions aligned with the existing Sales Intelligence Platform."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class KPIDefinition:
    """Metadata and business definition for a single KPI."""

    key: str
    label: str
    formula: str
    unit: str
    description: str


KPI_DEFINITIONS: dict[str, KPIDefinition] = {
    "merchandise_revenue": KPIDefinition(
        key="merchandise_revenue",
        label="Merchandise Revenue",
        formula="SUM(order_items.price) for eligible orders",
        unit="BRL",
        description="Total item price excluding freight, canceled, and unavailable orders.",
    ),
    "freight_value": KPIDefinition(
        key="freight_value",
        label="Freight Revenue",
        formula="SUM(order_items.freight_value) for eligible orders",
        unit="BRL",
        description="Total shipping charges collected across eligible order items.",
    ),
    "total_orders": KPIDefinition(
        key="total_orders",
        label="Eligible Orders",
        formula="COUNT(DISTINCT orders.order_id) excluding canceled/unavailable",
        unit="orders",
        description="Unique orders excluding canceled and unavailable statuses.",
    ),
    "unique_customers": KPIDefinition(
        key="unique_customers",
        label="Unique Customers",
        formula="COUNT(DISTINCT customers.customer_unique_id)",
        unit="customers",
        description="Distinct individuals using customer_unique_id (not order-level customer_id).",
    ),
    "average_order_value": KPIDefinition(
        key="average_order_value",
        label="Average Order Value",
        formula="Merchandise Revenue / Eligible Orders",
        unit="BRL",
        description="Average merchandise revenue generated per eligible order.",
    ),
    "units_sold": KPIDefinition(
        key="units_sold",
        label="Units Sold",
        formula="COUNT(order_items.order_item_id) for eligible orders",
        unit="units",
        description="Total order-item rows across eligible orders.",
    ),
    "repeat_customers": KPIDefinition(
        key="repeat_customers",
        label="Repeat Customers",
        formula="COUNT(customer_unique_id with >= 2 eligible orders)",
        unit="customers",
        description="Unique customers who placed more than one eligible order.",
    ),
    "repeat_purchase_rate": KPIDefinition(
        key="repeat_purchase_rate",
        label="Repeat Purchase Rate",
        formula="(Repeat Customers / Unique Customers) * 100",
        unit="%",
        description="Percentage of unique customers with two or more eligible orders.",
    ),
    "payment_value": KPIDefinition(
        key="payment_value",
        label="Total Payment Value",
        formula="SUM(order_payments.payment_value) for eligible orders",
        unit="BRL",
        description="Total payment value recorded across all payment methods.",
    ),
    "average_delivery_days": KPIDefinition(
        key="average_delivery_days",
        label="Average Delivery Time",
        formula="AVG(order_delivered_customer_date - order_purchase_timestamp) in days",
        unit="days",
        description="Mean calendar days from purchase to customer delivery for delivered orders.",
    ),
    "on_time_rate": KPIDefinition(
        key="on_time_rate",
        label="On-Time Delivery Rate",
        formula="(Delivered on or before estimated date / Delivered orders with timestamps) * 100",
        unit="%",
        description="Share of delivered orders arriving on or before the estimated delivery date.",
    ),
}
