
import streamlit as st
import hashlib
import secrets

from database.db_connection import get_connection


def apply_teacher_style():

    st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #0b1220, #111c30);
        color: #e5edf8;
    }

    [data-testid="stSidebar"] {
        background: #111c30;
        border-right: 1px solid #263852;
    }

    h1, h2, h3 {
        color: #f1f5f9 !important;
    }

    [data-testid="stMetric"] {
        background: #1b2b45;
        border: 1px solid #304766;
        padding: 18px;
        border-radius: 12px;
    }

    .teacher-header {
        background: linear-gradient(120deg, #1e3a5f, #1d4ed8);
        padding: 25px;
        border-radius: 15px;
        margin-bottom: 25px;
    }

    .teacher-header h2 {
        color: white !important;
        margin-bottom: 5px;
    }

    .teacher-header p {
        color: #dbeafe;
    }
    </style>
    """, unsafe_allow_html=True)


def hash_password(password):

    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        200000
    ).hex()

    return f"{salt}${password_hash}"


def show_teacher_management():

    role = st.session_state.get("role", "").lower()

    if role != "admin":
        st.error("Access Denied! Only Admin can manage teachers.")
        return

    apply_teacher_style()

    st.markdown("""
    <div class="teacher-header">
        <h2>Teacher Management</h2>
        <p>Create and manage teacher login accounts.</p>
    </div>
    """, unsafe_allow_html=True)

    connection = get_connection()

    if connection is None:
        st.error("Database Connection Failed!")
        return

    cursor = connection.cursor(dictionary=True)

    try:

        # CREATE TEACHER ACCOUNT
        st.subheader("Create Teacher Account")

        with st.form("create_teacher_form"):

            username = st.text_input(
                "Teacher Username",
                placeholder="Enter teacher username"
            ).strip()

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter password"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
                placeholder="Re-enter password"
            )

            submit = st.form_submit_button(
                "Create Teacher Account",
                use_container_width=True
            )

            if submit:

                if not username or not password or not confirm_password:
                    st.error("Please fill all fields.")

                elif len(username) < 3:
                    st.error("Username must contain at least 3 characters.")

                elif len(password) < 8:
                    st.error("Password must contain at least 8 characters.")

                elif password != confirm_password:
                    st.error("Passwords do not match.")

                else:

                    cursor.execute(
                        "SELECT user_id FROM users WHERE username = %s",
                        (username,)
                    )

                    existing_user = cursor.fetchone()

                    if existing_user:
                        st.error("This username already exists.")

                    else:

                        password_hash = hash_password(password)

                        cursor.execute("""
                            INSERT INTO users
                            (username, password_hash, role)
                            VALUES (%s, %s, 'teacher')
                        """, (username, password_hash))

                        connection.commit()

                        st.success(
                            f"Teacher account '{username}' created successfully!"
                        )

        st.divider()

        # TEACHER LIST
        st.subheader("Registered Teachers")

        cursor.execute("""
            SELECT user_id, username, role
            FROM users
            WHERE role = 'teacher'
            ORDER BY user_id DESC
        """)

        teachers = cursor.fetchall()

        total_teachers = len(teachers)

        st.metric("Total Teachers", total_teachers)

        if teachers:

            st.dataframe(
                teachers,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No teacher accounts have been created yet.")

    except Exception as error:

        connection.rollback()
        st.error(f"Teacher Management Error: {error}")

    finally:

        cursor.close()
        connection.close()
