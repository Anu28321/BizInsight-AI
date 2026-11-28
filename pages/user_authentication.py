
import streamlit as st

st.title("🔐 User Authentication & Role Management")
st.write("Demonstration of role-based access in BizInsight AI.")

# Demo accounts
USERS = {
    "admin": {
        "password": "admin123",
        "role": "Admin"
    },
    "analyst": {
        "password": "analyst123",
        "role": "Analyst"
    },
    "viewer": {
        "password": "viewer123",
        "role": "Viewer"
    }
}

# Initialize session
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    st.subheader("User Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        user = USERS.get(username)

        if user and user["password"] == password:
            st.session_state.logged_in = True
            st.session_state.username = username
            st.session_state.role = user["role"]
            st.success("Login successful!")
            st.rerun()
        else:
            st.error("Invalid username or password.")

else:
    username = st.session_state.username
    role = st.session_state.role

    st.success(f"Welcome, {username}!")
    st.info(f"Your role: {role}")

    st.subheader("Access Permissions")

    permissions = {
        "Admin": [
            "Dashboard",
            "Sales Analytics",
            "Forecasting",
            "AI Insights",
            "SQL Explorer",
            "Export Centre",
            "System Monitoring"
        ],
        "Analyst": [
            "Dashboard",
            "Sales Analytics",
            "Forecasting",
            "AI Insights"
        ],
        "Viewer": [
            "Dashboard",
            "Data Visualization"
        ]
    }

    for page in permissions[role]:
        st.write("✅", page)

    st.divider()

    if st.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.pop("username", None)
        st.session_state.pop("role", None)
        st.rerun()
