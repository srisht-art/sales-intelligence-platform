# KPI Dictionary

The definitions below match the current Python dashboard pipeline. Eligible order status means the source status is neither `canceled` nor `unavailable`.

| KPI | Formula | Source grain and filters | Verified value in inspected snapshot |
|---|---|---|---:|
| Merchandise revenue | `SUM(order_items.price)` | Eligible order-item records | R$ 13,494,400.74 |
| Freight value | `SUM(order_items.freight_value)` | Same eligible order-item records; kept separate from merchandise revenue | R$ 2,241,126.29 |
| Eligible orders | `COUNT(DISTINCT order_id)` | Eligible orders represented by at least one eligible item row | 98,199 |
| Unique customers | `COUNT(DISTINCT customer_unique_id)` | Customers associated with eligible item rows | 94,983 |
| Average order value | Merchandise revenue / eligible distinct item-bearing orders | Same eligibility and item-bearing order population as above | R$ 137.42 |
| Units sold | Count of eligible order-item rows | Each row is treated as one unit; the source has no quantity field | 112,101 |
| Repeat customers | Count of unique customers with more than one distinct eligible order | Deduplicate (`order_id`, `customer_unique_id`) before counting each customer's orders | 2,887 |
| Repeat purchase rate | Repeat customers / unique customers × 100 | Same eligible customer population | 3.04% |
| Payment value | `SUM(payment_value)` | Payment transaction records whose order is eligible; calculated independently from order items | R$ 15,739,137.01 |
| Average delivery duration | Mean of `delivered_customer_date - purchase_timestamp` in days | `order_status = delivered` and both timestamps present | 12.6 days |
| On-time delivery rate | On-time delivered orders / delivered orders with purchase and actual delivery timestamps × 100 | On time means actual delivery is on or before estimated delivery. A missing estimate does not satisfy the on-time comparison. | 91.89% |
| Order-status count | Count of source orders by `order_status` | All statuses, including canceled and unavailable | Displayed as the full status distribution |
| Monthly merchandise revenue | `SUM(price)` grouped by purchase calendar month | Eligible order-item rows | Displayed as a monthly trend |
| Category merchandise revenue | `SUM(price)` grouped by translated/fallback product category | Eligible order-item rows | Displayed as category ranking |
| Customer-state merchandise revenue | `SUM(price)` grouped by customer state | Eligible order-item rows | Displayed as geographic comparison |
| Payment-method value | `SUM(payment_value)` grouped by payment type | Eligible payment records; independent payment grain | Displayed as payment-type comparison |

## Interpretation notes

- The baseline figures are verified for the local data snapshot only; they are not hard-coded universal Olist totals.
- Revenue is merchandise sales, not profit. Freight is a separate measure.
- Payment value is a different business measure from item price. Differences are not artificially reconciled.
- Item and payment facts have different grains. Do not join both detail tables and sum their money columns without first aggregating to a compatible grain.
- Canceled and unavailable orders remain in the operational order-status visualization, but are excluded from the eligible sales/payment population.
- The dashboard's period/category/state selectors have limited, inconsistent effects across pages. Other cards and charts should not be assumed to reflect every selected filter.
