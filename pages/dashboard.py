
import streamlit as st
import pandas as pd
import plotly.express as px

st.title("📊 BizInsight AI")
st.subheader("AI-Powered Business Intelligence Platform")

# Load dataset
if "business_df" not in st.session_state:
    st.session_state.business_df = pd.read_csv(
        "data/sales_data.csv"
    )

df = st.session_state.business_df.copy()

# Prepare data
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

for col in ["Sales", "Profit", "Quantity"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(subset=["Date", "Sales", "Profit", "Quantity"])

if df.empty:
    st.error("No valid business records found.")
    st.stop()

# Business overview
st.header("📈 Business Overview")

revenue = df["Sales"].sum()
customers = df["Customer_ID"].nunique()
orders = df["Order_ID"].nunique()
profit = df["Profit"].sum()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Revenue", f"₹{revenue:,.0f}")
col2.metric("Total Customers", customers)
col3.metric("Total Orders", orders)
col4.metric("Total Profit", f"₹{profit:,.0f}")

# Dataset
st.divider()
st.header("📋 Sales Dataset")
st.dataframe(df, width="stretch")

# Product-wise sales
st.divider()
st.header("📊 Product-wise Sales")

product_sales = df.groupby(
    "Product", as_index=False
)["Sales"].sum()

fig = px.bar(
    product_sales,
    x="Product",
    y="Sales",
    title="Product Revenue Analysis",
    text_auto=True
)

st.plotly_chart(fig, width="stretch")

# Category-wise sales
st.header("🏷️ Category-wise Sales")

category_sales = df.groupby(
    "Category", as_index=False
)["Sales"].sum()

fig2 = px.pie(
    category_sales,
    names="Category",
    values="Sales",
    title="Sales Distribution by Category"
)

st.plotly_chart(fig2, width="stretch")

st.success("Dashboard loaded successfully!")
