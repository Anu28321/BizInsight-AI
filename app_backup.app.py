
import streamlit as st
import pandas as pd
import plotly.express as px
from sklearn.linear_model import LinearRegression
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest
st.set_page_config(
    page_title="BizInsight AI",
    page_icon="📊",
    layout="wide"
)

st.title("📊 BizInsight AI")
st.subheader("AI-Powered Business Intelligence Platform")

st.success("Welcome to BizInsight AI!")

# Required columns
required_columns = [
    "Order_ID", "Date", "Product", "Category",
    "Customer_ID", "Quantity", "Sales", "Profit"
]

# CSV Upload
st.header("📂 Upload Business Dataset")

uploaded_file = st.file_uploader(
    "Upload your sales CSV file",
    type=["csv"]
)

if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)

        missing = [
            col for col in required_columns
            if col not in df.columns
        ]

        if missing:
            st.error(f"Missing columns: {missing}")
            st.stop()

        st.success("Your dataset uploaded successfully!")

    except Exception as e:
        st.error(f"Unable to read CSV: {e}")
        st.stop()

else:
    st.info("Using the default sample dataset.")
    df = pd.read_csv("data/sales_data.csv")

# Convert numeric columns
for col in ["Sales", "Profit", "Quantity"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(
    subset=["Sales", "Profit", "Quantity"]
)
# Convert Date column
df["Date"] = pd.to_datetime(
    df["Date"],
    errors="coerce"
)

df = df.dropna(subset=["Date"])
if df.empty:
    st.error("No valid business records found.")
    st.stop()

# Dashboard Metrics
st.divider()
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

st.dataframe(df, use_container_width=True)

# Product Analysis
st.divider()
st.header("📊 Product-wise Sales")

product_sales = (
    df.groupby("Product", as_index=False)["Sales"]
    .sum()
)

fig = px.bar(
    product_sales,
    x="Product",
    y="Sales",
    title="Product Revenue Analysis",
    text_auto=True
)

fig.update_yaxes(rangemode="tozero")
st.plotly_chart(fig, use_container_width=True)

# Category Analysis
st.header("🏷️ Category-wise Sales")

category_sales = (
    df.groupby("Category", as_index=False)["Sales"]
    .sum()
)

fig2 = px.pie(
    category_sales,
    names="Category",
    values="Sales",
    title="Sales Distribution by Category"
)

st.plotly_chart(fig2, use_container_width=True)

st.success("Business analytics completed successfully!")

# Monthly Sales Analysis
st.divider()

st.header("📅 Monthly Business Performance")

# Extract month
df["Month"] = df["Date"].dt.to_period("M").astype(str)

# Calculate monthly revenue and profit
monthly_sales = (
    df.groupby("Month", as_index=False)
    .agg({
        "Sales": "sum",
        "Profit": "sum"
    })
)

# Revenue trend
st.subheader("Monthly Revenue Trend")

fig3 = px.line(
    monthly_sales,
    x="Month",
    y="Sales",
    markers=True,
    title="Monthly Revenue Growth"
)

fig3.update_yaxes(rangemode="tozero")

st.plotly_chart(
    fig3,
    use_container_width=True
)

# Profit trend
st.subheader("Monthly Profit Trend")

fig4 = px.bar(
    monthly_sales,
    x="Month",
    y="Profit",
    text_auto=True,
    title="Monthly Profit Analysis"
)

st.plotly_chart(
    fig4,
    use_container_width=True
)

# Monthly data table
st.subheader("Monthly Performance Report")

st.dataframe(
    monthly_sales,
    use_container_width=True
)

# ==================================
# MACHINE LEARNING - SALES PREDICTION
# ==================================

st.divider()

st.header("🤖 Machine Learning - Sales Prediction")

st.write(
    "Predict future business revenue using "
    "a Linear Regression model."
)

# Prepare daily sales data
daily_sales = (
    df.groupby("Date", as_index=False)["Sales"]
    .sum()
    .sort_values("Date")
)

if len(daily_sales) < 3:

    st.warning(
        "At least 3 different dates are required "
        "for the sales prediction model."
    )

else:

    # Convert dates into numerical values
    daily_sales["Day_Number"] = range(len(daily_sales))

    X = daily_sales[["Day_Number"]]
    y = daily_sales["Sales"]

    # Train Machine Learning model
    model = LinearRegression()

    model.fit(X, y)

    # Predict next 7 days
    future_days = list(
        range(len(daily_sales), len(daily_sales) + 7)
    )

    future_dates = pd.date_range(
        start=daily_sales["Date"].max()
        + pd.Timedelta(days=1),
        periods=7,
        freq="D"
    )

    future_sales = model.predict(
        pd.DataFrame({"Day_Number": future_days})
    )

    # Avoid negative revenue predictions
    future_sales = future_sales.clip(min=0)

    # Display predictions
    prediction_df = pd.DataFrame({
        "Date": future_dates,
        "Predicted Sales": future_sales.round(2)
    })

    st.subheader("📈 Next 7 Days Sales Forecast")

    st.dataframe(
        prediction_df,
        use_container_width=True
    )

    # Combine actual and predicted values
    actual_df = daily_sales[["Date", "Sales"]].copy()
    actual_df["Type"] = "Actual Sales"
    actual_df = actual_df.rename(
        columns={"Sales": "Revenue"}
    )

    forecast_df = prediction_df.copy()
    forecast_df["Type"] = "Predicted Sales"
    forecast_df = forecast_df.rename(
        columns={"Predicted Sales": "Revenue"}
    )

    chart_df = pd.concat(
        [actual_df, forecast_df],
        ignore_index=True
    )

    # Forecast visualization
    fig_ml = px.line(
        chart_df,
        x="Date",
        y="Revenue",
        color="Type",
        markers=True,
        title="Actual vs Predicted Sales"
    )

    st.plotly_chart(
        fig_ml,
        use_container_width=True
    )

    st.success(
        "Sales prediction model trained successfully!"
    )

# ==================================
# CUSTOMER SEGMENTATION - KMEANS
# ==================================

st.divider()

st.header("👥 Customer Segmentation")

st.write(
    "Group customers based on their purchasing behaviour "
    "using K-Means Clustering."
)

# Prepare customer-level data
customer_data = (
    df.groupby("Customer_ID")
    .agg(
        Total_Sales=("Sales", "sum"),
        Total_Profit=("Profit", "sum"),
        Total_Quantity=("Quantity", "sum"),
        Total_Orders=("Order_ID", "nunique")
    )
    .reset_index()
)

if len(customer_data) < 3:

    st.warning(
        "At least 3 customers are required for clustering."
    )

else:

    # Select features
    features = [
        "Total_Sales",
        "Total_Profit",
        "Total_Quantity",
        "Total_Orders"
    ]

    X = customer_data[features]

    # Scale the data
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Train K-Means model
    kmeans = KMeans(
        n_clusters=3,
        random_state=42,
        n_init=10
    )

    customer_data["Cluster"] = kmeans.fit_predict(
        X_scaled
    )

    # Rank clusters by average customer sales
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

    customer_data["Segment"] = (
        customer_data["Cluster"].map(segment_names)
    )

    # Display customer segments
    st.subheader("Customer Groups")

    st.dataframe(
        customer_data[
            ["Customer_ID", "Total_Sales",
             "Total_Profit", "Total_Orders", "Segment"]
        ],
        use_container_width=True
    )

    # Segment counts
    segment_counts = (
        customer_data["Segment"]
        .value_counts()
        .reset_index()
    )

    segment_counts.columns = ["Segment", "Customers"]

    st.subheader("Customer Distribution")

    fig_cluster = px.pie(
        segment_counts,
        names="Segment",
        values="Customers",
        title="Customer Segmentation Distribution"
    )

    st.plotly_chart(
        fig_cluster,
        use_container_width=True
    )

    # Customer scatter plot
    st.subheader("Customer Behaviour Analysis")

    fig_scatter = px.scatter(
        customer_data,
        x="Total_Sales",
        y="Total_Profit",
        color="Segment",
        hover_name="Customer_ID",
        title="Customer Segmentation Analysis"
    )

    st.plotly_chart(
        fig_scatter,
        use_container_width=True
    )

    st.success(
        "Customer segmentation completed successfully!"
    )

# ==================================
# CUSTOMER CHURN RISK ANALYSIS
# ==================================

st.divider()

st.header("⚠️ Customer Churn Risk Analysis")

st.write(
    "Identify customers who may need attention "
    "based on their purchasing behaviour."
)

# Calculate customer purchase behaviour
reference_date = df["Date"].max()

churn_data = (
    df.groupby("Customer_ID")
    .agg(
        Last_Purchase=("Date", "max"),
        Total_Orders=("Order_ID", "nunique"),
        Total_Spending=("Sales", "sum")
    )
    .reset_index()
)

# Calculate days since last purchase
churn_data["Days_Inactive"] = (
    reference_date - churn_data["Last_Purchase"]
).dt.days

# Assign potential risk levels
def identify_risk(row):

    if row["Days_Inactive"] >= 7:
        return "High Risk"

    elif row["Days_Inactive"] >= 3:
        return "Medium Risk"

    else:
        return "Low Risk"


churn_data["Churn_Risk"] = churn_data.apply(
    identify_risk,
    axis=1
)

# Display results
st.subheader("Customer Risk Report")

st.dataframe(
    churn_data[
        [
            "Customer_ID",
            "Total_Orders",
            "Total_Spending",
            "Days_Inactive",
            "Churn_Risk"
        ]
    ],
    use_container_width=True
)

# Risk distribution
risk_counts = (
    churn_data["Churn_Risk"]
    .value_counts()
    .reset_index()
)

risk_counts.columns = ["Risk Level", "Customers"]

st.subheader("Churn Risk Distribution")

fig_churn = px.pie(
    risk_counts,
    names="Risk Level",
    values="Customers",
    title="Customer Churn Risk"
)

st.plotly_chart(
    fig_churn,
    use_container_width=True
)

st.success("Customer risk analysis completed!")

# ==================================
# ANOMALY DETECTION
# ==================================

st.divider()

st.header("🔍 Business Anomaly Detection")

st.write(
    "Identify unusual sales patterns using "
    "the Isolation Forest algorithm."
)

# Calculate daily sales
daily_anomaly = (
    df.groupby("Date", as_index=False)
    .agg(
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum"),
        Quantity=("Quantity", "sum")
    )
)

if len(daily_anomaly) < 5:

    st.warning(
        "At least 5 different dates are required "
        "for anomaly detection. Upload a larger dataset."
    )

else:

    # Prepare model input
    X_anomaly = daily_anomaly[
        ["Sales", "Profit", "Quantity"]
    ]

    # Train Isolation Forest
    anomaly_model = IsolationForest(
        contamination=0.10,
        random_state=42
    )

    predictions = anomaly_model.fit_predict(
        X_anomaly
    )

    # Assign anomaly labels
    daily_anomaly["Status"] = [
        "Normal" if value == 1 else "Anomaly"
        for value in predictions
    ]

    # Display results
    st.subheader("Anomaly Detection Results")

    st.dataframe(
        daily_anomaly,
        use_container_width=True
    )

    # Count anomalies
    anomaly_count = (
        daily_anomaly["Status"] == "Anomaly"
    ).sum()

    normal_count = (
        daily_anomaly["Status"] == "Normal"
    ).sum()

    col1, col2 = st.columns(2)

    col1.metric("Normal Records", normal_count)
    col2.metric("Anomalies Detected", anomaly_count)

    # Visualize results
    fig_anomaly = px.scatter(
        daily_anomaly,
        x="Date",
        y="Sales",
        color="Status",
        hover_data=["Profit", "Quantity"],
        title="Daily Sales Anomaly Detection"
    )

    st.plotly_chart(
        fig_anomaly,
        use_container_width=True
    )

    st.success(
        "Anomaly detection completed successfully!"
    )
# STEP 17: BUSINESS INSIGHTS

st.header("🤖 AI Business Insights")

if not df.empty:

    total_sales = df["Sales"].sum()
    total_profit = df["Profit"].sum()

    best_product = (
        df.groupby("Product")["Sales"]
        .sum()
        .idxmax()
    )

    best_category = (
        df.groupby("Category")["Sales"]
        .sum()
        .idxmax()
    )

    average_profit = df["Profit"].mean()

    st.subheader("Business Summary")

    st.write(
        f"Your business generated total revenue of ₹{total_sales:,.2f}."
    )

    st.write(
        f"The best-selling product is {best_product}."
    )

    st.write(
        f"The highest revenue-generating category is {best_category}."
    )

    st.write(
        f"The average profit per order is ₹{average_profit:,.2f}."
    )

    if total_profit > 0:
        st.success("Your business is currently generating an overall profit.")
    elif total_profit < 0:
        st.warning("Your business is currently experiencing an overall loss.")
    else:
        st.info("Your business is currently at the break-even point.")

else:
    st.warning("Please upload a valid sales dataset.")
# STEP 18: AI BUSINESS RECOMMENDATIONS

st.header("💡 AI Business Recommendations")

if not df.empty:

    recommendations = []

    # Product performance
    product_sales = df.groupby("Product")["Sales"].sum()
    best_product = product_sales.idxmax()
    lowest_product = product_sales.idxmin()

    recommendations.append(
        f"Focus on promoting {best_product}, "
        "which currently has the highest sales."
    )

    recommendations.append(
        f"Review the performance and customer demand for "
        f"{lowest_product}, which has the lowest sales."
    )

    # Category performance
    category_sales = df.groupby("Category")["Sales"].sum()
    best_category = category_sales.idxmax()

    recommendations.append(
        f"Consider expanding opportunities in the "
        f"{best_category} category."
    )

    # Profit analysis
    total_profit = df["Profit"].sum()

    if total_profit > 0:
        recommendations.append(
            "Your overall profit is positive. "
            "Continue monitoring expenses and profit margins."
        )
    else:
        recommendations.append(
            "Review operating costs and product pricing "
            "to improve profitability."
        )

    st.subheader("Recommended Business Actions")

    for i, recommendation in enumerate(recommendations, start=1):
        st.info(f"{i}. {recommendation}")

else:
    st.warning("Please upload a valid sales dataset.")
    # STEP 19: NATURAL LANGUAGE BUSINESS QUERIES

st.header("💬 Ask Your Business Data")

if not df.empty:

    question = st.text_input(
        "Ask a question about your business:",
        placeholder="Example: What is my total revenue?"
    )

    if st.button("Get Answer"):

        if question.strip():

            q = question.lower()

            if "total sales" in q or "total revenue" in q:
                answer = f"Your total revenue is ₹{df['Sales'].sum():,.2f}"

            elif "total profit" in q:
                answer = f"Your total profit is ₹{df['Profit'].sum():,.2f}"

            elif "total orders" in q or "number of orders" in q:
                answer = f"Your total number of orders is {len(df)}"

            elif "customer" in q:
                answer = (
                    f"Your dataset contains "
                    f"{df['Customer_ID'].nunique()} unique customers."
                )

            elif "best product" in q or "top product" in q:
                product_sales = df.groupby("Product")["Sales"].sum()
                answer = (
                    f"Your best-selling product is "
                    f"{product_sales.idxmax()}."
                )

            elif "best category" in q:
                category_sales = df.groupby("Category")["Sales"].sum()
                answer = (
                    f"Your highest revenue category is "
                    f"{category_sales.idxmax()}."
                )

            else:
                answer = (
                    "Sorry, I cannot answer that question yet. "
                    "Try asking about revenue, profit, orders, "
                    "customers, products or categories."
                )

            st.success(answer)

        else:
            st.warning("Please enter a question.")

else:
    st.warning("Please upload a valid sales dataset.")
    # STEP 20: DUCKDB SQL INTEGRATION

import duckdb

st.header("🗄️ Business Data SQL Explorer")

if not df.empty:

    # Create an in-memory DuckDB connection
    con = duckdb.connect(database=":memory:")

    # Register the sales DataFrame as a SQL table
    con.register("sales_data", df)

    st.subheader("Run SQL Queries")

    sql_query = st.text_area(
        "Enter your SQL query:",
        value="SELECT Product, SUM(Sales) AS Total_Sales "
              "FROM sales_data GROUP BY Product "
              "ORDER BY Total_Sales DESC"
    )

    if st.button("Execute SQL"):

        try:
            result = con.execute(sql_query).df()

            st.success("Query executed successfully!")
            st.dataframe(result, use_container_width=True)

        except Exception as e:
            st.error(f"SQL Error: {e}")

    con.close()

else:
    st.warning("Please upload a valid sales dataset.")
    # STEP 21: DOWNLOADABLE BUSINESS REPORT

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from io import BytesIO

st.header("📄 Download Business Report")

if not df.empty:

    buffer = BytesIO()

    pdf = canvas.Canvas(buffer, pagesize=A4)

    # Report title
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, 800, "BizInsight AI - Business Report")

    pdf.setFont("Helvetica", 11)

    # Business metrics
    pdf.drawString(50, 750, f"Total Revenue: Rs. {df['Sales'].sum():,.2f}")
    pdf.drawString(50, 725, f"Total Profit: Rs. {df['Profit'].sum():,.2f}")
    pdf.drawString(50, 700, f"Total Orders: {len(df)}")
    pdf.drawString(
        50, 675,
        f"Total Customers: {df['Customer_ID'].nunique()}"
    )

    # Best-selling product
    best_product = df.groupby("Product")["Sales"].sum().idxmax()

    pdf.drawString(50, 640, f"Best Selling Product: {best_product}")

    # Category performance
    best_category = df.groupby("Category")["Sales"].sum().idxmax()

    pdf.drawString(50, 615, f"Top Category: {best_category}")

    pdf.drawString(50, 570, "Generated by BizInsight AI")

    pdf.save()

    buffer.seek(0)

    st.download_button(
        label="📥 Download Business Report",
        data=buffer,
        file_name="BizInsight_Business_Report.pdf",
        mime="application/pdf"
    )

