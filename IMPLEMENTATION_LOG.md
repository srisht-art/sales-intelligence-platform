# Implementation Log

## 2026-12-18 - Milestone 1 inspection

### Decision
Preserve the existing HTML, CSS, JavaScript, Pandas and JSON implementation as the verified baseline.

### Reason
The dashboard already provides working business views and calculated metrics. Rebuilding it before the source model is understood would risk changing verified results.

### Result
- PostgreSQL 19 is installed and accepting connections on `localhost:5432`.
- The PostgreSQL client is available.
- The local server requires credentials; credential-free `postgres` login was rejected.
- All nine required CSV files exist in `data/raw`.
- A source profile was generated in `source_profile.json`.
- Existing metrics were rebuilt successfully with Pandas.
 - The modular ETL initially differed only on on-time delivery (91.89% direct result versus an earlier 91.95% displayed/stored value).
 - Direct source verification resolved the baseline to 91.89% based on 88,644 on-time orders among 96,470 delivered orders with valid purchase and delivery timestamps.

### Concept
An ETL baseline separates source truth from derived reports. The source profile identifies grain and key relationships before warehouse tables are created.

## 2026-12-18 - Portfolio repository preparation

### Audit and validation

- Confirmed that the project folder was not a Git repository and had no branch, history or remote to preserve.
- Confirmed all nine local Olist CSV inputs, the existing five-page frontend, generated JSON payload, Python pipeline, and four pytest cases.
- Ran the modular pytest suite: 4 passed. The pipeline test output was redirected to a temporary directory to preserve the existing dashboard JSON.
- Ran the legacy `build_dashboard_data.py` with its output redirected to a temporary directory; it generated the expected payload successfully.
- Verified the browser document, stylesheet, script and JSON all return HTTP 200; browser reload rendered KPI cards and 10 SVG charts with no console or page errors.
- `pip check` reported no broken requirements.

### Documentation and Git decisions

- Added `docs/architecture.md`, `docs/data_dictionary.md` and `docs/kpi_dictionary.md` using verified implementation and source-profile evidence.
- Hardened `.gitignore` for environment secrets, Python environments/caches, editor files, local data archives, database files and temporary logs.
- Raw Olist CSVs, the downloaded archive, `.venv`, and `.vscode` settings are not candidates for staging.
- Keep `dashboard-data.json` and `source_profile.json`: both are small and support dashboard rendering/reproducibility and source documentation.
- No remote was configured and GitHub CLI was not available. Do not create a repository or push until the owner/repository, visibility and explicit publication approval are provided.
- Local Git configuration contains a personal email address. A push would disclose that address in commit metadata unless the author identity is changed before commit or publication.
