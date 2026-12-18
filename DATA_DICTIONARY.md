# Olist Source Data Dictionary

## Orders

Purpose: One record per customer order and order lifecycle timestamps.

| Column | Data type | Role |
|---|---|---|
| `order_id` | Text | Primary source key |
| `customer_id` | Text | Links to the order customer record |
| `order_status` | Text | Source status |
| `order_purchase_timestamp` | Text, convert to timestamp | Purchase date |
| `order_approved_at` | Text, convert to timestamp | Approval date |
| `order_delivered_carrier_date` | Text, convert to timestamp | Carrier handoff date |
| `order_delivered_customer_date` | Text, convert to timestamp | Actual delivery date |
| `order_estimated_delivery_date` | Text, convert to timestamp | Estimated delivery date |

## Order Items

Purpose: One purchased product line item. Each source row represents one unit.

Key: (`order_id`, `order_item_id`)

Key fields: `order_id`, `product_id`, `seller_id`, `price`, `freight_value`.

## Customers

Purpose: Customer postal and geographic attributes.

Key: `customer_id`.

Business customer identifier: `customer_unique_id`.

## Products

Purpose: Product attributes and category.

Key: `product_id`.

The category is translated to English through `product_category_name_translation.csv`.

## Payments

Purpose: Order payment transaction records.

Key: (`order_id`, `payment_sequential`).

This table must be aggregated independently because it is at a payment-transaction grain.

## Reviews

Purpose: Customer review record and score.

Key: `review_id`.

The source can contain multiple review records for an order; aggregation must be verified before joining.

## Sellers

Purpose: Seller location attributes.

Key: `seller_id`.

## Category Translation

Purpose: Translate Portuguese category names to English labels.

Key: `product_category_name`.

## Geolocation

Purpose: Postal-prefix latitude and longitude reference.

There can be multiple source rows for one postal prefix. Deduplicate or aggregate coordinates before joining to facts.
