
import streamlit as st
import pandas as pd
import plotly.express as px

from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

st.title("🚨 Anomaly Detection & Fraud Monitoring")
st.write(
    "Identify unusual business transactions using the Isolation Forest algorithm."
)

# Load dataset
if "business_df" in st.session_state:
    df = st.session_state.business_df.copy()
else:
    df = pd.read_csv("data/sales_data.csv")

if df.empty:
    st.warning("No data available.")
    st.stop()

# Select numeric columns
numeric_columns = df.select_dtypes(include="number").columns.tolist()

if not numeric_columns:
    st.error("No numeric columns found in the dataset.")
    st.stop()

st.subheader("1. Dataset Overview")

col1, col2 = st.columns(2)
col1.metric("Total Records", len(df))
col2.metric("Numeric Features", len(numeric_columns))

st.dataframe(df.head(10), use_container_width=True)

if len(df) < 5:
    st.warning("At least 5 records are recommended for anomaly detection.")
    st.stop()

st.divider()

# Feature selection
st.subheader("2. Select Analysis Features")

selected_features = st.multiselect(
    "Choose numeric columns",
    options=numeric_columns,
    default=numeric_columns[:min(3, len(numeric_columns))]
)

if len(selected_features) < 1:
    st.info("Select at least one numeric column.")
    st.stop()

contamination = st.slider(
    "Expected proportion of unusual records",
    min_value=0.01,
    max_value=0.20,
    value=0.05,
    step=0.01
)

st.caption(
    "This setting controls the expected anomaly proportion. "
    "It does not represent a confirmed fraud rate."
)

# Run detection
if st.button("🔍 Detect Anomalies"):

    analysis_df = df[selected_features].copy()

    # Handle missing and infinite values
    analysis_df = analysis_df.replace(
        [float("inf"), float("-inf")],
        float("nan")
    )

    analysis_df = analysis_df.fillna(
        analysis_df.median()
    )

    scaler = StandardScaler()
    scaled_data = scaler.fit_transform(analysis_df)

    model = IsolationForest(
        contamination=contamination,
        random_state=42
    )

    predictions = model.fit_predict(scaled_data)

    results = df.copy()

    results["Anomaly_Status"] = [
        "Normal" if value == 1 else "Unusual"
        for value in predictions
    ]

    results["Anomaly_Score"] = model.decision_function(
        scaled_data
    )

    st.session_state.anomaly_results = results

    st.success("Anomaly detection completed!")

# Display results
if "anomaly_results" in st.session_state:

    results = st.session_state.anomaly_results.copy()

    st.subheader("3. Detection Results")

    normal_count = int(
        (results["Anomaly_Status"] == "Normal").sum()
    )

    unusual_count = int(
        (results["Anomaly_Status"] == "Unusual").sum()
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Records", len(results))
    col2.metric("Normal Records", normal_count)
    col3.metric("Unusual Records", unusual_count)

    st.dataframe(
        results.sort_values("Anomaly_Score"),
        use_container_width=True
    )

    st.subheader("4. Anomaly Distribution")

    distribution = results["Anomaly_Status"].value_counts().reset_index()
    distribution.columns = ["Status", "Count"]

    fig = px.pie(
        distribution,
        names="Status",
        values="Count",
        title="Normal vs Unusual Records",
        hole=0.4
    )

    st.plotly_chart(fig, use_container_width=True)

    # Detailed unusual records
    st.subheader("5. Unusual Transactions")

    unusual_records = results[
        results["Anomaly_Status"] == "Unusual"
    ]

    if unusual_records.empty:
        st.success("No unusual records detected.")
    else:
        st.warning(
            f"{len(unusual_records)} unusual record(s) require review."
        )
        st.dataframe(
            unusual_records,
            use_container_width=True
        )

    # Download results
    csv_data = results.to_csv(index=False).encode("utf-8")

    st.download_button(
        "📥 Download Detection Results",
        data=csv_data,
        file_name="anomaly_detection_results.csv",
        mime="text/csv"
    )

    st.info(
        "An unusual record is only a signal for further investigation. "
        "It is not proof of fraud or wrongdoing."
    )