else:
    st.warning("Please upload a valid sales dataset.")
    # STEP 22: INTERACTIVE DASHBOARD FILTERS

st.header("🔎 Interactive Dashboard Filters")

if not df.empty:

    filter_df = df.copy()

    filter_df["Date"] = pd.to_datetime(
        filter_df["Date"], errors="coerce"
    )

    filter_df = filter_df.dropna(subset=["Date"])

    if not filter_df.empty:

        st.subheader("Select Filters")

        # Date filter
        start_date = st.date_input(
            "Start Date",
            value=filter_df["Date"].min().date()
        )

        end_date = st.date_input(
            "End Date",
            value=filter_df["Date"].max().date()
        )

        # Product filter
        products = st.multiselect(
            "Select Products",
            options=sorted(filter_df["Product"].unique()),
            default=sorted(filter_df["Product"].unique())
        )

        # Category filter
        categories = st.multiselect(
            "Select Categories",
            options=sorted(filter_df["Category"].unique()),
            default=sorted(filter_df["Category"].unique())
        )

        if start_date > end_date:
            st.error("Start date cannot be after end date.")

        else:
            filtered_df = filter_df[
                (filter_df["Date"].dt.date >= start_date)
                & (filter_df["Date"].dt.date <= end_date)
                & (filter_df["Product"].isin(products))
                & (filter_df["Category"].isin(categories))
            ]

            st.subheader("Filtered Business Results")

            st.metric(
                "Filtered Revenue",
                f"₹{filtered_df['Sales'].sum():,.2f}"
            )

            st.metric(
                "Filtered Profit",
                f"₹{filtered_df['Profit'].sum():,.2f}"
            )

            st.metric(
                "Filtered Orders",
                len(filtered_df)
            )

            st.dataframe(filtered_df, use_container_width=True)

    else:
        st.warning("No valid dates found in the dataset.")

