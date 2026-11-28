
import streamlit as st
import re

from database.db_connection import get_connection


# -----------------------------------------
# SUBJECT VALIDATION
# -----------------------------------------

def validate_subject_name(name):

    if not name.strip():
        return False

    if not re.search(r"[A-Za-z]", name):
        return False

    if not re.fullmatch(
        r"[A-Za-z0-9 &().,+/-]+",
        name.strip()
    ):
        return False

    return True


# -----------------------------------------
# UI STYLING
# -----------------------------------------

def apply_subject_style():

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

    [data-testid="stSidebar"] * {
        color: #e2e8f0;
    }

    h1, h2, h3 {
        color: #f1f5f9 !important;
        font-weight: 700 !important;
    }

    [data-testid="stMetric"] {
        background: linear-gradient(145deg, #1b2b45, #17243a);
        border: 1px solid #304766;
        padding: 18px;
        border-radius: 14px;
    }

    [data-testid="stMetricValue"] {
        color: #60a5fa !important;
        font-weight: 800;
    }

    [data-testid="stMetricLabel"] {
        color: #a9bdd8 !important;
    }

    [data-testid="stTextInput"] input {
        background: #17243a;
        color: white;
        border: 1px solid #304766;
        border-radius: 8px;
    }

    [data-testid="stSelectbox"] > div > div {
        background: #17243a;
        border-radius: 8px;
    }

    [data-testid="stForm"] {
        background: #142239;
        border: 1px solid #304766;
        padding: 24px;
        border-radius: 14px;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #304766;
        border-radius: 12px;
    }

    [data-testid="stExpander"] {
        background: #17243a;
        border: 1px solid #304766;
        border-radius: 10px;
    }

    .subject-header {
        background: linear-gradient(120deg, #1e3a5f, #1d4ed8);
        padding: 28px 30px;
        border-radius: 16px;
        margin-bottom: 25px;
        border: 1px solid #3b82f6;
    }

    .subject-label {
        color: #bfdbfe;
        font-size: 13px;
        letter-spacing: 2px;
        font-weight: 600;
    }

    .subject-title {
        color: white;
        font-size: 30px;
        font-weight: 800;
        margin: 8px 0;
    }

    .subject-description {
        color: #dbeafe;
        font-size: 14px;
        margin: 0;
    }

    hr {
        border-color: #304766;
    }

    </style>
    """, unsafe_allow_html=True)


def show_subject_header(title, description):

    st.markdown(f"""
    <div class="subject-header">
        <div class="subject-label">
            SMART ATTENDANCE SYSTEM
        </div>
        <div class="subject-title">
            {title}
        </div>
        <p class="subject-description">
            {description}
        </p>
    </div>
    """, unsafe_allow_html=True)


# -----------------------------------------
# SUBJECT MANAGEMENT
# -----------------------------------------

def show_subject_management():

    role = st.session_state.get("role", "").lower()

    apply_subject_style()

    # Admin-only access protection
    if role != "admin":

        st.error(
            "Access Denied! Only Admin can manage subjects."
        )
        return

    show_subject_header(
        "Subject Management",
        "Manage semester-wise subjects and academic records."
    )

    # Sidebar
    st.sidebar.title("SUBJECT MANAGEMENT")

    st.sidebar.write(
        f"Welcome, {st.session_state.get('username', '')}"
    )

    st.sidebar.write("Role: Administrator")

    menu = st.sidebar.selectbox(
        "Subject Menu",
        [
            "Add Subject",
            "View Subjects",
            "Edit Subject",
            "Delete Subject"
        ]
    )

    connection = get_connection()

    if connection is None:

        st.error("Database Connection Failed!")
        return

    cursor = connection.cursor(dictionary=True)

    try:

        # Load Semesters
        cursor.execute(
            """
            SELECT semester_id, semester_name
            FROM semesters
            ORDER BY semester_id
            """
        )

        semesters = cursor.fetchall()

        semester_options = {
            item["semester_name"]: item["semester_id"]
            for item in semesters
        }

        # ---------------------------------
        # ADD SUBJECT
        # ---------------------------------

        if menu == "Add Subject":

            st.subheader("Add New Subject")

            st.caption(
                "Add a subject and assign it to the correct semester."
            )

            if not semesters:

                st.warning("No semesters found!")

            else:

                with st.form("add_subject_form"):

                    st.markdown("### Subject Information")

                    subject_name = st.text_input(
                        "Subject Name",
                        placeholder="Enter subject name"
                    )

                    semester_name = st.selectbox(
                        "Select Semester",
                        list(semester_options.keys())
                    )

                    submit = st.form_submit_button(
                        "Add Subject",
                        use_container_width=True
                    )

                    if submit:

                        if not validate_subject_name(subject_name):

                            st.warning(
                                "Enter a valid subject name using letters, "
                                "numbers or common symbols."
                            )

                        else:

                            cursor.execute(
                                """
                                SELECT subject_id
                                FROM subjects
                                WHERE LOWER(subject_name) = LOWER(%s)
                                AND semester_id = %s
                                """,
                                (
                                    subject_name.strip(),
                                    semester_options[semester_name]
                                )
                            )

                            existing = cursor.fetchone()

                            if existing:

                                st.warning(
                                    "Subject already exists in this semester."
                                )

                            else:

                                cursor.execute(
                                    """
                                    INSERT INTO subjects
                                    (subject_name, semester_id)
                                    VALUES (%s, %s)
                                    """,
                                    (
                                        subject_name.strip(),
                                        semester_options[semester_name]
                                    )
                                )

                                connection.commit()

                                st.success(
                                    "Subject Added Successfully!"
                                )

        # ---------------------------------
        # VIEW SUBJECTS
        # ---------------------------------

        elif menu == "View Subjects":

            st.subheader("All Subject Records")

            st.caption(
                "Search and view subjects semester-wise."
            )

            col1, col2 = st.columns(2)

            with col1:

                search_text = st.text_input(
                    "Search Subject",
                    placeholder="Enter subject name"
                )

            with col2:

                selected_semester = st.selectbox(
                    "Filter by Semester",
                    ["All Semesters"] + list(
                        semester_options.keys()
                    )
                )

            query = """
                SELECT
                    s.subject_id,
                    s.subject_name,
                    sem.semester_name
                FROM subjects s
                JOIN semesters sem
                    ON s.semester_id = sem.semester_id
            """

            conditions = []
            params = []

            if selected_semester != "All Semesters":

                conditions.append("s.semester_id = %s")

                params.append(
                    semester_options[selected_semester]
                )

            if search_text.strip():

                conditions.append(
                    "s.subject_name LIKE %s"
                )

                params.append(
                    f"%{search_text.strip()}%"
                )

            if conditions:

                query += " WHERE " + " AND ".join(conditions)

            query += """
                ORDER BY s.semester_id, s.subject_name
            """

            cursor.execute(query, tuple(params))

            records = cursor.fetchall()

            if records:

                st.divider()

                st.metric(
                    "Total Subjects Found",
                    len(records)
                )

                display_data = []

                for record in records:

                    display_data.append({
                        "Subject ID": record["subject_id"],
                        "Subject Name": record["subject_name"],
                        "Semester": record["semester_name"]
                    })

                st.dataframe(
                    display_data,
                    use_container_width=True,
                    hide_index=True
                )

                st.subheader("Subject Details")

                for record in records:

                    with st.expander(
                        f"{record['subject_name']} - "
                        f"{record['semester_name']}"
                    ):

                        col1, col2 = st.columns(2)

                        col1.write(
                            f"**Subject ID:** {record['subject_id']}"
                        )

                        col2.write(
                            f"**Semester:** {record['semester_name']}"
                        )

            else:

                st.info("No matching subjects found.")

        # ---------------------------------
        # EDIT SUBJECT
        # ---------------------------------

        elif menu == "Edit Subject":

            st.subheader("Update Subject Details")

            st.caption(
                "Select a subject to update its name or semester."
            )

            cursor.execute(
                """
                SELECT
                    subject_id,
                    subject_name,
                    semester_id
                FROM subjects
                ORDER BY subject_id
                """
            )

            subjects = cursor.fetchall()

            if subjects and semesters:

                subject_options = {
                    f"{item['subject_name']} (ID: {item['subject_id']})": item
                    for item in subjects
                }

                selected_name = st.selectbox(
                    "Select Subject",
                    list(subject_options.keys())
                )

                selected_subject = subject_options[selected_name]

                current_semester = next(
                    (
                        name
                        for name, sid in semester_options.items()
                        if sid == selected_subject["semester_id"]
                    ),
                    list(semester_options.keys())[0]
                )

                st.divider()

                with st.form("edit_subject_form"):

                    st.markdown("### Edit Subject Information")

                    new_subject_name = st.text_input(
                        "Subject Name",
                        value=selected_subject["subject_name"]
                    )

                    new_semester = st.selectbox(
                        "Semester",
                        list(semester_options.keys()),
                        index=list(semester_options.keys()).index(
                            current_semester
                        )
                    )

                    update = st.form_submit_button(
                        "Update Subject",
                        use_container_width=True
                    )

                    if update:

                        if not validate_subject_name(new_subject_name):

                            st.warning(
                                "Please enter a valid subject name."
                            )

                        else:

                            cursor.execute(
                                """
                                SELECT subject_id
                                FROM subjects
                                WHERE LOWER(subject_name) = LOWER(%s)
                                AND semester_id = %s
                                AND subject_id != %s
                                """,
                                (
                                    new_subject_name.strip(),
                                    semester_options[new_semester],
                                    selected_subject["subject_id"]
                                )
                            )

                            existing = cursor.fetchone()

                            if existing:

                                st.warning(
                                    "Another subject with this name already "
                                    "exists in the selected semester."
                                )

                            else:

                                cursor.execute(
                                    """
                                    UPDATE subjects
                                    SET subject_name = %s,
                                        semester_id = %s
                                    WHERE subject_id = %s
                                    """,
                                    (
                                        new_subject_name.strip(),
                                        semester_options[new_semester],
                                        selected_subject["subject_id"]
                                    )
                                )

                                connection.commit()

                                st.success(
                                    "Subject Updated Successfully!"
                                )

            else:

                st.info("No subjects or semesters found.")

        # ---------------------------------
        # DELETE SUBJECT
        # ---------------------------------

        elif menu == "Delete Subject":

            st.subheader("Delete Subject Record")

            st.caption(
                "Review the selected subject before deleting it."
            )

            cursor.execute(
                """
                SELECT
                    subject_id,
                    subject_name,
                    semester_id
                FROM subjects
                ORDER BY subject_id
                """
            )

            subjects = cursor.fetchall()

            if subjects:

                subject_options = {
                    f"{item['subject_name']} (ID: {item['subject_id']})": item
                    for item in subjects
                }

                selected_name = st.selectbox(
                    "Select Subject to Delete",
                    list(subject_options.keys())
                )

                selected_subject = subject_options[selected_name]

                st.divider()

                st.warning(
                    f"You selected: {selected_subject['subject_name']}"
                )

                cursor.execute(
                    """
                    SELECT COUNT(*) AS total
                    FROM attendance
                    WHERE subject_id = %s
                    """,
                    (selected_subject["subject_id"],)
                )

                attendance_count = cursor.fetchone()["total"]

                if attendance_count > 0:

                    st.error(
                        f"This subject has {attendance_count} attendance "
                        "records. Delete is blocked to protect existing "
                        "attendance data."
                    )

                else:

                    confirm = st.checkbox(
                        "I confirm that I want to permanently delete this subject."
                    )

                    if st.button(
                        "Delete Subject",
                        type="primary",
                        use_container_width=True
                    ):

                        if confirm:

                            cursor.execute(
                                """
                                DELETE FROM subjects
                                WHERE subject_id = %s
                                """,
                                (selected_subject["subject_id"],)
                            )

                            connection.commit()

                            st.success(
                                "Subject Deleted Successfully!"
                            )

                        else:

                            st.warning(
                                "Please confirm before deleting."
                            )

            else:

                st.info(
                    "No subject records available."
                )

    except Exception as error:

        connection.rollback()

        st.error(
            f"Subject Management Error: {error}"
        )

    finally:

        cursor.close()
        connection.close()


if __name__ == "__main__":

    show_subject_management()
