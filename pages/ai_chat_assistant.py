
import streamlit as st
import pandas as pd
import requests

st.title("🤖 AI Business Chat Assistant")
st.write("Chat with your business data using an AI language model.")

# Load dataset
if "business_df" in st.session_state:
    df = st.session_state.business_df.copy()
else:
    df = pd.read_csv("data/sales_data.csv")

if df.empty:
    st.warning("No business data available.")
    st.stop()

st.subheader("Business Data Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Total Records", len(df))
col2.metric("Total Columns", len(df.columns))

if "Sales" in df.columns:
    col3.metric("Total Revenue", f"Rs. {df['Sales'].sum():,.0f}")
else:
    col3.metric("Total Columns", len(df.columns))

# Prepare business context
data_preview = df.head(30).to_string(index=False)

numeric_summary = df.describe().to_string()

business_context = f"""
You are BizInsight AI, a business intelligence assistant.

Answer questions using only the business data provided below.

If the data does not contain the answer, clearly say that the
available dataset does not provide enough information.

Do not invent business figures or facts.

BUSINESS DATA:
{data_preview}

NUMERIC DATA SUMMARY:
{numeric_summary}
"""

st.divider()

st.subheader("Ask Your Business Question")

# Initialize chat history
if "business_chat_history" not in st.session_state:
    st.session_state.business_chat_history = []

# Display previous messages
for message in st.session_state.business_chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
user_question = st.chat_input(
    "Ask something about your business data..."
)

if user_question:

    st.session_state.business_chat_history.append({
        "role": "user",
        "content": user_question
    })

    with st.chat_message("user"):
        st.markdown(user_question)

    with st.chat_message("assistant"):

        with st.spinner("BizInsight AI is analyzing your data..."):

            try:
                conversation = ""

                for message in st.session_state.business_chat_history[-8:]:
                    conversation += (
                        f"{message['role'].upper()}: "
                        f"{message['content']}\n"
                    )

                prompt = f"""
{business_context}

CONVERSATION:
{conversation}

Provide a clear, useful business answer.
Use simple language and explain calculations when relevant.
"""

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

                answer = response.json().get(
                    "response",
                    "No response received from the AI model."
                )

                st.markdown(answer)

                st.session_state.business_chat_history.append({
                    "role": "assistant",
                    "content": answer
                })

            except requests.exceptions.ConnectionError:
                answer = (
                    "Cannot connect to Ollama. "
                    "Please start Ollama and try again."
                )
                st.error(answer)

            except requests.exceptions.Timeout:
                answer = (
                    "The AI response took too long. "
                    "Please try again."
                )
                st.error(answer)

            except Exception as error:
                answer = f"An error occurred: {error}"
                st.error(answer)

# Clear conversation
if st.button("🗑️ Clear Chat History"):
    st.session_state.business_chat_history = []
    st.rerun()

st.caption(
    "AI-generated responses may contain errors. "
    "Verify important business decisions against the original data."
)
