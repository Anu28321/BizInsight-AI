
import streamlit as st
import pandas as pd

st.title("🧠 Smart Business Recommendations")
st.write("AI-assisted recommendations based on business performance.")

# Load dataset
if "business_df" in st.session_state:
    df = st.session_state.business_df.copy()
else:
    df = pd.read_csv("data/sales_data.csv")

required = ["Sales", "Profit", "Product", "Category"]

if not all(col in df.columns for col in required):
    st.error("Dataset must contain Sales, Profit, Product and Category.")
    st.stop()

df["Sales"] = pd.to_numeric(df["Sales"], errors="coerce").fillna(0)
df["Profit"] = pd.to_numeric(df["Profit"], errors="coerce").fillna(0)

total_sales = df["Sales"].sum()
total_profit = df["Profit"].sum()

product_summary = df.groupby("Product").agg(
    Sales=("Sales", "sum"),
    Profit=("Profit", "sum")
).sort_values("Sales", ascending=False)

category_summary = df.groupby("Category").agg(
    Sales=("Sales", "sum"),
    Profit=("Profit", "sum")
).sort_values("Sales", ascending=False)

st.subheader("Business Performance")

col1, col2 = st.columns(2)
col1.metric("Total Revenue", f"Rs. {total_sales:,.0f}")
col2.metric("Total Profit", f"Rs. {total_profit:,.0f}")

st.divider()

st.subheader("Recommended Business Actions")

recommendations = []

if total_sales > 0:
    profit_margin = (total_profit / total_sales) * 100

    if profit_margin < 10:
        recommendations.append(
            "Review operating costs and product pricing to improve profit margin."
        )
    else:
        recommendations.append(
            "Profit margin is above 10%. Continue monitoring costs and profitability."
        )

if not product_summary.empty:
    best_product = product_summary["Sales"].idxmax()
    worst_product = product_summary["Sales"].idxmin()

    recommendations.append(
        f"Top-selling product: {best_product}. "
        "Consider maintaining sufficient stock."
    )

    if best_product != worst_product:
        recommendations.append(
            f"Lowest-selling product: {worst_product}. "
            "Review customer demand and marketing strategy."
        )

if not category_summary.empty:
    best_category = category_summary["Sales"].idxmax()

    recommendations.append(
        f"Leading category: {best_category}. "
        "Explore opportunities to grow this category."
    )

for number, recommendation in enumerate(recommendations, start=1):
    st.info(f"{number}. {recommendation}")

st.divider()

st.subheader("Product Performance")
st.dataframe(product_summary, use_container_width=True)

st.subheader("Category Performance")
st.dataframe(category_summary, use_container_width=True)

report = "\n".join(
    f"{i}. {item}" for i, item in enumerate(recommendations, start=1)
)

st.download_button(
    "Download Recommendations",
    data=report,
    file_name="business_recommendations.txt",
    mime="text/plain"
)
