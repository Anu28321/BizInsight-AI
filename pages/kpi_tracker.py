
import streamlit as st
import pandas as pd

st.title("🎯 Business KPI Targets & Performance")
st.write("Track actual business performance against your targets.")

# Load business data
if "business_df" in st.session_state:
    df = st.session_state.business_df.copy()
else:
    df = pd.read_csv("data/sales_data.csv")

# Validate columns
required = ["Sales", "Profit"]

if not all(col in df.columns for col in required):
    st.error("Dataset must contain Sales and Profit columns.")
    st.stop()

df["Sales"] = pd.to_numeric(df["Sales"], errors="coerce").fillna(0)
df["Profit"] = pd.to_numeric(df["Profit"], errors="coerce").fillna(0)

actual_sales = df["Sales"].sum()
actual_profit = df["Profit"].sum()

st.subheader("Set Business Targets")

col1, col2 = st.columns(2)

with col1:
    sales_target = st.number_input(
        "Sales Target (Rs.)",
        min_value=1,
        value=400000
    )

with col2:
    profit_target = st.number_input(
        "Profit Target (Rs.)",
        min_value=1,
        value=80000
    )

st.divider()

st.subheader("Performance Overview")

col1, col2 = st.columns(2)

with col1:
    st.metric(
        "Actual Sales",
        f"Rs. {actual_sales:,.0f}",
        f"{actual_sales - sales_target:,.0f} vs target"
    )

    sales_progress = min(actual_sales / sales_target, 1.0)
    st.write("Sales Target Achievement")
    st.progress(sales_progress)
    st.write(f"{actual_sales / sales_target * 100:.1f}% achieved")

with col2:
    st.metric(
        "Actual Profit",
        f"Rs. {actual_profit:,.0f}",
        f"{actual_profit - profit_target:,.0f} vs target"
    )

    profit_progress = min(actual_profit / profit_target, 1.0)
    st.write("Profit Target Achievement")
    st.progress(profit_progress)
    st.write(f"{actual_profit / profit_target * 100:.1f}% achieved")

st.divider()

st.subheader("Business Performance Status")

if actual_sales >= sales_target and actual_profit >= profit_target:
    st.success("Excellent! Both sales and profit targets achieved.")
elif actual_sales >= sales_target or actual_profit >= profit_target:
    st.warning("One business target has been achieved. Improve the other.")
else:
    st.info("Targets are not yet achieved. Review business performance.")

st.subheader("KPI Summary")

summary = pd.DataFrame({
    "KPI": ["Sales", "Profit"],
    "Target": [sales_target, profit_target],
    "Actual": [actual_sales, actual_profit],
    "Achievement (%)": [
        actual_sales / sales_target * 100,
        actual_profit / profit_target * 100
    ]
})

st.dataframe(summary, use_container_width=True)

st.download_button(
    "Download KPI Report",
    summary.to_csv(index=False),
    file_name="bizinsight_kpi_report.csv",
    mime="text/csv"
)
