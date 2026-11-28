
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
            margin-bottom: 20px;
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

        .welcome-card {
            background: #172943;
            border: 1px solid #2b4263;
            padding: 18px;
            border-radius: 12px;
            margin-bottom: 20px;
        }

        .welcome-card h3 {
            color: #93c5fd;
            margin: 0;
        }

        .welcome-card p {
            color: #cbd5e1;
            margin: 5px 0 0 0;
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

        div[data-testid="stExpander"] {
            background: #172943;
            border: 1px solid #2b4263;
            border-radius: 10px;
        }

        .stButton > button {
            background: linear-gradient(90deg, #2563eb, #0ea5e9);
            color: white;
            border: none;
            border-radius: 9px;
            font-weight: 600;
        }

        .stButton > button:hover {
            background: linear-gradient(90deg, #1d4ed8, #0284c7);
            color: white;
            border: none;
        }

        div[data-testid="stAlert"] {
            border-radius: 10px;
        }

        hr {
            border-color: #334155;
        }
        </style>
    """, unsafe_allow_html=True)


def show_student_attendance():

    # Student-only access protection
    role = st.session_state.get("role", "").lower()

    if role != "student":
        st.error("Access Denied! Only students can view their attendance.")
        return

    apply_attendance_style()

    st.markdown("""
        <div class="page-header">
            <h1>My Attendance</h1>
            <p>Track your attendance records and subject-wise performance</p>
        </div>
    """, unsafe_allow_html=True)

    user_id = st.session_state.get("user_id")

    if user_id is None:
        st.error("Please login again.")
        return

    connection = get_connection()

    if connection is None:
        st.error("Database Connection Failed!")
        return

    cursor = connection.cursor(dictionary=True)

    try:

        # GET STUDENT DETAILS
        cursor.execute(
            """
            SELECT student_id, student_name, roll_number, semester_id
            FROM students
            WHERE user_id = %s
            """,
            (user_id,)
        )

        student = cursor.fetchone()

        if not student:
            st.warning("Student record not found!")
            return

        student_id = student["student_id"]

        st.markdown(
            f"""
            <div class="welcome-card">
                <h3>Welcome, {student['student_name']}!</h3>
                <p>Roll Number: {student['roll_number']}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.divider()

        # OVERALL ATTENDANCE SUMMARY
        st.subheader("Overall Attendance Summary")

        cursor.execute(
            """
            SELECT
                COUNT(*) AS total_classes,
                SUM(CASE WHEN status = 'Present' THEN 1 ELSE 0 END) AS present_count,
                SUM(CASE WHEN status = 'Absent' THEN 1 ELSE 0 END) AS absent_count
            FROM attendance
            WHERE student_id = %s
            """,
            (student_id,)
        )

        summary = cursor.fetchone()

        total = int(summary["total_classes"] or 0)
        present = int(summary["present_count"] or 0)
        absent = int(summary["absent_count"] or 0)

        percentage = present / total * 100 if total > 0 else 0

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Classes", total)
        col2.metric("Present", present)
        col3.metric("Absent", absent)
        col4.metric("Attendance", f"{percentage:.2f}%")

        if total > 0:

            st.progress(percentage / 100)

            if percentage < 75:
                st.warning(
                    "Your attendance is below 75%. Please attend more classes."
                )
            else:
                st.success("Your attendance is satisfactory.")

        else:
            st.info("No attendance records available.")

        st.divider()

        # SUBJECT-WISE ATTENDANCE
        st.subheader("Subject-wise Attendance")

        cursor.execute(
            """
            SELECT
                sub.subject_name,
                COUNT(*) AS total_classes,
                SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END) AS present_count,
                SUM(CASE WHEN a.status = 'Absent' THEN 1 ELSE 0 END) AS absent_count
            FROM attendance a
            JOIN subjects sub ON a.subject_id = sub.subject_id
            WHERE a.student_id = %s
            GROUP BY sub.subject_id, sub.subject_name
            ORDER BY sub.subject_name
            """,
            (student_id,)
        )

        subject_records = cursor.fetchall()

        if subject_records:

            for record in subject_records:

                subject_total = int(record["total_classes"] or 0)
                subject_present = int(record["present_count"] or 0)
                subject_absent = int(record["absent_count"] or 0)

                subject_percentage = (
                    subject_present / subject_total * 100
                    if subject_total > 0 else 0
                )

                with st.expander(record["subject_name"]):

                    col1, col2, col3 = st.columns(3)

                    col1.metric("Total Classes", subject_total)
                    col2.metric("Present", subject_present)
                    col3.metric("Absent", subject_absent)

                    st.write(
                        f"Attendance: {subject_percentage:.2f}%"
                    )

                    st.progress(subject_percentage / 100)

                    if subject_percentage < 75:
                        st.warning("Attendance is below 75%.")
                    else:
                        st.success("Attendance is satisfactory.")

        else:
            st.info("No subject attendance records available.")

        st.divider()

        # ATTENDANCE HISTORY
        st.subheader("Attendance History")

        cursor.execute(
            """
            SELECT
                sub.subject_name,
                a.attendance_date,
                a.status
            FROM attendance a
            JOIN subjects sub ON a.subject_id = sub.subject_id
            WHERE a.student_id = %s
            ORDER BY a.attendance_date DESC, a.attendance_id DESC
            """,
            (student_id,)
        )

        records = cursor.fetchall()

        if records:

            # SEARCH AND FILTERS
            st.markdown("### Search and Filter Attendance")

            subject_names = sorted(
                set(record["subject_name"] for record in records)
            )

            filter_col1, filter_col2 = st.columns(2)

            with filter_col1:
                selected_subject = st.selectbox(
                    "Filter by Subject",
                    ["All Subjects"] + subject_names
                )

            with filter_col2:
                selected_status = st.selectbox(
                    "Filter by Status",
                    ["All", "Present", "Absent"]
                )

            search_text = st.text_input(
                "Search Subject",
                placeholder="Enter subject name..."
            )

            date_col1, date_col2 = st.columns(2)

            with date_col1:
                from_date = st.date_input(
                    "From Date",
                    value=min(
                        record["attendance_date"] for record in records
                    ),
                    max_value=date.today()
                )

            with date_col2:
                to_date = st.date_input(
                    "To Date",
                    value=min(
                        max(
                            record["attendance_date"] for record in records
                        ),
                        date.today()
                    ),
                    max_value=date.today()
                )

            if from_date > to_date:

                st.error("From Date cannot be later than To Date.")

            else:

                filtered_records = []

                for record in records:

                    if (
                        selected_subject != "All Subjects"
                        and record["subject_name"] != selected_subject
                    ):
                        continue

                    if (
                        selected_status != "All"
                        and record["status"] != selected_status
                    ):
                        continue

                    if (
                        search_text.strip().lower()
                        not in record["subject_name"].lower()
                    ):
                        continue

                    if not (
                        from_date <= record["attendance_date"] <= to_date
                    ):
                        continue

                    filtered_records.append(record)

                st.write(
                    f"Total Matching Records: {len(filtered_records)}"
                )

                if filtered_records:

                    for index, record in enumerate(
                        filtered_records, start=1
                    ):

                        with st.expander(
                            f"{index}. {record['subject_name']} - "
                            f"{record['attendance_date']}"
                        ):

                            st.write(
                                f"**Subject:** {record['subject_name']}"
                            )

                            st.write(
                                f"**Date:** {record['attendance_date']}"
                            )

                            st.write(
                                f"**Status:** {record['status']}"
                            )

                            if record["status"] == "Present":
                                st.success("Present")
                            else:
                                st.warning("Absent")

                else:
                    st.info("No attendance records match your filters.")

        else:
            st.info("No attendance history available.")

    except Exception as error:

        st.error(f"Attendance Error: {error}")

    finally:

        cursor.close()
        connection.close()


if __name__ == "__main__":
    show_student_attendance()