else:
    st.warning("Please upload a valid sales dataset.")
    # STEP 23: CUSTOMER LIFETIME VALUE ANALYSIS

st.header("💰 Customer Lifetime Value Analysis")

if not df.empty:

    clv_data = df.groupby("Customer_ID").agg(
        Total_Revenue=("Sales", "sum"),
        Total_Profit=("Profit", "sum"),
        Total_Orders=("Order_ID", "nunique")
    ).reset_index()

    clv_data["Average_Order_Value"] = (
        clv_data["Total_Revenue"] /
        clv_data["Total_Orders"].replace(0, 1)
    )

    st.subheader("Customer Value Summary")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Average Customer Revenue",
            f"₹{clv_data['Total_Revenue'].mean():,.2f}"
        )

    with col2:
        st.metric(
            "Highest Customer Revenue",
            f"₹{clv_data['Total_Revenue'].max():,.2f}"
        )

    with col3:
        st.metric(
            "Total Customers",
            len(clv_data)
        )

    st.subheader("Customer Lifetime Value Table")

    st.dataframe(
        clv_data.sort_values(
            "Total_Revenue", ascending=False
        ),
        use_container_width=True
    )

    st.subheader("Customer Revenue Comparison")

    st.bar_chart(
        clv_data.set_index("Customer_ID")["Total_Revenue"]
    )

