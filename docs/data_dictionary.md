# Olist Source Data Dictionary

This dictionary describes the local Olist snapshot profiled into `source_profile.json`. Counts and missing-value totals are observations for that copy, not guarantees about future versions. The CSVs are locally downloaded inputs and are excluded from Git.

| File | Rows | Grain and key | Columns | Observed data quality |
|---|---:|---|---|---|
| `olist_orders_dataset.csv` | 99,441 | One row per order; `order_id` | `order_id`, `customer_id`, `order_status`, `order_purchase_timestamp`, `order_approved_at`, `order_delivered_carrier_date`, `order_delivered_customer_date`, `order_estimated_delivery_date` | 160 missing approval timestamps; 1,783 missing carrier timestamps; 2,965 missing customer-delivery timestamps; no duplicate full rows |
| `olist_order_items_dataset.csv` | 112,650 | One row per order item/unit; (`order_id`, `order_item_id`) | `order_id`, `order_item_id`, `product_id`, `seller_id`, `shipping_limit_date`, `price`, `freight_value` | No missing values or duplicate full rows in inspected copy |
| `olist_customers_dataset.csv` | 99,441 | One row per order-scoped customer record; `customer_id` | `customer_id`, `customer_unique_id`, `customer_zip_code_prefix`, `customer_city`, `customer_state` | No missing values or duplicate full rows in inspected copy |
| `olist_products_dataset.csv` | 32,951 | One row per product; `product_id` | `product_id`, `product_category_name`, `product_name_lenght`, `product_description_lenght`, `product_photos_qty`, `product_weight_g`, `product_length_cm`, `product_height_cm`, `product_width_cm` | 610 missing category/name/description/photo values; 2 missing values in each of the four physical-dimension fields |
| `olist_order_payments_dataset.csv` | 103,886 | One row per payment record; (`order_id`, `payment_sequential`) | `order_id`, `payment_sequential`, `payment_type`, `payment_installments`, `payment_value` | No missing values or duplicate full rows in inspected copy |
| `olist_order_reviews_dataset.csv` | 99,224 | One row per review record; `review_id` | `review_id`, `order_id`, `review_score`, `review_comment_title`, `review_comment_message`, `review_creation_date`, `review_answer_timestamp` | 87,656 missing comment titles; 58,247 missing comment messages; no duplicate full rows in inspected copy |
| `olist_sellers_dataset.csv` | 3,095 | One row per seller; `seller_id` | `seller_id`, `seller_zip_code_prefix`, `seller_city`, `seller_state` | No missing values or duplicate full rows in inspected copy |
| `product_category_name_translation.csv` | 71 | One row per translated Portuguese category; `product_category_name` | `product_category_name`, `product_category_name_english` | No missing values or duplicate full rows in inspected copy |
| `olist_geolocation_dataset.csv` | 1,000,163 | Multiple rows per postal prefix; no unique single-row key established | `geolocation_zip_code_prefix`, `geolocation_lat`, `geolocation_lng`, `geolocation_city`, `geolocation_state` | 261,831 duplicate full rows; repeated postal prefixes |

The inspected dtype profile is in `source_profile.json`. Most timestamp fields are initially read as strings by CSV inspection; the modular cleaner parses selected order and review timestamps for analysis. Numeric CSV columns are inferred by Pandas.

## Relationships and join cautions

| Source | Relationship | Caution |
|---|---|---|
| Orders to customers | `orders.customer_id` → `customers.customer_id` | `customer_id` identifies an order-scoped customer record; use `customer_unique_id` to count customers across orders. |
| Order items to orders | `order_items.order_id` → `orders.order_id` | One order can have many item rows. |
| Order items to products | `order_items.product_id` → `products.product_id` | Category is translated through the category translation file when available. |
| Order items to sellers | `order_items.seller_id` → `sellers.seller_id` | Seller location is distinct from customer location. |
| Payments to orders | `payments.order_id` → `orders.order_id` | One order may have multiple payment rows. Aggregate separately from item rows before combining measures. |
| Reviews to orders | `reviews.order_id` → `orders.order_id` | Do not assume one review per order without checking source uniqueness. |
| Geolocation to customer/seller postal prefix | Postal-prefix match | The prefix is not unique; joining raw geolocation can multiply fact rows. The current cleaner retains one row per prefix but does not use it to calculate dashboard sales. |

## Data handling in the current pipeline

- The raw CSV inputs are preserved; cleaning works on in-memory copies.
- Missing order lifecycle timestamps are retained as missing values rather than fabricated.
- Empty product category values become an empty string during cleaning and are represented as `Unknown` after the modular transform if no translated/source category remains.
- Geolocation is sorted by postal prefix and reduced to the first row for each prefix. This is a technical deduplication rule, not a statistically representative coordinate calculation.
- The data validator checks selected source columns, duplicate rows, keys and relationships. It is not a comprehensive schema or numeric-range validator.
