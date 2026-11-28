
import streamlit as st
from database.db_connection import get_connection
from datetime import date


def apply_attendance_style():
    st.markdown("""
        <style>
        .stApp {
            background: linear-gradient(135deg, #0b1220 0%, #111c33 55%, #172b4d 100%);
            color: #f1f5f9;
        }

        [data-testid="stSidebar"] {
            background: #101b30;
            border-right: 1px solid #263b5c;
        }

        h1, h2, h3, p, label {
            color: #f1f5f9;
        }

        .page-header {
            background: linear-gradient(110deg, #1d4ed8, #2563eb, #0ea5e9);
            padding: 25px;
            border-radius: 15px;
            margin-bottom: 25px;
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.25);
        }

        .page-header h1 {
            color: white;
            font-size: 30px;
            margin: 0;
        }

        .page-header p {
            color: #dbeafe;
            margin: 7px 0 0 0;
        }

        div[data-testid="stMetric"] {
            background: #172943;
            border: 1px solid #2b4263;
            padding: 17px;
            border-radius: 12px;
        }

        div[data-testid="stMetricLabel"] {
            color: #bfdbfe;
        }

        div[data-testid="stMetricValue"] {
            color: #ffffff;
        }

        .stButton > button,
        .stFormSubmitButton > button {
            background: linear-gradient(90deg, #2563eb, #0ea5e9);
            color: white;
            border: none;
            border-radius: 9px;
            font-weight: 600;
            padding: 10px 18px;
        }

        .stButton > button:hover,
        .stFormSubmitButton > button:hover {
            background: linear-gradient(90deg, #1d4ed8, #0284c7);
            color: white;
            border: none;
        }

        div[data-baseweb="tab-list"] {
            gap: 10px;
        }

        button[data-baseweb="tab"] {
            background: #172943;
            border-radius: 8px;
            color: #dbeafe;
        }

        button[data-baseweb="tab"][aria-selected="true"] {
            background: #2563eb;
            color: white;
        }

        div[data-testid="stExpander"] {
            background: #172943;
            border: 1px solid #2b4263;
            border-radius: 10px;
        }

        div[data-testid="stAlert"] {
            border-radius: 10px;
        }

        hr {
            border-color: #334155;
        }
        </style>
    """, unsafe_allow_html=True)


def show_attendance_header():
    st.markdown("""
        <div class="page-header">
            <h1>Attendance Management</h1>
            <p>Mark student attendance and manage attendance records</p>
        </div>
    """, unsafe_allow_html=True)


