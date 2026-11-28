
import streamlit as st
import pandas as pd
import plotly.express as px

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

st.title("👥 Customer Analytics & Segmentation")
st.write("Analyze customer behaviour and identify customer groups using machine learning.")

# Load dataset
if "business_df" in st.session_state:
    df = st.session_state.business_df.copy()
else:
    df = pd.read_csv("data/sales_data.csv")

if df.empty:
    st.warning("No customer data available.")
    st.stop()

required_columns = ["Customer_ID", "Sales", "Quantity"]

if not all(column in df.columns for column in required_columns):
    st.error("Dataset must contain Customer_ID, Sales and Quantity columns.")
    st.stop()

# Customer-level analysis
customer_data = df.groupby("Customer_ID").agg(
    Total_Spending=("Sales", "sum"),
    Total_Quantity=("Quantity", "sum"),
    Total_Orders=("Customer_ID", "count")
).reset_index()

st.subheader("1. Customer Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Total Customers", len(customer_data))
col2.metric(
    "Average Spending",
    f"Rs. {customer_data['Total_Spending'].mean():,.2f}"
)
col3.metric(
    "Average Orders",
    f"{customer_data['Total_Orders'].mean():.1f}"
)

st.subheader("2. Customer Purchase Details")

st.dataframe(
    customer_data.sort_values("Total_Spending", ascending=False),
    use_container_width=True
)

# Spending chart
st.subheader("3. Customer Spending Analysis")

spending_chart = px.bar(
    customer_data,
    x="Customer_ID",
    y="Total_Spending",
    title="Total Spending by Customer",
    text_auto=True
)

st.plotly_chart(spending_chart, use_container_width=True)

# Customer segmentation
st.subheader("4. Machine Learning - Customer Segmentation")

features = customer_data[
    ["Total_Spending", "Total_Quantity", "Total_Orders"]
]

if len(customer_data) < 2:
    st.info("At least two customers are required for segmentation.")
    st.stop()

max_clusters = min(4, len(customer_data))

clusters = st.slider(
    "Select Number of Customer Groups",
    min_value=2,
    max_value=max_clusters,
    value=min(3, max_clusters)
)

if st.button("Run Customer Segmentation"):

    scaler = StandardScaler()
    scaled_features = scaler.fit_transform(features)

    model = KMeans(
        n_clusters=clusters,
        random_state=42,
        n_init=10
    )

    customer_data["Customer_Segment"] = model.fit_predict(
        scaled_features
    )

    customer_data["Customer_Segment"] = (
        customer_data["Customer_Segment"].astype(str)
    )

    st.session_state.customer_segments = customer_data

    st.success("Customer segmentation completed!")

if "customer_segments" in st.session_state:

    segmented_data = st.session_state.customer_segments.copy()

    st.subheader("5. Customer Segment Results")

    st.dataframe(segmented_data, use_container_width=True)

    segment_summary = segmented_data.groupby(
        "Customer_Segment"
    ).agg(
        Customers=("Customer_ID", "count"),
        Average_Spending=("Total_Spending", "mean"),
        Total_Revenue=("Total_Spending", "sum")
    ).reset_index()

    st.subheader("6. Segment Summary")

    st.dataframe(segment_summary, use_container_width=True)

    segment_chart = px.scatter(
        segmented_data,
        x="Total_Orders",
        y="Total_Spending",
        color="Customer_Segment",
        size="Total_Quantity",
        hover_name="Customer_ID",
        title="Customer Segmentation Analysis"
    )

    st.plotly_chart(segment_chart, use_container_width=True)

    csv_data = segmented_data.to_csv(index=False).encode("utf-8")

    st.download_button(
        "📥 Download Customer Segments",
        data=csv_data,
        file_name="customer_segments.csv",
        mime="text/csv"
    )

st.success("Customer analytics page is ready!")
