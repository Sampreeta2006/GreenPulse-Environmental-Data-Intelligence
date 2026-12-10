# GreenPulse — Environmental Data Intelligence Platform

GreenPulse is a Streamlit dashboard for exploring air-quality observations and historical groundwater chemical observations in Tamil Nadu.

## Online demo deployment

This folder is the **CSV-based online demo**. It does not connect to your local MySQL server. It loads the two supplied dataset snapshots into a temporary SQLite database at startup, while keeping the existing dashboard SQL queries and page structure.

### Files required

- `app.py`
- `requirements.txt`
- `data/processed/air_quality_cleaned.csv`
- `data/processed/water_quality_final.csv`

Do not upload `.env`, API keys, MySQL passwords, or local database credentials.

### Run locally

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

### Deploy on Streamlit Community Cloud

1. Push this folder's contents to a GitHub repository.
2. Sign in at https://share.streamlit.io/ using GitHub.
3. Choose **Create app**, select the repository and branch, and set the app file to `app.py`.
4. Deploy. Streamlit Community Cloud will provide a shareable `*.streamlit.app` URL.

## Dataset scope and limitations

- Air data: 126 OpenAQ records across 8 Tamil Nadu monitoring stations in the supplied snapshot. Records include a mix of recent and stale observations; the dashboard must not be described as guaranteed live monitoring or official AQI.
- Groundwater data: 8,419 CGWB observations across 33 districts. The observation period in this file is 25 May 2000 to 30 May 2024. These are historical observations, not live groundwater measurements.
- Station labels are case-normalized for station counts where the dashboard displays coverage; the groundwater dataset has 1,213 normalized station names.
- Missing measurements remain missing. Statistical IQR flags are screening indicators, not proof of measurement errors.
- The online demo uses the CSV files committed to the repository. It will not automatically refresh from OpenAQ, CGWB, or the original local MySQL database.

Before making the GitHub repository public, verify that the source datasets may be redistributed under their applicable terms.
