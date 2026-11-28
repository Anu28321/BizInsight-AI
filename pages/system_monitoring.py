
import streamlit as st
import pandas as pd
from datetime import datetime

st.title("🖥️ System Monitoring & Activity Logs")
st.write("Monitor platform activities and system information.")

# Initialize activity logs
if "activity_logs" not in st.session_state:
    st.session_state.activity_logs = []

def log_activity(activity, details):
    st.session_state.activity_logs.append({
        "Time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Activity": activity,
        "Details": details,
        "Status": "Success"
    })

# Record page visit
if "monitoring_visited" not in st.session_state:
    log_activity("System Monitoring", "Monitoring page opened")
    st.session_state.monitoring_visited = True

logs = st.session_state.activity_logs
df = pd.DataFrame(logs)

# Metrics
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Activities", len(df))

with col2:
    st.metric("Successful Activities", 
              len(df[df["Status"] == "Success"]) if not df.empty else 0)

with col3:
    st.metric("System Status", "Running 🟢")

st.divider()

# Manual activity logger
st.subheader("📝 Record Activity")

activity = st.selectbox(
    "Select Activity",
    [
        "Dashboard Viewed",
        "Dataset Uploaded",
        "AI Insights Viewed",
        "SQL Query Executed",
        "Report Downloaded"
    ]
)

details = st.text_input("Activity Details")

if st.button("Record Activity"):
    log_activity(activity, details or "No additional details")
    st.success("Activity recorded successfully!")
    st.rerun()

st.divider()

# Activity history
st.subheader("📋 Activity History")

if not df.empty:
    st.dataframe(df, use_container_width=True)

    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Activity Logs",
        data=csv,
        file_name="bizinsight_activity_logs.csv",
        mime="text/csv"
    )

    if st.button("Clear Activity Logs"):
        st.session_state.activity_logs = []
        st.rerun()
else:
    st.info("No activities recorded yet.")