def show_attendance_management():

    # Role-Based Access Protection
    role = st.session_state.get("role", "").lower()

    if role not in ["admin", "teacher"]:
        st.error("Access Denied! You are not authorized to manage attendance.")
        return

    apply_attendance_style()
    show_attendance_header()

    st.caption(
        f"Logged in as: {st.session_state.get('username', 'User')} "
        f"| Role: {role.title()}"
    )

    connection = get_connection()

    if connection is None:
        st.error("Database Connection Failed!")
        return

    cursor = connection.cursor(dictionary=True)

    try:

        tab1, tab2 = st.tabs([
            "📝 Mark Attendance",
            "📋 View Attendance Records"
        ])

        # MARK ATTENDANCE
        with tab1:

            st.subheader("Mark Student Attendance")
            st.write("Select semester, subject and date to mark attendance.")

            cursor.execute(
                """
                SELECT semester_id, semester_name
                FROM semesters
                ORDER BY semester_id
                """
            )
            semesters = cursor.fetchall()

            if semesters:

                semester_map = {
                    item["semester_name"]: item["semester_id"]
                    for item in semesters
                }

                selected_semester = st.selectbox(
                    "Select Semester",
                    list(semester_map.keys()),
                    key="attendance_semester"
                )

                semester_id = semester_map[selected_semester]

                cursor.execute(
                    """
                    SELECT subject_id, subject_name
                    FROM subjects
                    WHERE semester_id = %s
                    ORDER BY subject_name
                    """,
                    (semester_id,)
                )
                subjects = cursor.fetchall()

                if subjects:

                    subject_map = {
                        item["subject_name"]: item["subject_id"]
                        for item in subjects
                    }

                    selected_subject = st.selectbox(
                        "Select Subject",
                        list(subject_map.keys()),
                        key="attendance_subject"
                    )

                    subject_id = subject_map[selected_subject]

                    attendance_date = st.date_input(
                        "Attendance Date",
                        value=date.today(),
                        max_value=date.today(),
                        key="attendance_date"
                    )

                    cursor.execute(
                        """
                        SELECT student_id, student_name, roll_number
                        FROM students
                        WHERE semester_id = %s
                        ORDER BY student_name
                        """,
                        (semester_id,)
                    )
                    students = cursor.fetchall()

                    if students:

                        cursor.execute(
                            """
                            SELECT student_id, status
                            FROM attendance
                            WHERE subject_id = %s
                            AND attendance_date = %s
                            """,
                            (subject_id, attendance_date)
                        )

                        existing_records = {
                            item["student_id"]: item["status"]
                            for item in cursor.fetchall()
                        }

                        st.divider()
                        st.subheader("Student Attendance")

                        st.info(
                            f"Semester: {selected_semester} | "
                            f"Subject: {selected_subject} | "
                            f"Date: {attendance_date}"
                        )

                        st.caption(
                            "Existing attendance records will be updated. "
                            "New records will be inserted."
                        )

                        with st.form("attendance_form"):

                            attendance_records = []

                            for student in students:

                                student_id = student["student_id"]

                                old_status = existing_records.get(
                                    student_id, "Present"
                                )

                                status_index = (
                                    0 if old_status == "Present" else 1
                                )

                                col1, col2 = st.columns([2, 1])

                                with col1:
                                    st.markdown(
                                        f"**{student['student_name']}**"
                                    )
                                    st.caption(
                                        f"Roll Number: {student['roll_number']}"
                                    )

                                with col2:
                                    status = st.selectbox(
                                        "Status",
                                        ["Present", "Absent"],
                                        index=status_index,
                                        key=(
                                            f"status_{student_id}_"
                                            f"{subject_id}_{attendance_date}"
                                        )
                                    )

                                attendance_records.append(
                                    (student_id, status)
                                )

                                st.divider()

                            save_button = st.form_submit_button(
                                "Save Attendance",
                                use_container_width=True
                            )

                            if save_button:

                                user_id = st.session_state.get("user_id")

                                if user_id is None:
                                    st.error(
                                        "User ID not found. Please login again."
                                    )

                                else:

                                    try:

                                        for student_id, status in attendance_records:

                                            if student_id in existing_records:

                                                cursor.execute(
                                                    """
                                                    UPDATE attendance
                                                    SET status = %s,
                                                        marked_by = %s
                                                    WHERE student_id = %s
                                                    AND subject_id = %s
                                                    AND attendance_date = %s
                                                    """,
                                                    (
                                                        status,
                                                        user_id,
                                                        student_id,
                                                        subject_id,
                                                        attendance_date
                                                    )
                                                )

                                            else:

                                                cursor.execute(
                                                    """
                                                    INSERT INTO attendance
                                                    (
                                                        student_id,
                                                        subject_id,
                                                        attendance_date,
                                                        status,
                                                        marked_by
                                                    )
                                                    VALUES (%s, %s, %s, %s, %s)
                                                    """,
                                                    (
                                                        student_id,
                                                        subject_id,
                                                        attendance_date,
                                                        status,
                                                        user_id
                                                    )
                                                )

                                        connection.commit()

                                        st.success(
                                            "Attendance Saved Successfully!"
                                        )

                                    except Exception as error:
                                        connection.rollback()
                                        st.error(
                                            f"Attendance Save Error: {error}"
                                        )

                    else:
                        st.warning(
                            "No students found in this semester."
                        )

                else:
                    st.warning(
                        "No subjects found in this semester."
                    )

            else:
                st.warning("No semesters found.")

        # VIEW ATTENDANCE RECORDS
        with tab2:

            st.subheader("Attendance Records")
            st.write(
                "Search and filter previously marked attendance records."
            )

            cursor.execute(
                """
                SELECT semester_id, semester_name
                FROM semesters
                ORDER BY semester_id
                """
            )
            semesters = cursor.fetchall()

            semester_options = {"All Semesters": None}

            for item in semesters:
                semester_options[item["semester_name"]] = (
                    item["semester_id"]
                )

            col1, col2 = st.columns(2)

            with col1:
                selected_filter = st.selectbox(
                    "Filter by Semester",
                    list(semester_options.keys()),
                    key="record_semester"
                )

            with col2:
                status_filter = st.selectbox(
                    "Filter by Status",
                    ["All Status", "Present", "Absent"],
                    key="record_status"
                )

            col3, col4 = st.columns(2)

            with col3:
                start_date = st.date_input(
                    "From Date",
                    value=date.today(),
                    key="record_start_date"
                )

            with col4:
                end_date = st.date_input(
                    "To Date",
                    value=date.today(),
                    key="record_end_date"
                )

            search_text = st.text_input(
                "Search by Student Name or Roll Number",
                placeholder="Enter student name or roll number..."
            ).strip().lower()

            if start_date > end_date:

                st.error(
                    "From Date cannot be after To Date."
                )

            else:

                query = """
                    SELECT
                        a.attendance_id,
                        s.student_name,
                        s.roll_number,
                        sub.subject_name,
                        sem.semester_name,
                        a.attendance_date,
                        a.status,
                        u.username AS teacher_name
                    FROM attendance a
                    JOIN students s
                        ON a.student_id = s.student_id
                    JOIN subjects sub
                        ON a.subject_id = sub.subject_id
                    JOIN semesters sem
                        ON s.semester_id = sem.semester_id
                    LEFT JOIN users u
                        ON a.marked_by = u.user_id
                    WHERE a.attendance_date BETWEEN %s AND %s
                """

                params = [start_date, end_date]

                if semester_options[selected_filter] is not None:

                    query += " AND sem.semester_id = %s"

                    params.append(
                        semester_options[selected_filter]
                    )

                if status_filter != "All Status":

                    query += " AND a.status = %s"
                    params.append(status_filter)

                query += " ORDER BY a.attendance_date DESC"

                cursor.execute(query, tuple(params))

                records = cursor.fetchall()

                filtered_records = []

                for record in records:

                    name_match = (
                        search_text in record["student_name"].lower()
                    )

                    roll_match = (
                        search_text in record["roll_number"].lower()
                    )

                    if name_match or roll_match:
                        filtered_records.append(record)

                if filtered_records:

                    total_records = len(filtered_records)

                    present_count = sum(
                        1 for record in filtered_records
                        if record["status"] == "Present"
                    )

                    absent_count = sum(
                        1 for record in filtered_records
                        if record["status"] == "Absent"
                    )

                    attendance_percentage = (
                        present_count / total_records
                    ) * 100

                    st.divider()
                    st.subheader("Attendance Summary")

                    col1, col2, col3, col4 = st.columns(4)

                    col1.metric(
                        "Total Records",
                        total_records
                    )

                    col2.metric(
                        "Present",
                        present_count
                    )

                    col3.metric(
                        "Absent",
                        absent_count
                    )

                    col4.metric(
                        "Attendance %",
                        f"{attendance_percentage:.2f}%"
                    )

                    st.divider()

                    st.success(
                        f"Total Attendance Records: {total_records}"
                    )

                    for record in filtered_records:

                        with st.expander(
                            f"{record['student_name']} "
                            f"({record['roll_number']}) - "
                            f"{record['attendance_date']}"
                        ):

                            col1, col2 = st.columns(2)

                            with col1:
                                st.write(
                                    f"**Subject:** {record['subject_name']}"
                                )
                                st.write(
                                    f"**Semester:** {record['semester_name']}"
                                )
                                st.write(
                                    f"**Date:** {record['attendance_date']}"
                                )

                            with col2:
                                st.write(
                                    f"**Status:** {record['status']}"
                                )
                                st.write(
                                    f"**Marked By:** "
                                    f"{record['teacher_name'] or 'Not Available'}"
                                )

                else:
                    st.info("No matching attendance records found.")

    except Exception as error:

        connection.rollback()

        st.error(
            f"Attendance Error: {error}"
        )

    finally:

        cursor.close()
        connection.close()


if __name__ == "__main__":
    show_attendance_management()
