# Project Architecture

## Current implementation

The working project is a local batch analytics workflow. It reads Olist CSV files, calculates aggregates in Python, writes a JSON payload, and renders the payload in a static browser dashboard.

```mermaid
flowchart LR
    CSV["Olist CSV files<br/>data/raw/"] --> EX["Extract<br/>python/extract.py"]
    EX --> CLEAN["Clean<br/>python/clean.py"]
    CLEAN --> VALIDATE["Validate<br/>python/validate.py"]
    VALIDATE --> TRANSFORM["Transform and aggregate<br/>python/transform.py"]
    TRANSFORM --> JSON["dashboard-data.json"]
    JSON --> UI["Browser dashboard<br/>index.html, styles.css, app.js"]
    LEGACY["Standalone builder<br/>build_dashboard_data.py"] --> JSON
```

### Component responsibilities

| Component | Responsibility |
|---|---|
| `python/extract.py` | Reads the configured nine CSV sources from `data/raw/`; raises an error if a required file is absent. |
| `python/clean.py` | Parses selected order/review timestamps, fills missing product category values with an empty string, and keeps one geolocation record per postal prefix in the in-memory frame. |
| `python/validate.py` | Checks required columns, full-row duplicates (allowing geolocation duplicates), selected primary/natural key uniqueness, and selected foreign-key existence. |
| `python/transform.py` | Applies the eligible-order rule and produces dashboard KPIs and grouped datasets. |
| `python/pipeline.py` | Coordinates extract, clean, validate and transform, then writes the output payload to `dashboard-data.json`. |
| `build_dashboard_data.py` | Earlier standalone Pandas implementation that reads the source files and independently generates the same dashboard payload format. |
| `index.html`, `styles.css`, `app.js` | Present the JSON as a five-page browser dashboard; JavaScript draws charts with native SVG. |

The Python pipeline is a local full-data refresh: every run reads the CSV sources and rewrites the single pre-aggregated JSON output. There is no API or database service between the script and the browser. Serve the project root over HTTP for the dashboard's `fetch("dashboard-data.json")` request to work.

## Planned architecture

The following components are not implemented or connected in the current project:

```mermaid
flowchart LR
    JSON["Validated Python aggregates"] -. "planned" .-> STAGE["PostgreSQL staging"]
    STAGE -. "planned SQL transforms" .-> WH["PostgreSQL warehouse"]
    WH -. "planned" .-> ANALYTICS["SQL analytics views"]
    ANALYTICS -. "planned reporting source" .-> BI["Power BI model and DAX"]
```

PostgreSQL schemas, warehouse tables, SQL analytics views, Power BI files and DAX measures must not be treated as existing deliverables.

## Data-grain safeguards currently applied

- Item-price revenue and freight are summed from order-item rows.
- Each source order-item row represents one unit; no quantity is invented.
- Repeat-customer calculations use `customer_unique_id`.
- Payments are summed from payment records independently from order-item rows to avoid join fanout.
- Geolocation is not joined to sales aggregates; its postal prefix is not unique in the source.
- Canceled and unavailable orders are excluded from eligible merchandise, order, customer and payment measures; the status distribution retains every source order status.

## Current operational requirements

- Local Python environment with dependencies from `requirements.txt`.
- Nine source CSV files under `data/raw/`.
- A generated `dashboard-data.json` in the project root.
- A static HTTP server serving that project root.

There is no verified remote deployment or PostgreSQL connection configuration.
