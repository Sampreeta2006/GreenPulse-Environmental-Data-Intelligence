GreenPulse — Environmental Data Intelligence Platform
GreenPulse is a Streamlit-based environmental data dashboard for exploring air-quality observations and historical groundwater chemical observations across Tamil Nadu, India. It brings two independent datasets into one interface for filtering, descriptive analysis, data-quality review, and report downloads.
<p align="left">
  <a href="https://greenpulse-environmental-data-intelligence-kuy6ryejozwyaxfkvvu.streamlit.app/">Live Demo</a> ·
  <a href="https://github.com/Sampreeta2006/GreenPulse-Environmental-Data-Intelligence">Source Code</a>
</p>
Dashboard Preview
Open the live GreenPulse application to explore the dashboard.
Features
Home Dashboard — overview of the available air and groundwater records, station coverage, and observation periods.
Air Quality — browse observations, filter by monitoring station, and inspect recorded parameters, values, units, and timestamps.
Groundwater Quality — filter historical observations by district; review parameter summaries, distributions, district comparisons, year-wise summaries, and observation records.
Analytics — explore air-pollutant summaries with units kept separate, groundwater summaries, dataset coverage, parameter availability, and statistical screening.
Reports — view and download air-quality, groundwater-quality, and data-quality CSV reports.
Technology Stack
Language: Python
Dashboard: Streamlit
Data processing: Pandas
Visualizations: Plotly Express
Demo data storage: SQLite (temporary database created from the CSV files when the app starts)
Deployment: Streamlit Community Cloud
Version control: Git and GitHub
Data Sources and Coverage
GreenPulse uses prepared dataset snapshots sourced from OpenAQ and the Central Ground Water Board (CGWB) groundwater-quality dataset.
Dataset	Records	Coverage	Observation period
Air quality	126	8 monitoring stations	16 Oct 2022 – 10 Dec 2026 (timestamps stored in UTC)
Groundwater chemical quality	8,419	33 districts; 1,213 normalized station names	25 May 2000 – 30 May 2024
Important Data Limitations
The online application reads the CSV snapshots stored in this repository. It does not continuously fetch new measurements from OpenAQ or CGWB.
Air records have different observation times and include both recent and older readings. They represent the latest available records in the snapshot, not synchronized real-time monitoring.
GreenPulse does not calculate or claim to display an official Air Quality Index (AQI).
Groundwater records are historical observations; the latest date in this dataset is 30 May 2024. They are not live groundwater measurements.
Air and groundwater datasets have different sampling frequencies, units, and observation periods, so they are analyzed separately.
Missing measurements are kept as missing, not replaced with zero. Statistical IQR outlier flags are screening indicators and do not by themselves prove that a measurement is wrong.
A recorded zero value should be interpreted according to the source dataset's measurement and reporting conventions; it should not automatically be treated as proof that a substance is absent.
Project Structure
```text
GreenPulse-Environmental-Data-Intelligence/
├── app.py
├── requirements.txt
├── README.md
└── data/
    └── processed/
        ├── air\_quality\_cleaned.csv
        └── water\_quality\_final.csv
```
Run Locally
1. Clone the repository
```bash
git clone https://github.com/Sampreeta2006/GreenPulse-Environmental-Data-Intelligence.git
cd GreenPulse-Environmental-Data-Intelligence
```
2. Create and activate a virtual environment
Windows Command Prompt:
```cmd
python -m venv .venv
.venv\\Scripts\\activate
```
macOS / Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
```
3. Install dependencies
```bash
pip install -r requirements.txt
```
4. Start the application
```bash
streamlit run app.py
```
Streamlit will display a local address in the terminal (usually `http://localhost:8501`).
Deploy on Streamlit Community Cloud
Push the project files to a GitHub repository.
Sign in to Streamlit Community Cloud with GitHub.
Create an app and select this repository and the `main` branch.
Set the app's main file path to `app.py` and deploy.
The deployed application uses the CSV files committed to the repository and creates its temporary SQLite database at startup. No local MySQL server or `.env` file is required for this cloud demo.
Responsible Use
This project is intended for environmental data exploration and descriptive analysis. Dashboard summaries are not substitutes for official environmental assessments, regulatory determinations, or drinking-water safety advice. Refer to the original data providers for source methodology, measurement definitions, and updates.
Author
Sampreeta2006  
GitHub Profile
