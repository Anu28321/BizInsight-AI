
import streamlit as st
import pandas as pd
import plotly.express as px

st.title("📈 Sales Analytics")
st.subheader("Detailed Business Performance Analysis")

# Load business data
if "business_df" not in st.session_state:
    st.session_state.business_df = pd.read_csv(
        "data/sales_data.csv"
    )

df = st.session_state.business_df.copy()

# Prepare data
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
df["Sales"] = pd.to_numeric(df["Sales"], errors="coerce")
df["Profit"] = pd.to_numeric(df["Profit"], errors="coerce")

df = df.dropna(subset=["Date", "Sales", "Profit"])

if df.empty:
    st.warning("No valid sales data available.")
    st.stop()

# Monthly analysis
st.header("📅 Monthly Business Performance")

df["Month"] = df["Date"].dt.to_period("M").astype(str)

monthly_sales = df.groupby("Month", as_index=False).agg(
    Revenue=("Sales", "sum"),
    Profit=("Profit", "sum")
)

col1, col2 = st.columns(2)

with col1:
    st.subheader("Monthly Revenue")
    fig1 = px.line(
        monthly_sales,
        x="Month",
        y="Revenue",
        markers=True,
        title="Monthly Revenue Trend"
    )
    st.plotly_chart(fig1, width="stretch")

with col2:
    st.subheader("Monthly Profit")
    fig2 = px.bar(
        monthly_sales,
        x="Month",
        y="Profit",
        title="Monthly Profit Analysis"
    )
    st.plotly_chart(fig2, width="stretch")

# Product performance
st.divider()
st.header("📦 Product Performance")

product_sales = df.groupby(
    "Product", as_index=False
).agg(
    Revenue=("Sales", "sum"),
    Profit=("Profit", "sum")
)

fig3 = px.bar(
    product_sales,
    x="Product",
    y="Revenue",
    color="Product",
    title="Product-wise Revenue"
)
st.plotly_chart(fig3, width="stretch")

st.dataframe(product_sales, width="stretch")

# Category performance
st.divider()
st.header("🏷️ Category Performance")

category_sales = df.groupby(
    "Category", as_index=False
).agg(
    Revenue=("Sales", "sum"),
    Profit=("Profit", "sum")
)

fig4 = px.pie(
    category_sales,
    names="Category",
    values="Revenue",
    title="Revenue Distribution by Category"
)
st.plotly_chart(fig4, width="stretch")

st.dataframe(category_sales, width="stretch")

# Best performers
best_product = product_sales.loc[
    product_sales["Revenue"].idxmax(), "Product"
]

best_category = category_sales.loc[
    category_sales["Revenue"].idxmax(), "Category"
]

st.success(f"Top-selling product: {best_product}")
st.success(f"Top-performing category: {best_category}")
