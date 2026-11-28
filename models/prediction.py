
def get_risk_category(percentage):
    """Return attendance risk category."""

    if percentage >= 75:
        return "Low Risk"

    elif percentage >= 60:
        return "Medium Risk"

    return "High Risk"


def get_attendance_trend(slope):
    """Identify attendance trend."""

    if slope > 0.02:
        return "Improving"

    elif slope < -0.02:
        return "Declining"

    return "Stable"


def predict_attendance(attendance_records):
    """
    Predict future attendance using Linear Regression.

    Attendance records must contain a status field.
    """

    if not attendance_records:
        return {
            "success": False,
            "message": "No attendance records available."
        }

    # Convert attendance status into numeric values
    values = []

    for record in attendance_records:

        if not isinstance(record, dict):
            continue

        status = str(
            record.get("status", "")
        ).strip().lower()

        if status == "present":
            values.append(1)

        elif status == "absent":
            values.append(0)

    if not values:
        return {
            "success": False,
            "message": "No valid attendance records found."
        }

    # Calculate current attendance
    total = len(values)
    present = sum(values)
    absent = total - present

    current_percentage = (present / total) * 100

    # Basic estimation when records are insufficient
    if total < 3:

        predicted_percentage = current_percentage

        return {
            "success": True,
            "current_percentage": round(current_percentage, 2),
            "predicted_percentage": round(predicted_percentage, 2),
            "risk_category": get_risk_category(predicted_percentage),
            "model": "Average Attendance Estimation",
            "total_classes": total,
            "present_classes": present,
            "absent_classes": absent,
            "future_classes": 5,
            "attendance_trend": "Insufficient Data",
            "future_predictions": [],
            "message": (
                "More attendance records are needed "
                "for reliable trend prediction."
            )
        }

    # Linear Regression Calculation
    x_values = list(range(total))

    x_mean = sum(x_values) / total
    y_mean = sum(values) / total

    numerator = sum(
        (x_values[i] - x_mean) * (values[i] - y_mean)
        for i in range(total)
    )

    denominator = sum(
        (x - x_mean) ** 2
        for x in x_values
    )

    slope = numerator / denominator if denominator else 0

    intercept = y_mean - slope * x_mean

    # Predict attendance for the next 5 classes
    future_predictions = []

    for i in range(total, total + 5):

        prediction = intercept + slope * i

        prediction = max(0, min(1, prediction))

        future_predictions.append(prediction)

    predicted_percentage = (
        sum(future_predictions) / len(future_predictions)
    ) * 100

    # Attendance trend
    attendance_trend = get_attendance_trend(slope)

    return {
        "success": True,
        "current_percentage": round(current_percentage, 2),
        "predicted_percentage": round(predicted_percentage, 2),
        "risk_category": get_risk_category(predicted_percentage),
        "model": "Linear Regression",
        "total_classes": total,
        "present_classes": present,
        "absent_classes": absent,
        "future_classes": 5,
        "attendance_trend": attendance_trend,
        "future_predictions": [
            round(value * 100, 2)
            for value in future_predictions
        ],
        "message": (
            "Attendance prediction generated successfully "
            "using Linear Regression."
        )
    }


def save_prediction_result(
    connection,
    student_id,
    subject_id,
    prediction_result
):
    """
    Save AI prediction result into prediction_results table.

    subject_id = None for overall attendance prediction.
    subject_id = actual subject ID for subject-wise prediction.
    """

    if not prediction_result or not prediction_result.get("success"):
        return {
            "success": False,
            "message": "Invalid prediction result."
        }

    if not student_id:
        return {
            "success": False,
            "message": "Student ID is required."
        }

    try:

        predicted_percentage = float(
            prediction_result.get("predicted_percentage", 0)
        )

        risk_category = prediction_result.get("risk_category")

        # Convert Python risk category to database ENUM values
        risk_mapping = {
            "Low Risk": "Good",
            "Medium Risk": "Warning",
            "High Risk": "Critical"
        }

        database_risk = risk_mapping.get(risk_category)

        if database_risk is None:
            return {
                "success": False,
                "message": "Invalid attendance risk category."
            }

        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO prediction_results
            (
                student_id,
                subject_id,
                attendance_percentage,
                risk_level
            )
            VALUES (%s, %s, %s, %s)
            """,
            (
                student_id,
                subject_id,
                predicted_percentage,
                database_risk
            )
        )

        connection.commit()

        return {
            "success": True,
            "prediction_id": cursor.lastrowid,
            "message": "Prediction result saved successfully."
        }

    except Exception as error:

        connection.rollback()

        return {
            "success": False,
            "message": f"Database saving failed: {error}"
        }

    finally:

        if "cursor" in locals():
            cursor.close()