else:
    st.warning("Please upload a valid sales dataset.")
    # STEP 24: CUSTOMER RETENTION ANALYSIS

st.header("🔄 Customer Retention Analysis")

if not df.empty:

    retention_data = df.groupby("Customer_ID").agg(
        Total_Orders=("Order_ID", "nunique"),
        Total_Revenue=("Sales", "sum")
    ).reset_index()

    # Identify repeat and one-time customers
    retention_data["Customer_Type"] = retention_data[
        "Total_Orders"
    ].apply(
        lambda orders: "Repeat Customer"
        if orders > 1 else "One-Time Customer"
    )

    total_customers = len(retention_data)

    repeat_customers = (
        retention_data["Customer_Type"] == "Repeat Customer"
    ).sum()

    one_time_customers = (
        retention_data["Customer_Type"] == "One-Time Customer"
    ).sum()

    retention_rate = (
        repeat_customers / total_customers * 100
        if total_customers > 0 else 0
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Customers", total_customers)

    col2.metric("Repeat Customers", int(repeat_customers))

    col3.metric("Retention Rate", f"{retention_rate:.2f}%")

    st.subheader("Customer Retention Details")

    st.dataframe(
        retention_data,
        use_container_width=True
    )

    st.subheader("Customer Type Distribution")

    retention_chart = retention_data[
        "Customer_Type"
    ].value_counts()

    st.bar_chart(retention_chart)

    st.info(
        f"{retention_rate:.2f}% of customers in this dataset "
        "have made more than one order."
    )

else:
    st.warning("Please upload a valid sales dataset.")
    # STEP 25: ROLE-BASED ACCESS CONTROL

st.header("🔐 User Login and Role Management")

# Demo login credentials
users = {
    "admin": {
        "password": "admin123",
        "role": "Admin"
    },
    "business": {
        "password": "user123",
        "role": "Business User"
    }
}

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user_role" not in st.session_state:
    st.session_state.user_role = None

if not st.session_state.logged_in:

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):

        if username in users and password == users[username]["password"]:

            st.session_state.logged_in = True
            st.session_state.user_role = users[username]["role"]

            st.success("Login successful!")
            st.rerun()

        else:
            st.error("Invalid username or password.")

else:

    st.success(
        f"Welcome! Role: {st.session_state.user_role}"
    )

    if st.session_state.user_role == "Admin":
        st.subheader("Admin Dashboard")
        st.write("Access to all business analytics and reports.")

    elif st.session_state.user_role == "Business User":
        st.subheader("Business User Dashboard")
        st.write("Access to business analytics and reports.")

    if st.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.user_role = None
        st.rerun()
        # STEP 26: EXCEL REPORT EXPORT

from io import BytesIO

st.header("📊 Download Excel Business Report")

