# Sales Intelligence Platform - Project Progress

Last updated: 2026-12-18

## Status Summary

| Milestone | Status | Evidence |
|---|---|---|
| 1. Inspect existing project, dataset and calculations | Complete | Existing dashboard and all nine source CSV files inspected |
| 2. Improve data quality and Python ETL | Complete, first reconciliation run found and documented one metric correction | Modular extract/clean/validate/transform pipeline added |
| 3. PostgreSQL schemas, staging and warehouse | Blocked on database credentials | PostgreSQL 19 is accepting connections, but no password was supplied |
| 4. SQL analytics and metric validation | Pending | |
| 5. Redesign web dashboard | Partially complete | Five working pages exist; premium redesign pending |
| 6. Power BI model and reports | Pending | |
| 7. Automated testing and documentation | Partially complete | Four pytest checks pass; README and architecture/data/KPI documentation prepared |
| 8. GitHub-ready delivery | In progress | Ignore rules hardened; local Git repository and initial commit being prepared; no remote configured |

## Milestone 1 Findings

### Existing implementation

- Frontend: `index.html`, `styles.css`, `app.js`
- Existing metric builder: `build_dashboard_data.py`
- Browser data: `dashboard-data.json`
- Data location: `data/raw/`
- Existing pages:
  1. Executive Overview
  2. Product & Seller
  3. Geographic Analytics
  4. Customer Analytics
  5. Payments & Operations

### Source profile

| File | Rows | Primary or natural key | Missing values | Duplicate whole rows |
|---|---:|---|---:|---:|
| orders | 99,441 | `order_id` | Approval 160; carrier 1,783; delivery 2,965 | 0 |
| order_items | 112,650 | (`order_id`, `order_item_id`) | 0 | 0 |
| customers | 99,441 | `customer_id` | 0 | 0 |
| products | 32,951 | `product_id` | Category and text fields 610; dimensions 2 | 0 |
| payments | 103,886 | (`order_id`, `payment_sequential`) | 0 | 0 |
| reviews | 99,224 | `review_id` is source key; order relation is not necessarily one-to-one | Comment fields 87,656 / 58,247 | 0 |
| sellers | 3,095 | `seller_id` | 0 | 0 |
| category translation | 71 | `product_category_name` | 0 | 0 |
| geolocation | 1,000,163 | No single-row unique key; postal prefix repeats | 0 | 261,831 |

### Verified existing metric baseline

| Metric | Value |
|---|---:|
| Eligible merchandise revenue | R$ 13,494,400.74 |
| Freight value | R$ 2,241,126.29 |
| Eligible orders | 98,199 |
| Unique customers | 94,983 |
| Average order value | R$ 137.42 |
| Units sold | 112,101 |
| Repeat customers | 2,887 |
| Repeat purchase rate | 3.04% |
| Payment value | R$ 15,739,137.01 |
| Average delivered-days | 12.6 |
| On-time delivery rate | 91.89% |

Eligibility baseline: exclude order statuses `canceled` and `unavailable`.

## Commands Executed

```powershell
& "C:\Sales Analytics Dashboard\.venv\Scripts\python.exe" "C:\Sales Analytics Dashboard\inspect_source.py"
& "C:\Sales Analytics Dashboard\.venv\Scripts\python.exe" "C:\Sales Analytics Dashboard\build_dashboard_data.py"
& "C:\Program Files\PostgreSQL\19\bin\pg_isready.exe" -h localhost -p 5432
& "C:\Program Files\PostgreSQL\19\bin\psql.exe" -h localhost -p 5432 -U postgres -d postgres -w -c "SELECT current_database(), current_user;"
```

## Known Issues

- PostgreSQL is running, but no local database password or `.env` credentials are available.
- Product category values are missing in 610 source rows.
- Reviews include mostly blank comment text but have a populated review score.
- The geolocation table has many duplicates for postal prefixes and must be deduplicated before use.
- The existing dashboard does not yet aggregate category/state/month filters consistently across every page.
- The initial on-time delivery baseline is superseded by direct source verification: 91.89% is the verified value.
- GitHub CLI is not installed and no Git remote exists; repository creation/selection and an approved push are still required.
- Git's configured author email is a personal address; review commit-email exposure before publishing.

## Technical Decisions

1. Preserve existing dashboard UI behavior and calculations until PostgreSQL and the new ETL baseline are verified.
2. Treat each order-item record as one unit.
3. Keep merchandise revenue, freight, and payment value separate.
4. Use `customer_unique_id` for customer-level repeat analysis.
5. Exclude `canceled` and `unavailable` orders from eligible-sales KPIs.
6. Do not join geolocation coordinates directly to revenue facts.
7. Exclude local virtual environments, raw data, archives, local database files, editor settings and environment credentials from Git.
8. Treat PostgreSQL, SQL analytics and Power BI as planned until implemented and verified.
