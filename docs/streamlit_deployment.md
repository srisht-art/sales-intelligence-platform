# Streamlit Community Cloud Deployment Guide

## 1. Repository Requirements
- Ensure `streamlit_app.py`, `requirements.txt`, `.streamlit/config.toml`, `dashboard-data.json`, `streamlit_pages/`, `streamlit_components/`, and `streamlit_services/` are committed to your GitHub repository.
- Do **not** commit `.env`, `.venv/`, `__pycache__/`, or large raw ZIP/CSV files (`olist-ecommerce.zip` is already excluded or should remain untracked if over GitHub's 100 MB limit).
- All file paths in the Streamlit app use relative `pathlib.Path` resolution (no hardcoded Windows paths).

## 2. Streamlit Community Cloud Setup
1. Sign in to [share.streamlit.io](https://share.streamlit.io/) with your GitHub account.
2. Click **Create app** -> **Yup, I have an app**.
3. Select your **Repository** and **Branch** (e.g., `main`).
4. Set **Main file path** to `streamlit_app.py`.
5. Click **Deploy**.

## 3. Troubleshooting
- **Missing package**: Verify `requirements.txt` includes `streamlit>=1.68.0,<2.0.0` and `plotly>=7.2.0,<8.0.0`.
- **Data file not found**: Confirm `dashboard-data.json` is committed in the repository root.
- **No secrets required**: The Streamlit app reads `dashboard-data.json` directly and requires no database credentials or `.env` file.
