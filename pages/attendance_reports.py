
import streamlit as st
import csv

from io import StringIO
from datetime import date

from database.db_connection import get_connection

from reports.report_generator import (
    generate_attendance_csv,
    generate_student_summary_csv
)


def apply_reports_style():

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
        .stDownloadButton > button {
            background: linear-gradient(90deg, #2563eb, #0ea5e9);
            color: white;
            border: none;
            border-radius: 9px;
            font-weight: 600;
            padding: 10px 18px;
        }

        .stButton > button:hover,
        .stDownloadButton > button:hover {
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


def show_reports_header():

    st.markdown("""
        <div class="page-header">
            <h1>Attendance Reports</h1>
            <p>Analyze attendance, view performance and download reports</p>
        </div>
    """, unsafe_allow_html=True)


def show_attendance_reports():

    # Admin-only access protection
    role = st.session_state.get("role", "").lower()

    if role != "admin":
        st.error("Access Denied! Only Admin can access Attendance Reports.")
        return

    apply_reports_style()
    show_reports_header()

    st.caption(
        f"Logged in as: {st.session_state.get('username', 'Admin')} | Role: Admin"
    )

    connection = get_connection()

    if connection is None:
        st.error("Database Connection Failed!")
        return

    cursor = connection.cursor(dictionary=True)

    try:

        # SEMESTER SELECTION
        st.subheader("Report Filters")

        cursor.execute(
            """
            SELECT semester_id, semester_name
            FROM semesters
            ORDER BY semester_id
            """
        )

        semesters = cursor.fetchall()

        semester_options = {"All Semesters": None}

        for semester in semesters:
            semester_options[semester["semester_name"]] = semester["semester_id"]

        selected_semester = st.selectbox(
            "Select Semester",
            list(semester_options.keys())
        )

        semester_id = semester_options[selected_semester]

        # DATE FILTERS
        st.subheader("Attendance Date Filter")

        col1, col2 = st.columns(2)

        with col1:
            from_date = st.date_input(
                "From Date",
                value=date.today().replace(day=1),
                max_value=date.today()
            )

        with col2:
            to_date = st.date_input(
                "To Date",
                value=date.today(),
                max_value=date.today()
            )

        if from_date > to_date:
            st.error("From Date cannot be greater than To Date.")
            return

        # OVERALL ATTENDANCE SUMMARY
        summary_query = """
            SELECT
                COUNT(*) AS total_classes,
                SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END) AS present_count,
                SUM(CASE WHEN a.status = 'Absent' THEN 1 ELSE 0 END) AS absent_count
            FROM attendance a
            JOIN students s ON a.student_id = s.student_id
            WHERE a.attendance_date BETWEEN %s AND %s
        """

        params = [from_date, to_date]

        if semester_id is not None:
            summary_query += " AND s.semester_id = %s"
            params.append(semester_id)

        cursor.execute(summary_query, tuple(params))
        summary = cursor.fetchone()

        total = int(summary["total_classes"] or 0)
        present = int(summary["present_count"] or 0)
        absent = int(summary["absent_count"] or 0)

        percentage = (
            present / total * 100
            if total > 0 else 0.0
        )

        st.divider()
        st.subheader("Attendance Overview")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Records", total)
        col2.metric("Present", present)
        col3.metric("Absent", absent)
        col4.metric("Attendance", f"{percentage:.2f}%")

        st.progress(
            float(percentage / 100) if total > 0 else 0.0
        )

        # ATTENDANCE DISTRIBUTION CHART
        st.divider()
        st.subheader("Attendance Distribution Chart")

        if total > 0:

            distribution_data = {
                "Attendance": ["Present", "Absent"],
                "Count": [present, absent]
            }

            st.bar_chart(
                distribution_data,
                x="Attendance",
                y="Count"
            )

            if percentage >= 75:
                st.success(
                    "Overall attendance performance is satisfactory."
                )
            else:
                st.warning(
                    "Overall attendance is below the 75% target."
                )

        else:
            st.info("No attendance data available for visualization.")

        # DAILY ATTENDANCE TREND
        st.divider()
        st.subheader("Daily Attendance Trend")

        trend_query = """
            SELECT
                a.attendance_date,
                COUNT(*) AS total_classes,
                SUM(
                    CASE
                        WHEN a.status = 'Present' THEN 1
                        ELSE 0
                    END
                ) AS present_count
            FROM attendance a
            JOIN students s ON a.student_id = s.student_id
            WHERE a.attendance_date BETWEEN %s AND %s
        """

        trend_params = [from_date, to_date]

        if semester_id is not None:
            trend_query += " AND s.semester_id = %s"
            trend_params.append(semester_id)

        trend_query += """
            GROUP BY a.attendance_date
            ORDER BY a.attendance_date
        """

        cursor.execute(trend_query, tuple(trend_params))
        trend_records = cursor.fetchall()

        if trend_records:

            trend_data = []

            for record in trend_records:

                daily_total = int(record["total_classes"] or 0)
                daily_present = int(record["present_count"] or 0)

                daily_percentage = (
                    daily_present / daily_total * 100
                    if daily_total > 0 else 0
                )

                trend_data.append({
                    "Date": record["attendance_date"],
                    "Attendance Percentage": round(daily_percentage, 2)
                })

            st.line_chart(
                trend_data,
                x="Date",
                y="Attendance Percentage"
            )

        else:
            st.info("No daily attendance trend available.")

        st.divider()

        # REPORT TABS
        tab1, tab2, tab3 = st.tabs(
            [
                "Overall Report",
                "Subject-wise Report",
                "Student-wise Report"
            ]
        )

        # OVERALL REPORT
        with tab1:

            st.subheader("Overall Attendance Report")

            detail_query = """
                SELECT
                    s.student_name,
                    s.roll_number,
                    sub.subject_name,
                    sem.semester_name,
                    a.attendance_date,
                    a.status
                FROM attendance a
                JOIN students s ON a.student_id = s.student_id
                JOIN subjects sub ON a.subject_id = sub.subject_id
                JOIN semesters sem ON s.semester_id = sem.semester_id
                WHERE a.attendance_date BETWEEN %s AND %s
            """

            detail_params = [from_date, to_date]

            if semester_id is not None:
                detail_query += " AND s.semester_id = %s"
                detail_params.append(semester_id)

            detail_query += " ORDER BY a.attendance_date DESC"

            cursor.execute(detail_query, tuple(detail_params))
            attendance_records = cursor.fetchall()

            if attendance_records:

                for index, record in enumerate(attendance_records, start=1):

                    with st.expander(
                        f"{index}. {record['student_name']} - {record['subject_name']}"
                    ):

                        col1, col2 = st.columns(2)

                        with col1:
                            st.write(f"**Roll Number:** {record['roll_number']}")
                            st.write(f"**Semester:** {record['semester_name']}")

                        with col2:
                            st.write(f"**Date:** {record['attendance_date']}")
                            st.write(f"**Status:** {record['status']}")

                csv_data = generate_attendance_csv(attendance_records)

                st.download_button(
                    label="Download Overall Report (CSV)",
                    data=csv_data,
                    file_name="overall_attendance_report.csv",
                    mime="text/csv",
                    use_container_width=True
                )

            else:
                st.info(
                    "No attendance records available for selected dates."
                )

        # SUBJECT-WISE REPORT
        with tab2:

            st.subheader("Subject-wise Attendance Report")

            subject_query = """
                SELECT
                    sub.subject_name,
                    COUNT(*) AS total_classes,
                    SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END) AS present_count,
                    SUM(CASE WHEN a.status = 'Absent' THEN 1 ELSE 0 END) AS absent_count
                FROM attendance a
                JOIN students s ON a.student_id = s.student_id
                JOIN subjects sub ON a.subject_id = sub.subject_id
                WHERE a.attendance_date BETWEEN %s AND %s
            """

            subject_params = [from_date, to_date]

            if semester_id is not None:
                subject_query += " AND s.semester_id = %s"
                subject_params.append(semester_id)

            subject_query += """
                GROUP BY sub.subject_id, sub.subject_name
                ORDER BY sub.subject_name
            """

            cursor.execute(subject_query, tuple(subject_params))
            subject_records = cursor.fetchall()

            if subject_records:

                chart_subjects = []

                for index, record in enumerate(subject_records, start=1):

                    subject_total = int(record["total_classes"] or 0)
                    subject_present = int(record["present_count"] or 0)
                    subject_absent = int(record["absent_count"] or 0)

                    subject_percentage = (
                        subject_present / subject_total * 100
                        if subject_total > 0 else 0.0
                    )

                    chart_subjects.append({
                        "Subject": record["subject_name"],
                        "Attendance Percentage": round(subject_percentage, 2)
                    })

                    with st.expander(
                        f"{index}. {record['subject_name']}"
                    ):

                        col1, col2, col3 = st.columns(3)

                        col1.metric("Total Records", subject_total)
                        col2.metric("Present", subject_present)
                        col3.metric("Absent", subject_absent)

                        st.write(
                            f"Attendance Percentage: {subject_percentage:.2f}%"
                        )

                        st.progress(float(subject_percentage / 100))

                st.divider()
                st.subheader("Subject-wise Attendance Comparison")

                st.bar_chart(
                    chart_subjects,
                    x="Subject",
                    y="Attendance Percentage"
                )

            else:
                st.info(
                    "No subject attendance records found for selected dates."
                )

        # STUDENT-WISE REPORT
        with tab3:

            st.subheader("Student-wise Attendance Report")

            search_text = st.text_input(
                "Search Student by Name or Roll Number",
                placeholder="Enter student name or roll number..."
            )

            student_query = """
                SELECT
                    s.student_id,
                    s.student_name,
                    s.roll_number,
                    COUNT(*) AS total_classes,
                    SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END) AS present,
                    SUM(CASE WHEN a.status = 'Absent' THEN 1 ELSE 0 END) AS absent
                FROM attendance a
                JOIN students s ON a.student_id = s.student_id
                WHERE a.attendance_date BETWEEN %s AND %s
            """

            student_params = [from_date, to_date]
            conditions = []

            if semester_id is not None:
                conditions.append("s.semester_id = %s")
                student_params.append(semester_id)

            if search_text.strip():

                conditions.append(
                    "(s.student_name LIKE %s OR s.roll_number LIKE %s)"
                )

                search_value = f"%{search_text.strip()}%"
                student_params.extend([search_value, search_value])

            if conditions:
                student_query += " AND " + " AND ".join(conditions)

            student_query += """
                GROUP BY s.student_id, s.student_name, s.roll_number
                ORDER BY s.student_name
            """

            cursor.execute(student_query, tuple(student_params))
            student_records = cursor.fetchall()

            if student_records:

                for index, record in enumerate(student_records, start=1):

                    student_total = int(record["total_classes"] or 0)
                    student_present = int(record["present"] or 0)
                    student_absent = int(record["absent"] or 0)

                    student_percentage = (
                        student_present / student_total * 100
                        if student_total > 0 else 0.0
                    )

                    record["total_classes"] = student_total
                    record["present"] = student_present
                    record["absent"] = student_absent
                    record["percentage"] = round(student_percentage, 2)

                    with st.expander(
                        f"{index}. {record['student_name']} - {record['roll_number']}"
                    ):

                        col1, col2, col3 = st.columns(3)

                        col1.metric("Total Classes", student_total)
                        col2.metric("Present", student_present)
                        col3.metric("Absent", student_absent)

                        st.write(
                            f"Attendance Percentage: {student_percentage:.2f}%"
                        )

                        st.progress(float(student_percentage / 100))

                csv_data = generate_student_summary_csv(student_records)

                st.download_button(
                    label="Download Student Report (CSV)",
                    data=csv_data,
                    file_name="student_attendance_report.csv",
                    mime="text/csv",
                    use_container_width=True
                )

            else:
                st.info(
                    "No student attendance records found for selected dates."
                )

        # LOW ATTENDANCE STUDENTS
        st.divider()
        st.subheader("Low Attendance Students")

        st.caption(
            "Students with attendance below the minimum target of 75%."
        )

        attendance_limit = 75

        low_attendance_query = """
            SELECT
                s.student_name,
                s.roll_number,
                COUNT(a.attendance_id) AS total_classes,
                COALESCE(
                    SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END),
                    0
                ) AS present
            FROM students s
            LEFT JOIN attendance a
                ON s.student_id = a.student_id
                AND a.attendance_date BETWEEN %s AND %s
        """

        low_params = [from_date, to_date]

        if semester_id is not None:
            low_attendance_query += " WHERE s.semester_id = %s"
            low_params.append(semester_id)

        low_attendance_query += """
            GROUP BY s.student_id, s.student_name, s.roll_number
            HAVING COUNT(a.attendance_id) = 0
                OR (
                    SUM(
                        CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END
                    ) * 100.0 / NULLIF(COUNT(a.attendance_id), 0)
                ) < %s
            ORDER BY s.student_name
        """

        low_params.append(attendance_limit)

        cursor.execute(low_attendance_query, tuple(low_params))
        low_students = cursor.fetchall()

        if low_students:

            low_report_records = []

            for index, student in enumerate(low_students, start=1):

                total_classes = int(student["total_classes"] or 0)
                present_classes = int(student["present"] or 0)

                attendance_percentage = (
                    present_classes / total_classes * 100
                    if total_classes > 0 else 0.0
                )

                low_report_records.append({
                    "Student Name": student["student_name"],
                    "Roll Number": student["roll_number"],
                    "Total Classes": total_classes,
                    "Present Classes": present_classes,
                    "Attendance Percentage": f"{attendance_percentage:.2f}%",
                    "Status": (
                        "No Attendance Records"
                        if total_classes == 0
                        else "Low Attendance"
                    )
                })

                with st.expander(
                    f"{index}. {student['student_name']} - {student['roll_number']}"
                ):

                    col1, col2 = st.columns(2)

                    with col1:
                        st.write(f"**Total Classes:** {total_classes}")
                        st.write(f"**Present Classes:** {present_classes}")

                    with col2:
                        st.write(
                            f"**Attendance:** {attendance_percentage:.2f}%"
                        )

                    if total_classes == 0:
                        st.warning("No attendance records available.")
                    else:
                        st.warning("Low Attendance! Below 75%.")

            # LOW ATTENDANCE CSV DOWNLOAD
            csv_buffer = StringIO()

            csv_writer = csv.DictWriter(
                csv_buffer,
                fieldnames=[
                    "Student Name",
                    "Roll Number",
                    "Total Classes",
                    "Present Classes",
                    "Attendance Percentage",
                    "Status"
                ]
            )

            csv_writer.writeheader()
            csv_writer.writerows(low_report_records)

            st.download_button(
                label="Download Low Attendance Report (CSV)",
                data=csv_buffer.getvalue(),
                file_name="low_attendance_report.csv",
                mime="text/csv",
                use_container_width=True
            )

        else:
            st.success(
                "No students have attendance below 75%."
            )

    except Exception as error:

        connection.rollback()
        st.error(f"Reports Error: {error}")

    finally:

        cursor.close()
        connection.close()


if __name__ == "__main__":
    show_attendance_reports()
