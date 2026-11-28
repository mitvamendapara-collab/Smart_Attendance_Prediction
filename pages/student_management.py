
import streamlit as st
import hashlib
import secrets
import re

from database.db_connection import get_connection


# -----------------------------------------
# PASSWORD HASHING
# -----------------------------------------

def hash_password(password):

    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        200000
    ).hex()

    return f"{salt}${password_hash}"


# -----------------------------------------
# VALIDATION
# -----------------------------------------

def validate_student_name(name):

    return bool(
        re.fullmatch(r"[A-Za-z .'-]{2,}", name.strip())
    )


def validate_email(email):

    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

    return bool(re.fullmatch(pattern, email.strip()))


# -----------------------------------------
# UI STYLING
# -----------------------------------------

def apply_student_style():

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

    .student-header {
        background: linear-gradient(120deg, #1e3a5f, #1d4ed8);
        padding: 28px 30px;
        border-radius: 16px;
        margin-bottom: 25px;
        border: 1px solid #3b82f6;
    }

    .student-label {
        color: #bfdbfe;
        font-size: 13px;
        letter-spacing: 2px;
        font-weight: 600;
    }

    .student-title {
        color: white;
        font-size: 30px;
        font-weight: 800;
        margin: 8px 0;
    }

    .student-description {
        color: #dbeafe;
        font-size: 14px;
        margin: 0;
    }

    hr {
        border-color: #304766;
    }

    </style>
    """, unsafe_allow_html=True)


def show_student_header(title, description):

    st.markdown(f"""
    <div class="student-header">
        <div class="student-label">
            SMART ATTENDANCE SYSTEM
        </div>
        <div class="student-title">
            {title}
        </div>
        <p class="student-description">
            {description}
        </p>
    </div>
    """, unsafe_allow_html=True)


# -----------------------------------------
# STUDENT MANAGEMENT
# -----------------------------------------

def show_student_management():

    role = st.session_state.get("role", "").lower()

    apply_student_style()

    # Admin-only access protection
    if role != "admin":

        st.error(
            "Access Denied! Only Admin can manage student records."
        )
        return

    show_student_header(
        "Student Management",
        "Register, view, update and manage student records."
    )

    # Sidebar menu
    st.sidebar.title("STUDENT MANAGEMENT")

    st.sidebar.write(
        f"Welcome, {st.session_state.get('username', '')}"
    )

    st.sidebar.write("Role: Administrator")

    menu = st.sidebar.selectbox(
        "Student Menu",
        [
            "Add Student",
            "View Students",
            "Edit Student",
            "Delete Student"
        ]
    )

    connection = get_connection()

    if not connection:
        st.error("Database Connection Failed!")
        return

    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            SELECT semester_id, semester_name
            FROM semesters
            ORDER BY semester_id
            """
        )

        semesters = cursor.fetchall()

        semester_options = {
            item[1]: item[0]
            for item in semesters
        }

        # ---------------------------------
        # ADD STUDENT
        # ---------------------------------

        if menu == "Add Student":

            st.subheader("Student Registration")

            st.caption(
                "Enter the student's details to create a new account."
            )

            if semesters:

                with st.form("student_registration_form"):

                    st.markdown("### Personal Information")

                    col1, col2 = st.columns(2)

                    with col1:

                        student_name = st.text_input(
                            "Student Name",
                            placeholder="Enter full name"
                        )

                        username = st.text_input(
                            "Username",
                            placeholder="Create login username"
                        )

                        roll_number = st.text_input(
                            "Roll Number",
                            placeholder="Enter roll number"
                        )

                    with col2:

                        email = st.text_input(
                            "Email Address",
                            placeholder="student@example.com"
                        )

                        password = st.text_input(
                            "Password",
                            type="password",
                            placeholder="Minimum 8 characters"
                        )

                        course = st.text_input(
                            "Course",
                            value="BCA"
                        )

                    st.markdown("### Academic Information")

                    semester_name = st.selectbox(
                        "Select Semester",
                        list(semester_options.keys())
                    )

                    submit = st.form_submit_button(
                        "Register Student",
                        use_container_width=True
                    )

                    if submit:

                        student_name = student_name.strip()
                        username = username.strip()
                        roll_number = roll_number.strip()
                        course = course.strip()
                        email = email.strip()

                        if not all([
                            student_name,
                            username,
                            password,
                            roll_number,
                            course,
                            email
                        ]):

                            st.warning("Please fill all fields.")

                        elif not validate_student_name(student_name):

                            st.warning(
                                "Please enter a valid student name."
                            )

                        elif len(username) < 3:

                            st.warning(
                                "Username must contain at least 3 characters."
                            )

                        elif len(password) < 8:

                            st.warning(
                                "Password must contain at least 8 characters."
                            )

                        elif not validate_email(email):

                            st.warning(
                                "Please enter a valid email address."
                            )

                        else:

                            try:

                                cursor.execute(
                                    """
                                    SELECT student_id
                                    FROM students
                                    WHERE roll_number=%s
                                    """,
                                    (roll_number,)
                                )

                                duplicate_roll = cursor.fetchone()

                                cursor.execute(
                                    """
                                    SELECT user_id
                                    FROM users
                                    WHERE username=%s
                                    """,
                                    (username,)
                                )

                                duplicate_username = cursor.fetchone()

                                if duplicate_roll:

                                    st.warning(
                                        "This Roll Number is already registered."
                                    )

                                elif duplicate_username:

                                    st.warning(
                                        "This Username is already taken."
                                    )

                                else:

                                    cursor.execute(
                                        """
                                        INSERT INTO users
                                        (username, password_hash, role)
                                        VALUES (%s, %s, %s)
                                        """,
                                        (
                                            username,
                                            hash_password(password),
                                            "student"
                                        )
                                    )

                                    user_id = cursor.lastrowid

                                    cursor.execute(
                                        """
                                        INSERT INTO students
                                        (
                                            user_id,
                                            student_name,
                                            roll_number,
                                            course,
                                            semester_id,
                                            email
                                        )
                                        VALUES (%s, %s, %s, %s, %s, %s)
                                        """,
                                        (
                                            user_id,
                                            student_name,
                                            roll_number,
                                            course,
                                            semester_options[semester_name],
                                            email
                                        )
                                    )

                                    connection.commit()

                                    st.success(
                                        "Student Registered Successfully!"
                                    )

                            except Exception as error:

                                connection.rollback()

                                st.error(
                                    f"Registration Error: {error}"
                                )

            else:

                st.warning("No semesters found!")

        # ---------------------------------
        # VIEW STUDENTS
        # ---------------------------------

        elif menu == "View Students":

            st.subheader("Student Records")

            cursor.execute(
                """
                SELECT
                    students.student_id,
                    students.student_name,
                    students.roll_number,
                    students.course,
                    semesters.semester_name,
                    students.email
                FROM students
                JOIN semesters
                    ON students.semester_id = semesters.semester_id
                ORDER BY students.student_id
                """
            )

            records = cursor.fetchall()

            if records:

                col1, col2 = st.columns(2)

                with col1:

                    search_text = st.text_input(
                        "Search Student",
                        placeholder="Name or roll number"
                    ).strip().lower()

                with col2:

                    semester_filter = st.selectbox(
                        "Filter by Semester",
                        ["All Semesters"] + list(
                            semester_options.keys()
                        )
                    )

                filtered_records = []

                for record in records:

                    name_match = (
                        search_text in record[1].lower()
                    )

                    roll_match = (
                        search_text in record[2].lower()
                    )

                    search_match = (
                        name_match or roll_match
                    )

                    semester_match = (
                        semester_filter == "All Semesters"
                        or record[4] == semester_filter
                    )

                    if search_match and semester_match:

                        filtered_records.append(record)

                st.divider()

                st.metric(
                    "Showing Student Records",
                    f"{len(filtered_records)} / {len(records)}"
                )

                if filtered_records:

                    headers = [
                        "ID",
                        "Student Name",
                        "Roll Number",
                        "Course",
                        "Semester",
                        "Email"
                    ]

                    display_data = []

                    for record in filtered_records:

                        display_data.append({
                            headers[index]: value
                            for index, value in enumerate(record)
                        })

                    st.dataframe(
                        display_data,
                        use_container_width=True,
                        hide_index=True
                    )

                else:

                    st.info(
                        "No matching student records found."
                    )

            else:

                st.info("No student records found.")

        # ---------------------------------
        # EDIT STUDENT
        # ---------------------------------

        elif menu == "Edit Student":

            st.subheader("Update Student Details")

            st.caption(
                "Select a student and update their academic or personal information."
            )

            cursor.execute(
                """
                SELECT
                    student_id,
                    student_name,
                    roll_number,
                    course,
                    semester_id,
                    email
                FROM students
                ORDER BY student_id
                """
            )

            students = cursor.fetchall()

            if students and semesters:

                student_options = {
                    f"{item[1]} - {item[2]} (ID: {item[0]})": item
                    for item in students
                }

                selected_name = st.selectbox(
                    "Select Student",
                    list(student_options.keys())
                )

                selected_student = student_options[selected_name]

                semester_names = list(
                    semester_options.keys()
                )

                current_semester = next(
                    (
                        name
                        for name, sid in semester_options.items()
                        if sid == selected_student[4]
                    ),
                    semester_names[0]
                )

                st.divider()

                with st.form("edit_student_form"):

                    st.markdown("### Edit Student Information")

                    col1, col2 = st.columns(2)

                    with col1:

                        new_name = st.text_input(
                            "Student Name",
                            value=selected_student[1]
                        )

                        new_roll = st.text_input(
                            "Roll Number",
                            value=selected_student[2]
                        )

                        new_course = st.text_input(
                            "Course",
                            value=selected_student[3]
                        )

                    with col2:

                        new_email = st.text_input(
                            "Email Address",
                            value=selected_student[5]
                        )

                        new_semester = st.selectbox(
                            "Semester",
                            semester_names,
                            index=semester_names.index(
                                current_semester
                            )
                        )

                    update = st.form_submit_button(
                        "Update Student",
                        use_container_width=True
                    )

                    if update:

                        new_name = new_name.strip()
                        new_roll = new_roll.strip()
                        new_course = new_course.strip()
                        new_email = new_email.strip()

                        if not all([
                            new_name,
                            new_roll,
                            new_course,
                            new_email
                        ]):

                            st.warning("Please fill all fields.")

                        elif not validate_student_name(new_name):

                            st.warning(
                                "Please enter a valid student name."
                            )

                        elif not validate_email(new_email):

                            st.warning(
                                "Please enter a valid email address."
                            )

                        else:

                            try:

                                cursor.execute(
                                    """
                                    SELECT student_id
                                    FROM students
                                    WHERE roll_number=%s
                                    AND student_id != %s
                                    """,
                                    (
                                        new_roll,
                                        selected_student[0]
                                    )
                                )

                                if cursor.fetchone():

                                    st.warning(
                                        "This Roll Number is already assigned "
                                        "to another student."
                                    )

                                else:

                                    cursor.execute(
                                        """
                                        UPDATE students
                                        SET
                                            student_name=%s,
                                            roll_number=%s,
                                            course=%s,
                                            semester_id=%s,
                                            email=%s
                                        WHERE student_id=%s
                                        """,
                                        (
                                            new_name,
                                            new_roll,
                                            new_course,
                                            semester_options[new_semester],
                                            new_email,
                                            selected_student[0]
                                        )
                                    )

                                    connection.commit()

                                    st.success(
                                        "Student Details Updated Successfully!"
                                    )

                            except Exception as error:

                                connection.rollback()

                                st.error(
                                    f"Update Error: {error}"
                                )

            else:

                st.info(
                    "No students or semesters found."
                )

        # ---------------------------------
        # DELETE STUDENT
        # ---------------------------------

        elif menu == "Delete Student":

            st.subheader("Delete Student Record")

            st.caption(
                "Select a student carefully before deleting their record."
            )

            cursor.execute(
                """
                SELECT
                    student_id,
                    user_id,
                    student_name,
                    roll_number
                FROM students
                ORDER BY student_id
                """
            )

            students = cursor.fetchall()

            if students:

                student_options = {
                    f"{item[2]} - Roll No: {item[3]} (ID: {item[0]})": item
                    for item in students
                }

                selected_name = st.selectbox(
                    "Select Student to Delete",
                    list(student_options.keys())
                )

                selected_student = student_options[selected_name]

                st.divider()

                st.warning(
                    f"You selected: {selected_student[2]} "
                    f"(Roll No: {selected_student[3]})"
                )

                confirm = st.checkbox(
                    "I confirm that I want to permanently delete this student."
                )

                if st.button(
                    "Delete Student",
                    type="primary",
                    use_container_width=True
                ):

                    if confirm:

                        try:

                            cursor.execute(
                                """
                                DELETE FROM students
                                WHERE student_id=%s
                                """,
                                (selected_student[0],)
                            )

                            cursor.execute(
                                """
                                DELETE FROM users
                                WHERE user_id=%s
                                """,
                                (selected_student[1],)
                            )

                            connection.commit()

                            st.success(
                                "Student Deleted Successfully!"
                            )

                        except Exception as error:

                            connection.rollback()

                            st.error(
                                "Unable to delete student. Related attendance "
                                f"records may exist. Details: {error}"
                            )

                    else:

                        st.warning(
                            "Please confirm before deleting."
                        )

            else:

                st.info(
                    "No student records available to delete."
                )

    except Exception as error:

        st.error(
            f"Student Management Error: {error}"
        )

    finally:

        cursor.close()
        connection.close()


if __name__ == "__main__":

    show_student_management()
