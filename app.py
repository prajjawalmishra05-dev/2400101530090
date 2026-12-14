
import streamlit as st
import pandas as pd
import tempfile
import os

from analyzer import analyze_data, recommend_charts
from charts import create_chart
from exports import export_powerbi_json, create_pdf_report


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="DashGenius AI",
    page_icon="📊",
    layout="wide"
)

st.title("📊 DashGenius AI")
st.caption("Transform raw data into intelligent dashboards.")


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.header("Dashboard Settings")

uploaded_file = st.sidebar.file_uploader(
    "Upload CSV or Excel file",
    type=["csv", "xlsx", "xls"]
)


# --------------------------------------------------
# INITIAL STATE
# --------------------------------------------------

if "pdf_data" not in st.session_state:
    st.session_state.pdf_data = None


# --------------------------------------------------
# FILE UPLOAD
# --------------------------------------------------

if uploaded_file is None:

    st.info("Upload a CSV or Excel dataset to get started.")

    st.markdown("""
    ### What DashGenius AI can do

    - Upload CSV and Excel files
    - Automatically analyze datasets
    - Detect missing values and duplicates
    - Recommend suitable charts
    - Generate interactive dashboards
    - Export data as JSON and CSV
    - Generate PDF reports
    """)

    st.stop()


# --------------------------------------------------
# READ DATASET
# --------------------------------------------------

df = None

try:

    file_name = uploaded_file.name.lower()

    if file_name.endswith(".csv"):

        df = pd.read_csv(uploaded_file)

    elif file_name.endswith((".xlsx", ".xls")):

        df = pd.read_excel(uploaded_file)

    else:

        st.error("Unsupported file format.")
        st.stop()

except Exception as e:

    st.error(f"Unable to read uploaded file: {e}")
    st.stop()


# --------------------------------------------------
# DATA VALIDATION
# --------------------------------------------------

if df is None or df.empty:

    st.error("Your uploaded dataset is empty.")
    st.stop()

if df.shape[1] == 0:

    st.error("No columns were found in the dataset.")
    st.stop()

if not df.columns.is_unique:

    st.warning(
        "Duplicate column names detected. "
        "Please rename duplicate columns before analysis."
    )
    st.stop()

st.success("Dataset uploaded successfully!")


# --------------------------------------------------
# DATA ANALYSIS
# --------------------------------------------------

try:

    analysis = analyze_data(df)

    if not isinstance(analysis, dict):
        raise ValueError("analyze_data() must return a dictionary.")

except Exception as e:

    st.error(f"Dataset analysis failed: {e}")
    st.stop()


# --------------------------------------------------
# KPI CARDS
# --------------------------------------------------

st.subheader("📊 Dataset Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Total Records",
    analysis.get("rows", len(df))
)

c2.metric(
    "Total Columns",
    analysis.get("columns", len(df.columns))
)

c3.metric(
    "Missing Values",
    analysis.get("missing", int(df.isna().sum().sum()))
)

c4.metric(
    "Duplicates",
    analysis.get("duplicates", int(df.duplicated().sum()))
)


# --------------------------------------------------
# DATA PREVIEW
# --------------------------------------------------

st.subheader("Dataset Preview")

st.dataframe(
    df.head(100),
    use_container_width=True
)


# --------------------------------------------------
# AUTOMATIC DATA ANALYSIS
# --------------------------------------------------

st.subheader("Automatic Data Analysis")

tab1, tab2, tab3 = st.tabs([
    "Column Information",
    "Missing Values",
    "Statistics"
])


with tab1:

    column_types = analysis.get("column_types", {})

    types_df = pd.DataFrame(
        list(column_types.items()),
        columns=["Column", "Data Type"]
    )

    st.dataframe(
        types_df,
        use_container_width=True
    )


with tab2:

    missing_values = analysis.get("missing_by_column", {})

    missing_df = pd.DataFrame(
        list(missing_values.items()),
        columns=["Column", "Missing Values"]
    )

    st.dataframe(
        missing_df,
        use_container_width=True
    )


with tab3:

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    if numeric_columns:

        numeric_summary = analysis.get("numeric_summary")

        if numeric_summary is not None:

            st.dataframe(
                numeric_summary,
                use_container_width=True
            )

        else:

            st.info("Numeric statistics are unavailable.")

    else:

        st.info("No numeric columns found.")


# --------------------------------------------------
# CHART RECOMMENDATIONS
# --------------------------------------------------

st.subheader("🤖 Smart Chart Recommendations")

try:

    recommendations = recommend_charts(df)

    if not isinstance(recommendations, list):
        recommendations = []

except Exception as e:

    st.error(f"Chart recommendation failed: {e}")
    recommendations = []


for i, rec in enumerate(recommendations, start=1):

    if isinstance(rec, dict):

        chart_type = rec.get("type", "Unknown Chart")
        reason = rec.get("reason", "No explanation available.")

        st.write(
            f"**{i}. {chart_type}** — {reason}"
        )


# --------------------------------------------------
# DASHBOARD FILTERS
# --------------------------------------------------

