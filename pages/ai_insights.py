
import streamlit as st
import pandas as pd
import requests

st.title("🤖 AI Insights & GenAI Assistant")
st.write("Understand your business performance and get AI-powered recommendations.")

# Load business dataset
if "business_df" not in st.session_state:
    st.session_state.business_df = pd.read_csv("data/sales_data.csv")

df = st.session_state.business_df.copy()

if df.empty:
    st.warning("Please upload a valid sales dataset.")
    st.stop()

# Business summary
st.header("📊 Business Summary")

revenue = df["Sales"].sum()
profit = df["Profit"].sum()
orders = df["Order_ID"].nunique()
customers = df["Customer_ID"].nunique()

product_sales = df.groupby("Product")["Sales"].sum()
category_sales = df.groupby("Category")["Sales"].sum()

best_product = product_sales.idxmax()
lowest_product = product_sales.idxmin()
best_category = category_sales.idxmax()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Revenue", f"₹{revenue:,.0f}")
c2.metric("Total Profit", f"₹{profit:,.0f}")
c3.metric("Total Orders", orders)
c4.metric("Customers", customers)

st.divider()

# Business observations
st.header("🔍 Business Observations")

st.write(f"🏆 Best-selling product: **{best_product}**")
st.write(f"📦 Lowest-selling product: **{lowest_product}**")
st.write(f"🏷️ Best-performing category: **{best_category}**")

if profit > 0:
    st.success("Your business is generating an overall profit.")
elif profit < 0:
    st.warning("Your business is experiencing an overall loss.")
else:
    st.info("Your business is at the break-even point.")

st.divider()

# Recommendations
st.header("💡 Business Recommendations")

recommendations = [
    f"Promote {best_product}, which has the highest sales.",
    f"Review customer demand for {lowest_product}, which has the lowest sales.",
    f"Explore growth opportunities in the {best_category} category.",
    "Monitor operating costs and profit margins regularly."
]

for i, item in enumerate(recommendations, 1):
    st.info(f"{i}. {item}")

st.divider()

# GenAI assistant
st.header("🧠 GenAI Business Intelligence Assistant")
st.write("Ask questions about your business data.")

question = st.text_input(
    "Enter your business question",
    placeholder="How can I improve my business profit?"
)

if st.button("✨ Generate AI Insights"):
    if not question.strip():
        st.warning("Please enter a business question.")
    else:
        business_data = f"""
        Total Revenue: ₹{revenue:,.2f}
        Total Profit: ₹{profit:,.2f}
        Total Orders: {orders}
        Total Customers: {customers}

        Product Sales:
        {product_sales.to_string()}

        Category Sales:
        {category_sales.to_string()}
        """

        prompt = f"""
        You are a Business Intelligence Assistant.

        Analyse the following business data:
        {business_data}

        User Question: {question}

        Provide:
        1. Business observations
        2. Important findings
        3. Practical recommendations

        Use only the supplied data for factual claims.
        Do not invent facts or statistics.
        """

        try:
            with st.spinner("AI is analysing your business data..."):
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

            st.subheader("✨ AI-Generated Business Insights")
            st.write(result)

            st.session_state["ai_business_insights"] = result

        except requests.exceptions.ConnectionError:
            st.error("Ollama is not running. Please start Ollama.")

        except requests.exceptions.RequestException as error:
            st.error(f"AI request failed: {error}")

st.divider()

# Download summary
st.header("📥 Download Business Summary")

summary = f"""
BIZINSIGHT AI - BUSINESS SUMMARY

Total Revenue: ₹{revenue:,.2f}
Total Profit: ₹{profit:,.2f}
Total Orders: {orders}
Total Customers: {customers}

Best Selling Product: {best_product}
Best Performing Category: {best_category}

Product Sales:
{product_sales.to_string()}

Category Sales:
{category_sales.to_string()}
"""

st.download_button(
    "Download Business Summary",
    data=summary,
    file_name="BizInsight_AI_Summary.txt",
    mime="text/plain"
)
