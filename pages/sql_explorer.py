
import streamlit as st
import pandas as pd
import duckdb

st.title("🗄️ Business Data SQL Explorer")
st.write("Explore your business dataset using SQL queries.")

# Load dataset
if "business_df" not in st.session_state:
    st.session_state.business_df = pd.read_csv("data/sales_data.csv")

df = st.session_state.business_df.copy()

if df.empty:
    st.warning("No business data available.")
    st.stop()

# Display available columns
st.header("📋 Available Dataset")
st.dataframe(df, width="stretch")

st.subheader("Database Information")
st.write("SQL Table Name: `sales_data`")
st.write("Database Engine: DuckDB")
st.write(f"Total Records: {len(df)}")

st.divider()

# SQL Explorer
st.header("💻 Execute SQL Queries")

default_query = """SELECT
    Product,
    SUM(Sales) AS Total_Sales,
    SUM(Profit) AS Total_Profit
FROM sales_data
GROUP BY Product
ORDER BY Total_Sales DESC"""

sql_query = st.text_area(
    "Enter your SQL query:",
    value=default_query,
    height=180
)

if st.button("▶ Execute SQL", type="primary"):
    if sql_query.strip():
        try:
            con = duckdb.connect(database=":memory:")
            con.register("sales_data", df)

            result = con.execute(sql_query).df()

            st.success("SQL query executed successfully!")

            st.subheader("Query Results")
            st.dataframe(result, width="stretch")

            st.metric("Rows Returned", len(result))

            if not result.empty:
                csv_result = result.to_csv(index=False).encode("utf-8")

                st.download_button(
                    "📥 Download Query Results",
                    data=csv_result,
                    file_name="BizInsight_SQL_Results.csv",
                    mime="text/csv"
                )

            con.close()

        except Exception as error:
            st.error(f"SQL Error: {error}")
    else:
        st.warning("Please enter a SQL query.")

st.divider()

# Sample queries
st.header("💡 Sample SQL Queries")

queries = {
    "Total Revenue": "SELECT SUM(Sales) AS Total_Revenue FROM sales_data",
    "Total Profit": "SELECT SUM(Profit) AS Total_Profit FROM sales_data",
    "Top Selling Products": """
SELECT Product, SUM(Sales) AS Revenue
FROM sales_data
GROUP BY Product
ORDER BY Revenue DESC
""",
    "Category Performance": """
SELECT Category, SUM(Sales) AS Revenue,
SUM(Profit) AS Profit
FROM sales_data
GROUP BY Category
"""
}

for name, query in queries.items():
    with st.expander(name):
        st.code(query, language="sql")
