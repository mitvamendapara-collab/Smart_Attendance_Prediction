
import streamlit as st
import math

from database.db_connection import get_connection
from models.prediction import (
    predict_attendance,
    save_prediction_result
)


def apply_prediction_style():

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


def show_prediction_details(result):

    if not result.get("success"):
        st.info(result.get("message", "Prediction unavailable."))
        return

    current = result.get("current_percentage", 0)
    predicted = result.get("predicted_percentage", 0)

    col1, col2 = st.columns(2)

    col1.metric("Current Attendance", f"{current:.2f}%")
    col2.metric("Predicted Attendance", f"{predicted:.2f}%")

    risk = result.get("risk_category")

    if risk == "Low Risk":
        st.success("Attendance Risk: Low Risk")

    elif risk == "Medium Risk":
        st.warning("Attendance Risk: Medium Risk")

    else:
        st.error("Attendance Risk: High Risk")

    st.write(
        f"Attendance Trend: "
        f"{result.get('attendance_trend', 'Not available')}"
    )

    st.caption(
        f"Prediction Model: {result.get('model', 'Not specified')}"
    )

    future_predictions = result.get("future_predictions", [])

    if future_predictions:

        st.markdown("### Future Attendance Prediction")
        st.caption("Estimated attendance for the next 5 classes.")

        chart_data = {
            "Predicted Attendance (%)": future_predictions
        }

        st.line_chart(chart_data)

        for index, value in enumerate(future_predictions, start=1):
            st.write(f"Class {index}: {value:.2f}%")