st.sidebar.subheader("Dashboard Filters")

filter_column = st.sidebar.selectbox(
    "Filter by column",
    ["None"] + df.columns.tolist()
)

filtered_df = df.copy()

if filter_column != "None":

    try:

        unique_values = filtered_df[filter_column].dropna().unique()

        if len(unique_values) <= 100:

            selected_values = st.sidebar.multiselect(
                "Select values",
                unique_values.tolist(),
                default=unique_values.tolist(),
                key="dashboard_filter"
            )

            filtered_df = filtered_df[
                filtered_df[filter_column].isin(selected_values)
            ]

        else:

            st.sidebar.warning(
                "Too many unique values for this filter."
            )

    except Exception as e:

        st.sidebar.error(f"Filter error: {e}")


# --------------------------------------------------
# INTERACTIVE DASHBOARD
# --------------------------------------------------

st.subheader("📈 Interactive Dashboard")

if not recommendations:

    st.warning(
        "No chart recommendations are available "
        "for this dataset."
    )

else:

    valid_recommendations = [
        rec for rec in recommendations
        if isinstance(rec, dict)
        and rec.get("type")
        and rec.get("x") in df.columns
    ]

    if not valid_recommendations:

        st.warning(
            "No valid chart recommendations were found."
        )

    else:

        chart_names = [
            rec["type"] for rec in valid_recommendations
        ]

        selected_chart = st.selectbox(
            "Choose a recommended chart",
            chart_names
        )

        selected_rec = next(
            rec for rec in valid_recommendations
            if rec["type"] == selected_chart
        )

        # X-axis

        x_columns = df.columns.tolist()

        recommended_x = selected_rec.get("x")

        x_index = (
            x_columns.index(recommended_x)
            if recommended_x in x_columns
            else 0
        )

        x = st.selectbox(
            "Select X-axis",
            x_columns,
            index=x_index
        )

        # Y-axis

        numeric_columns = df.select_dtypes(
            include="number"
        ).columns.tolist()

        y = None

        charts_requiring_y = [
            "Bar Chart",
            "Line Chart",
            "Scatter Plot"
        ]

        if selected_chart in charts_requiring_y:

            if not numeric_columns:

                st.warning(
                    "This chart requires numeric columns. "
                    "Choose a different chart or upload numeric data."
                )

            else:

                recommended_y = selected_rec.get("y")

                y_index = (
                    numeric_columns.index(recommended_y)
                    if recommended_y in numeric_columns
                    else 0
                )

                y = st.selectbox(
                    "Select Y-axis",
                    numeric_columns,
                    index=y_index
                )

        if (
            selected_chart not in charts_requiring_y
            or y is not None
        ):

            try:

                chart = create_chart(
                    filtered_df,
                    selected_chart,
                    x,
                    y
                )

                if chart is not None:

                    st.plotly_chart(
                        chart,
                        use_container_width=True
                    )

                else:

                    st.info(
                        "Unable to generate a chart "
                        "for the selected configuration."
                    )

            except Exception as e:

                st.error(f"Chart generation failed: {e}")


# --------------------------------------------------
# CSV EXPORT
# --------------------------------------------------

st.subheader("📥 Export Dashboard Data")

try:

    csv_data = filtered_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="Download Cleaned CSV",
        data=csv_data,
        file_name="dashgenius_data.csv",
        mime="text/csv"
    )

except Exception as e:

    st.error(f"CSV export failed: {e}")


# --------------------------------------------------
# POWER BI JSON EXPORT
# --------------------------------------------------

try:

    json_data = export_powerbi_json(filtered_df)

    if json_data is not None:

        st.download_button(
            label="Download Power BI JSON",
            data=json_data,
            file_name="powerbi_data.json",
            mime="application/json"
        )

    else:

        st.warning("JSON export returned no data.")

except Exception as e:

    st.error(f"JSON export failed: {e}")


# --------------------------------------------------
# PDF REPORT GENERATION
# --------------------------------------------------

st.subheader("📄 PDF Report")

if st.button("Generate PDF Report"):

    try:

        with tempfile.NamedTemporaryFile(
            suffix=".pdf",
            delete=False
        ) as temp_file:

            pdf_path = temp_file.name

        try:

            create_pdf_report(
                filtered_df,
                pdf_path
            )

            with open(pdf_path, "rb") as pdf_file:

                st.session_state.pdf_data = pdf_file.read()

        finally:

            if os.path.exists(pdf_path):
                os.remove(pdf_path)

        st.success("PDF report generated successfully!")

    except Exception as e:

        st.session_state.pdf_data = None

        st.error(f"PDF generation failed: {e}")


if st.session_state.pdf_data is not None:

    st.download_button(
        label="Download PDF Report",
        data=st.session_state.pdf_data,
        file_name="dashgenius_report.pdf",
        mime="application/pdf",
        key="download_pdf"
    )


# --------------------------------------------------
# COMPLETION
# --------------------------------------------------

st.success("Your DashGenius AI dashboard is ready!")