if not df.empty:

    excel_buffer = BytesIO()

    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl"
    ) as writer:

        # Sheet 1: Complete sales data
        df.to_excel(
            writer,
            sheet_name="Sales Data",
            index=False
        )

        # Sheet 2: Product-wise analysis
        product_report = df.groupby("Product").agg(
            Total_Sales=("Sales", "sum"),
            Total_Profit=("Profit", "sum"),
            Total_Quantity=("Quantity", "sum")
        ).reset_index()

        product_report.to_excel(
            writer,
            sheet_name="Product Analysis",
            index=False
        )

        # Sheet 3: Customer analysis
        customer_report = df.groupby("Customer_ID").agg(
            Total_Revenue=("Sales", "sum"),
            Total_Orders=("Order_ID", "nunique")
        ).reset_index()

        customer_report.to_excel(
            writer,
            sheet_name="Customer Analysis",
            index=False
        )

    excel_buffer.seek(0)

    st.download_button(
        label="📥 Download Excel Report",
        data=excel_buffer.getvalue(),
        file_name="BizInsight_Business_Report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

else:
    st.warning("Please upload a valid sales dataset.")
    # STEP 27: AUTOMATED DATA VALIDATION AND CLEANING

st.header("🧹 Automated Data Validation")

if not df.empty:

    validation_df = df.copy()

    # Check missing values
    missing_values = validation_df.isnull().sum().sum()

    # Check duplicate orders
    duplicate_orders = validation_df["Order_ID"].duplicated().sum()

    # Convert numeric columns
    numeric_columns = ["Sales", "Profit", "Quantity"]

    for column in numeric_columns:
        validation_df[column] = pd.to_numeric(
            validation_df[column],
            errors="coerce"
        )

    # Check invalid values
    invalid_sales = (
        (validation_df["Sales"] < 0) |
        (validation_df["Profit"] < 0) |
        (validation_df["Quantity"] <= 0)
    ).sum()

    # Check invalid dates
    validation_df["Date"] = pd.to_datetime(
        validation_df["Date"],
        errors="coerce"
    )

    invalid_dates = validation_df["Date"].isnull().sum()

    # Display validation results
    col1, col2 = st.columns(2)

    col1.metric("Missing Values", int(missing_values))
    col2.metric("Duplicate Orders", int(duplicate_orders))

    col3, col4 = st.columns(2)

    col3.metric("Invalid Numeric Records", int(invalid_sales))
    col4.metric("Invalid Dates", int(invalid_dates))

    # Clean data
    cleaned_df = validation_df.dropna().copy()

    cleaned_df = cleaned_df.drop_duplicates(
        subset=["Order_ID"]
    )

    cleaned_df = cleaned_df[
        (cleaned_df["Sales"] >= 0) &
        (cleaned_df["Profit"] >= 0) &
        (cleaned_df["Quantity"] > 0)
    ]

    st.subheader("Cleaned Dataset")

    st.dataframe(cleaned_df, use_container_width=True)

    st.success(
        f"Data validation completed. "
        f"{len(cleaned_df)} valid records are available."
    )

    st.download_button(
        "📥 Download Cleaned CSV",
        data=cleaned_df.to_csv(index=False),
        file_name="BizInsight_Cleaned_Data.csv",
        mime="text/csv"
    )

else:
    st.warning("Please upload a valid sales dataset.")
    # STEP 28: RANDOM FOREST SALES FORECASTING

from sklearn.ensemble import RandomForestRegressor

st.header("📈 Advanced Sales Forecasting")

if not df.empty:

    forecast_df = df.copy()

    forecast_df["Date"] = pd.to_datetime(
        forecast_df["Date"],
        errors="coerce"
    )

    forecast_df = forecast_df.dropna(
        subset=["Date", "Sales"]
    )

    # Aggregate sales by date
    daily_sales = (
        forecast_df.groupby("Date")["Sales"]
        .sum()
        .reset_index()
        .sort_values("Date")
    )

    if len(daily_sales) >= 5:

        # Create time-based features
        daily_sales["Day_Number"] = range(len(daily_sales))

        daily_sales["Day_Of_Week"] = (
            daily_sales["Date"].dt.dayofweek
        )

        X = daily_sales[
            ["Day_Number", "Day_Of_Week"]
        ]

        y = daily_sales["Sales"]

        # Train Random Forest model
        model = RandomForestRegressor(
            n_estimators=100,
            random_state=42
        )

        model.fit(X, y)

        # Predict next 7 days
        last_date = daily_sales["Date"].max()

        future_dates = pd.date_range(
            start=last_date + pd.Timedelta(days=1),
            periods=7
        )

        future_day_numbers = range(
            len(daily_sales),
            len(daily_sales) + 7
        )

        future_data = pd.DataFrame({
            "Day_Number": list(future_day_numbers),
            "Day_Of_Week": future_dates.dayofweek
        })

        predictions = model.predict(future_data)

        forecast_result = pd.DataFrame({
            "Date": future_dates,
            "Predicted_Sales": predictions
        })

        st.subheader("Next 7 Days Sales Prediction")

        st.dataframe(
            forecast_result,
            use_container_width=True
        )

        st.line_chart(
            forecast_result.set_index("Date")[
                "Predicted_Sales"
            ]
        )

        st.metric(
            "Average Predicted Daily Sales",
            f"₹{predictions.mean():,.2f}"
        )

    else:
        st.warning(
            "At least 5 different sales dates are required."
        )

else:
    st.warning("Please upload a valid sales dataset.")
    # STEP 29: MODEL PERFORMANCE EVALUATION

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

st.header("🎯 Sales Prediction Model Evaluation")

if not df.empty:

    evaluation_df = df.copy()

    evaluation_df["Date"] = pd.to_datetime(
        evaluation_df["Date"], errors="coerce"
    )

    evaluation_df = evaluation_df.dropna(
        subset=["Date", "Sales"]
    )

    daily_data = (
        evaluation_df.groupby("Date")["Sales"]
        .sum()
        .reset_index()
        .sort_values("Date")
    )

    if len(daily_data) >= 5:

        daily_data["Day_Number"] = range(len(daily_data))
        daily_data["Day_Of_Week"] = (
            daily_data["Date"].dt.dayofweek
        )

        X = daily_data[["Day_Number", "Day_Of_Week"]]
        y = daily_data["Sales"]

        # Time-based split: earlier dates for training
        split_index = int(len(daily_data) * 0.8)

        X_train = X.iloc[:split_index]
        X_test = X.iloc[split_index:]

        y_train = y.iloc[:split_index]
        y_test = y.iloc[split_index:]

        if len(X_test) > 0:

            model = RandomForestRegressor(
                n_estimators=100,
                random_state=42
            )

            model.fit(X_train, y_train)

            predictions = model.predict(X_test)

            mae = mean_absolute_error(y_test, predictions)
            rmse = mean_squared_error(
                y_test, predictions
            ) ** 0.5

            r2 = r2_score(y_test, predictions)

            col1, col2, col3 = st.columns(3)

            col1.metric("MAE", f"₹{mae:,.2f}")
            col2.metric("RMSE", f"₹{rmse:,.2f}")
            col3.metric("R² Score", f"{r2:.3f}")

            comparison = pd.DataFrame({
                "Actual Sales": y_test.values,
                "Predicted Sales": predictions
            })

            st.subheader("Actual vs Predicted Sales")

            st.dataframe(comparison, use_container_width=True)

            st.line_chart(comparison)

            st.caption(
                "MAE and RMSE measure prediction error. "
                "R² measures how well the model explains "
                "variation in the test data."
            )

        else:
            st.warning("Not enough testing records.")

    else:
        st.warning(
            "At least 5 different sales dates are required."
        )

else:
    st.warning("Please upload a valid sales dataset.")
    # STEP 30: AI MODEL EXPLAINABILITY USING SHAP

import shap
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestRegressor

st.header("🔍 AI Model Explainability - SHAP")

if not df.empty:

    shap_df = df.copy()

    shap_df["Date"] = pd.to_datetime(
        shap_df["Date"], errors="coerce"
    )

    shap_df = shap_df.dropna(
        subset=["Date", "Sales"]
    )

    daily_data = (
        shap_df.groupby("Date")["Sales"]
        .sum()
        .reset_index()
        .sort_values("Date")
    )

    if len(daily_data) >= 5:

        daily_data["Day_Number"] = range(len(daily_data))

        daily_data["Day_Of_Week"] = (
            daily_data["Date"].dt.dayofweek
        )

        X = daily_data[
            ["Day_Number", "Day_Of_Week"]
        ]

        y = daily_data["Sales"]

        model = RandomForestRegressor(
            n_estimators=100,
            random_state=42
        )

        model.fit(X, y)

        # Calculate SHAP values
        explainer = shap.TreeExplainer(model)
        shap_values = explainer.shap_values(X)

        st.subheader("Feature Importance")

        importance = pd.DataFrame({
            "Feature": X.columns,
            "Mean Absolute SHAP Value": abs(
                shap_values
            ).mean(axis=0)
        })

        importance = importance.sort_values(
            "Mean Absolute SHAP Value",
            ascending=False
        )

        st.dataframe(
            importance,
            use_container_width=True
        )

        st.subheader("SHAP Summary Plot")

        fig, ax = plt.subplots()

        shap.summary_plot(
            shap_values,
            X,
            show=False
        )

        st.pyplot(plt.gcf())
        plt.close()

        st.info(
            "SHAP values explain how model features "
            "influence individual sales predictions."
        )

    else:
        st.warning(
            "At least 5 different sales dates are required."
        )

else:
    st.warning("Please upload a valid sales dataset.")
    # STEP 31: GENAI BUSINESS REPORT SUMMARY

st.header("🤖 AI Business Report Summary")

if not df.empty:

    total_revenue = df["Sales"].sum()
    total_profit = df["Profit"].sum()
    total_orders = df["Order_ID"].nunique()
    total_customers = df["Customer_ID"].nunique()

    product_sales = df.groupby("Product")["Sales"].sum()
    category_sales = df.groupby("Category")["Sales"].sum()

    best_product = product_sales.idxmax()
    best_category = category_sales.idxmax()

    business_summary = f"""
    BIZINSIGHT AI - BUSINESS SUMMARY

    Total Revenue: ₹{total_revenue:,.2f}
    Total Profit: ₹{total_profit:,.2f}
    Total Orders: {total_orders}
    Total Customers: {total_customers}

    Best Selling Product: {best_product}
    Best Performing Category: {best_category}

    Product Sales:
    {product_sales.to_string()}

    Category Sales:
    {category_sales.to_string()}
    """

    st.subheader("Generated Business Summary")

    st.text_area(
        "Business Summary",
        value=business_summary,
        height=300
    )

    st.download_button(
        "📥 Download Business Summary",
        data=business_summary,
        file_name="BizInsight_AI_Summary.txt",
        mime="text/plain"
    )


else:
    st.warning("Please upload a valid sales dataset.")

# STEP 32: REAL GENAI BUSINESS INTELLIGENCE ASSISTANT

import requests

st.header("🧠 GenAI Business Intelligence Assistant")

if not df.empty:

    st.write("Ask questions about your business data.")

    question = st.text_input(
        "Enter your business question:",
        placeholder="How can I improve my business profit?"
    )

    if st.button("Generate AI Insights"):

        if question.strip():

            business_data = f"""
            Total Revenue: {df['Sales'].sum()}
            Total Profit: {df['Profit'].sum()}
            Total Orders: {df['Order_ID'].nunique()}
            Total Customers: {df['Customer_ID'].nunique()}

            Product Sales:
            {df.groupby('Product')['Sales'].sum().to_string()}

            Category Sales:
            {df.groupby('Category')['Sales'].sum().to_string()}
            """

            prompt = f"""
            You are a Business Intelligence Assistant.

            Analyse this business data:
            {business_data}

            User Question: {question}

            Give:
            1. Business observations
            2. Important findings
            3. Practical recommendations

            Do not invent facts.
            """

            try:
                with st.spinner("AI is analysing your data..."):

                    response = requests.post(
                        "http://localhost:11434/api/generate",
                        json={
                            "model": "llama3.2:1b",
                            "prompt": prompt,
                            "stream": False
                        },
                        timeout=180
                    )

                    response.raise_for_status()
                    result = response.json()["response"]

                st.subheader("AI-Generated Business Insights")
                st.write(result)
                st.session_state["ai_business_insights"] = result

            except requests.exceptions.ConnectionError:
                st.error("Ollama is not running. Start Ollama and try again.")

            except requests.exceptions.RequestException as error:
                st.error(f"AI request failed: {error}")

        else:
            st.warning("Please enter a question.")

else:
    st.warning("Please upload a valid sales dataset.")

# STEP 42: DOWNLOAD AI BUSINESS REPORT

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from io import BytesIO
from datetime import datetime

st.header("📄 AI Business Report Download")

if st.button("Generate AI Business PDF"):

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, 800, "BizInsight AI - Business Report")

    pdf.setFont("Helvetica", 11)
    pdf.drawString(50, 770, f"Generated: {datetime.now().strftime('%d-%m-%Y %H:%M')}")

    pdf.drawString(50, 730, f"Total Revenue: Rs. {df['Sales'].sum():,.2f}")
    pdf.drawString(50, 710, f"Total Profit: Rs. {df['Profit'].sum():,.2f}")
    pdf.drawString(50, 690, f"Total Orders: {df['Order_ID'].nunique()}")
    pdf.drawString(50, 670, f"Total Customers: {df['Customer_ID'].nunique()}")

    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(50, 630, "AI Business Insights")

    pdf.setFont("Helvetica", 10)

    insights = st.session_state.get(
        "ai_business_insights",
        "No AI insights generated yet."
    )

    y = 605

    for line in insights.splitlines():
        if y < 60:
            pdf.showPage()
            pdf.setFont("Helvetica", 10)
            y = 800

        pdf.drawString(50, y, line[:100])
        y -= 16

    pdf.save()
    buffer.seek(0)

    st.download_button(
        "⬇ Download Business Report PDF",
        data=buffer,
        file_name="BizInsight_AI_Report.pdf",
        mime="application/pdf"
    )

