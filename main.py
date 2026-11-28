
import streamlit as st

from pages.login import show_login
from pages.admin_dashboard import show_admin_dashboard
from pages.student_dashboard import show_student_dashboard


# PAGE CONFIGURATION
st.set_page_config(
    page_title="Smart Attendance Prediction System",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)


# SESSION INITIALIZATION
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False


# GLOBAL UI DESIGN
st.markdown("""
<style>

.stApp {
    background: linear-gradient(
        135deg,
        #0b1220 0%,
        #111c33 55%,
        #172b4d 100%
    );
    color: #f1f5f9;
}

/* SIDEBAR DESIGN */
[data-testid="stSidebar"] {
    background: #101b30;
    border-right: 1px solid #263b5c;
}

/* HIDE AUTOMATIC PAGE NAVIGATION */
[data-testid="stSidebarNav"] {
    display: none;
}

/* SIDEBAR TEXT */
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p {
    color: #f1f5f9;
}

/* BUTTON DESIGN */
.stButton > button {
    border-radius: 9px;
    font-weight: 600;
}

/* DIVIDER */
hr {
    border-color: #334155;
}

</style>
""", unsafe_allow_html=True)


# LOGIN PAGE
if not st.session_state["logged_in"]:
    show_login()
    st.stop()


# USER DETAILS
username = st.session_state.get("username", "")
role = st.session_state.get("role", "").lower()


# SIDEBAR
st.sidebar.title("Smart Attendance System")
st.sidebar.write(f"Welcome, {username}")
st.sidebar.write(f"Role: {role.capitalize()}")

st.sidebar.divider()


# LOGOUT BUTTON
if st.sidebar.button("Logout", use_container_width=True):

    st.session_state["logged_in"] = False

    st.session_state.pop("username", None)
    st.session_state.pop("role", None)
    st.session_state.pop("user_id", None)

    st.rerun()


# ROLE-BASED DASHBOARD
if role == "admin":

    show_admin_dashboard()

elif role == "teacher":

    show_admin_dashboard()

elif role == "student":

    show_student_dashboard()

else:

    st.error("Invalid User Role!")
