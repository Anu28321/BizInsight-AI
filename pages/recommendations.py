
import streamlit as st
import pandas as pd
import plotly.express as px

st.title("🧠 Business Recommendations & Decision Support")
st.write(
    "Generate data-driven business suggestions using sales and profit analysis."
)

# Load dataset
if "business_df" in st.session_state:
    df = st.session_state.business_df.copy()
else:
    df = pd.read_csv("data/sales_data.csv")

if df.empty:
    st.warning("No business data available.")
    st.stop()

required_columns = ["Product", "Category", "Sales", "Profit"]

if not all(column in df.columns for column in required_columns):
    st.error("Dataset must contain Product, Category, Sales and Profit columns.")
    st.stop()

# Calculate business metrics
total_sales = df["Sales"].sum()
total_profit = df["Profit"].sum()
total_orders = len(df)

product_summary = df.groupby("Product").agg(
    Total_Sales=("Sales", "sum"),
    Total_Profit=("Profit", "sum")
).reset_index()

category_summary = df.groupby("Category").agg(
    Total_Sales=("Sales", "sum"),
    Total_Profit=("Profit", "sum")
).reset_index()

top_product = product_summary.loc[
    product_summary["Total_Sales"].idxmax()
]

low_product = product_summary.loc[
    product_summary["Total_Sales"].idxmin()
]

top_category = category_summary.loc[
    category_summary["Total_Sales"].idxmax()
]

# Business overview
st.subheader("1. Business Performance")

col1, col2, col3 = st.columns(3)

col1.metric("Total Revenue", f"Rs. {total_sales:,.0f}")
col2.metric("Total Profit", f"Rs. {total_profit:,.0f}")
col3.metric("Total Orders", total_orders)

# Product analysis
st.subheader("2. Product Performance")

st.dataframe(product_summary, use_container_width=True)

fig = px.bar(
    product_summary,
    x="Product",
    y="Total_Sales",
    title="Product Revenue Comparison",
    text_auto=True
)

st.plotly_chart(fig, use_container_width=True)

# Category analysis
st.subheader("3. Category Performance")

st.dataframe(category_summary, use_container_width=True)

# Generate recommendations
st.subheader("4. Automated Business Recommendations")

recommendations = []

recommendations.append(
    f"Top-selling product: {top_product['Product']}. "
    "Consider monitoring its stock and maintaining product availability."
)

recommendations.append(
    f"Highest-revenue category: {top_category['Category']}. "
    "Review its product performance and explore suitable growth opportunities."
)

recommendations.append(
    f"Lowest-revenue product: {low_product['Product']}. "
    "Review its pricing, customer demand and marketing performance."
)

if total_sales > 0:
    profit_margin = (total_profit / total_sales) * 100
else:
    profit_margin = 0

recommendations.append(
    f"Overall profit margin is {profit_margin:.2f}%. "
    "Review product costs and expenses to understand profitability."
)

if total_profit < 0:
    recommendations.append(
        "Overall profit is negative. Review costs, pricing and operating expenses."
    )

for index, recommendation in enumerate(recommendations, start=1):
    st.info(f"**Recommendation {index}:** {recommendation}")

# Decision support table
st.subheader("5. Business Decision Support")

decision_data = pd.DataFrame({
    "Business Area": [
        "Product Performance",
        "Category Performance",
        "Profitability",
        "Inventory Planning"
    ],
    "Suggested Action": [
        f"Review performance of {top_product['Product']}",
        f"Study opportunities in {top_category['Category']}",
        "Monitor profit margins and product costs",
        "Use sales trends to plan stock levels"
    ]
})

st.dataframe(decision_data, use_container_width=True)

# Download recommendations
report_text = "\n".join(
    f"{i}. {item}"
    for i, item in enumerate(recommendations, start=1)
)

st.download_button(
    "📥 Download Business Recommendations",
    data=report_text,
    file_name="business_recommendations.txt",
    mime="text/plain"
)

st.success("Business recommendations generated successfully!")

st.caption(
    "These are automated suggestions based on the available dataset, "
    "not guaranteed business outcomes."
)
