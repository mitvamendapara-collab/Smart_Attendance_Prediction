
import streamlit as st

from database.db_connection import get_connection
from models.prediction import predict_attendance

from pages.student_attendance import show_student_attendance
from pages.attendance_prediction import show_attendance_prediction


def apply_student_style():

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


def show_student_header():

    st.markdown("""
        <div class="page-header">
            <h1>Student Dashboard</h1>
            <p>View your attendance, academic performance and AI predictions</p>
        </div>
    """, unsafe_allow_html=True)


def show_student_dashboard():

    # Role-Based Access Protection
    role = st.session_state.get("role", "").lower()

    if role != "student":
        st.error(
            "Access Denied! Only students can access the Student Dashboard."
        )
        return

    apply_student_style()
    show_student_header()

    username = st.session_state.get("username", "Student")
    user_id = st.session_state.get("user_id")

    st.markdown(
        f"""
        <div class="welcome-card">
            <h3>Welcome, {username}!</h3>
            <p>Here is your attendance and academic performance overview.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.sidebar.title("Student Panel")
    st.sidebar.write(f"Username: {username}")
    st.sidebar.write("Role: Student")

    st.sidebar.divider()

    menu = st.sidebar.selectbox(
        "Student Menu",
        [
            "Dashboard",
            "My Attendance",
            "AI Attendance Prediction"
        ]
    )

    if menu == "Dashboard":

        st.subheader("My Attendance Overview")

        if not user_id:
            st.error("Student account information not found.")
            return

        connection = get_connection()

        if connection is None:
            st.error("Database Connection Failed!")
            return

        cursor = connection.cursor(dictionary=True)

        try:

            # STUDENT PROFILE DETAILS
            cursor.execute(
                """
                SELECT
                    s.student_id,
                    s.student_name,
                    s.roll_number,
                    s.course,
                    s.email,
                    sem.semester_name
                FROM students s
                LEFT JOIN semesters sem
                    ON s.semester_id = sem.semester_id
                WHERE s.user_id = %s
                """,
                (user_id,)
            )

            student = cursor.fetchone()

            if not student:
                st.warning("Student record not found.")
                return

            student_id = student["student_id"]

            # STUDENT PROFILE
            st.divider()
            st.subheader("My Profile")

            col1, col2 = st.columns(2)

            with col1:
                st.write(f"**Student Name:** {student['student_name']}")
                st.write(f"**Roll Number:** {student['roll_number']}")
                st.write(f"**Course:** {student['course']}")

            with col2:
                st.write(
                    f"**Semester:** "
                    f"{student['semester_name'] or 'Not Available'}"
                )
                st.write(
                    f"**Email:** {student['email'] or 'Not Available'}"
                )
                st.write(f"**Username:** {username}")

            st.divider()

            # OVERALL ATTENDANCE SUMMARY
            st.subheader("Overall Attendance Summary")

            cursor.execute(
                """
                SELECT
                    COUNT(*) AS total_classes,
                    SUM(
                        CASE
                            WHEN status = 'Present' THEN 1
                            ELSE 0
                        END
                    ) AS present_count,
                    SUM(
                        CASE
                            WHEN status = 'Absent' THEN 1
                            ELSE 0
                        END
                    ) AS absent_count
                FROM attendance
                WHERE student_id = %s
                """,
                (student_id,)
            )

            summary = cursor.fetchone()

            total = int(summary["total_classes"] or 0)
            present = int(summary["present_count"] or 0)
            absent = int(summary["absent_count"] or 0)

            percentage = (
                present / total * 100
                if total > 0 else 0.0
            )

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("Total Classes", total)
            col2.metric("Present", present)
            col3.metric("Absent", absent)
            col4.metric("Attendance", f"{percentage:.2f}%")

            if total > 0:

                st.progress(float(percentage / 100))

                if percentage < 75:
                    st.warning(
                        "Your attendance is below 75%. "
                        "Please attend more classes."
                    )
                else:
                    st.success(
                        "Your attendance is satisfactory."
                    )

            else:
                st.info("No attendance records available yet.")

            st.divider()

            # AI PREDICTION SUMMARY
            st.subheader("AI Attendance Prediction Summary")

            cursor.execute(
                """
                SELECT status
                FROM attendance
                WHERE student_id = %s
                ORDER BY attendance_date ASC, attendance_id ASC
                """,
                (student_id,)
            )

            attendance_records = cursor.fetchall()

            if attendance_records:

                prediction = predict_attendance(
                    attendance_records
                )

                if prediction.get("success"):

                    col1, col2 = st.columns(2)

                    col1.metric(
                        "Current Attendance",
                        f"{prediction['current_percentage']:.2f}%"
                    )

                    col2.metric(
                        "Predicted Attendance",
                        f"{prediction['predicted_percentage']:.2f}%"
                    )

                    st.divider()

                    # ATTENDANCE STATISTICS
                    st.subheader("AI Attendance Statistics")

                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Total Classes",
                        prediction.get("total_classes", total)
                    )

                    col2.metric(
                        "Present Classes",
                        prediction.get("present_classes", present)
                    )

                    col3.metric(
                        "Absent Classes",
                        prediction.get("absent_classes", absent)
                    )

                    st.divider()

                    # RISK CATEGORY
                    st.subheader("Attendance Risk Status")

                    risk = prediction.get("risk_category")

                    if risk == "Low Risk":
                        st.success(f"Attendance Status: {risk}")

                    elif risk == "Medium Risk":
                        st.warning(f"Attendance Status: {risk}")

                    else:
                        st.error(f"Attendance Status: {risk}")

                    # ATTENDANCE TREND
                    st.subheader("Attendance Trend")

                    trend = prediction.get(
                        "attendance_trend",
                        "Not Available"
                    )

                    if trend == "Improving":
                        st.success(
                            "Your attendance trend is improving."
                        )

                    elif trend == "Declining":
                        st.warning(
                            "Your attendance trend is declining. "
                            "Try to attend upcoming classes regularly."
                        )

                    elif trend == "Stable":
                        st.info(
                            "Your attendance trend is stable."
                        )

                    else:
                        st.info(
                            "More attendance records are needed "
                            "to identify your attendance trend."
                        )

                    # FUTURE ATTENDANCE PREDICTIONS
                    future_predictions = prediction.get(
                        "future_predictions", []
                    )

                    if future_predictions:

                        st.subheader(
                            "Next 5 Classes Attendance Prediction"
                        )

                        chart_data = {
                            "Predicted Attendance (%)": future_predictions
                        }

                        st.line_chart(chart_data)

                        for index, value in enumerate(
                            future_predictions,
                            start=1
                        ):
                            st.write(
                                f"Class {index}: "
                                f"{value:.2f}% predicted attendance"
                            )

                    st.divider()

                    # PREDICTION TARGET STATUS
                    st.subheader("75% Attendance Target")

                    predicted_percentage = prediction[
                        "predicted_percentage"
                    ]

                    if predicted_percentage >= 75:

                        st.success(
                            "Your predicted attendance is at or "
                            "above the 75% target."
                        )

                    elif predicted_percentage >= 60:

                        st.warning(
                            "Your predicted attendance needs improvement."
                        )

                    else:

                        st.error(
                            "Your predicted attendance is critical. "
                            "Try to attend upcoming classes regularly."
                        )

                    st.caption(
                        f"Prediction Model: "
                        f"{prediction.get('model', 'Not specified')}"
                    )

                    st.caption(
                        prediction.get("message", "")
                    )

                else:

                    st.info(
                        prediction.get(
                            "message",
                            "Prediction is not available."
                        )
                    )

            else:

                st.info(
                    "AI prediction will be available after "
                    "attendance records are added."
                )

            st.divider()

            # SUBJECT-WISE ATTENDANCE
            st.subheader("Subject-wise Attendance")

            cursor.execute(
                """
                SELECT
                    sub.subject_name,
                    COUNT(*) AS total_classes,
                    SUM(
                        CASE
                            WHEN a.status = 'Present' THEN 1
                            ELSE 0
                        END
                    ) AS present_count,
                    SUM(
                        CASE
                            WHEN a.status = 'Absent' THEN 1
                            ELSE 0
                        END
                    ) AS absent_count
                FROM attendance a
                JOIN subjects sub
                    ON a.subject_id = sub.subject_id
                WHERE a.student_id = %s
                GROUP BY sub.subject_id, sub.subject_name
                ORDER BY sub.subject_name
                """,
                (student_id,)
            )

            subject_records = cursor.fetchall()

            if subject_records:

                subject_chart_data = {}

                for record in subject_records:

                    subject_total = int(
                        record["total_classes"] or 0
                    )

                    subject_present = int(
                        record["present_count"] or 0
                    )

                    subject_absent = int(
                        record["absent_count"] or 0
                    )

                    subject_percentage = (
                        subject_present / subject_total * 100
                        if subject_total > 0 else 0.0
                    )

                    with st.expander(record["subject_name"]):

                        col1, col2, col3 = st.columns(3)

                        col1.metric("Total Classes", subject_total)
                        col2.metric("Present", subject_present)
                        col3.metric("Absent", subject_absent)

                        st.write(
                            f"Attendance: {subject_percentage:.2f}%"
                        )

                        st.progress(
                            float(subject_percentage / 100)
                        )

                        if subject_percentage < 75:
                            st.warning(
                                "Attendance is below 75%."
                            )
                        else:
                            st.success(
                                "Attendance is satisfactory."
                            )

                    subject_chart_data[record["subject_name"]] = (
                        round(subject_percentage, 2)
                    )

                st.subheader(
                    "Subject-wise Attendance Comparison"
                )

                st.bar_chart(subject_chart_data)

            else:

                st.info(
                    "No subject-wise attendance records found."
                )

            st.divider()

            # RECENT ATTENDANCE HISTORY
            st.subheader("Recent Attendance History")

            cursor.execute(
                """
                SELECT
                    sub.subject_name,
                    a.attendance_date,
                    a.status
                FROM attendance a
                JOIN subjects sub
                    ON a.subject_id = sub.subject_id
                WHERE a.student_id = %s
                ORDER BY a.attendance_date DESC, a.attendance_id DESC
                LIMIT 5
                """,
                (student_id,)
            )

            recent_records = cursor.fetchall()

            if recent_records:

                for index, record in enumerate(
                    recent_records,
                    start=1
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

                st.info(
                    "No recent attendance records available."
                )

        except Exception as error:

            st.error(f"Dashboard Error: {error}")

        finally:

            cursor.close()
            connection.close()

    elif menu == "My Attendance":

        show_student_attendance()

    elif menu == "AI Attendance Prediction":

        show_attendance_prediction()


if __name__ == "__main__":
    show_student_dashboard()
