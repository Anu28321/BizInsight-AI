
import streamlit as st

st.set_page_config(

    page_title="BizInsight AI",
    page_icon="📊",
    layout="wide"
)
with open("assets/style.css", encoding="utf-8") as f:
    st.markdown(
        f"<style>{f.read()}</style>",
        unsafe_allow_html=True
    )
    
dashboard = st.Page(
    "pages/dashboard.py",
    title="Dashboard",
    icon="📊",
    default=True
)

sales = st.Page(
    "pages/sales_analytics.py",
    title="Sales Analytics",
    icon="📈"
)
forecast = st.Page(
    "pages/forecasting.py",
    title="Forecasting & ML",
    icon="🤖"
)
ai_insights = st.Page(
    "pages/ai_insights.py",
    title="AI Insights",
    icon="🧠"
)
sql_page = st.Page(
    "pages/sql_explorer.py",
    title="SQL Explorer",
    icon="🗄️"
)
export_page = st.Page(
    "pages/export_centre.py",
    title="Export Centre",
    icon="📥"
)
pdf_page = st.Page(
    "pages/pdf_report.py",
    title="PDF Report",
    icon="📄"
)
upload_page = st.Page(
    "pages/data_upload.py",
    title="Data Upload & Cleaning",
    icon="📂"
)
visualization_page = st.Page(
    "pages/data_visualization.py",
    title="Data Visualization",
    icon="📊"
)
quality_page = st.Page(
    "pages/data_quality.py",
    title="Data Quality Monitor",
    icon="🔍"
)
customer_page = st.Page(
    "pages/customer_analytics.py",
    title="Customer Analytics",
    icon="👥"
)
anomaly_page = st.Page(
    "pages/anomaly_detection.py",
    title="Anomaly Detection",
    icon="🚨"
)
recommendations_page = st.Page(
    "pages/recommendations.py",
    title="Business Recommendations",
    icon="🧠"
)
nlq_page = st.Page(
    "pages/natural_language_query.py",
    title="Ask Your Data",
    icon="💬"
)
monitoring = st.Page(
    "pages/system_monitoring.py",
    title="System Monitoring",
    icon="🖥️"
)
authentication = st.Page(
    "pages/user_authentication.py",
    title="User Authentication",
    icon="🔐"
)
kpi_page = st.Page(
    "pages/kpi_tracker.py",
    title="KPI Performance Tracker",
    icon="🎯"
)
smart_recommendations = st.Page(
    "pages/smart_recommendations.py",
    title="Smart Recommendations",
    icon="🧠"
)

# Initialize user role
role = st.session_state.get("role", "Viewer")

# Select pages based on login status
if not st.session_state.get("logged_in", False):

    allowed_pages = [authentication]

else:

    admin_pages = [
        dashboard,
        sales,
        forecast,
        ai_insights,
        sql_page,
        export_page,
        pdf_page,
        upload_page,
        visualization_page,
        quality_page,
        customer_page,
        anomaly_page,
        recommendations_page,
        nlq_page,
        monitoring,
        kpi_page,
        smart_recommendations,
    ]

    analyst_pages = [
        dashboard,
        sales,
        forecast,
        ai_insights,
        visualization_page,
        customer_page,
        anomaly_page,
        recommendations_page,
        nlq_page,
        kpi_page,
        smart_recommendations,
    ]

    viewer_pages = [
        dashboard,
        visualization_page,
    ]

    if role == "Admin":
        allowed_pages = admin_pages

    elif role == "Analyst":
        allowed_pages = analyst_pages

    else:
        allowed_pages = viewer_pages

    allowed_pages.append(authentication)

# Create navigation
navigation = st.navigation(
    allowed_pages,
    position="sidebar"
)

navigation.run()

