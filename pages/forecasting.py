
import streamlit as st
import pandas as pd
import plotly.express as px

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, IsolationForest
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

st.title("🤖 Forecasting & Machine Learning")
st.subheader("Predictive Business Analytics")

# Load dataset
if "business_df" not in st.session_state:
    st.session_state.business_df = pd.read_csv("data/sales_data.csv")

df = st.session_state.business_df.copy()

df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

for col in ["Sales", "Profit", "Quantity"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(subset=["Date", "Sales", "Profit", "Quantity"])

if df.empty:
    st.warning("No valid data available.")
    st.stop()

# Prepare daily sales
daily_sales = (
    df.groupby("Date")["Sales"]
    .sum()
    .reset_index()
    .sort_values("Date")
)

if len(daily_sales) < 5:
    st.warning("At least 5 different sales dates are required for forecasting.")
    st.stop()

daily_sales["Day_Number"] = range(len(daily_sales))
daily_sales["Day_Of_Week"] = daily_sales["Date"].dt.dayofweek

X = daily_sales[["Day_Number", "Day_Of_Week"]]
y = daily_sales["Sales"]

# 1. Linear Regression
st.header("📈 Linear Regression Forecast")

linear_model = LinearRegression()
linear_model.fit(daily_sales[["Day_Number"]], y)

future_dates = pd.date_range(
    start=daily_sales["Date"].max() + pd.Timedelta(days=1),
    periods=7
)

future_days = pd.DataFrame({
    "Day_Number": range(len(daily_sales), len(daily_sales) + 7)
})

linear_predictions = linear_model.predict(future_days).clip(min=0)

linear_result = pd.DataFrame({
    "Date": future_dates,
    "Predicted Sales": linear_predictions.round(2)
})

st.dataframe(linear_result, width="stretch")
st.line_chart(linear_result.set_index("Date"))

# 2. Random Forest Forecast
st.divider()
st.header("🌳 Random Forest Sales Forecast")

rf_model = RandomForestRegressor(
    n_estimators=100,
    random_state=42
)

rf_model.fit(X, y)

future_data = pd.DataFrame({
    "Day_Number": range(len(daily_sales), len(daily_sales) + 7),
    "Day_Of_Week": future_dates.dayofweek
})

rf_predictions = rf_model.predict(future_data)

rf_result = pd.DataFrame({
    "Date": future_dates,
    "Predicted Sales": rf_predictions.round(2)
})

st.dataframe(rf_result, width="stretch")
st.line_chart(rf_result.set_index("Date"))

# 3. Model Evaluation
st.divider()
st.header("🎯 Model Performance Evaluation")

split_index = max(1, int(len(daily_sales) * 0.8))

X_train = X.iloc[:split_index]
X_test = X.iloc[split_index:]
y_train = y.iloc[:split_index]
y_test = y.iloc[split_index:]

if len(X_test) > 0:
    evaluation_model = RandomForestRegressor(
        n_estimators=100,
        random_state=42
    )

    evaluation_model.fit(X_train, y_train)
    predictions = evaluation_model.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)
    rmse = mean_squared_error(y_test, predictions) ** 0.5
    r2 = r2_score(y_test, predictions)

    col1, col2, col3 = st.columns(3)
    col1.metric("MAE", f"₹{mae:,.2f}")
    col2.metric("RMSE", f"₹{rmse:,.2f}")
    col3.metric("R² Score", f"{r2:.3f}")

    comparison = pd.DataFrame({
        "Actual Sales": y_test.values,
        "Predicted Sales": predictions.round(2)
    })

    st.dataframe(comparison, width="stretch")
else:
    st.warning("Not enough testing records for evaluation.")

st.caption("The sample dataset is small, so these forecasts and evaluation metrics are demonstrations, not reliable business predictions.")

# 4. Customer Segmentation
st.divider()
st.header("👥 Customer Segmentation - K-Means")

customer_data = df.groupby("Customer_ID").agg(
    Total_Sales=("Sales", "sum"),
    Total_Profit=("Profit", "sum"),
    Total_Quantity=("Quantity", "sum"),
    Total_Orders=("Order_ID", "nunique")
).reset_index()

if len(customer_data) >= 3:
    features = [
        "Total_Sales",
        "Total_Profit",
        "Total_Quantity",
        "Total_Orders"
    ]

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(customer_data[features])

    kmeans = KMeans(
        n_clusters=3,
        random_state=42,
        n_init=10
    )

    customer_data["Cluster"] = kmeans.fit_predict(X_scaled)

    cluster_ranking = (
        customer_data.groupby("Cluster")["Total_Sales"]
        .mean()
        .sort_values()
    )

    segment_names = {
        cluster_ranking.index[0]: "Low Value",
        cluster_ranking.index[1]: "Medium Value",
        cluster_ranking.index[2]: "High Value"
    }

    customer_data["Segment"] = customer_data["Cluster"].map(segment_names)

    st.dataframe(customer_data, width="stretch")

    segment_counts = (
        customer_data["Segment"]
        .value_counts()
        .reset_index()
    )
    segment_counts.columns = ["Segment", "Customers"]

    fig = px.pie(
        segment_counts,
        names="Segment",
        values="Customers",
        title="Customer Segmentation Distribution"
    )
    st.plotly_chart(fig, width="stretch")
else:
    st.warning("At least 3 customers are required for segmentation.")

# 5. Customer Churn Risk
st.divider()
st.header("⚠️ Customer Churn Risk Analysis")

reference_date = df["Date"].max()

churn_data = df.groupby("Customer_ID").agg(
    Last_Purchase=("Date", "max"),
    Total_Orders=("Order_ID", "nunique"),
    Total_Spending=("Sales", "sum")
).reset_index()

churn_data["Days_Inactive"] = (
    reference_date - churn_data["Last_Purchase"]
).dt.days

def identify_risk(row):
    if row["Days_Inactive"] >= 7:
        return "High Risk"
    elif row["Days_Inactive"] >= 3:
        return "Medium Risk"
    return "Low Risk"

churn_data["Churn_Risk"] = churn_data.apply(
    identify_risk,
    axis=1
)

st.dataframe(churn_data, width="stretch")

risk_counts = churn_data["Churn_Risk"].value_counts().reset_index()
risk_counts.columns = ["Risk Level", "Customers"]

fig = px.pie(
    risk_counts,
    names="Risk Level",
    values="Customers",
    title="Customer Churn Risk Distribution"
)
st.plotly_chart(fig, width="stretch")

st.caption("Churn risk here is a simple inactivity-based rule, not a trained churn prediction model.")

# 6. Anomaly Detection
st.divider()
st.header("🔍 Business Anomaly Detection")

daily_anomaly = df.groupby("Date", as_index=False).agg(
    Sales=("Sales", "sum"),
    Profit=("Profit", "sum"),
    Quantity=("Quantity", "sum")
)

if len(daily_anomaly) >= 5:
    X_anomaly = daily_anomaly[["Sales", "Profit", "Quantity"]]

    anomaly_model = IsolationForest(
        contamination=0.10,
        random_state=42
    )

    predictions = anomaly_model.fit_predict(X_anomaly)

    daily_anomaly["Status"] = [
        "Normal" if value == 1 else "Anomaly"
        for value in predictions
    ]

    st.dataframe(daily_anomaly, width="stretch")

    fig = px.scatter(
        daily_anomaly,
        x="Date",
        y="Sales",
        color="Status",
        title="Daily Sales Anomaly Detection"
    )
    st.plotly_chart(fig, width="stretch")
else:
    st.warning("At least 5 different dates are required for anomaly detection.")

st.success("Machine Learning analysis completed!")
