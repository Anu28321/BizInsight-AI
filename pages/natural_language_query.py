
import streamlit as st
import pandas as pd

st.title("💬 Natural Language Query")
st.write(
    "Ask questions about your business data using simple English."
)

# Load dataset
if "business_df" in st.session_state:
    df = st.session_state.business_df.copy()
else:
    df = pd.read_csv("data/sales_data.csv")

if df.empty:
    st.warning("No data available.")
    st.stop()

st.subheader("1. Your Business Dataset")
st.dataframe(df.head(10), use_container_width=True)

st.divider()

# Example questions
st.subheader("2. Example Questions")

examples = [
    "What is the total revenue?",
    "What is the total profit?",
    "Which product generated the highest sales?",
    "Which category performed best?",
    "What is the average sales?",
    "Show the top 5 products by sales."
]

for question in examples:
    st.write("• " + question)

st.divider()

# User question
st.subheader("3. Ask Your Question")

question = st.text_input(
    "Enter your business question",
    placeholder="Example: Which product generated the highest sales?"
)

def answer_question(question, data):

    q = question.lower().strip()

    if "sales" not in data.columns and "revenue" in q:
        return "The dataset does not contain a Sales column.", None

    if "Sales" in data.columns:

        if "total revenue" in q or "total sales" in q:
            value = data["Sales"].sum()
            return f"Total revenue is Rs. {value:,.2f}", None

        if "average sales" in q or "average revenue" in q:
            value = data["Sales"].mean()
            return f"Average sales is Rs. {value:,.2f}", None

        if "highest sales" in q or "top selling" in q:
            if "Product" not in data.columns:
                return "Product column is not available.", None

            result = (
                data.groupby("Product")["Sales"]
                .sum()
                .reset_index()
                .sort_values("Sales", ascending=False)
                .head(1)
            )

            product = result.iloc[0]["Product"]
            value = result.iloc[0]["Sales"]

            return (
                f"{product} generated the highest sales: Rs. {value:,.2f}",
                result
            )

        if "top" in q and "product" in q:
            if "Product" not in data.columns:
                return "Product column is not available.", None

            result = (
                data.groupby("Product")["Sales"]
                .sum()
                .reset_index()
                .sort_values("Sales", ascending=False)
                .head(5)
            )

            return "Here are the top products by sales.", result

        if "category" in q and (
            "best" in q or "highest" in q or "perform" in q
        ):
            if "Category" not in data.columns:
                return "Category column is not available.", None

            result = (
                data.groupby("Category")["Sales"]
                .sum()
                .reset_index()
                .sort_values("Sales", ascending=False)
            )

            best = result.iloc[0]

            return (
                f"{best['Category']} is the top category "
                f"with Rs. {best['Sales']:,.2f} in sales.",
                result
            )

    if "Profit" in data.columns:

        if "total profit" in q:
            value = data["Profit"].sum()
            return f"Total profit is Rs. {value:,.2f}", None

        if "average profit" in q:
            value = data["Profit"].mean()
            return f"Average profit is Rs. {value:,.2f}", None

        if "highest profit" in q:
            if "Product" not in data.columns:
                return "Product column is not available.", None

            result = (
                data.groupby("Product")["Profit"]
                .sum()
                .reset_index()
                .sort_values("Profit", ascending=False)
            )

            best = result.iloc[0]

            return (
                f"{best['Product']} has the highest profit: "
                f"Rs. {best['Profit']:,.2f}",
                result.head(5)
            )

    if "customer" in q and "Customer_ID" in data.columns:
        if "how many" in q or "total" in q or "count" in q:
            count = data["Customer_ID"].nunique()
            return f"There are {count} unique customers.", None

    if "order" in q or "orders" in q:
        return f"The dataset contains {len(data)} records.", None

    return (
        "I could not understand that question. "
        "Try one of the example questions above.",
        None
    )


if st.button("🔎 Ask BizInsight AI", use_container_width=True):

    if not question.strip():
        st.warning("Please enter a question.")
    else:
        answer, result = answer_question(question, df)

        st.session_state.nlq_answer = answer
        st.session_state.nlq_result = result

if "nlq_answer" in st.session_state:

    st.subheader("4. Answer")

    st.success(st.session_state.nlq_answer)

    result = st.session_state.nlq_result

    if result is not None:
        st.subheader("Query Results")
        st.dataframe(result, use_container_width=True)

        csv_data = result.to_csv(index=False).encode("utf-8")

        st.download_button(
            "📥 Download Query Result",
            data=csv_data,
            file_name="business_query_result.csv",
            mime="text/csv"
        )

st.caption(
    "Answers are generated using predefined question patterns "
    "and calculations from the current dataset."
)