def show_attendance_prediction():

    # STUDENT-ONLY ACCESS PROTECTION
    role = st.session_state.get("role", "").lower()

    if role != "student":
        st.error(
            "Access Denied! Only students can access AI Attendance Prediction."
        )
        return

    apply_prediction_style()

    st.markdown("""
        <div class="page-header">
            <h1>AI Attendance Prediction</h1>
            <p>Understand your attendance trends and predict future performance</p>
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
            SELECT student_id, student_name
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
                <p>Your personal AI-powered attendance analysis</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        # GET ATTENDANCE RECORDS
        cursor.execute(
            """
            SELECT
                a.attendance_id,
                a.attendance_date,
                a.status,
                a.subject_id,
                sub.subject_name
            FROM attendance a
            JOIN subjects sub
                ON a.subject_id = sub.subject_id
            WHERE a.student_id = %s
            ORDER BY a.attendance_date ASC, a.attendance_id ASC
            """,
            (student_id,)
        )

        records = cursor.fetchall()

        if not records:
            st.info("No attendance records available yet.")
            return

        # OVERALL ATTENDANCE SUMMARY
        total = len(records)

        present = sum(
            1 for record in records
            if str(record["status"]).lower() == "present"
        )

        absent = sum(
            1 for record in records
            if str(record["status"]).lower() == "absent"
        )

        percentage = (present / total) * 100

        st.divider()
        st.subheader("Current Attendance")

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Classes", total)
        col2.metric("Present", present)
        col3.metric("Absent", absent)

        st.metric("Attendance Percentage", f"{percentage:.2f}%")

        st.progress(min(percentage / 100, 1.0))

        if percentage < 75:
            st.warning(
                "Your attendance is below 75%. "
                "You need to attend more classes."
            )
        else:
            st.success("You have achieved the 75% attendance target.")

        # OVERALL AI PREDICTION
        st.divider()
        st.subheader("Overall AI Attendance Prediction")

        overall_result = predict_attendance(records)

        show_prediction_details(overall_result)

        # OVERALL 75% TARGET
        st.divider()
        st.subheader("Overall 75% Attendance Target")

        if percentage >= 75:

            allowed_absences = math.floor(
                (present - (0.75 * total)) / 0.75
            )

            st.success("75% attendance target achieved.")

            st.info(
                f"You can miss approximately {allowed_absences} "
                "future classes while maintaining 75% attendance."
            )

        else:

            required_classes = math.ceil(
                (0.75 * total - present) / 0.25
            )

            st.warning(
                f"Attend the next {max(0, required_classes)} "
                "consecutive classes to reach 75%."
            )

        # SUBJECT-WISE ATTENDANCE
        st.divider()
        st.subheader("Subject-wise Attendance")

        cursor.execute(
            """
            SELECT
                sub.subject_id,
                sub.subject_name,
                COUNT(*) AS total_classes,
                SUM(
                    CASE WHEN a.status = 'Present'
                    THEN 1 ELSE 0 END
                ) AS present_count,
                SUM(
                    CASE WHEN a.status = 'Absent'
                    THEN 1 ELSE 0 END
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

        subjects = cursor.fetchall()
        subject_predictions = []

        for subject in subjects:

            subject_id = subject["subject_id"]
            subject_name = subject["subject_name"]

            subject_total = int(subject["total_classes"] or 0)
            subject_present = int(subject["present_count"] or 0)
            subject_absent = int(subject["absent_count"] or 0)

            subject_percentage = (
                (subject_present / subject_total) * 100
                if subject_total else 0
            )

            with st.expander(subject_name):

                col1, col2, col3 = st.columns(3)

                col1.metric("Total Classes", subject_total)
                col2.metric("Present", subject_present)
                col3.metric("Absent", subject_absent)

                st.write(
                    f"Attendance: {subject_percentage:.2f}%"
                )

                st.progress(
                    min(subject_percentage / 100, 1.0)
                )

                if subject_percentage >= 75:

                    st.success("75% attendance target achieved.")

                    allowed = math.floor(
                        (
                            subject_present
                            - (0.75 * subject_total)
                        ) / 0.75
                    )

                    st.caption(
                        f"Approximate future absences allowed: {allowed}"
                    )

                else:

                    required = math.ceil(
                        (
                            0.75 * subject_total
                            - subject_present
                        ) / 0.25
                    )

                    st.warning(
                        f"Attend the next {max(0, required)} "
                        "consecutive classes to reach 75%."
                    )

                # GET RECORDS FOR THIS SUBJECT
                subject_records = [
                    record for record in records
                    if record["subject_id"] == subject_id
                ]

                subject_result = predict_attendance(
                    subject_records
                )

                st.divider()
                st.markdown("### AI Subject Prediction")

                show_prediction_details(subject_result)

                if subject_result.get("success"):
                    subject_predictions.append(
                        (subject_id, subject_result)
                    )

        # SAVE PREDICTIONS BUTTON
        st.divider()
        st.subheader("Save AI Prediction Results")

        st.info(
            "Click below to save the current overall and "
            "subject-wise prediction results in the database."
        )

        if st.button(
            "Save Prediction Results",
            type="primary",
            use_container_width=True
        ):

            if not overall_result.get("success"):

                st.error(
                    "Overall prediction is not available. "
                    "No results were saved."
                )

            else:

                save_messages = []

                # SAVE OVERALL PREDICTION
                overall_save = save_prediction_result(
                    connection,
                    student_id,
                    None,
                    overall_result
                )

                save_messages.append(
                    ("Overall Attendance", overall_save)
                )

                # SAVE SUBJECT-WISE PREDICTIONS
                for subject_id, subject_result in subject_predictions:

                    subject_save = save_prediction_result(
                        connection,
                        student_id,
                        subject_id,
                        subject_result
                    )

                    save_messages.append(
                        ("Subject Prediction", subject_save)
                    )

                successful = 0
                failed = 0

                for label, save_result in save_messages:

                    if save_result.get("success"):
                        successful += 1

                    else:
                        failed += 1

                        st.error(
                            f"{label}: "
                            f"{save_result.get('message')}"
                        )

                if successful:
                    st.success(
                        f"{successful} prediction result(s) "
                        "saved successfully."
                    )

                if failed:
                    st.warning(
                        f"{failed} prediction result(s) could not be saved."
                    )

    except Exception as error:

        st.error(f"Prediction Error: {error}")

    finally:

        cursor.close()
        connection.close()


if __name__ == "__main__":
    show_attendance_prediction()
