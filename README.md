# 🌿 GreenPulse — Environmental Data Intelligence Platform

GreenPulse is a Streamlit-based environmental data dashboard designed to explore **air quality observations** and **historical groundwater chemical observations** across Tamil Nadu, India.

It combines two independent environmental datasets into a single platform for data visualization, filtering, descriptive analytics, data-quality assessment, and report generation.

🔗 **Live Demo:** [Open GreenPulse](https://greenpulse-environmental-data-intelligence-kuy6ryejozwyaxfkvvu.streamlit.app/)

💻 **GitHub Repository:** [GreenPulse Source Code](https://github.com/Sampreeta2006/GreenPulse-Environmental-Data-Intelligence)

---

## 🚀 Features

### 1. Home Dashboard
- Overview of air and groundwater datasets.
- Total observations and station coverage.
- Latest available observation dates.
- Separate summaries for air and groundwater data.

### 2. Air Quality Monitoring
- Explore air-quality observations across Tamil Nadu.
- Filter observations by monitoring station.
- View recorded parameters, measured values, units, and timestamps.
- Inspect available pollutant measurements.

### 3. Groundwater Quality Analysis
- Filter groundwater observations by district.
- Analyze chemical parameters such as:
  - pH
  - Electrical Conductivity
  - Total Dissolved Solids
  - Chloride
  - Sulphate
  - Total Hardness
  - Calcium
  - Magnesium
  - Sodium
  - Iron
  - Arsenic
  - Uranium
- View parameter distributions.
- Compare district-wise median values.
- Explore historical year-wise summaries.
- Download filtered groundwater records.

### 4. Environmental Analytics
- Air pollutant summaries.
- Station-wise pollutant comparisons.
- Groundwater chemical parameter analysis.
- District-wise comparisons.
- Dataset coverage and parameter availability.
- Statistical outlier screening.

### 5. Reports and Data Quality
- Air Quality Report.
- Groundwater Quality Report.
- Data Quality Summary.
- Air observation freshness analysis.
- Groundwater parameter availability.
- IQR-based statistical validation.
- Downloadable CSV reports.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Dashboard Framework | Streamlit |
| Data Processing | Pandas, NumPy |
| Data Visualization | Plotly Express |
| Demo Data Storage | SQLite |
| Database (Original Local Version) | MySQL |
| Version Control | Git, GitHub |
| Deployment | Streamlit Community Cloud |

---

## 📊 Dataset Information

GreenPulse uses environmental datasets from OpenAQ and the Central Ground Water Board (CGWB).

| Dataset | Records | Coverage | Observation Period |
|---|---:|---|---|
| Air Quality | 126 | 8 monitoring stations | 16 October 2022 – 10 December 2026 |
| Groundwater Quality | 8,419 | 33 districts, 1,213 normalized station names | 25 May 2000 – 30 May 2024 |

### Data Sources
- **Air Quality:** [OpenAQ](https://openaq.org/)
- **Groundwater Quality:** [Central Ground Water Board](https://cgwb.gov.in/)

### Important Data Limitations
- The deployed application uses prepared CSV dataset snapshots stored in the repository.
- The application does not continuously fetch new measurements from OpenAQ or CGWB.
- Air observations have different timestamps and may include older measurements. They represent the latest available records in the dataset, not synchronized real-time monitoring.
- GreenPulse does not calculate or claim to display an official Air Quality Index (AQI).
- Groundwater observations are historical. The latest available observation in the dataset is 30 May 2024.
- Air and groundwater datasets have different sampling frequencies, units, and observation periods, so they are analyzed separately.
- Missing measurements are not replaced with zero.
- IQR outlier flags identify unusual statistical values; they do not automatically indicate measurement errors.
- A recorded zero should not automatically be interpreted as proof that a substance is absent.

---

## 📁 Project Structure

```text
GreenPulse-Environmental-Data-Intelligence/
│
├── app.py
├── requirements.txt
├── README.md
│
└── data/
    └── processed/
        ├── air_quality_cleaned.csv
        └── water_quality_final.csv

⚙️ Installation and Local Setup
Follow these steps to run GreenPulse on your computer.
Step 1: Clone the Repository
git clone https://github.com/Sampreeta2006/GreenPulse-Environmental-Data-Intelligence.git


Step 2: Navigate to the Project Folder
cd GreenPulse-Environmental-Data-Intelligence


Step 3: Create a Virtual Environment
python -m venv venv


Activate it on Windows:
venv\Scripts\activate


Step 4: Install Dependencies
pip install -r requirements.txt


Step 5: Run the Application
streamlit run app.py


The application will open in your browser at:
http://localhost:8501



☁️ Deployment
GreenPulse is deployed using Streamlit Community Cloud.

Live Application:

https://greenpulse-environmental-data-intelligence-kuy6ryejozwyaxfkvvu.streamlit.app/

The deployed demo reads the CSV datasets stored in the GitHub repository and creates a temporary SQLite database when the application starts. It does not require access to the original local MySQL server.

🎯 Project Objective
The main objective of GreenPulse is to provide a unified platform for exploring environmental datasets, understanding air pollution observations, analyzing historical groundwater chemical measurements, and identifying data-quality issues through interactive visualizations.


👩‍💻 Author
Sampreeta

B.E. Computer Science and Engineering

GitHub: @Sampreeta2006
