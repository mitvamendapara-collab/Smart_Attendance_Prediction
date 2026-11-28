
import streamlit as st
import hashlib
import hmac

from database.db_connection import get_connection


def verify_password(password, stored_password):
    """Verify password using PBKDF2 hashing."""

    try:
        salt, saved_hash = stored_password.split("$")

        password_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            200000
        ).hex()

        return hmac.compare_digest(password_hash, saved_hash)

    except (ValueError, AttributeError):
        return False


def show_login():

    # Custom Login Page Styling
    st.markdown("""
        <style>
        .stApp {
            background:
                radial-gradient(circle at top left, #172d50 0%, transparent 40%),
                linear-gradient(135deg, #080f1e, #101c32, #0b1425);
        }

        .block-container {
            max-width: 1100px;
            padding-top: 5rem;
            padding-bottom: 3rem;
        }

        [data-testid="stHeader"] {
            background: transparent;
        }

        .login-heading {
            text-align: center;
            color: #f8fafc;
            font-size: 38px;
            font-weight: 800;
            margin-bottom: 8px;
        }

        .login-subheading {
            text-align: center;
            color: #60a5fa;
            font-size: 16px;
            margin-bottom: 12px;
            letter-spacing: 2px;
            font-weight: 600;
        }

        .login-description {
            text-align: center;
            color: #a8b7cc;
            font-size: 14px;
            margin-bottom: 30px;
        }

        div[data-testid="stForm"] {
            background: rgba(25, 40, 65, 0.88);
            border: 1px solid #304767;
            border-radius: 18px;
            padding: 30px;
            box-shadow: 0 15px 45px rgba(0, 0, 0, 0.3);
        }

        div[data-testid="stTextInput"] label,
        div[data-testid="stSelectbox"] label {
            color: #e2e8f0 !important;
            font-weight: 600;
        }

        div[data-testid="stTextInput"] input {
            background-color: #111d30;
            color: white;
            border: 1px solid #3b526f;
            border-radius: 9px;
        }

        div[data-testid="stSelectbox"] div[data-baseweb="select"] {
            background-color: #111d30;
            border-radius: 9px;
        }

        div[data-testid="stFormSubmitButton"] button {
            width: 100%;
            background: linear-gradient(90deg, #2563eb, #0891b2);
            color: white;
            border: none;
            border-radius: 9px;
            height: 45px;
            font-weight: 700;
            margin-top: 15px;
        }

        div[data-testid="stFormSubmitButton"] button:hover {
            background: linear-gradient(90deg, #1d4ed8, #0e7490);
            color: white;
            border: none;
        }

        .login-footer {
            text-align: center;
            color: #8294ad;
            font-size: 12px;
            margin-top: 28px;
        }
        </style>
    """, unsafe_allow_html=True)

    # Centered Login Layout
    left, center, right = st.columns([1, 1.5, 1])

    with center:

        st.markdown("""
            <div class="login-heading">
                Smart Attendance
            </div>
            <div class="login-subheading">
                PREDICTION SYSTEM
            </div>
            <div class="login-description">
                Intelligent Attendance Management Portal
            </div>
        """, unsafe_allow_html=True)

        with st.form("login_form"):

            st.markdown(
                "### Welcome Back",
            )

            st.caption("Please enter your account details to continue.")

            username = st.text_input(
                "Username",
                placeholder="Enter your username"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password"
            )

            role = st.selectbox(
                "Login As",
                ["Admin", "Teacher", "Student"]
            )

            submitted = st.form_submit_button("LOGIN →")

        if submitted:

            if not username.strip() or not password:
                st.warning("Please enter both username and password.")

            else:

                connection = get_connection()

                if connection is None:
                    st.error("Database Connection Failed!")

                else:
                    cursor = None

                    try:
                        cursor = connection.cursor()

                        cursor.execute(
                            """
                            SELECT user_id, username, password_hash, role
                            FROM users
                            WHERE username = %s AND role = %s
                            """,
                            (username.strip(), role.lower())
                        )

                        user = cursor.fetchone()

                        if user and verify_password(password, user[2]):

                            st.session_state["logged_in"] = True
                            st.session_state["user_id"] = user[0]
                            st.session_state["username"] = user[1]
                            st.session_state["role"] = user[3]

                            st.success("Login Successful!")
                            st.rerun()

                        else:
                            st.error("Invalid Username or Password!")

                    except Exception as error:
                        st.error(f"Login Error: {error}")

                    finally:

                        if cursor is not None:
                            cursor.close()

                        connection.close()

        st.markdown("""
            <div class="login-footer">
                Smart Attendance Prediction System
                <br>
                AI-Based Attendance Management
            </div>
        """, unsafe_allow_html=True)