# STEP 44: ADVANCED INTERACTIVE KPI DASHBOARD

import plotly.express as px

st.header("📊 Advanced Business KPI Dashboard")

if not df.empty:

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Revenue by Category")

        category_revenue = (
            df.groupby("Category", as_index=False)["Sales"].sum()
        )

        fig1 = px.pie(
            category_revenue,
            names="Category",
            values="Sales",
            title="Category Revenue Distribution",
            hole=0.4
        )

        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        st.subheader("Profit by Category")

        category_profit = (
            df.groupby("Category", as_index=False)["Profit"].sum()
        )

        fig2 = px.bar(
            category_profit,
            x="Category",
            y="Profit",
            title="Category-wise Profit",
            color="Category"
        )

        st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Top 5 Products by Revenue")

    top_products = (
        df.groupby("Product", as_index=False)["Sales"]
        .sum()
        .nlargest(5, "Sales")
    )

    fig3 = px.bar(
        top_products,
        x="Product",
        y="Sales",
        color="Sales",
        title="Top 5 Revenue Generating Products"
    )

    st.plotly_chart(fig3, use_container_width=True)

    st.subheader("Sales and Profit Comparison")

    comparison = df.groupby("Product", as_index=False)[
        ["Sales", "Profit"]
    ].sum()

    fig4 = px.bar(
        comparison,
        x="Product",
        y=["Sales", "Profit"],
        barmode="group",
        title="Product-wise Sales vs Profit"
    )

    st.plotly_chart(fig4, use_container_width=True)

