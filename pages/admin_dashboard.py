
import streamlit as st

from database.db_connection import get_connection
from models.prediction import predict_attendance

from pages.student_management import show_student_management
from pages.subject_management import show_subject_management
from pages.attendance_management import show_attendance_management
from pages.attendance_reports import show_attendance_reports
from pages.teacher_management import show_teacher_management

def apply_dashboard_style():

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
        padding: 20px;
        border-radius: 14px;
        box-shadow: 0 5px 18px rgba(0,0,0,0.18);
    }

    [data-testid="stMetricLabel"] {
        color: #a9bdd8 !important;
    }

    [data-testid="stMetricValue"] {
        color: #60a5fa !important;
        font-weight: 800;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #304766;
        border-radius: 12px;
        overflow: hidden;
    }

    [data-testid="stExpander"] {
        background: #17243a;
        border: 1px solid #304766;
        border-radius: 10px;
    }

    hr {
        border-color: #304766;
    }

    .dashboard-header {
        background: linear-gradient(120deg, #1e3a5f, #1d4ed8);
        padding: 28px 30px;
        border-radius: 16px;
        margin-bottom: 25px;
        border: 1px solid #3b82f6;
    }

    .dashboard-label {
        color: #bfdbfe;
        font-size: 13px;
        letter-spacing: 2px;
        font-weight: 600;
    }

    .dashboard-title {
        color: white;
        font-size: 30px;
        font-weight: 800;
        margin: 8px 0;
    }

    .dashboard-description {
        color: #dbeafe;
        font-size: 14px;
        margin: 0;
    }

    .chart-container {
        background: #17243a;
        border: 1px solid #304766;
        padding: 22px;
        border-radius: 14px;
        margin-top: 10px;
    }

    .chart-label {
        color: #e2e8f0;
        font-size: 14px;
        font-weight: 600;
        margin-bottom: 8px;
    }

    .chart-track {
        background: #263852;
        height: 18px;
        width: 100%;
        border-radius: 20px;
        overflow: hidden;
        margin-bottom: 20px;
    }

    .chart-present {
        background: linear-gradient(90deg, #16a34a, #4ade80);
        height: 18px;
        border-radius: 20px;
    }

    .chart-absent {
        background: linear-gradient(90deg, #dc2626, #fb7185);
        height: 18px;
        border-radius: 20px;
    }

    .chart-total {
        color: #94a3b8;
        font-size: 13px;
        margin-top: 8px;
    }
    </style>
    """, unsafe_allow_html=True)


def show_dashboard_header(title, description):

    st.markdown(f"""
    <div class="dashboard-header">
        <div class="dashboard-label">
            SMART ATTENDANCE SYSTEM
        </div>
        <div class="dashboard-title">
            {title}
        </div>
        <p class="dashboard-description">
            {description}
        </p>
    </div>
    """, unsafe_allow_html=True)


def show_admin_dashboard():

    role = st.session_state.get("role", "").lower()

    apply_dashboard_style()

    # TEACHER ACCESS
    if role == "teacher":

        show_dashboard_header(
            "Teacher Dashboard",
            "Manage student attendance and view previous records."
        )

        st.sidebar.title("Teacher Menu")
        st.sidebar.write(
            f"Welcome, {st.session_state.get('username', '')}"
        )
        st.sidebar.write("Role: Teacher")

        st.info(
            "You can mark attendance and view previous attendance records."
        )

        show_attendance_management()
        return

    # STUDENT ACCESS PROTECTION
    if role == "student":
        st.error(
            "Access Denied! Students cannot access the Admin Dashboard."
        )
        return

    # ADMIN ACCESS PROTECTION
    if role != "admin":
        st.error("Unauthorized Access!")
        return

    # ADMIN HEADER
    show_dashboard_header(
        "Admin Dashboard",
        "Manage students, subjects and attendance analytics."
    )

    st.sidebar.title("ADMIN PANEL")
    st.sidebar.write(
        f"Welcome, {st.session_state.get('username', '')}"
    )
    st.sidebar.write("Role: Administrator")

    menu = st.sidebar.selectbox(
        "Navigation Menu",
        [
            "Dashboard",
            "Manage Students",
            "Manage Teachers",
            "Manage Subjects",
            "Manage Attendance",
            "View Reports"
        ]
    )

    # DASHBOARD
    if menu == "Dashboard":

        st.subheader("System Overview")

        connection = get_connection()

        if connection is None:
            st.error("Database Connection Failed!")
            return

        cursor = connection.cursor(dictionary=True)

        try:

            # TOTAL STUDENTS
            cursor.execute(
                "SELECT COUNT(*) AS total FROM students"
            )
            total_students = int(cursor.fetchone()["total"] or 0)

            # TOTAL SUBJECTS
            cursor.execute(
                "SELECT COUNT(*) AS total FROM subjects"
            )
            total_subjects = int(cursor.fetchone()["total"] or 0)

            # TOTAL SEMESTERS
            cursor.execute(
                "SELECT COUNT(*) AS total FROM semesters"
            )
            total_semesters = int(cursor.fetchone()["total"] or 0)

            # ATTENDANCE SUMMARY
            cursor.execute("""
                SELECT
                    COUNT(*) AS total_attendance,
                    SUM(CASE WHEN status = 'Present' THEN 1 ELSE 0 END)
                        AS present_count,
                    SUM(CASE WHEN status = 'Absent' THEN 1 ELSE 0 END)
                        AS absent_count
                FROM attendance
            """)

            attendance_summary = cursor.fetchone()

            total_attendance = int(
                attendance_summary["total_attendance"] or 0
            )

            present_count = int(
                attendance_summary["present_count"] or 0
            )

            absent_count = int(
                attendance_summary["absent_count"] or 0
            )

            attendance_percentage = (
                present_count / total_attendance * 100
                if total_attendance > 0 else 0.0
            )

            # ACADEMIC STATISTICS
            st.subheader("Academic Statistics")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("Total Students", total_students)
            col2.metric("Total Subjects", total_subjects)
            col3.metric("Total Semesters", total_semesters)
            col4.metric("Attendance Records", total_attendance)

            st.divider()

            # ATTENDANCE OVERVIEW
            st.subheader("Attendance Overview")

            col1, col2, col3 = st.columns(3)

            col1.metric("Present", present_count)
            col2.metric("Absent", absent_count)

            col3.metric(
                "Attendance Percentage",
                f"{attendance_percentage:.2f}%"
            )

            st.progress(
                min(float(attendance_percentage / 100), 1.0)
            )

            if total_attendance == 0:
                st.info("No attendance records available.")

            elif attendance_percentage >= 75:
                st.success(
                    "Overall attendance performance is satisfactory."
                )

            else:
                st.warning(
                    "Overall attendance is below the 75% target."
                )

            st.divider()

            # ATTENDANCE DISTRIBUTION
            st.subheader("Attendance Distribution")

            if total_attendance > 0:

                present_width = (
                    present_count / total_attendance * 100
                )

                absent_width = (
                    absent_count / total_attendance * 100
                )

                st.markdown(f"""
                <div class="chart-container">

                    <div class="chart-label">
                        Present: {present_count}
                        ({present_width:.2f}%)
                    </div>

                    <div class="chart-track">
                        <div class="chart-present"
                             style="width: {present_width}%;">
                        </div>
                    </div>

                    <div class="chart-label">
                        Absent: {absent_count}
                        ({absent_width:.2f}%)
                    </div>

                    <div class="chart-track">
                        <div class="chart-absent"
                             style="width: {absent_width}%;">
                        </div>
                    </div>

                    <div class="chart-total">
                        Total Attendance Records: {total_attendance}
                    </div>

                </div>
                """, unsafe_allow_html=True)

            else:
                st.info(
                    "Chart will be available after attendance is recorded."
                )

            st.divider()

            # SUBJECT-WISE STATISTICS
            st.subheader("Subject-wise Attendance Statistics")

            cursor.execute("""
                SELECT
                    sub.subject_name,
                    COUNT(a.attendance_id) AS total_classes,
                    SUM(
                        CASE WHEN a.status = 'Present'
                        THEN 1 ELSE 0 END
                    ) AS present_count,
                    SUM(
                        CASE WHEN a.status = 'Absent'
                        THEN 1 ELSE 0 END
                    ) AS absent_count
                FROM subjects sub
                LEFT JOIN attendance a
                    ON sub.subject_id = a.subject_id
                GROUP BY sub.subject_id, sub.subject_name
                ORDER BY sub.subject_name
            """)

            subject_statistics = cursor.fetchall()

            if subject_statistics:

                display_subjects = []

                for subject in subject_statistics:

                    subject_total = int(
                        subject["total_classes"] or 0
                    )

                    subject_present = int(
                        subject["present_count"] or 0
                    )

                    subject_absent = int(
                        subject["absent_count"] or 0
                    )

                    subject_percentage = (
                        subject_present / subject_total * 100
                        if subject_total > 0 else 0.0
                    )

                    display_subjects.append({
                        "Subject": subject["subject_name"],
                        "Total Classes": subject_total,
                        "Present": subject_present,
                        "Absent": subject_absent,
                        "Attendance %": round(
                            subject_percentage, 2
                        )
                    })

                st.dataframe(
                    display_subjects,
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.info("No subject records available.")

            st.divider()

            # STUDENTS BELOW 75%
            st.subheader("Students Below 75% Attendance")

            cursor.execute("""
                SELECT
                    s.student_name,
                    s.roll_number,
                    COUNT(a.attendance_id) AS total_classes,
                    SUM(
                        CASE WHEN a.status = 'Present'
                        THEN 1 ELSE 0 END
                    ) AS present_count,
                    SUM(
                        CASE WHEN a.status = 'Absent'
                        THEN 1 ELSE 0 END
                    ) AS absent_count
                FROM students s
                JOIN attendance a
                    ON s.student_id = a.student_id
                GROUP BY
                    s.student_id,
                    s.student_name,
                    s.roll_number
                HAVING
                    COUNT(a.attendance_id) > 0
                    AND (
                        SUM(
                            CASE WHEN a.status = 'Present'
                            THEN 1 ELSE 0 END
                        ) * 100.0 / COUNT(a.attendance_id)
                    ) < 75
                ORDER BY s.student_name
            """)

            low_attendance_students = cursor.fetchall()

            if low_attendance_students:

                low_attendance_data = []

                for student in low_attendance_students:

                    student_total = int(
                        student["total_classes"] or 0
                    )

                    student_present = int(
                        student["present_count"] or 0
                    )

                    student_absent = int(
                        student["absent_count"] or 0
                    )

                    student_percentage = (
                        student_present / student_total * 100
                        if student_total > 0 else 0.0
                    )

                    low_attendance_data.append({
                        "Student Name": student["student_name"],
                        "Roll Number": student["roll_number"],
                        "Total Classes": student_total,
                        "Present": student_present,
                        "Absent": student_absent,
                        "Attendance %": round(
                            student_percentage, 2
                        )
                    })

                st.warning(
                    f"{len(low_attendance_data)} student(s) "
                    "have attendance below 75%."
                )

                st.dataframe(
                    low_attendance_data,
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.success(
                    "No students are currently below 75% attendance."
                )

            st.divider()

            # AI ATTENDANCE PREDICTION
            st.subheader("AI Attendance Prediction Results")

            cursor.execute("""
                SELECT
                    s.student_id,
                    s.student_name,
                    s.roll_number,
                    a.status
                FROM students s
                LEFT JOIN attendance a
                    ON s.student_id = a.student_id
                ORDER BY s.student_name, a.attendance_id
            """)

            prediction_records = cursor.fetchall()

            student_records = {}

            for record in prediction_records:

                student_id = record["student_id"]

                if student_id not in student_records:

                    student_records[student_id] = {
                        "student_name": record["student_name"],
                        "roll_number": record["roll_number"],
                        "attendance": []
                    }

                if record["status"] is not None:

                    student_records[student_id]["attendance"].append({
                        "status": record["status"]
                    })

            prediction_data = []

            for student_id, student in student_records.items():

                result = predict_attendance(
                    student["attendance"]
                )

                if result.get("success"):

                    prediction_data.append({
                        "Student Name": student["student_name"],
                        "Roll Number": student["roll_number"],
                        "Current Attendance %": result[
                            "current_percentage"
                        ],
                        "Predicted Attendance %": result[
                            "predicted_percentage"
                        ],
                        "Risk Category": result["risk_category"],
                        "Attendance Trend": result.get(
                            "attendance_trend",
                            "Not Available"
                        )
                    })

                else:

                    prediction_data.append({
                        "Student Name": student["student_name"],
                        "Roll Number": student["roll_number"],
                        "Current Attendance %": "N/A",
                        "Predicted Attendance %": "N/A",
                        "Risk Category": "Insufficient Data",
                        "Attendance Trend": "Insufficient Data"
                    })

            if prediction_data:

                st.caption(
                    "Predictions are calculated from existing attendance "
                    "records using the trend-based Linear Regression approach."
                )

                st.dataframe(
                    prediction_data,
                    use_container_width=True,
                    hide_index=True
                )

                high_risk_count = sum(
                    1 for item in prediction_data
                    if item["Risk Category"] == "High Risk"
                )

                medium_risk_count = sum(
                    1 for item in prediction_data
                    if item["Risk Category"] == "Medium Risk"
                )

                low_risk_count = sum(
                    1 for item in prediction_data
                    if item["Risk Category"] == "Low Risk"
                )

                st.subheader("AI Risk Summary")

                col1, col2, col3 = st.columns(3)

                col1.metric("High Risk", high_risk_count)
                col2.metric("Medium Risk", medium_risk_count)
                col3.metric("Low Risk", low_risk_count)

            else:
                st.info(
                    "No student records available for AI prediction."
                )

            st.divider()

            # SAVED AI PREDICTION HISTORY
            st.subheader("Saved AI Prediction History")

            cursor.execute("""
                SELECT
                    pr.prediction_id,
                    s.student_name,
                    s.roll_number,
                    sub.subject_name,
                    pr.attendance_percentage,
                    pr.risk_level,
                    pr.prediction_date
                FROM prediction_results pr
                JOIN students s
                    ON pr.student_id = s.student_id
                LEFT JOIN subjects sub
                    ON pr.subject_id = sub.subject_id
                ORDER BY
                    pr.prediction_date DESC,
                    pr.prediction_id DESC
                LIMIT 100
            """)

            saved_predictions = cursor.fetchall()

            if saved_predictions:

                history_data = []

                for record in saved_predictions:

                    prediction_date = record["prediction_date"]

                    history_data.append({
                        "Student Name": record["student_name"],
                        "Roll Number": record["roll_number"],
                        "Prediction Type": (
                            record["subject_name"]
                            if record["subject_name"]
                            else "Overall Attendance"
                        ),
                        "Predicted Attendance %": float(
                            record["attendance_percentage"]
                        ),
                        "Risk Level": record["risk_level"],
                        "Prediction Date": str(prediction_date)
                    })

                st.caption(
                    "Showing the latest 100 saved prediction records."
                )

                st.dataframe(
                    history_data,
                    use_container_width=True,
                    hide_index=True
                )

                st.subheader("Saved Prediction Summary")

                good_count = sum(
                    1 for item in history_data
                    if item["Risk Level"] == "Good"
                )

                warning_count = sum(
                    1 for item in history_data
                    if item["Risk Level"] == "Warning"
                )

                critical_count = sum(
                    1 for item in history_data
                    if item["Risk Level"] == "Critical"
                )

                col1, col2, col3 = st.columns(3)

                col1.metric("Good", good_count)
                col2.metric("Warning", warning_count)
                col3.metric("Critical", critical_count)

            else:
                st.info(
                    "No saved AI prediction history available yet. "
                    "Prediction records will appear here after students "
                    "save their results."
                )

            st.divider()

            # RECENT ATTENDANCE ACTIVITY
            st.subheader("Recent Attendance Activity")

            cursor.execute("""
                SELECT
                    s.student_name,
                    s.roll_number,
                    sub.subject_name,
                    a.attendance_date,
                    a.status
                FROM attendance a
                JOIN students s
                    ON a.student_id = s.student_id
                JOIN subjects sub
                    ON a.subject_id = sub.subject_id
                ORDER BY
                    a.attendance_date DESC,
                    a.attendance_id DESC
                LIMIT 10
            """)

            recent_records = cursor.fetchall()

            if recent_records:

                for index, record in enumerate(
                    recent_records, start=1
                ):

                    with st.expander(
                        f"{index}. {record['student_name']} - "
                        f"{record['subject_name']}"
                    ):

                        st.write(
                            f"Roll Number: {record['roll_number']}"
                        )

                        st.write(
                            f"Subject: {record['subject_name']}"
                        )

                        st.write(
                            f"Date: {record['attendance_date']}"
                        )

                        st.write(
                            f"Status: {record['status']}"
                        )

            else:
                st.info("No recent attendance activity found.")

            st.divider()

            # QUICK NAVIGATION
            st.subheader("Quick Navigation")

            st.write(
                "Use the Admin Menu in the sidebar to manage the system."
            )

            st.markdown("""
            - **Manage Students:** Add, edit, search and delete students.
            - **Manage Subjects:** Manage semester-wise subjects.
            - **Manage Attendance:** Mark and view student attendance.
            - **View Reports:** View overall, subject-wise and student-wise reports.
            """)

        except Exception as error:

            st.error(f"Dashboard Error: {error}")

        finally:

            cursor.close()
            connection.close()

    elif menu == "Manage Students":

        show_student_management()

    elif menu == "Manage Subjects":

        show_subject_management()

    elif menu == "Manage Attendance":

        show_attendance_management()

    elif menu == "Manage Teachers":

       show_teacher_management()

    elif menu == "View Reports":

        show_attendance_reports()
