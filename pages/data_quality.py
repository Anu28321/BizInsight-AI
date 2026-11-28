
import streamlit as st
import pandas as pd

st.title("🔍 Data Validation & Quality Monitor")
st.write("Check the accuracy, completeness and consistency of your business data.")

# Load dataset
if "business_df" in st.session_state:
    df = st.session_state.business_df.copy()
else:
    df = pd.read_csv("data/sales_data.csv")

if df.empty:
    st.warning("No data available.")
    st.stop()

st.subheader("1. Dataset Overview")

col1, col2, col3 = st.columns(3)
col1.metric("Total Rows", len(df))
col2.metric("Total Columns", len(df.columns))
col3.metric("Duplicate Rows", int(df.duplicated().sum()))

# Missing values
st.subheader("2. Missing Value Analysis")

missing = df.isnull().sum()

missing_report = pd.DataFrame({
    "Column": df.columns,
    "Missing Values": missing.values,
    "Missing Percentage": (
        missing.values / len(df) * 100
    ).round(2)
})

st.dataframe(missing_report, use_container_width=True)

# Duplicate analysis
st.subheader("3. Duplicate Record Analysis")

duplicates = df[df.duplicated(keep=False)]

if duplicates.empty:
    st.success("No duplicate records found.")
else:
    st.warning(f"{df.duplicated().sum()} duplicate rows found.")
    st.dataframe(duplicates, use_container_width=True)

# Data type validation
st.subheader("4. Data Type Analysis")

dtype_report = pd.DataFrame({
    "Column": df.columns,
    "Data Type": df.dtypes.astype(str).values
})

st.dataframe(dtype_report, use_container_width=True)

# Numeric validation
st.subheader("5. Numeric Value Validation")

numeric_columns = df.select_dtypes(include="number").columns.tolist()

if numeric_columns:
    for column in numeric_columns:
        invalid_count = int((df[column] < 0).sum())

        if invalid_count > 0:
            st.warning(
                f"{column}: {invalid_count} negative value(s) found."
            )
        else:
            st.success(f"{column}: No negative values found.")

# Business-specific checks
st.subheader("6. Business Data Validation")

business_checks = {
    "Sales": "Sales should not be negative.",
    "Profit": "Profit should not be negative.",
    "Quantity": "Quantity should be greater than zero."
}

for column, message in business_checks.items():
    if column in df.columns:
        if column == "Quantity":
            invalid = int((df[column] <= 0).sum())
        else:
            invalid = int((df[column] < 0).sum())

        if invalid:
            st.warning(f"{column}: {invalid} invalid value(s). {message}")
        else:
            st.success(f"{column}: Values passed this check.")

# Overall quality score
st.subheader("7. Overall Data Quality Score")

total_cells = df.shape[0] * df.shape[1]

missing_cells = int(df.isnull().sum().sum())
duplicate_rows = int(df.duplicated().sum())

missing_score = (
    100 * (total_cells - missing_cells) / total_cells
    if total_cells else 100
)

duplicate_score = (
    100 * (len(df) - duplicate_rows) / len(df)
    if len(df) else 100
)

quality_score = round((missing_score + duplicate_score) / 2, 2)

st.metric("Data Quality Score", f"{quality_score}%")
st.progress(quality_score / 100)

if quality_score >= 90:
    st.success("Excellent data quality!")
elif quality_score >= 70:
    st.info("Good data quality, but some improvements are needed.")
else:
    st.warning("Data quality needs attention.")

# Download report
report_csv = missing_report.to_csv(index=False).encode("utf-8")

st.download_button(
    "📥 Download Quality Report",
    data=report_csv,
    file_name="data_quality_report.csv",
    mime="text/csv"
)