else:
    st.warning("Please upload a valid sales dataset.")

# STEP 45: AUTOMATED BUSINESS PERFORMANCE ALERTS

st.header("🚨 Automated Business Performance Alerts")

if not df.empty:

    product_performance = (
        df.groupby("Product", as_index=False)
        .agg(
            Total_Sales=("Sales", "sum"),
            Total_Profit=("Profit", "sum")
        )
    )

    st.subheader("Product Performance Analysis")

    for _, row in product_performance.iterrows():

        product = row["Product"]
        sales = row["Total_Sales"]
        profit = row["Total_Profit"]

        if profit < 0:
            st.error(
                f"{product}: Loss detected. "
                f"Profit = Rs. {profit:,.2f}"
            )

        elif profit == 0:
            st.warning(
                f"{product}: No profit generated."
            )

        elif profit < sales * 0.10:
            st.warning(
                f"{product}: Low profit margin. "
                f"Profit = Rs. {profit:,.2f}"
            )

        else:
            st.success(
                f"{product}: Performing well. "
                f"Profit = Rs. {profit:,.2f}"
            )

    st.subheader("Category Performance")

    category_performance = (
        df.groupby("Category", as_index=False)
        .agg(
            Revenue=("Sales", "sum"),
            Profit=("Profit", "sum")
        )
    )

    st.dataframe(
        category_performance,
        use_container_width=True
    )

else:
    st.warning("Please upload a valid sales dataset.")

# STEP 46: BUSINESS GOAL TRACKING

st.header("🎯 Business Goal Tracking")

if not df.empty:

    st.write("Set your business revenue and profit targets.")

    col1, col2 = st.columns(2)

    with col1:
        revenue_target = st.number_input(
            "Revenue Target (Rs.)",
            min_value=1.0,
            value=500000.0,
            step=10000.0
        )

    with col2:
        profit_target = st.number_input(
            "Profit Target (Rs.)",
            min_value=1.0,
            value=100000.0,
            step=5000.0
        )

    actual_revenue = float(df["Sales"].sum())
    actual_profit = float(df["Profit"].sum())

    revenue_progress = min(actual_revenue / revenue_target, 1.0)
    profit_progress = min(actual_profit / profit_target, 1.0)

    st.subheader("Revenue Target Progress")

    st.progress(revenue_progress)

    st.write(
        f"Achieved: Rs. {actual_revenue:,.2f} "
        f" / Target: Rs. {revenue_target:,.2f}"
    )

    st.subheader("Profit Target Progress")

    st.progress(profit_progress)

    st.write(
        f"Achieved: Rs. {actual_profit:,.2f} "
        f" / Target: Rs. {profit_target:,.2f}"
    )

    if actual_revenue >= revenue_target:
        st.success("Revenue target achieved!")
    else:
        st.warning("Revenue target not yet achieved.")

    if actual_profit >= profit_target:
        st.success("Profit target achieved!")
    else:
        st.warning("Profit target not yet achieved.")

else:
    st.warning("Please upload a valid sales dataset.")

# STEP 47: CUSTOMER PURCHASE BEHAVIOUR ANALYTICS

st.header("👥 Customer Purchase Behaviour Analytics")

