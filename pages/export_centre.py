
import streamlit as st
import pandas as pd
from io import BytesIO

st.title("📥 Business Data Export Centre")
st.write("Download your business data and reports.")

# Load dataset
if "business_df" not in st.session_state:
    st.session_state.business_df = pd.read_csv("data/sales_data.csv")

df = st.session_state.business_df.copy()

if df.empty:
    st.warning("No business data available to export.")
    st.stop()

# Dataset preview
st.header("📊 Export Overview")

col1, col2, col3 = st.columns(3)
col1.metric("Total Records", len(df))
col2.metric("Total Revenue", f"₹{df['Sales'].sum():,.0f}")
col3.metric("Total Profit", f"₹{df['Profit'].sum():,.0f}")

st.divider()

# CSV Export
st.header("📄 CSV Export")

st.write("Download your complete sales dataset.")

csv_data = df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇ Download Sales Data CSV",
    data=csv_data,
    file_name="BizInsight_Sales_Data.csv",
    mime="text/csv"
)

st.divider()

# Excel Export
st.header("📗 Excel Business Report")

excel_buffer = BytesIO()

product_summary = (
    df.groupby("Product")[["Sales", "Profit"]]
    .sum()
    .reset_index()
)

category_summary = (
    df.groupby("Category")[["Sales", "Profit"]]
    .sum()
    .reset_index()
)

with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
    df.to_excel(
        writer,
        sheet_name="Sales Data",
        index=False
    )

    product_summary.to_excel(
        writer,
        sheet_name="Product Summary",
        index=False
    )

    category_summary.to_excel(
        writer,
        sheet_name="Category Summary",
        index=False
    )

st.download_button(
    label="⬇ Download Business Excel Report",
    data=excel_buffer.getvalue(),
    file_name="BizInsight_Business_Report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)

st.success("Your business reports are ready for download!")

st.divider()

# Summary preview
st.header("📈 Product Performance")
st.dataframe(product_summary, width="stretch")

st.header("🏷️ Category Performance")
st.dataframe(category_summary, width="stretch")
