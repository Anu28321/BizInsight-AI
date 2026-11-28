
import streamlit as st
import pandas as pd
import plotly.express as px

st.title("📊 Interactive Data Visualization")
st.write("Explore your business data using interactive charts.")

# Load uploaded dataset or sample dataset
if "business_df" in st.session_state:
    df = st.session_state.business_df.copy()
else:
    df = pd.read_csv("data/sales_data.csv")

if df.empty:
    st.warning("No data available.")
    st.stop()

st.subheader("Dataset Overview")
st.dataframe(df.head(10), use_container_width=True)

# Identify column types
numeric_columns = df.select_dtypes(include="number").columns.tolist()
all_columns = df.columns.tolist()
categorical_columns = [
    column for column in all_columns
    if column not in numeric_columns
]

st.divider()
st.subheader("1. Create Your Own Chart")

chart_type = st.selectbox(
    "Select Chart Type",
    ["Bar Chart", "Line Chart", "Pie Chart", "Scatter Plot", "Histogram"]
)

if chart_type == "Histogram":
    selected_column = st.selectbox(
        "Select Numeric Column",
        numeric_columns
    )

    fig = px.histogram(
        df,
        x=selected_column,
        title=f"Distribution of {selected_column}"
    )

elif chart_type == "Pie Chart":
    if not categorical_columns:
        st.warning("No categorical columns available.")
        st.stop()

    category = st.selectbox(
        "Select Category Column",
        categorical_columns
    )

    fig = px.pie(
        df,
        names=category,
        title=f"Distribution by {category}"
    )

else:
    if not numeric_columns:
        st.warning("No numeric columns available.")
        st.stop()

    x_column = st.selectbox(
        "Select X-Axis",
        all_columns
    )

    y_column = st.selectbox(
        "Select Y-Axis",
        numeric_columns
    )

    if chart_type == "Bar Chart":
        fig = px.bar(
            df,
            x=x_column,
            y=y_column,
            title=f"{y_column} by {x_column}"
        )

    elif chart_type == "Line Chart":
        fig = px.line(
            df,
            x=x_column,
            y=y_column,
            title=f"{y_column} Trend"
        )

    else:
        fig = px.scatter(
            df,
            x=x_column,
            y=y_column,
            title=f"{y_column} vs {x_column}"
        )

st.plotly_chart(fig, use_container_width=True)

st.divider()

# Automatic business charts
if "Product" in df.columns and "Sales" in df.columns:

    st.subheader("2. Product Sales Analysis")

    product_sales = (
        df.groupby("Product", as_index=False)["Sales"]
        .sum()
        .sort_values("Sales", ascending=False)
    )

    product_chart = px.bar(
        product_sales,
        x="Product",
        y="Sales",
        title="Total Sales by Product",
        text_auto=True
    )

    st.plotly_chart(product_chart, use_container_width=True)

if "Category" in df.columns and "Sales" in df.columns:

    st.subheader("3. Category Sales Distribution")

    category_sales = (
        df.groupby("Category", as_index=False)["Sales"]
        .sum()
    )

    category_chart = px.pie(
        category_sales,
        names="Category",
        values="Sales",
        title="Sales Distribution by Category",
        hole=0.4
    )

    st.plotly_chart(category_chart, use_container_width=True)

st.success("Interactive visualizations generated successfully!")