if not df.empty:

    customer_analysis = (
        df.groupby("Customer_ID")
        .agg(
            Total_Orders=("Order_ID", "nunique"),
            Total_Spending=("Sales", "sum"),
            Total_Profit=("Profit", "sum"),
            Total_Quantity=("Quantity", "sum")
        )
        .reset_index()
    )

    st.subheader("Customer Analysis")

    st.dataframe(
        customer_analysis.sort_values(
            "Total_Spending", ascending=False
        ),
        use_container_width=True
    )

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Repeat Customers",
            int((customer_analysis["Total_Orders"] > 1).sum())
        )

    with col2:
        st.metric(
            "Average Customer Spending",
            f"Rs. {customer_analysis['Total_Spending'].mean():,.2f}"
        )

    st.subheader("Top 5 Customers by Spending")

    top_customers = customer_analysis.nlargest(
        5, "Total_Spending"
    )

    import plotly.express as px

    fig = px.bar(
        top_customers,
        x="Customer_ID",
        y="Total_Spending",
        color="Total_Spending",
        title="Top 5 Customers by Revenue"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Customer Purchase Frequency")

    frequency = customer_analysis["Total_Orders"].value_counts().sort_index()

    st.bar_chart(frequency)

else:
    st.warning("Please upload a valid sales dataset.")

# STEP 48: AI BUSINESS DECISION SUPPORT SYSTEM

st.header("🧠 AI Business Decision Support")

if not df.empty:

    st.write(
        "Generate business decisions using your sales and profit data."
    )

    if st.button("Generate Business Decisions"):

        business_summary = f"""
        Revenue: Rs. {df['Sales'].sum():,.2f}
        Profit: Rs. {df['Profit'].sum():,.2f}
        Orders: {df['Order_ID'].nunique()}
        Customers: {df['Customer_ID'].nunique()}

        Product Performance:
        {df.groupby('Product')[['Sales', 'Profit']].sum().to_string()}

        Category Performance:
        {df.groupby('Category')[['Sales', 'Profit']].sum().to_string()}
        """

        decision_prompt = f"""
        You are an experienced Business Decision Support Assistant.

        Analyse this business data:
        {business_summary}

        Provide:
        1. Current business situation
        2. Main business problems
        3. Opportunities for growth
        4. Three practical business decisions
        5. Expected business benefits

        Use only the supplied data for factual claims.
        Clearly label suggestions as recommendations.
        Do not invent statistics.
        """

        try:
            with st.spinner("AI is preparing business decisions..."):

                response = requests.post(
                    "http://localhost:11434/api/generate",
                    json={
                        "model": "llama3.2:1b",
                        "prompt": decision_prompt,
                        "stream": False
                    },
                    timeout=180
                )

                response.raise_for_status()

                decision_result = response.json()["response"]

            st.subheader("AI Business Decisions")
            st.write(decision_result)

        except requests.exceptions.ConnectionError:
            st.error("Ollama is not running. Please start Ollama.")

        except requests.exceptions.RequestException as error:
            st.error(f"AI request failed: {error}")

else:
    st.warning("Please upload a valid sales dataset.")

# STEP 49: BUSINESS DATA EXPORT CENTRE

import pandas as pd
from io import BytesIO

st.header("📥 Business Data Export Centre")

if not df.empty:

    st.write("Download your business data in different formats.")

    st.subheader("Export Sales Data")

    csv_data = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="⬇ Download Sales Data CSV",
        data=csv_data,
        file_name="BizInsight_Sales_Data.csv",
        mime="text/csv"
    )

    excel_buffer = BytesIO()

    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl"
    ) as writer:

        df.to_excel(
            writer,
            sheet_name="Sales Data",
            index=False
        )

        product_summary = df.groupby(
            "Product"
        )[["Sales", "Profit"]].sum().reset_index()

        product_summary.to_excel(
            writer,
            sheet_name="Product Summary",
            index=False
        )

        category_summary = df.groupby(
            "Category"
        )[["Sales", "Profit"]].sum().reset_index()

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

    st.success("Your business data is ready to export!")

else:
    st.warning("Please upload a valid sales dataset.")

# STEP 50: USER ACTIVITY LOGS AND AUDIT MONITORING

import os
import pandas as pd
from datetime import datetime


st.header("📋 User Activity Logs")

LOG_FILE = "logs/activity_logs.csv"

os.makedirs("logs", exist_ok=True)

if not os.path.exists(LOG_FILE):
    pd.DataFrame(
        columns=["Timestamp", "Activity", "Details"]
    ).to_csv(LOG_FILE, index=False)


def log_activity(activity, details):
    new_log = pd.DataFrame([{
        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Activity": activity,
        "Details": details
    }])

    new_log.to_csv(
        LOG_FILE,
        mode="a",
        header=False,
        index=False
    )


if st.button("Log Dashboard Visit"):
    log_activity(
        "Dashboard Visit",
        "User opened the activity monitoring section"
    )
    st.success("Activity recorded successfully!")


if st.button("Log AI Analysis"):
    log_activity(
        "AI Analysis",
        "User requested business analysis"
    )
    st.success("AI activity recorded!")


if st.button("Log Report Download"):
    log_activity(
        "Report Download",
        "User requested a business report"
    )
    st.success("Report activity recorded!")


st.subheader("Activity History")

activity_df = pd.read_csv(LOG_FILE)

if not activity_df.empty:
    st.dataframe(
        activity_df,
        use_container_width=True
    )

    st.download_button(
        "⬇ Download Activity Logs",
        data=activity_df.to_csv(index=False),
        file_name="BizInsight_Activity_Logs.csv",
        mime="text/csv"
    )
else:
    st.info("No activities recorded yet.")

# STEP 51: SYSTEM HEALTH MONITORING

import os
import requests
import streamlit as st

st.header("🖥️ System Health Monitoring")

st.write("Check the status of BizInsight AI components.")

# Python status
st.success("Python environment is running")

# Dataset status
if "df" in globals() and not df.empty:
    st.success(f"Dataset loaded: {len(df)} records")
else:
    st.warning("No valid dataset loaded")

# Required columns
required_columns = [
    "Order_ID", "Date", "Product", "Category",
    "Customer_ID", "Quantity", "Sales", "Profit"
]

if "df" in globals() and not df.empty:
    missing = [
        col for col in required_columns
        if col not in df.columns
    ]

    if not missing:
        st.success("All required dataset columns are available")
    else:
        st.error(f"Missing columns: {missing}")

# Ollama status
try:
    response = requests.get(
        "http://localhost:11434/api/tags",
        timeout=5
    )

    if response.status_code == 200:
        st.success("Ollama AI service is running")
    else:
        st.warning("Ollama service returned an unexpected response")

except requests.exceptions.RequestException:
    st.error("Ollama AI service is unavailable")

# DuckDB status
try:
    import duckdb

    connection = duckdb.connect(database=":memory:")
    connection.execute("SELECT 1").fetchone()
    connection.close()

    st.success("DuckDB database is working")

except Exception as error:
    st.error(f"DuckDB error: {error}")




