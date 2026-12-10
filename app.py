
import sqlite3
import tempfile
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px

# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="GreenPulse | Environmental Intelligence",
    page_icon="🌿",
    layout="wide"
)

# --------------------------------
# CUSTOM STYLING
# --------------------------------

st.markdown("""
<style>
.main {
    background-color: #f7faf8;
}
.block-container {
    padding-top: 2rem;
}
.metric-card {
    background-color: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #e3ebe5;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------
# CSV DATA SOURCE (ONLINE DEMO)
# --------------------------------

PROJECT_DIR = Path(__file__).resolve().parent
AIR_CSV_PATH = PROJECT_DIR / "data" / "processed" / "air_quality_cleaned.csv"
WATER_CSV_PATH = PROJECT_DIR / "data" / "processed" / "water_quality_final.csv"


@st.cache_resource(show_spinner="Loading GreenPulse datasets...")
def initialize_demo_database():
    """
    Load the supplied CSV snapshots into a temporary SQLite database.
    This keeps the existing dashboard SQL queries working without MySQL.
    """
    missing_files = [
        str(path) for path in (AIR_CSV_PATH, WATER_CSV_PATH) if not path.is_file()
    ]
    if missing_files:
        raise FileNotFoundError(
            "Required dataset file(s) were not found: " + ", ".join(missing_files)
        )

    air_df = pd.read_csv(AIR_CSV_PATH)
    water_df = pd.read_csv(WATER_CSV_PATH)

    required_air = {
        "station_name", "parameter", "value", "unit", "observed_at"
    }
    missing_air_columns = required_air.difference(air_df.columns)
    if missing_air_columns:
        raise ValueError(
            "Air CSV is missing required columns: "
            + ", ".join(sorted(missing_air_columns))
        )

    water_column_map = {
        "Station": "station",
        "Agency": "agency",
        "State": "state",
        "District": "district",
        "Latitude": "latitude",
        "Longitude": "longitude",
        "Data Acquisition Time": "observation_date",
        "Potential of Hydrogen (pH)": "ph",
        "Electric Conductivity (μS/cm)": "electrical_conductivity",
        "Total Dissolved Solids (mg/L)": "total_dissolved_solids",
        "Chloride (mg/L)": "chloride",
        "Sulphate (mg/L)": "sulphate",
        "Total Hardness (mgCaCO3/L)": "total_hardness",
        "Calcium (mg/L)": "calcium",
        "Magnesium (mg/L)": "magnesium",
        "Sodium (mg/L)": "sodium",
        "Iron(mg/L)": "iron",
        "Arsenic (mg/L)": "arsenic",
        "Uranium(mg/L)": "uranium",
    }
    missing_water_columns = set(water_column_map).difference(water_df.columns)
    if missing_water_columns:
        raise ValueError(
            "Groundwater CSV is missing required columns: "
            + ", ".join(sorted(missing_water_columns))
        )

    # Rename only the columns used by the existing dashboard SQL.
    # All other source columns and validation flags are retained.
    water_df = water_df.rename(columns=water_column_map)

    # Use ISO-like strings so SQLite sorts dates chronologically.
    air_df["observed_at"] = pd.to_datetime(
        air_df["observed_at"], errors="coerce", utc=True
    ).dt.strftime("%Y-%m-%d %H:%M:%S%z")

    water_df["observation_date"] = pd.to_datetime(
        water_df["observation_date"], errors="coerce"
    ).dt.strftime("%Y-%m-%d %H:%M:%S")

    db_dir = Path(tempfile.mkdtemp(prefix="greenpulse_demo_"))
    db_path = db_dir / "greenpulse_demo.sqlite3"

    with sqlite3.connect(db_path) as connection:
        air_df.to_sql("air_quality", connection, if_exists="replace", index=False)
        water_df.to_sql("water_quality", connection, if_exists="replace", index=False)
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_air_observed_at "
            "ON air_quality (observed_at)"
        )
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_water_observation_date "
            "ON water_quality (observation_date)"
        )
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_water_district "
            "ON water_quality (district)"
        )

    return str(db_path)


def fetch_data(query):
    try:
        database_path = initialize_demo_database()
        with sqlite3.connect(database_path) as connection:
            return pd.read_sql_query(query, connection)
    except Exception as error:
        st.error(f"Unable to load GreenPulse demo data: {error}")
        return pd.DataFrame()


# --------------------------------
# SIDEBAR NAVIGATION
# --------------------------------

st.sidebar.title("🌿 GreenPulse")
st.sidebar.caption("Environmental Data Intelligence")

page = st.sidebar.radio(
    "Navigation",
    [
        "Home Dashboard",
        "Air Quality",
        "Groundwater Quality",
        "Analytics",
        "Reports"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Data sources: OpenAQ and CGWB")


# --------------------------------
# HOME DASHBOARD
# --------------------------------

if page == "Home Dashboard":

    st.title("🌿 GreenPulse")
    st.subheader("Environmental Data Intelligence Platform")

    st.write(
        "Monitor air pollution and groundwater quality "
        "through environmental datasets."
    )

    air = fetch_data("""
        SELECT
            COUNT(*) AS total_records,
            COUNT(DISTINCT station_name) AS total_stations,
            MAX(observed_at) AS latest_observation
        FROM air_quality
    """)

    water = fetch_data("""
        SELECT
            COUNT(*) AS total_records,
            COUNT(DISTINCT LOWER(TRIM(station))) AS total_stations,
            COUNT(DISTINCT district) AS total_districts,
            MAX(observation_date) AS latest_observation
        FROM water_quality
    """)

    if not air.empty and not water.empty:

        st.markdown("### Environmental Data Overview")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Air Observations",
            f"{int(air.iloc[0]['total_records']):,}"
        )

        col2.metric(
            "Groundwater Observations",
            f"{int(water.iloc[0]['total_records']):,}"
        )

        col3.metric(
            "Air Monitoring Stations",
            int(air.iloc[0]["total_stations"])
        )

        col4.metric(
            "Groundwater Stations",
            int(water.iloc[0]["total_stations"])
        )

        st.divider()

        left, right = st.columns(2)

        with left:
            st.markdown("### 🌬️ Air Quality")
            st.write("Source: OpenAQ")
            st.write(
                "Latest available observation:",
                air.iloc[0]["latest_observation"]
            )
            st.write(
                "Monitoring stations:",
                int(air.iloc[0]["total_stations"])
            )

        with right:
            st.markdown("### 💧 Groundwater Quality")
            st.write("Source: CGWB")
            st.write(
                "Latest available observation:",
                water.iloc[0]["latest_observation"]
            )
            st.write(
                "Districts covered:",
                int(water.iloc[0]["total_districts"])
            )

        st.divider()

        st.info(
            "Air and groundwater observations have different "
            "collection frequencies. Groundwater records are "
            "historical observations, not live measurements."
        )


# --------------------------------
# AIR QUALITY PAGE
# --------------------------------

elif page == "Air Quality":

    st.title("🌬️ Air Quality Monitoring")

    df = fetch_data("""
        SELECT station_name, parameter, value, unit, observed_at
        FROM air_quality
        ORDER BY observed_at DESC
    """)

    if not df.empty:

        stations = ["All"] + sorted(
            df["station_name"].dropna().unique().tolist()
        )

        selected_station = st.selectbox(
            "Select Monitoring Station",
            stations
        )

        if selected_station != "All":
            df = df[df["station_name"] == selected_station]

        st.metric("Available Observations", len(df))

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.warning("No air-quality records found.")


# --------------------------------

# --------------------------------
# GROUNDWATER QUALITY PAGE
# --------------------------------

elif page == "Groundwater Quality":

    st.title("💧 Groundwater Quality Analysis")

    st.caption(
        "Historical groundwater chemical observations "
        "from CGWB, Tamil Nadu."
    )

    # Load groundwater data
    df = fetch_data("""
        SELECT
            station,
            agency,
            district,
            observation_date,
            latitude,
            longitude,
            ph,
            electrical_conductivity,
            total_dissolved_solids,
            chloride,
            sulphate,
            total_hardness,
            calcium,
            magnesium,
            sodium,
            iron,
            arsenic,
            uranium
        FROM water_quality
        ORDER BY observation_date DESC
    """)

    if not df.empty:

        # Convert date and numeric columns
        df["observation_date"] = pd.to_datetime(
            df["observation_date"], errors="coerce"
        )

        parameters = {
            "pH": "ph",
            "Electrical Conductivity": "electrical_conductivity",
            "Total Dissolved Solids": "total_dissolved_solids",
            "Chloride": "chloride",
            "Sulphate": "sulphate",
            "Total Hardness": "total_hardness",
            "Calcium": "calcium",
            "Magnesium": "magnesium",
            "Sodium": "sodium",
            "Iron": "iron",
            "Arsenic": "arsenic",
            "Uranium": "uranium"
        }

        for column in parameters.values():
            df[column] = pd.to_numeric(
                df[column], errors="coerce"
            )

        # --------------------------------
        # DISTRICT FILTER
        # --------------------------------

        st.subheader("District Filter")

        districts = ["All"] + sorted(
            df["district"].dropna().unique().tolist()
        )

        selected_district = st.selectbox(
            "Select District",
            districts,
            key="groundwater_district"
        )

        if selected_district != "All":
            df = df[
                df["district"] == selected_district
            ].copy()

        # --------------------------------
        # OVERVIEW METRICS
        # --------------------------------

        st.divider()
        st.subheader("1. Groundwater Overview")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Observations",
            f"{len(df):,}"
        )

        col2.metric(
            "Stations Covered",         
            df["station"].astype(str).str.strip().str.casefold().nunique()
        )

        col3.metric(
            "Districts Covered",
            df["district"].nunique()
        )

        valid_dates = df["observation_date"].dropna()

        if not valid_dates.empty:
            st.caption(
                f"Observation period: "
                f"{valid_dates.min().date()} to "
                f"{valid_dates.max().date()}"
            )

        st.divider()

        # --------------------------------
        # PARAMETER SUMMARY
        # --------------------------------

        st.subheader("2. Groundwater Parameter Summary")

        summary_rows = []

        for label, column in parameters.items():

            values = df[column].dropna()

            if not values.empty:
                summary_rows.append({
                    "Parameter": label,
                    "Available Records": len(values),
                    "Average": values.mean(),
                    "Median": values.median(),
                    "Minimum": values.min(),
                    "Maximum": values.max()
                })

        summary_df = pd.DataFrame(summary_rows)

        st.dataframe(
            summary_df.round(2),
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "Statistics use available non-missing values. "
            "Parameter units follow the source dataset."
        )

        st.divider()

        # --------------------------------
        # PARAMETER DISTRIBUTION
        # --------------------------------

        st.subheader("3. Parameter Distribution")

        selected_parameter = st.selectbox(
            "Choose Groundwater Parameter",
            list(parameters.keys()),
            key="groundwater_parameter"
        )

        selected_column = parameters[selected_parameter]

        parameter_df = df[
            df[selected_column].notna()
        ].copy()

        if not parameter_df.empty:

            fig = px.histogram(
                parameter_df,
                x=selected_column,
                nbins=30,
                title=f"{selected_parameter} Distribution",
                labels={
                    selected_column: selected_parameter,
                    "count": "Number of Observations"
                }
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.metric(
                f"Available {selected_parameter} Records",
                len(parameter_df)
            )

        else:
            st.info(
                f"No available records for {selected_parameter}."
            )

        st.divider()

        # --------------------------------
        # DISTRICT COMPARISON
        # --------------------------------

        st.subheader("4. District-wise Comparison")

        district_parameter = st.selectbox(
            "Select Parameter for District Comparison",
            list(parameters.keys()),
            key="district_parameter"
        )

        district_column = parameters[district_parameter]

        district_summary = (
            df.groupby("district")[district_column]
            .agg(["median", "count"])
            .reset_index()
            .dropna(subset=["median"])
            .sort_values("median", ascending=False)
        )

        if not district_summary.empty:

            fig = px.bar(
                district_summary,
                x="district",
                y="median",
                hover_data=["count"],
                title=(
                    f"District-wise Median "
                    f"{district_parameter}"
                ),
                labels={
                    "district": "District",
                    "median": f"Median {district_parameter}",
                    "count": "Available Records"
                }
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.dataframe(
                district_summary.round(2),
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info(
                f"No district comparison data for {district_parameter}."
            )

        st.divider()

        # --------------------------------
        # YEARLY HISTORICAL ANALYSIS
        # --------------------------------

        st.subheader("5. Year-wise Groundwater Analysis")

        yearly_df = df.dropna(
            subset=["observation_date"]
        ).copy()

        yearly_df["year"] = (
            yearly_df["observation_date"].dt.year
        )

        yearly_parameter = st.selectbox(
            "Select Parameter for Yearly Analysis",
            list(parameters.keys()),
            key="yearly_parameter"
        )

        yearly_column = parameters[yearly_parameter]

        yearly_summary = (
            yearly_df.groupby("year")[yearly_column]
            .agg(["median", "count"])
            .reset_index()
            .dropna(subset=["median"])
            .sort_values("year")
        )

        if not yearly_summary.empty:

            fig = px.line(
                yearly_summary,
                x="year",
                y="median",
                markers=True,
                title=(
                    f"Yearly Median {yearly_parameter}"
                ),
                labels={
                    "year": "Year",
                    "median": f"Median {yearly_parameter}"
                }
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.dataframe(
                yearly_summary,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                "Yearly values are historical descriptive summaries. "
                "The number of observations varies by year."
            )

        else:
            st.info(
                f"No yearly records for {yearly_parameter}."
            )

        st.divider()

        # --------------------------------
        # DOWNLOAD DATA
        # --------------------------------

        st.subheader("6. Download Groundwater Data")

        csv_data = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="📥 Download Filtered Groundwater Data",
            data=csv_data,
            file_name="greenpulse_groundwater_data.csv",
            mime="text/csv"
        )

        # --------------------------------
        # RAW DATA TABLE
        # --------------------------------

        st.subheader("7. Groundwater Observation Records")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.warning("No groundwater records found.")




# --------------------------------
# ENVIRONMENTAL INSIGHTS PAGE
# --------------------------------

elif page == "Analytics":

    st.title("🌍 Environmental Insights")

    st.write(
        "Explore air pollution and groundwater quality "
        "observations across Tamil Nadu."
    )

    air_tab, water_tab, quality_tab = st.tabs([
        "🌬️ Air Insights",
        "💧 Groundwater Insights",
        "🔍 Data Quality & Coverage"
    ])

    # =================================
    # AIR INSIGHTS
    # =================================

    with air_tab:

        st.subheader("Air Quality Analytics")

        air_df = fetch_data("""
            SELECT station_name, parameter, value, unit, observed_at
            FROM air_quality
            WHERE LOWER(parameter) IN
            ('pm25', 'pm10', 'no2', 'so2', 'co', 'o3')
            AND value IS NOT NULL
        """)

        if not air_df.empty:

            air_df["value"] = pd.to_numeric(
                air_df["value"], errors="coerce"
            )

            air_df["observed_at"] = pd.to_datetime(
                air_df["observed_at"], errors="coerce", utc=True
            )

            air_df = air_df.dropna(
                subset=["value", "parameter", "unit"]
            )

            c1, c2, c3 = st.columns(3)

            c1.metric("Pollutant Records", len(air_df))
            c2.metric(
                "Monitoring Stations",
                air_df["station_name"].nunique()
            )
            c3.metric(
                "Pollutants",
                air_df["parameter"].nunique()
            )

            st.divider()

            st.markdown("#### Pollutant Summary")

            air_summary = (
                air_df.groupby(["parameter", "unit"])["value"]
                .agg(["count", "mean", "median", "min", "max"])
                .reset_index()
            )

            air_summary.columns = [
                "Pollutant", "Unit", "Records",
                "Average", "Median", "Minimum", "Maximum"
            ]

            st.dataframe(
                air_summary.round(2),
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                "Statistics are descriptive measurements, not official AQI."
            )

            st.divider()

            st.markdown("#### Interactive Pollutant Analysis")

            col1, col2 = st.columns(2)

            with col1:
                selected_air = st.selectbox(
                    "Select Pollutant",
                    sorted(air_df["parameter"].unique()),
                    key="insight_air_parameter"
                )

            selected_air_df = air_df[
                air_df["parameter"] == selected_air
            ].copy()

            with col2:
                selected_unit = st.selectbox(
                    "Select Unit",
                    sorted(selected_air_df["unit"].unique()),
                    key="insight_air_unit"
                )

            selected_air_df = selected_air_df[
                selected_air_df["unit"] == selected_unit
            ]

            fig = px.box(
                selected_air_df,
                y="value",
                points="all",
                title=f"{selected_air.upper()} Distribution ({selected_unit})"
            )

            st.plotly_chart(fig, use_container_width=True)

            st.markdown("#### Station-wise Comparison")

            station_summary = (
                selected_air_df.groupby("station_name")["value"]
                .mean()
                .reset_index()
                .sort_values("value", ascending=False)
            )

            fig = px.bar(
                station_summary,
                x="station_name",
                y="value",
                title=f"Average {selected_air.upper()} by Station",
                labels={
                    "station_name": "Station",
                    "value": f"Average ({selected_unit})"
                }
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.warning("No air-quality observations available.")

    # =================================
    # GROUNDWATER INSIGHTS
    # =================================

    with water_tab:

        st.subheader("Groundwater Quality Analytics")

        water_df = fetch_data("""
            SELECT
                station,
                district,
                observation_date,
                ph,
                electrical_conductivity,
                total_dissolved_solids,
                chloride,
                sulphate,
                total_hardness,
                calcium,
                magnesium,
                sodium,
                iron,
                arsenic,
                uranium
            FROM water_quality
        """)

        if not water_df.empty:

            water_df["observation_date"] = pd.to_datetime(
                water_df["observation_date"], errors="coerce"
            )

            water_parameters = {
                "pH": "ph",
                "Electrical Conductivity": "electrical_conductivity",
                "Total Dissolved Solids": "total_dissolved_solids",
                "Chloride": "chloride",
                "Sulphate": "sulphate",
                "Total Hardness": "total_hardness",
                "Calcium": "calcium",
                "Magnesium": "magnesium",
                "Sodium": "sodium",
                "Iron": "iron",
                "Arsenic": "arsenic",
                "Uranium": "uranium"
            }

            for column in water_parameters.values():
                water_df[column] = pd.to_numeric(
                    water_df[column], errors="coerce"
                )

            c1, c2, c3 = st.columns(3)

            c1.metric("Observations", f"{len(water_df):,}")
            c2.metric(
                "Stations",
                water_df["station"].str.strip().str.casefold().nunique()
            )
            c3.metric(
                "Districts",
                water_df["district"].nunique()
            )

            st.divider()

            st.markdown("#### Chemical Parameter Summary")

            summary_rows = []

            for label, column in water_parameters.items():

                values = water_df[column].dropna()

                if not values.empty:
                    summary_rows.append({
                        "Parameter": label,
                        "Records": len(values),
                        "Average": values.mean(),
                        "Median": values.median(),
                        "Minimum": values.min(),
                        "Maximum": values.max()
                    })

            water_summary = pd.DataFrame(summary_rows)

            st.dataframe(
                water_summary.round(2),
                use_container_width=True,
                hide_index=True
            )

            st.divider()

            st.markdown("#### District-wise Comparison")

            selected_water = st.selectbox(
                "Select Groundwater Parameter",
                list(water_parameters.keys()),
                key="insight_water_parameter"
            )

            selected_column = water_parameters[selected_water]

            district_summary = (
                water_df.groupby("district")[selected_column]
                .agg(["median", "count"])
                .reset_index()
                .dropna(subset=["median"])
                .sort_values("median", ascending=False)
            )

            if not district_summary.empty:

                fig = px.bar(
                    district_summary,
                    x="district",
                    y="median",
                    hover_data=["count"],
                    title=f"District-wise Median {selected_water}",
                    labels={
                        "district": "District",
                        "median": f"Median {selected_water}",
                        "count": "Available Records"
                    }
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            st.caption(
                "Groundwater data represents historical CGWB observations. "
                "District medians are descriptive, not safety ratings."
            )

        else:
            st.warning("No groundwater observations available.")

    # =================================
    # DATA QUALITY AND COVERAGE
    # =================================

    with quality_tab:

        st.subheader("Data Quality & Coverage")

        # Air data coverage
        air_quality_df = fetch_data("""
            SELECT station_name, parameter, value, unit, observed_at
            FROM air_quality
        """)

        # Water data coverage
        water_quality_df = fetch_data("""
            SELECT station, district, observation_date,
                   ph, electrical_conductivity,
                   total_dissolved_solids, chloride,
                   sulphate, total_hardness
            FROM water_quality
        """)

        if not air_quality_df.empty:

            air_quality_df["observed_at"] = pd.to_datetime(
                air_quality_df["observed_at"],
                errors="coerce",
                utc=True
            )

            now = pd.Timestamp.now(tz="UTC")

            air_quality_df["age_hours"] = (
                now - air_quality_df["observed_at"]
            ).dt.total_seconds() / 3600

            recent_count = (
                air_quality_df["age_hours"].between(0, 24).sum()
            )

            stale_count = (
                air_quality_df["age_hours"].gt(24).sum()
            )

            st.markdown("#### Air Observation Freshness")

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Total Records",
                len(air_quality_df)
            )

            c2.metric(
                "Within 24 Hours",
                int(recent_count)
            )

            c3.metric(
                "Older Than 24 Hours",
                int(stale_count)
            )

            freshness_df = pd.DataFrame({
                "Freshness": ["Within 24 hours", "Older than 24 hours"],
                "Records": [int(recent_count), int(stale_count)]
            })

            fig = px.pie(
                freshness_df,
                names="Freshness",
                values="Records",
                title="Air Observation Freshness"
            )

            st.plotly_chart(fig, use_container_width=True)

        st.divider()

        if not water_quality_df.empty:

            st.markdown("#### Groundwater Data Availability")

            water_quality_df["observation_date"] = pd.to_datetime(
                water_quality_df["observation_date"],
                errors="coerce"
            )

            water_columns = [
                "ph",
                "electrical_conductivity",
                "total_dissolved_solids",
                "chloride",
                "sulphate",
                "total_hardness"
            ]

            availability = pd.DataFrame({
                "Parameter": water_columns,
                "Available Records": [
                    water_quality_df[column].notna().sum()
                    for column in water_columns
                ],
                "Missing Records": [
                    water_quality_df[column].isna().sum()
                    for column in water_columns
                ]
            })

            availability["Availability (%)"] = (
                availability["Available Records"]
                / len(water_quality_df) * 100
            )

            st.dataframe(
                availability.round(2),
                use_container_width=True,
                hide_index=True
            )

            st.markdown("#### Groundwater Observation Period")

            valid_dates = water_quality_df[
                "observation_date"
            ].dropna()

            if not valid_dates.empty:

                st.write(
                    "First observation:",
                    valid_dates.min().date()
                )

                st.write(
                    "Latest observation:",
                    valid_dates.max().date()
                )

            st.caption(
                "Missing measurements are not treated as zero. "
                "Availability percentages describe the dataset only."
            )

        # Statistical outlier screening
        st.divider()
        st.markdown("#### Groundwater Statistical Outlier Screening")

        st.caption(
            "IQR screening identifies unusual statistical values. "
            "It does not establish that a measurement is erroneous."
        )

        if not water_quality_df.empty:

            outlier_rows = []

            for column in water_columns:

                values = pd.to_numeric(
                    water_quality_df[column],
                    errors="coerce"
                ).dropna()

                if len(values) >= 10:

                    q1 = values.quantile(0.25)
                    q3 = values.quantile(0.75)
                    iqr = q3 - q1

                    lower = q1 - 1.5 * iqr
                    upper = q3 + 1.5 * iqr

                    count = (
                        (values < lower) | (values > upper)
                    ).sum()

                    outlier_rows.append({
                        "Parameter": column,
                        "Records Checked": len(values),
                        "Statistical Outliers": int(count),
                        "Lower IQR Boundary": round(lower, 2),
                        "Upper IQR Boundary": round(upper, 2)
                    })

            if outlier_rows:

                outlier_df = pd.DataFrame(outlier_rows)

                st.dataframe(
                    outlier_df,
                    use_container_width=True,
                    hide_index=True
                )

        st.info(
            "Air and groundwater datasets have different sampling "
            "frequencies and observation periods. Their records are "
            "analyzed separately."
        )


# --------------------------------
# REPORTS PAGE
# --------------------------------


elif page == "Reports":

    st.title("📄 Environmental Reports")

    st.write(
        "Generate, preview and download environmental "
        "reports for Tamil Nadu."
    )

    report_type = st.selectbox(
        "Choose Report Type",
        [
            "Air Quality Report",
            "Groundwater Quality Report",
            "Data Quality Summary"
        ]
    )

    # --------------------------------
    # AIR QUALITY REPORT
    # --------------------------------

    if report_type == "Air Quality Report":

        air_df = fetch_data(
            "SELECT * FROM air_quality"
        )

        if not air_df.empty:

            air_df["observed_at"] = pd.to_datetime(
                air_df["observed_at"], errors="coerce", utc=True
            )

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Observations", len(air_df))
            col2.metric(
                "Monitoring Stations",
                air_df["station_name"].nunique()
            )
            col3.metric(
                "Recorded Parameters",
                air_df["parameter"].nunique()
            )

            st.subheader("Air Parameter Summary")

            pollutant_summary = (
                air_df.groupby(["parameter", "unit"])["value"]
                .agg(["count", "mean", "min", "max"])
                .reset_index()
            )

            pollutant_summary.columns = [
                "Parameter", "Unit", "Records",
                "Average", "Minimum", "Maximum"
            ]

            st.dataframe(
                pollutant_summary.round(2),
                use_container_width=True,
                hide_index=True
            )

            st.subheader("Observation Distribution")

            fig = px.bar(
                air_df.groupby("parameter").size()
                .reset_index(name="Records"),
                x="parameter",
                y="Records",
                title="Observations by Air Parameter",
                labels={
                    "parameter": "Parameter",
                    "Records": "Number of Observations"
                }
            )

            st.plotly_chart(fig, use_container_width=True)

            st.subheader("Observation Period")

            st.write(
                "First observation:",
                air_df["observed_at"].min()
            )

            st.write(
                "Latest observation:",
                air_df["observed_at"].max()
            )

            st.download_button(
                "⬇️ Download Air Quality CSV",
                data=air_df.to_csv(index=False).encode("utf-8"),
                file_name="greenpulse_air_quality_report.csv",
                mime="text/csv"
            )

        else:
            st.warning("No air quality records available.")

    # --------------------------------
    # GROUNDWATER QUALITY REPORT
    # --------------------------------

    elif report_type == "Groundwater Quality Report":

        water_df = fetch_data(
            "SELECT * FROM water_quality"
        )

        if not water_df.empty:

            water_df["observation_date"] = pd.to_datetime(
                water_df["observation_date"],
                errors="coerce"
            )

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Observations", len(water_df))
            col2.metric(
                "Monitoring Stations",
                water_df["station"].astype(str).str.strip().str.casefold().nunique()
            )
            col3.metric(
                "Districts",
                water_df["district"].nunique()
            )

            st.subheader("Groundwater Parameter Summary")

            water_parameters = {
                "ph": "pH",
                "electrical_conductivity": "Electrical Conductivity",
                "total_dissolved_solids": "Total Dissolved Solids",
                "chloride": "Chloride",
                "sulphate": "Sulphate",
                "total_hardness": "Total Hardness",
                "calcium": "Calcium",
                "magnesium": "Magnesium",
                "sodium": "Sodium",
                "iron": "Iron",
                "arsenic": "Arsenic",
                "uranium": "Uranium"
            }

            summary_rows = []

            for column, label in water_parameters.items():

                if column in water_df.columns:

                    values = pd.to_numeric(
                        water_df[column],
                        errors="coerce"
                    )

                    summary_rows.append({
                        "Parameter": label,
                        "Available Records": int(values.count()),
                        "Average": values.mean(),
                        "Median": values.median(),
                        "Minimum": values.min(),
                        "Maximum": values.max()
                    })

            water_summary = pd.DataFrame(summary_rows)

            st.dataframe(
                water_summary.round(2),
                use_container_width=True,
                hide_index=True
            )

            st.subheader("District-wise Groundwater Observations")

            district_data = (
                water_df.groupby("district")
                .size()
                .reset_index(name="Records")
                .sort_values("Records", ascending=False)
            )

            fig = px.bar(
                district_data,
                x="district",
                y="Records",
                title="Groundwater Records by District",
                labels={
                    "district": "District",
                    "Records": "Number of Observations"
                }
            )

            st.plotly_chart(fig, use_container_width=True)

            st.subheader("Observation Period")

            st.write(
                "First observation:",
                water_df["observation_date"].min()
            )

            st.write(
                "Latest observation:",
                water_df["observation_date"].max()
            )

            st.download_button(
                "⬇️ Download Groundwater CSV",
                data=water_df.to_csv(index=False).encode("utf-8"),
                file_name="greenpulse_groundwater_report.csv",
                mime="text/csv"
            )

        else:
            st.warning("No groundwater records available.")

    # --------------------------------
    # DATA QUALITY SUMMARY
    # --------------------------------
    
    # --------------------------------
    # DATA QUALITY SUMMARY
    # --------------------------------

    elif report_type == "Data Quality Summary":

        air_df = fetch_data(
            "SELECT * FROM air_quality"
        )

        water_df = fetch_data(
            "SELECT * FROM water_quality"
        )

        if not air_df.empty and not water_df.empty:

            # AIR DATA QUALITY
            air_df["observed_at"] = pd.to_datetime(
                air_df["observed_at"],
                errors="coerce",
                utc=True
            )

            current_time = pd.Timestamp.now(tz="UTC")

            air_df["age_hours"] = (
                current_time - air_df["observed_at"]
            ).dt.total_seconds() / 3600

            recent_count = int(
                (air_df["age_hours"].between(0, 24)).sum()
            )

            stale_count = int(
                (air_df["age_hours"] > 24).sum()
            )

            future_count = int(
                (air_df["age_hours"] < 0).sum()
            )

            st.subheader("Air Observation Freshness")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("Total Records", len(air_df))
            col2.metric("Within 24 Hours", recent_count)
            col3.metric("Older Than 24 Hours", stale_count)
            col4.metric("Future Timestamps", future_count)

            freshness_df = pd.DataFrame({
                "Freshness Category": [
                    "Within 24 Hours",
                    "Older Than 24 Hours",
                    "Future Timestamps"
                ],
                "Records": [
                    recent_count,
                    stale_count,
                    future_count
                ]
            })

            fig = px.pie(
                freshness_df,
                names="Freshness Category",
                values="Records",
                title="Air Observation Freshness"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            # GROUNDWATER DATA QUALITY
            st.divider()

            st.subheader("Groundwater Parameter Availability")

            water_parameters = {
                "ph": "pH",
                "electrical_conductivity": "Electrical Conductivity",
                "total_dissolved_solids": "Total Dissolved Solids",
                "chloride": "Chloride",
                "sulphate": "Sulphate",
                "total_hardness": "Total Hardness",
                "calcium": "Calcium",
                "magnesium": "Magnesium",
                "sodium": "Sodium",
                "iron": "Iron",
                "arsenic": "Arsenic",
                "uranium": "Uranium"
            }

            availability_rows = []

            for column, label in water_parameters.items():

                if column in water_df.columns:

                    values = pd.to_numeric(
                        water_df[column],
                        errors="coerce"
                    )

                    available = int(values.count())
                    missing = int(values.isna().sum())

                    availability_rows.append({
                        "Parameter": label,
                        "Available Records": available,
                        "Missing Records": missing,
                        "Availability (%)": round(
                            available / len(water_df) * 100, 2
                        )
                    })

            availability_df = pd.DataFrame(
                availability_rows
            )

            st.dataframe(
                availability_df,
                use_container_width=True,
                hide_index=True
            )

            # STATISTICAL VALIDATION
            st.divider()

            st.subheader("Groundwater Statistical Validation")

            validation_rows = []

            for column, label in water_parameters.items():

                if column in water_df.columns:

                    values = pd.to_numeric(
                        water_df[column],
                        errors="coerce"
                    ).dropna()

                    negative_count = int(
                        (values < 0).sum()
                    )

                    if len(values) >= 10:

                        q1 = values.quantile(0.25)
                        q3 = values.quantile(0.75)
                        iqr = q3 - q1

                        lower = q1 - 1.5 * iqr
                        upper = q3 + 1.5 * iqr

                        outlier_count = int(
                            ((values < lower) |
                             (values > upper)).sum()
                        )

                    else:
                        lower = None
                        upper = None
                        outlier_count = 0

                    validation_rows.append({
                        "Parameter": label,
                        "Records Checked": len(values),
                        "Negative Values": negative_count,
                        "IQR Statistical Outliers": outlier_count,
                        "Lower IQR Boundary": lower,
                        "Upper IQR Boundary": upper
                    })

            validation_df = pd.DataFrame(
                validation_rows
            )

            st.dataframe(
                validation_df.round(2),
                use_container_width=True,
                hide_index=True
            )

            magnesium_negative = (
                validation_df.loc[
                    validation_df["Parameter"] == "Magnesium",
                    "Negative Values"
                ].sum()
            )

            st.metric(
                "Negative Magnesium Values",
                int(magnesium_negative)
            )

            # DATASET COVERAGE
            st.divider()

            st.subheader("Dataset Coverage")

            water_df["observation_date"] = pd.to_datetime(
                water_df["observation_date"],
                errors="coerce"
            )

            coverage_df = pd.DataFrame([
                {
                    "Dataset": "Air Quality",
                    "Total Records": len(air_df),
                    "Stations": air_df["station_name"].nunique(),
                    "First Observation": str(
                        air_df["observed_at"].min()
                    ),
                    "Latest Observation": str(
                        air_df["observed_at"].max()
                    ),
                    "Source": "OpenAQ"
                },
                {
                    "Dataset": "Groundwater Quality",
                    "Total Records": len(water_df),
                    "Stations": water_df["station"].astype(str).str.strip().str.casefold().nunique(),
                    "First Observation": str(
                        water_df["observation_date"].min()
                    ),
                    "Latest Observation": str(
                        water_df["observation_date"].max()
                    ),
                    "Source": "CGWB / NWDP"
                }
            ])

            st.dataframe(
                coverage_df,
                use_container_width=True,
                hide_index=True
            )

            # EXPLANATORY NOTES
            st.info(
                "Air and groundwater observations have different "
                "sampling frequencies and observation periods. "
                "Their records are analyzed separately."
            )

            st.warning(
                "Groundwater records are historical. The latest "
                "available observation in this dataset is "
                "30 May 2024. Air freshness indicates the age of "
                "source observations, not guaranteed live monitoring."
            )

            st.caption(
                "IQR outliers are statistical flags, not confirmed "
                "measurement errors. Missing values are not treated "
                "as zero. Negative concentration values are not "
                "physically valid."
            )

            # DOWNLOAD OPTIONS
            st.subheader("Download Quality Reports")

            st.download_button(
                "⬇️ Download Dataset Coverage",
                data=coverage_df.to_csv(
                    index=False
                ).encode("utf-8"),
                file_name="greenpulse_dataset_coverage.csv",
                mime="text/csv"
            )

            st.download_button(
                "⬇️ Download Parameter Availability",
                data=availability_df.to_csv(
                    index=False
                ).encode("utf-8"),
                file_name="greenpulse_parameter_availability.csv",
                mime="text/csv"
            )

            st.download_button(
                "⬇️ Download Validation Results",
                data=validation_df.to_csv(
                    index=False
                ).encode("utf-8"),
                file_name="greenpulse_validation_results.csv",
                mime="text/csv"
            )

        else:
            st.warning(
                "Unable to generate the quality report. "
                "Check database records."
            )


st.sidebar.divider()
st.sidebar.caption("GreenPulse")